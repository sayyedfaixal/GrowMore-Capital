from __future__ import annotations

import json
from collections.abc import AsyncIterator

from supabase import AsyncClient

from app.chat.messages import build_ai_sdk_message, extract_last_user_message
from app.chat.schemas import ChatStreamRequest
from app.database.chats import (
    create_thread,
    get_thread,
    insert_message,
    next_sequence,
)
from app.database.models import MessageRole

STUB_RESPONSE = (
    "This is a stubbed response from Document Copilot. "
    "Retrieval and grounding are not yet wired in, but the streaming pipeline is working end to end."
)


def _format_sse(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


async def stream_chat_response(
    client: AsyncClient,
    user_id: str,
    request: ChatStreamRequest,
) -> AsyncIterator[str]:
    """Stream a stubbed assistant reply and persist both messages.

    Yields Server-Sent Event chunks. A new thread is created if no
    `thread_id` is provided. Ownership of an existing thread is enforced
    before any data is returned.
    """
    if request.thread_id is None:
        thread = await create_thread(client, user_id, title="New chat")
        thread_id = thread.id
    else:
        thread = await get_thread(client, request.thread_id, user_id)
        thread_id = thread.id

    last_message = extract_last_user_message(request.messages)
    user_content = last_message or ""

    user_sequence = await next_sequence(client, thread_id)
    await insert_message(
        client,
        thread_id,
        MessageRole.user,
        user_sequence,
        user_content,
        ai_sdk_message=build_ai_sdk_message("user", user_content),
    )

    # Stream the stubbed assistant reply as word deltas.
    words = STUB_RESPONSE.split(" ")
    for index, word in enumerate(words):
        delta = word if index == 0 else f" {word}"
        yield _format_sse({"type": "text", "text": delta})

    assistant_sequence = await next_sequence(client, thread_id)
    await insert_message(
        client,
        thread_id,
        MessageRole.assistant,
        assistant_sequence,
        STUB_RESPONSE,
        ai_sdk_message=build_ai_sdk_message("assistant", STUB_RESPONSE),
    )

    yield _format_sse({"type": "finish"})
