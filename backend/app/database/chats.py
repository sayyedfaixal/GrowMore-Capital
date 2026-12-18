from __future__ import annotations

from uuid import UUID

from fastapi import HTTPException, status
from supabase import AsyncClient

from app.chat.schemas import ChatMessageOut, ChatThreadOut
from app.database.models import MessageRole


def _row_to_thread(row: dict) -> ChatThreadOut:
    return ChatThreadOut.model_validate(row)


def _row_to_message(row: dict) -> ChatMessageOut:
    return ChatMessageOut.model_validate(row)


def _require_owner(thread: ChatThreadOut, user_id: str) -> None:
    if str(thread.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this thread",
        )


async def list_threads(client: AsyncClient, user_id: str) -> list[ChatThreadOut]:
    """Return all threads owned by the user, newest first."""
    response = (
        await client.table("chat_threads")
        .select("*")
        .eq("user_id", str(user_id))
        .order("updated_at", desc=True)
        .execute()
    )
    return [_row_to_thread(row) for row in response.data]


async def create_thread(
    client: AsyncClient,
    user_id: str,
    title: str | None,
) -> ChatThreadOut:
    """Create a new thread for the user."""
    response = (
        await client.table("chat_threads")
        .insert({"user_id": str(user_id), "title": title})
        .execute()
    )
    return _row_to_thread(response.data[0])


async def get_thread(
    client: AsyncClient,
    thread_id: UUID,
    user_id: str,
) -> ChatThreadOut:
    """Fetch a thread and enforce ownership."""
    try:
        response = (
            await client.table("chat_threads")
            .select("*")
            .eq("id", str(thread_id))
            .single()
            .execute()
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found",
        ) from exc

    if response.data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found",
        )

    thread = _row_to_thread(response.data)
    _require_owner(thread, user_id)
    return thread


async def list_messages(
    client: AsyncClient,
    thread_id: UUID,
    user_id: str,
) -> list[ChatMessageOut]:
    """Fetch messages for a thread after verifying ownership."""
    await get_thread(client, thread_id, user_id)
    response = (
        await client.table("chat_messages")
        .select("*")
        .eq("thread_id", str(thread_id))
        .order("sequence")
        .execute()
    )
    return [_row_to_message(row) for row in response.data]


async def insert_message(
    client: AsyncClient,
    thread_id: UUID,
    role: MessageRole,
    sequence: int,
    content: str,
    ai_sdk_message: dict | None = None,
) -> ChatMessageOut:
    """Persist a single chat message."""
    data = {
        "thread_id": str(thread_id),
        "role": role.value,
        "sequence": sequence,
        "content": content,
        "ai_sdk_message": ai_sdk_message,
    }
    response = await client.table("chat_messages").insert(data).execute()
    return _row_to_message(response.data[0])


async def next_sequence(client: AsyncClient, thread_id: UUID) -> int:
    """Return the next sequence number for appending to a thread."""
    response = (
        await client.table("chat_messages")
        .select("sequence")
        .eq("thread_id", str(thread_id))
        .order("sequence", desc=True)
        .limit(1)
        .execute()
    )
    if not response.data:
        return 0
    return response.data[0]["sequence"] + 1
