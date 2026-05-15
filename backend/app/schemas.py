from __future__ import annotations

import datetime as dt
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserRead"
    organizations: list["OrganizationRead"]
    active_organization_id: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=1, max_length=160)
    organization_name: str = Field(min_length=1, max_length=160)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserRead(ORMModel):
    id: str
    email: EmailStr
    full_name: str
    is_active: bool


class OrganizationRead(ORMModel):
    id: str
    name: str
    slug: str


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    description: str = ""


class ProjectRead(ORMModel):
    id: str
    organization_id: str
    name: str
    description: str
    created_at: dt.datetime


class RequirementCreate(BaseModel):
    project_id: str
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    priority: str = "medium"
    start_workflow: bool = True


class RequirementRead(ORMModel):
    id: str
    organization_id: str
    project_id: str
    title: str
    description: str
    priority: str
    status: str
    created_at: dt.datetime


class RunRead(ORMModel):
    id: str
    organization_id: str
    project_id: str
    requirement_id: str
    status: str
    current_agent: str | None = None
    summary: str
    error: str | None = None
    created_at: dt.datetime
    updated_at: dt.datetime


class TaskRead(ORMModel):
    id: str
    project_id: str
    requirement_id: str
    run_id: str | None
    title: str
    description: str
    agent_role: str
    status: str
    sort_order: int


class ArtifactRead(ORMModel):
    id: str
    run_id: str
    kind: str
    name: str
    content: str
    metadata_json: dict[str, Any]
    created_at: dt.datetime


class AgentMessageRead(ORMModel):
    id: str
    run_id: str
    agent_role: str
    content: str
    metadata_json: dict[str, Any]
    created_at: dt.datetime


class ToolCallRead(ORMModel):
    id: str
    run_id: str
    tool_name: str
    input_json: dict[str, Any]
    output_json: dict[str, Any]
    status: str
    created_at: dt.datetime


class DeploymentRead(ORMModel):
    id: str
    run_id: str
    environment: str
    status: str
    plan: str
    logs: str


class KnowledgeCreate(BaseModel):
    project_id: str | None = None
    title: str
    content: str
    source: str = "manual"


class KnowledgeRead(ORMModel):
    id: str
    organization_id: str
    project_id: str | None
    title: str
    source: str
    created_at: dt.datetime


class KnowledgeSearchResult(BaseModel):
    document_id: str
    chunk_id: str
    title: str
    content: str
    score: float


class SystemLogCreate(BaseModel):
    project_id: str | None = None
    run_id: str | None = None
    level: str = "error"
    source: str
    message: str
    analyze: bool = True


class SystemLogRead(ORMModel):
    id: str
    level: str
    source: str
    message: str
    analysis: str
    created_at: dt.datetime


class TokenUsageRead(ORMModel):
    id: str
    run_id: str | None
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost_cents: int
    created_at: dt.datetime


class RunDetail(BaseModel):
    run: RunRead
    requirement: RequirementRead
    tasks: list[TaskRead]
    messages: list[AgentMessageRead]
    tool_calls: list[ToolCallRead]
    artifacts: list[ArtifactRead]
    deployments: list[DeploymentRead]
    token_usage: list[TokenUsageRead]


class ConfigRead(BaseModel):
    app_name: str
    app_env: str
    ai_provider_mode: str
    openai_model: str
    openai_embedding_model: str
    workflows_inline: bool
    sandbox_require_docker: bool
    docker_available: bool


TokenResponse.model_rebuild()

