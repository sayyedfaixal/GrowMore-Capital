from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse
from supabase import AsyncClient

from app.auth.dependencies import CurrentUser, get_current_user
from app.chat.schemas import (
    ChatMessageOut,
    ChatStreamRequest,
    ChatThreadOut,
    CreateThreadRequest,
)
from app.chat.streaming import stream_chat_response
from app.database.chats import create_thread, get_thread, list_messages, list_threads
from app.database.supabase import create_service_role_client

router = APIRouter(prefix="/chat", tags=["chat"])


async def get_chat_db_client() -> AsyncGenerator[AsyncClient, None]:
    """Yield a service-role Supabase client and close it when the request ends."""
    client = await create_service_role_client()
    try:
        yield client
    finally:
        await client.auth.close()
        await client.postgrest.aclose()


@router.get("/threads")
async def get_threads(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    client: Annotated[AsyncClient, Depends(get_chat_db_client)],
) -> list[ChatThreadOut]:
    return await list_threads(client, current_user.id)


@router.post("/threads", status_code=status.HTTP_201_CREATED)
async def post_thread(
    request: CreateThreadRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    client: Annotated[AsyncClient, Depends(get_chat_db_client)],
) -> ChatThreadOut:
    return await create_thread(client, current_user.id, request.title)


@router.get("/threads/{thread_id}")
async def get_thread_detail(
    thread_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    client: Annotated[AsyncClient, Depends(get_chat_db_client)],
) -> ChatThreadOut:
    return await get_thread(client, thread_id, current_user.id)


@router.get("/threads/{thread_id}/messages")
async def get_thread_messages(
    thread_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    client: Annotated[AsyncClient, Depends(get_chat_db_client)],
) -> list[ChatMessageOut]:
    return await list_messages(client, thread_id, current_user.id)


@router.post("/stream")
async def post_stream(
    request: ChatStreamRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    client: Annotated[AsyncClient, Depends(get_chat_db_client)],
) -> StreamingResponse:
    return StreamingResponse(
        stream_chat_response(client, current_user.id, request),
        media_type="text/event-stream",
    )
