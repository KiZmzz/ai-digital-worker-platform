from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")

    app_name: str = "AI Digital Worker Platform"
    app_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    frontend_origin: str = "http://localhost:5173"

    database_url: str = "sqlite:///./digital_workers.db"
    redis_url: str = "redis://localhost:6379/0"

    secret_key: str = Field(default="change-me-in-production")
    access_token_expire_minutes: int = 1440

    ai_provider_mode: str = "auto"
    openai_api_key: str | None = None
    openai_model: str = "gpt-5.5"
    openai_embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536

    workflows_inline: bool = True
    celery_task_always_eager: bool = False

    sandbox_require_docker: bool = True
    sandbox_image: str = "python:3.11-slim"
    sandbox_cpu_limit: str = "1"
    sandbox_memory_limit: str = "256m"
    sandbox_timeout_seconds: int = 30

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.frontend_origin.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

