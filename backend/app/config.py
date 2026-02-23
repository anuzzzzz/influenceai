"""
Application settings loaded from environment variables.
Uses pydantic-settings for validation.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Supabase
    supabase_url: str
    supabase_anon_key: str
    supabase_service_key: str  # For backend operations bypassing RLS
    
    # Redis (Upstash)
    redis_url: str = ""
    
    # Claude API
    anthropic_api_key: str = ""
    
    # Email (Resend)
    resend_api_key: str = ""
    
    # Instagram platform account (for enrichment)
    platform_ig_username: str = ""
    platform_ig_password: str = ""
    
    # Encryption key (for IG passwords at rest)
    encryption_key: str = ""
    
    # App settings
    app_name: str = "InfluenceAI"
    debug: bool = False
    frontend_url: str = "http://localhost:3000"
    
    # Rate limits
    api_rate_limit: int = 100  # requests per minute per user
    dm_daily_limit: int = 18
    dm_hourly_limit: int = 5
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }


@lru_cache()
def get_settings() -> Settings:
    return Settings()
