from __future__ import annotations

import math

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import KnowledgeChunk, KnowledgeDocument
from app.schemas import KnowledgeCreate, KnowledgeSearchResult
from app.services.ai_provider import AIProvider


def chunk_text(text: str, size: int = 900) -> list[str]:
    cleaned = text.strip()
    if not cleaned:
        return []
    return [cleaned[index : index + size] for index in range(0, len(cleaned), size)]


def create_document(
    db: Session, organization_id: str, payload: KnowledgeCreate, ai: AIProvider
) -> KnowledgeDocument:
    document = KnowledgeDocument(
        organization_id=organization_id,
        project_id=payload.project_id,
        title=payload.title,
        content=payload.content,
        source=payload.source,
    )
    db.add(document)
    db.flush()
    for order, content in enumerate(chunk_text(payload.content)):
        db.add(
            KnowledgeChunk(
                organization_id=organization_id,
                document_id=document.id,
                content=content,
                embedding=ai.embed(content),
                metadata_json={"order": order},
            )
        )
    db.commit()
    db.refresh(document)
    return document


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right:
        return 0.0
    length = min(len(left), len(right))
    dot = sum(left[i] * right[i] for i in range(length))
    left_norm = math.sqrt(sum(value * value for value in left[:length]))
    right_norm = math.sqrt(sum(value * value for value in right[:length]))
    if not left_norm or not right_norm:
        return 0.0
    return dot / (left_norm * right_norm)


def search_documents(
    db: Session, organization_id: str, query: str, ai: AIProvider, limit: int = 8
) -> list[KnowledgeSearchResult]:
    query_embedding = ai.embed(query)
    chunks = db.scalars(
        select(KnowledgeChunk).where(KnowledgeChunk.organization_id == organization_id)
    ).all()
    scored = []
    for chunk in chunks:
        score = cosine_similarity(query_embedding, chunk.embedding or [])
        scored.append((score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    results: list[KnowledgeSearchResult] = []
    for score, chunk in scored[:limit]:
        document = db.get(KnowledgeDocument, chunk.document_id)
        if not document:
            continue
        results.append(
            KnowledgeSearchResult(
                document_id=document.id,
                chunk_id=chunk.id,
                title=document.title,
                content=chunk.content,
                score=score,
            )
        )
    return results

