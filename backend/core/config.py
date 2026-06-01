from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AI Career Copilot"
    api_prefix: str = "/api/v1"
    environment: str = "local"
    database_url: str = "postgresql+psycopg://career:career@localhost:5432/career"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = Field(default="change-me-in-production", min_length=16)
    access_token_minutes: int = 30
    refresh_token_days: int = 14
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    ai_default_provider: str = "gemini"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"
    browser_headless: bool = True
    uploads_dir: str = "storage/uploads"
    screenshots_dir: str = "storage/screenshots"
    linkedin_email: str | None = None
    linkedin_password: str | None = None
    linkedin_storage_state: str = "storage/linkedin/state.json"
    linkedin_user_data_dir: str = "storage/linkedin/browser-profile"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
