from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import func, select

from app.api.deps import CurrentOrganization, DbSession
from app.db.models import TokenUsage
from app.schemas import TokenUsageRead


router = APIRouter()


@router.get("/tokens", response_model=list[TokenUsageRead])
def list_token_usage(db: DbSession, organization: CurrentOrganization) -> list[TokenUsage]:
    return list(
        db.scalars(
            select(TokenUsage)
            .where(TokenUsage.organization_id == organization.id)
            .order_by(TokenUsage.created_at.desc())
            .limit(200)
        )
    )


@router.get("/summary")
def usage_summary(db: DbSession, organization: CurrentOrganization) -> dict[str, int]:
    total = db.scalar(
        select(func.coalesce(func.sum(TokenUsage.total_tokens), 0)).where(
            TokenUsage.organization_id == organization.id
        )
    )
    runs = db.scalar(
        select(func.count(func.distinct(TokenUsage.run_id))).where(
            TokenUsage.organization_id == organization.id
        )
    )
    return {"total_tokens": int(total or 0), "metered_runs": int(runs or 0)}

