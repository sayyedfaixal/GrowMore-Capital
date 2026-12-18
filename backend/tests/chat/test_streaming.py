from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import pytest

from app.chat.schemas import ChatMessageOut, ChatStreamRequest, ChatThreadOut
from app.chat.streaming import STUB_RESPONSE, stream_chat_response


@pytest.fixture
def current_user_id() -> str:
    return str(uuid4())


@pytest.fixture
def fake_client():
    return AsyncMock()


def _thread(user_id: str) -> ChatThreadOut:
    now = datetime.now(UTC)
    return ChatThreadOut(
        id=uuid4(),
        user_id=UUID(user_id),
        title="New chat",
        created_at=now,
        updated_at=now,
    )


def _message(thread_id: UUID, role: str, sequence: int, content: str) -> ChatMessageOut:
    return ChatMessageOut(
        id=uuid4(),
        thread_id=thread_id,
        role=role,
        sequence=sequence,
        content=content,
        created_at=datetime.now(UTC),
    )


def _run(coro):
    return asyncio.run(coro)


def test_stream_creates_thread_and_persists_messages(
    monkeypatch,
    fake_client,
    current_user_id,
):
    thread = _thread(current_user_id)
    create_thread_mock = AsyncMock(return_value=thread)
    get_thread_mock = AsyncMock()
    next_sequence_mock = AsyncMock(side_effect=[0, 1])
    insert_message_mock = AsyncMock()

    monkeypatch.setattr("app.chat.streaming.create_thread", create_thread_mock)
    monkeypatch.setattr("app.chat.streaming.get_thread", get_thread_mock)
    monkeypatch.setattr("app.chat.streaming.next_sequence", next_sequence_mock)
    monkeypatch.setattr("app.chat.streaming.insert_message", insert_message_mock)

    request = ChatStreamRequest(messages=[{"role": "user", "content": "hello"}])

    chunks = _run(_collect_stream(fake_client, current_user_id, request))

    create_thread_mock.assert_awaited_once()
    get_thread_mock.assert_not_awaited()
    assert next_sequence_mock.await_count == 2
    assert insert_message_mock.await_count == 2

    # First persisted message is the user message.
    first_call = insert_message_mock.await_args_list[0]
    assert first_call.args[2].value == "user"
    assert first_call.args[4] == "hello"

    # Second persisted message is the assistant stub.
    second_call = insert_message_mock.await_args_list[1]
    assert second_call.args[2].value == "assistant"
    assert second_call.args[4] == STUB_RESPONSE

    # The full stub text is reconstructed from deltas.
    text = _reconstruct_text(chunks)
    assert text == STUB_RESPONSE
    assert any(json.loads(chunk.removeprefix("data: "))["type"] == "finish" for chunk in chunks)


def test_stream_uses_existing_thread(monkeypatch, fake_client, current_user_id):
    thread = _thread(current_user_id)
    create_thread_mock = AsyncMock()
    get_thread_mock = AsyncMock(return_value=thread)
    next_sequence_mock = AsyncMock(side_effect=[2, 3])
    insert_message_mock = AsyncMock()

    monkeypatch.setattr("app.chat.streaming.create_thread", create_thread_mock)
    monkeypatch.setattr("app.chat.streaming.get_thread", get_thread_mock)
    monkeypatch.setattr("app.chat.streaming.next_sequence", next_sequence_mock)
    monkeypatch.setattr("app.chat.streaming.insert_message", insert_message_mock)

    request = ChatStreamRequest(
        thread_id=thread.id,
        messages=[{"role": "user", "content": "question"}],
    )

    chunks = _run(_collect_stream(fake_client, current_user_id, request))

    create_thread_mock.assert_not_awaited()
    get_thread_mock.assert_awaited_once_with(fake_client, thread.id, current_user_id)
    assert _reconstruct_text(chunks) == STUB_RESPONSE


def test_stream_falls_back_when_no_user_message(monkeypatch, fake_client, current_user_id):
    thread = _thread(current_user_id)
    create_thread_mock = AsyncMock(return_value=thread)
    next_sequence_mock = AsyncMock(side_effect=[0, 1])
    insert_message_mock = AsyncMock()

    monkeypatch.setattr("app.chat.streaming.create_thread", create_thread_mock)
    monkeypatch.setattr("app.chat.streaming.get_thread", AsyncMock())
    monkeypatch.setattr("app.chat.streaming.next_sequence", next_sequence_mock)
    monkeypatch.setattr("app.chat.streaming.insert_message", insert_message_mock)

    request = ChatStreamRequest(messages=[{"role": "assistant", "content": "only assistant"}])

    _run(_collect_stream(fake_client, current_user_id, request))

    first_call = insert_message_mock.await_args_list[0]
    assert first_call.args[4] == ""


async def _collect_stream(client, user_id, request):
    chunks = []
    async for chunk in stream_chat_response(client, user_id, request):
        chunks.append(chunk)
    return chunks


def _reconstruct_text(chunks: list[str]) -> str:
    text_parts = []
    for chunk in chunks:
        if not chunk.startswith("data: "):
            continue
        payload = json.loads(chunk.removeprefix("data: "))
        if payload.get("type") == "text":
            text_parts.append(payload["text"])
    return "".join(text_parts)
