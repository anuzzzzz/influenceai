"""
Shared dependencies injected into API routes.
"""
from supabase import create_client, Client
from app.config import get_settings
from functools import lru_cache
from typing import Optional
import redis


@lru_cache()
def get_supabase_client() -> Client:
    """Supabase client using service key (bypasses RLS for backend ops)."""
    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_service_key)


@lru_cache()
def get_supabase_anon_client() -> Client:
    """Supabase client using anon key (respects RLS — for user-context ops)."""
    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_anon_key)


def get_redis_client() -> Optional[redis.Redis]:
    """Redis client for job queue, rate limiting, session cache."""
    settings = get_settings()
    if not settings.redis_url:
        return None
    return redis.from_url(settings.redis_url, decode_responses=True)
