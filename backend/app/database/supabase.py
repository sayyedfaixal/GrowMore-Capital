from __future__ import annotations

from supabase import AsyncClient, AsyncClientOptions, create_async_client

from app.config import settings


def _server_client_options(access_token: str) -> AsyncClientOptions:
    # The browser owns session persistence and refresh; backend clients are request-scoped.
    return AsyncClientOptions(
        headers={"Authorization": f"Bearer {access_token}"},
        auto_refresh_token=False,
        persist_session=False,
    )


async def create_user_scoped_client(access_token: str) -> AsyncClient:
    """Create a Supabase client whose database operations are constrained by RLS."""
    return await create_async_client(
        settings.supabase_url,
        settings.supabase_anon_key,
        options=_server_client_options(access_token),
    )


async def create_service_role_client() -> AsyncClient:
    """Create the privileged backend-only Supabase client."""
    return await create_async_client(
        settings.supabase_url,
        settings.supabase_service_role_key,
        options=_server_client_options(settings.supabase_service_role_key),
    )
