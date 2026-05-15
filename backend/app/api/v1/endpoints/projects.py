from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import CurrentOrganization, DbSession
from app.db.models import Project
from app.schemas import ProjectCreate, ProjectRead


router = APIRouter()


@router.get("", response_model=list[ProjectRead])
def list_projects(db: DbSession, organization: CurrentOrganization) -> list[Project]:
    return list(
        db.scalars(
            select(Project)
            .where(Project.organization_id == organization.id)
            .order_by(Project.created_at.desc())
        )
    )


@router.post("", response_model=ProjectRead)
def create_project(
    payload: ProjectCreate, db: DbSession, organization: CurrentOrganization
) -> Project:
    project = Project(
        organization_id=organization.id,
        name=payload.name,
        description=payload.description,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project

