from __future__ import annotations

from fastapi import APIRouter, Query
from sqlalchemy import select

from app.api.deps import CurrentOrganization, DbSession
from app.db.models import KnowledgeDocument
from app.schemas import KnowledgeCreate, KnowledgeRead, KnowledgeSearchResult
from app.services.ai_provider import get_ai_provider
from app.services.knowledge import create_document, search_documents


router = APIRouter()


@router.get("", response_model=list[KnowledgeRead])
def list_documents(db: DbSession, organization: CurrentOrganization) -> list[KnowledgeDocument]:
    return list(
        db.scalars(
            select(KnowledgeDocument)
            .where(KnowledgeDocument.organization_id == organization.id)
            .order_by(KnowledgeDocument.created_at.desc())
        )
    )


@router.post("", response_model=KnowledgeRead)
def create_knowledge(
    payload: KnowledgeCreate, db: DbSession, organization: CurrentOrganization
) -> KnowledgeDocument:
    return create_document(db, organization.id, payload, get_ai_provider())


@router.get("/search", response_model=list[KnowledgeSearchResult])
def search_knowledge(
    db: DbSession,
    organization: CurrentOrganization,
    q: str = Query(min_length=1),
    limit: int = Query(default=8, ge=1, le=20),
) -> list[KnowledgeSearchResult]:
    return search_documents(db, organization.id, q, get_ai_provider(), limit=limit)

