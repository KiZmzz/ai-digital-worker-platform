from __future__ import annotations

from fastapi import APIRouter

from app.core.config import settings
from app.schemas import ConfigRead
from app.services.sandbox import sandbox_runner


router = APIRouter()


@router.get("", response_model=ConfigRead)
def read_config() -> ConfigRead:
    return ConfigRead(
        app_name=settings.app_name,
        app_env=settings.app_env,
        ai_provider_mode=settings.ai_provider_mode,
        openai_model=settings.openai_model,
        openai_embedding_model=settings.openai_embedding_model,
        workflows_inline=settings.workflows_inline,
        sandbox_require_docker=settings.sandbox_require_docker,
        docker_available=sandbox_runner.docker_available(),
    )

