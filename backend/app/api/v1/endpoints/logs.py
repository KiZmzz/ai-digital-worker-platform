from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import CurrentOrganization, DbSession
from app.db.models import SystemLog
from app.schemas import SystemLogCreate, SystemLogRead
from app.services.ai_provider import get_ai_provider


router = APIRouter()


@router.get("", response_model=list[SystemLogRead])
def list_logs(db: DbSession, organization: CurrentOrganization) -> list[SystemLog]:
    return list(
        db.scalars(
            select(SystemLog)
            .where(SystemLog.organization_id == organization.id)
            .order_by(SystemLog.created_at.desc())
            .limit(100)
        )
    )


@router.post("", response_model=SystemLogRead)
def create_log(payload: SystemLogCreate, db: DbSession, organization: CurrentOrganization) -> SystemLog:
    analysis = ""
    if payload.analyze:
        result = get_ai_provider().generate_text(
            "你是 SRE 日志异常分析 Agent。",
            f"请分析以下日志并给出根因假设、影响范围和处置建议：\n{payload.message}",
        )
        analysis = result.content
    log = SystemLog(
        organization_id=organization.id,
        project_id=payload.project_id,
        run_id=payload.run_id,
        level=payload.level,
        source=payload.source,
        message=payload.message,
        analysis=analysis,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

