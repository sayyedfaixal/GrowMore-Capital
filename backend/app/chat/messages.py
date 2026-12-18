from __future__ import annotations

from app.chat.schemas import ChatStreamMessage


def extract_last_user_message(messages: list[ChatStreamMessage]) -> str | None:
    """Return the content of the most recent user message, if any."""
    for message in reversed(messages):
        if message.role == "user":
            return message.content
    return None


def build_ai_sdk_message(role: str, content: str) -> dict:
    """Build an AI SDK-compatible message dictionary for persistence/replay."""
    return {"role": role, "content": content}
