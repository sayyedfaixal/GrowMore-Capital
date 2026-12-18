from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.api import chat as chat_api
from app.auth.dependencies import CurrentUser, get_current_user
from app.chat.schemas import ChatMessageOut, ChatThreadOut
from app.main import app


@pytest.fixture
def current_user() -> CurrentUser:
    return CurrentUser(id=str(uuid4()), email="analyst@example.com")


@pytest.fixture(autouse=True)
def override_auth(current_user: CurrentUser):
    app.dependency_overrides[get_current_user] = lambda: current_user
    yield
    app.dependency_overrides.clear()


def _thread(user_id: str, title: str | None = None) -> ChatThreadOut:
    now = datetime.now(UTC)
    return ChatThreadOut(
        id=uuid4(),
        user_id=UUID(user_id),
        title=title,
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


def test_missing_token_returns_401():
    saved_overrides = dict(app.dependency_overrides)
    app.dependency_overrides.clear()
    try:
        client = TestClient(app)
        response = client.get("/chat/threads")
        assert response.status_code == 401
    finally:
        app.dependency_overrides.update(saved_overrides)


def test_list_threads_returns_user_threads(monkeypatch, current_user):
    thread = _thread(current_user.id, title="My thread")

    async def fake_list_threads(client, user_id: str):
        assert user_id == current_user.id
        return [thread]

    monkeypatch.setattr(chat_api, "list_threads", fake_list_threads)

    client = TestClient(app)
    response = client.get("/chat/threads")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "My thread"


def test_create_thread_returns_new_thread(monkeypatch, current_user):
    thread = _thread(current_user.id, title="New thread")

    async def fake_create_thread(client, user_id: str, title: str | None):
        assert user_id == current_user.id
        assert title == "New thread"
        return thread

    monkeypatch.setattr(chat_api, "create_thread", fake_create_thread)

    client = TestClient(app)
    response = client.post("/chat/threads", json={"title": "New thread"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "New thread"
    assert data["user_id"] == current_user.id


def test_get_thread_messages_returns_history(monkeypatch, current_user):
    thread_id = uuid4()
    messages = [
        _message(thread_id, "user", 0, "hello"),
        _message(thread_id, "assistant", 1, "hi there"),
    ]

    async def fake_list_messages(client, tid: UUID, user_id: str):
        assert user_id == current_user.id
        assert tid == thread_id
        return messages

    monkeypatch.setattr(chat_api, "list_messages", fake_list_messages)

    client = TestClient(app)
    response = client.get(f"/chat/threads/{thread_id}/messages")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["role"] == "user"
    assert data[1]["role"] == "assistant"


def test_get_messages_forbidden_thread_returns_403(monkeypatch, current_user):
    async def fake_list_messages(client, tid: UUID, user_id: str):
        raise HTTPException(status_code=403, detail="Access denied")

    monkeypatch.setattr(chat_api, "list_messages", fake_list_messages)

    client = TestClient(app)
    response = client.get(f"/chat/threads/{uuid4()}/messages")
    assert response.status_code == 403


def test_stream_endpoint_returns_sse_chunks(monkeypatch, current_user):
    captured = {}

    async def fake_stream(client, user_id: str, request):
        captured["user_id"] = user_id
        yield 'data: {"type":"text","text":"Hello"}\n\n'
        yield 'data: {"type":"finish"}\n\n'

    monkeypatch.setattr(chat_api, "stream_chat_response", fake_stream)
    # Avoid real Supabase client creation; the fake stream ignores the client.
    monkeypatch.setattr(
        chat_api, "create_service_role_client", AsyncMock(return_value=AsyncMock())
    )

    client = TestClient(app)
    response = client.post(
        "/chat/stream",
        json={
            "thread_id": str(uuid4()),
            "messages": [{"role": "user", "content": "hi"}],
        },
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert captured["user_id"] == current_user.id
    assert 'data: {"type":"text","text":"Hello"}' in response.text
    assert 'data: {"type":"finish"}' in response.text
