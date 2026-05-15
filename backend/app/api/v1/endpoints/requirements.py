from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import CurrentOrganization, CurrentUser, DbSession
from app.core.config import settings
from app.db.models import Project, Requirement
from app.schemas import RequirementCreate, RequirementRead, RunRead
from app.services.workflow import WorkflowService
from app.workers.celery_app import execute_workflow_task


router = APIRouter()


@router.get("", response_model=list[RequirementRead])
def list_requirements(db: DbSession, organization: CurrentOrganization) -> list[Requirement]:
    return list(
        db.scalars(
            select(Requirement)
            .where(Requirement.organization_id == organization.id)
            .order_by(Requirement.created_at.desc())
        )
    )


@router.post("", response_model=RunRead | RequirementRead)
def create_requirement(
    payload: RequirementCreate,
    db: DbSession,
    organization: CurrentOrganization,
    user: CurrentUser,
) -> RunRead | Requirement:
    project = db.get(Project, payload.project_id)
    if not project or project.organization_id != organization.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    requirement = Requirement(
        organization_id=organization.id,
        project_id=project.id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        status="submitted",
        created_by_id=user.id,
    )
    db.add(requirement)
    db.commit()
    db.refresh(requirement)
    if not payload.start_workflow:
        return requirement

    service = WorkflowService(db)
    run = service.create_run(requirement)
    if settings.workflows_inline:
        run = service.execute_run(run.id)
    else:
        execute_workflow_task.delay(run.id)
    return run
