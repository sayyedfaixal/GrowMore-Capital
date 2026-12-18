from __future__ import annotations

from uuid import UUID

from supabase import AsyncClient

from app.database.supabase import create_service_role_client


def _serialize_uuid(value: UUID) -> str:
    return str(value)


async def _close_client(client: AsyncClient) -> None:
    await client.auth.close()
    await client.postgrest.aclose()


async def list_threads(user_id: UUID) -> list[dict]:
    client = await create_service_role_client()
    try:
        result = (
            await client.table("chat_threads")
            .select("*")
            .eq("user_id", _serialize_uuid(user_id))
            .order("updated_at", desc=True)
            .execute()
        )
        return result.data or []
    finally:
        await _close_client(client)


async def create_thread(user_id: UUID, title: str | None) -> dict:
    client = await create_service_role_client()
    try:
        result = (
            await client.table("chat_threads")
            .insert(
                {
                    "user_id": _serialize_uuid(user_id),
                    "title": title,
                }
            )
            .execute()
        )
        return result.data[0]
    finally:
        await _close_client(client)


async def get_thread_with_messages(thread_id: UUID) -> dict | None:
    client = await create_service_role_client()
    try:
        thread_result = (
            await client.table("chat_threads")
            .select("*")
            .eq("id", _serialize_uuid(thread_id))
            .maybe_single()
            .execute()
        )
        thread = thread_result.data
        if not thread:
            return None

        messages_result = (
            await client.table("chat_messages")
            .select("id, role, sequence, content, created_at")
            .eq("thread_id", _serialize_uuid(thread_id))
            .order("sequence")
            .execute()
        )
        thread["messages"] = messages_result.data or []
        return thread
    finally:
        await _close_client(client)


async def require_thread_owner(thread_id: UUID, user_id: UUID) -> bool:
    client = await create_service_role_client()
    try:
        result = (
            await client.table("chat_threads")
            .select("user_id")
            .eq("id", _serialize_uuid(thread_id))
            .maybe_single()
            .execute()
        )
        thread = result.data
        if not thread:
            return False
        return str(thread["user_id"]) == _serialize_uuid(user_id)
    finally:
        await _close_client(client)


async def next_sequence(thread_id: UUID) -> int:
    client = await create_service_role_client()
    try:
        result = (
            await client.table("chat_messages")
            .select("sequence")
            .eq("thread_id", _serialize_uuid(thread_id))
            .order("sequence", desc=True)
            .limit(1)
            .maybe_single()
            .execute()
        )
        message = result.data
        return (message["sequence"] + 1) if message else 0
    finally:
        await _close_client(client)


async def insert_message(
    thread_id: UUID,
    role: str,
    sequence: int,
    content: str,
) -> dict:
    client = await create_service_role_client()
    try:
        result = (
            await client.table("chat_messages")
            .insert(
                {
                    "thread_id": _serialize_uuid(thread_id),
                    "role": role,
                    "sequence": sequence,
                    "content": content,
                    "ai_sdk_message": {"role": role, "content": content},
                }
            )
            .execute()
        )
        return result.data[0]
    finally:
        await _close_client(client)
