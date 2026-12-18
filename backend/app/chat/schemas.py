from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class ChatThreadOut(BaseModel):
    """Chat thread metadata returned by the API."""

    id: UUID
    user_id: UUID
    title: str | None
    created_at: datetime
    updated_at: datetime


class CreateThreadRequest(BaseModel):
    """Payload for creating a new chat thread."""

    title: str | None = Field(default=None, max_length=255)


class ChatMessageOut(BaseModel):
    """Chat message returned by the API."""

    id: UUID
    thread_id: UUID
    role: str
    sequence: int
    content: str
    created_at: datetime


class ChatStreamMessage(BaseModel):
    """One message in the AI SDK-compatible message list."""

    role: str
    content: str


class ChatStreamRequest(BaseModel):
    """Payload for the streaming chat endpoint.

    If `thread_id` is omitted or empty, a new thread is created for the user.
    """

    thread_id: UUID | None = None
    messages: list[ChatStreamMessage]

    @field_validator("thread_id", mode="before")
    @classmethod
    def normalize_empty_thread_id(cls, value: object) -> object:
        """Treat an empty string from the frontend as "create a new thread"."""
        if value == "":
            return None
        return value
