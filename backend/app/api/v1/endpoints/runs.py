from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import CurrentOrganization, DbSession
from app.db.models import (
    AgentMessage,
    AgentRun,
    Artifact,
    Deployment,
    Requirement,
    Task,
    TokenUsage,
    ToolCall,
)
from app.schemas import ArtifactRead, RunDetail, RunRead, TaskRead
from app.services.workflow import WorkflowService


router = APIRouter()


def get_run_or_404(db: DbSession, organization_id: str, run_id: str) -> AgentRun:
    run = db.get(AgentRun, run_id)
    if not run or run.organization_id != organization_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")
    return run


@router.get("", response_model=list[RunRead])
def list_runs(db: DbSession, organization: CurrentOrganization) -> list[AgentRun]:
    return list(
        db.scalars(
            select(AgentRun)
            .where(AgentRun.organization_id == organization.id)
            .order_by(AgentRun.created_at.desc())
        )
    )


@router.get("/{run_id}", response_model=RunDetail)
def get_run(run_id: str, db: DbSession, organization: CurrentOrganization) -> RunDetail:
    run = get_run_or_404(db, organization.id, run_id)
    requirement = db.get(Requirement, run.requirement_id)
    if not requirement:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requirement not found")
    return RunDetail(
        run=run,
        requirement=requirement,
        tasks=list(db.scalars(select(Task).where(Task.run_id == run.id).order_by(Task.sort_order.asc()))),
        messages=list(
            db.scalars(
                select(AgentMessage).where(AgentMessage.run_id == run.id).order_by(AgentMessage.created_at.asc())
            )
        ),
        tool_calls=list(
            db.scalars(select(ToolCall).where(ToolCall.run_id == run.id).order_by(ToolCall.created_at.asc()))
        ),
        artifacts=list(
            db.scalars(select(Artifact).where(Artifact.run_id == run.id).order_by(Artifact.created_at.asc()))
        ),
        deployments=list(db.scalars(select(Deployment).where(Deployment.run_id == run.id))),
        token_usage=list(
            db.scalars(select(TokenUsage).where(TokenUsage.run_id == run.id).order_by(TokenUsage.created_at.asc()))
        ),
    )


@router.post("/{run_id}/retry", response_model=RunRead)
def retry_run(run_id: str, db: DbSession, organization: CurrentOrganization) -> AgentRun:
    run = get_run_or_404(db, organization.id, run_id)
    service = WorkflowService(db)
    return service.execute_run(run.id)


@router.get("/{run_id}/tasks", response_model=list[TaskRead])
def list_run_tasks(run_id: str, db: DbSession, organization: CurrentOrganization) -> list[Task]:
    run = get_run_or_404(db, organization.id, run_id)
    return list(db.scalars(select(Task).where(Task.run_id == run.id).order_by(Task.sort_order.asc())))


@router.get("/{run_id}/artifacts", response_model=list[ArtifactRead])
def list_run_artifacts(run_id: str, db: DbSession, organization: CurrentOrganization) -> list[Artifact]:
    run = get_run_or_404(db, organization.id, run_id)
    return list(db.scalars(select(Artifact).where(Artifact.run_id == run.id).order_by(Artifact.created_at.asc())))

