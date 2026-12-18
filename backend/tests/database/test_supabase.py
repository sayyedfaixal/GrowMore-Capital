import asyncio
from types import ModuleType

import pytest
from supabase import AsyncClient


@pytest.fixture
def supabase_module(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_ANON_KEY", "anon-key")
    monkeypatch.setenv("SUPABASE_SERVICE_ROLE_KEY", "service-key")
    monkeypatch.setenv("DATABASE_URL", "postgresql://example.invalid/db")
    monkeypatch.setenv("OPENAI_API_KEY", "openai-key")

    from app.database import supabase as module

    monkeypatch.setattr(module.settings, "supabase_url", "https://example.supabase.co")
    monkeypatch.setattr(module.settings, "supabase_anon_key", "anon-key")
    monkeypatch.setattr(module.settings, "supabase_service_role_key", "service-key")
    return module


async def close_client(client: AsyncClient) -> None:
    await client.auth.close()
    await client.postgrest.aclose()


def test_user_scoped_client_uses_anon_key_and_user_token(supabase_module) -> None:
    async def run() -> None:
        client = await supabase_module.create_user_scoped_client("user-jwt")
        try:
            assert client.supabase_key == "anon-key"
            assert client.options.headers["apiKey"] == "anon-key"
            assert client.options.headers["Authorization"] == "Bearer user-jwt"
            assert client.postgrest.headers["apikey"] == "anon-key"
            assert client.postgrest.headers["authorization"] == "Bearer user-jwt"
            assert client.options.auto_refresh_token is False
            assert client.options.persist_session is False
        finally:
            await close_client(client)

    asyncio.run(run())


def test_service_role_client_uses_service_key(supabase_module) -> None:
    async def run() -> None:
        client = await supabase_module.create_service_role_client()
        try:
            assert client.supabase_key == "service-key"
            assert client.options.headers["apiKey"] == "service-key"
            assert client.options.headers["Authorization"] == "Bearer service-key"
            assert client.postgrest.headers["apikey"] == "service-key"
            assert client.postgrest.headers["authorization"] == "Bearer service-key"
        finally:
            await close_client(client)

    asyncio.run(run())


def test_user_scoped_clients_do_not_share_auth_headers(supabase_module) -> None:
    async def run() -> None:
        first = await supabase_module.create_user_scoped_client("first-jwt")
        second = await supabase_module.create_user_scoped_client("second-jwt")
        try:
            assert first is not second
            assert first.postgrest.headers["authorization"] == "Bearer first-jwt"
            assert second.postgrest.headers["authorization"] == "Bearer second-jwt"
        finally:
            await close_client(first)
            await close_client(second)

    asyncio.run(run())
