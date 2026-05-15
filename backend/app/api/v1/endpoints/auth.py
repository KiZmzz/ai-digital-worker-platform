from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import DbSession
from app.schemas import LoginRequest, RegisterRequest, TokenResponse
from app.services import auth as auth_service


router = APIRouter()


@router.post("/register", response_model=TokenResponse)
def register(payload: RegisterRequest, db: DbSession) -> TokenResponse:
    return auth_service.register(db, payload)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: DbSession) -> TokenResponse:
    return auth_service.login(db, payload)

