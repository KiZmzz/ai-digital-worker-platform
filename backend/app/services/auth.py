from __future__ import annotations

import re

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import Membership, Organization, User
from app.schemas import LoginRequest, RegisterRequest, TokenResponse


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "organization"


def build_token_response(db: Session, user: User, active_org_id: str | None = None) -> TokenResponse:
    memberships = db.scalars(select(Membership).where(Membership.user_id == user.id)).all()
    orgs = [db.get(Organization, membership.organization_id) for membership in memberships]
    organizations = [org for org in orgs if org is not None]
    if not organizations:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User has no organization")
    active = active_org_id or organizations[0].id
    token = create_access_token(user.id, {"orgs": [org.id for org in organizations]})
    return TokenResponse(
        access_token=token,
        user=user,
        organizations=organizations,
        active_organization_id=active,
    )


def register(db: Session, payload: RegisterRequest) -> TokenResponse:
    existing_user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    base_slug = slugify(payload.organization_name)
    slug = base_slug
    suffix = 1
    while db.scalar(select(Organization).where(Organization.slug == slug)):
        suffix += 1
        slug = f"{base_slug}-{suffix}"

    org = Organization(name=payload.organization_name, slug=slug)
    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )
    db.add_all([org, user])
    db.flush()
    db.add(Membership(organization_id=org.id, user_id=user.id, role="owner"))
    db.commit()
    db.refresh(user)
    return build_token_response(db, user, active_org_id=org.id)


def login(db: Session, payload: LoginRequest) -> TokenResponse:
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return build_token_response(db, user)

