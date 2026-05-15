from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.endpoints import auth, config, knowledge, logs, projects, requirements, runs, usage


api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(requirements.router, prefix="/requirements", tags=["requirements"])
api_router.include_router(runs.router, prefix="/runs", tags=["runs"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["knowledge"])
api_router.include_router(logs.router, prefix="/logs", tags=["logs"])
api_router.include_router(usage.router, prefix="/usage", tags=["usage"])
api_router.include_router(config.router, prefix="/config", tags=["config"])

