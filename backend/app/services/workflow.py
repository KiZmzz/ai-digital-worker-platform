from __future__ import annotations

import datetime as dt
import asyncio
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session

from app.db.models import (
    AgentMessage,
    AgentRun,
    Artifact,
    Deployment,
    Requirement,
    SystemLog,
    Task,
    TokenUsage,
    ToolCall,
)
from app.db.session import SessionLocal
from app.services.ai_provider import AIProvider, AIStructuredResult, get_ai_provider
from app.services.sandbox import sandbox_runner
from app.services.websocket_manager import websocket_manager


WORKFLOW_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "tasks": {"type": "array"},
        "code": {"type": "string"},
        "sql": {"type": "string"},
        "tests": {"type": "string"},
        "deployment_plan": {"type": "string"},
        "log_analysis": {"type": "string"},
    },
    "required": ["summary"],
}


class WorkflowState(TypedDict, total=False):
    run_id: str
    requirement_id: str
    organization_id: str
    project_id: str
    requirement_title: str
    requirement_description: str
    summary: str
    tasks: list[dict[str, Any]]
    code: str
    sql: str
    tests: str
    deployment_plan: str
    log_analysis: str
    test_status: str


class WorkflowService:
    def __init__(self, db: Session, ai: AIProvider | None = None) -> None:
        self.db = db
        self.ai = ai or get_ai_provider()

    def create_run(self, requirement: Requirement) -> AgentRun:
        run = AgentRun(
            organization_id=requirement.organization_id,
            project_id=requirement.project_id,
            requirement_id=requirement.id,
            status="queued",
        )
        self.db.add(run)
        requirement.status = "queued"
        self.db.commit()
        self.db.refresh(run)
        return run

    def execute_run(self, run_id: str) -> AgentRun:
        run = self.db.get(AgentRun, run_id)
        if not run:
            raise ValueError(f"Run not found: {run_id}")
        requirement = self.db.get(Requirement, run.requirement_id)
        if not requirement:
            raise ValueError(f"Requirement not found: {run.requirement_id}")

        run.status = "running"
        run.started_at = dt.datetime.now(dt.UTC)
        self.db.commit()

        graph = self._build_graph()
        state: WorkflowState = {
            "run_id": run.id,
            "requirement_id": requirement.id,
            "organization_id": run.organization_id,
            "project_id": run.project_id,
            "requirement_title": requirement.title,
            "requirement_description": requirement.description,
        }
        try:
            final_state = graph.invoke(state)
            run.status = "completed"
            run.current_agent = None
            run.completed_at = dt.datetime.now(dt.UTC)
            run.summary = final_state.get("summary", "")
            requirement.status = "completed"
        except Exception as exc:
            run.status = "failed"
            run.error = str(exc)
            requirement.status = "failed"
            self.db.add(
                SystemLog(
                    organization_id=run.organization_id,
                    project_id=run.project_id,
                    run_id=run.id,
                    level="error",
                    source="workflow",
                    message=str(exc),
                    analysis="工作流执行失败，请检查 Agent 输出和基础设施状态。",
                )
            )
        self.db.commit()
        self.db.refresh(run)
        return run

    def _build_graph(self):
        graph = StateGraph(WorkflowState)
        graph.add_node("product_manager", self._product_manager)
        graph.add_node("developer", self._developer)
        graph.add_node("sql_agent", self._sql_agent)
        graph.add_node("tester", self._tester)
        graph.add_node("ops", self._ops)
        graph.add_node("log_analyst", self._log_analyst)
        graph.add_node("scheduler", self._scheduler)
        graph.set_entry_point("product_manager")
        graph.add_edge("product_manager", "developer")
        graph.add_edge("developer", "sql_agent")
        graph.add_edge("sql_agent", "tester")
        graph.add_edge("tester", "ops")
        graph.add_edge("ops", "log_analyst")
        graph.add_edge("log_analyst", "scheduler")
        graph.add_edge("scheduler", END)
        return graph.compile()

    def _set_agent(self, state: WorkflowState, role: str) -> AgentRun:
        run = self.db.get(AgentRun, state["run_id"])
        if not run:
            raise ValueError("Run disappeared")
        run.current_agent = role
        run.status = "running"
        self.db.commit()
        self._emit(state["run_id"], {"type": "agent_started", "agent": role, "run_id": state["run_id"]})
        return run

    def _emit(self, run_id: str, event: dict[str, Any]) -> None:
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            asyncio.run(websocket_manager.broadcast(run_id, event))
        else:
            loop.create_task(websocket_manager.broadcast(run_id, event))

    def _record_usage(self, state: WorkflowState, result: AIStructuredResult) -> None:
        self.db.add(
            TokenUsage(
                organization_id=state["organization_id"],
                run_id=state["run_id"],
                model=result.usage.model,
                prompt_tokens=result.usage.prompt_tokens,
                completion_tokens=result.usage.completion_tokens,
                total_tokens=result.usage.total_tokens,
            )
        )

    def _record_message(
        self, state: WorkflowState, role: str, content: str, metadata: dict[str, Any] | None = None
    ) -> None:
        self.db.add(
            AgentMessage(
                organization_id=state["organization_id"],
                run_id=state["run_id"],
                agent_role=role,
                content=content,
                metadata_json=metadata or {},
            )
        )
        self._emit(
            state["run_id"],
            {"type": "agent_message", "agent": role, "content": content, "metadata": metadata or {}},
        )

    def _record_artifact(
        self, state: WorkflowState, kind: str, name: str, content: str, metadata: dict[str, Any] | None = None
    ) -> Artifact:
        artifact = Artifact(
            organization_id=state["organization_id"],
            project_id=state["project_id"],
            run_id=state["run_id"],
            kind=kind,
            name=name,
            content=content,
            metadata_json=metadata or {},
        )
        self.db.add(artifact)
        self.db.flush()
        self._emit(
            state["run_id"],
            {
                "type": "artifact_created",
                "artifact_id": artifact.id,
                "kind": kind,
                "name": name,
            },
        )
        return artifact

    def _ask_agent(self, state: WorkflowState, role: str, instruction: str) -> AIStructuredResult:
        system_prompt = (
            f"你是企业 AI 数字员工平台中的 {role} Agent。"
            "输出要面向工程实施，保持结构清晰。"
        )
        user_prompt = (
            f"需求标题：{state['requirement_title']}\n"
            f"需求描述：{state['requirement_description']}\n\n"
            f"任务：{instruction}"
        )
        return self.ai.generate_structured(system_prompt, user_prompt, WORKFLOW_SCHEMA)

    def _product_manager(self, state: WorkflowState) -> WorkflowState:
        self._set_agent(state, "product_manager")
        result = self._ask_agent(state, "产品经理", "拆解用户故事、验收标准和任务列表。")
        data = result.data
        tasks = data.get("tasks") or []
        for index, task in enumerate(tasks):
            self.db.add(
                Task(
                    organization_id=state["organization_id"],
                    project_id=state["project_id"],
                    requirement_id=state["requirement_id"],
                    run_id=state["run_id"],
                    title=task.get("title", f"任务 {index + 1}"),
                    description=task.get("description", ""),
                    agent_role=task.get("agent_role", "product_manager"),
                    status="todo",
                    sort_order=index,
                )
            )
        self._record_usage(state, result)
        self._record_message(state, "product_manager", data.get("summary", ""), {"tasks": tasks})
        self.db.commit()
        return {**state, "summary": data.get("summary", ""), "tasks": tasks}

    def _developer(self, state: WorkflowState) -> WorkflowState:
        self._set_agent(state, "developer")
        result = self._ask_agent(state, "开发", "生成核心 Python/FastAPI 示例代码。")
        code = result.data.get("code", "")
        self._record_usage(state, result)
        self._record_message(state, "developer", "已生成代码产物。")
        self._record_artifact(state, "code", "generated_feature.py", code)
        self.db.commit()
        return {**state, "code": code}

    def _sql_agent(self, state: WorkflowState) -> WorkflowState:
        self._set_agent(state, "sql_agent")
        result = self._ask_agent(state, "SQL", "生成 PostgreSQL 迁移建议与索引策略。")
        sql = result.data.get("sql", "")
        self._record_usage(state, result)
        self._record_message(state, "sql_agent", "已生成 SQL 迁移建议。")
        self._record_artifact(state, "sql", "migration_plan.sql", sql)
        self.db.commit()
        return {**state, "sql": sql}

    def _tester(self, state: WorkflowState) -> WorkflowState:
        self._set_agent(state, "tester")
        result = self._ask_agent(state, "测试", "生成 pytest 测试并尝试在沙箱中执行。")
        tests = result.data.get("tests", "")
        self._record_usage(state, result)
        artifact = self._record_artifact(state, "test", "test_generated.py", tests)
        sandbox_result = sandbox_runner.run_tests(self.db, artifact.id)
        self.db.add(
            ToolCall(
                organization_id=state["organization_id"],
                run_id=state["run_id"],
                tool_name="sandbox.run_tests",
                input_json={"artifact_id": artifact.id},
                output_json={
                    "status": sandbox_result.status,
                    "logs": sandbox_result.logs,
                    "exit_code": sandbox_result.exit_code,
                    "resources": sandbox_result.resources,
                },
                status=sandbox_result.status,
            )
        )
        self._record_message(
            state,
            "tester",
            f"测试产物已生成，沙箱状态：{sandbox_result.status}",
            {"sandbox": sandbox_result.__dict__},
        )
        self.db.commit()
        return {**state, "tests": tests, "test_status": sandbox_result.status}

    def _ops(self, state: WorkflowState) -> WorkflowState:
        self._set_agent(state, "ops")
        result = self._ask_agent(state, "运维", "生成部署计划、回滚策略和监控指标。")
        plan = result.data.get("deployment_plan", "")
        self._record_usage(state, result)
        self._record_message(state, "ops", "已生成部署计划。")
        self._record_artifact(state, "deployment_plan", "deployment_plan.md", plan)
        self.db.add(
            Deployment(
                organization_id=state["organization_id"],
                project_id=state["project_id"],
                run_id=state["run_id"],
                environment="staging",
                status="planned",
                plan=plan,
                logs="等待人工确认后进入部署窗口。",
            )
        )
        self.db.commit()
        return {**state, "deployment_plan": plan}

    def _log_analyst(self, state: WorkflowState) -> WorkflowState:
        self._set_agent(state, "log_analyst")
        result = self._ask_agent(state, "日志分析", "分析潜在异常日志、告警项和排障建议。")
        analysis = result.data.get("log_analysis", "")
        self._record_usage(state, result)
        self._record_message(state, "log_analyst", analysis)
        self.db.add(
            SystemLog(
                organization_id=state["organization_id"],
                project_id=state["project_id"],
                run_id=state["run_id"],
                level="info",
                source="log_analyst",
                message="工作流完成前的风险分析",
                analysis=analysis,
            )
        )
        self.db.commit()
        return {**state, "log_analysis": analysis}

    def _scheduler(self, state: WorkflowState) -> WorkflowState:
        self._set_agent(state, "scheduler")
        self._record_message(
            state,
            "scheduler",
            "调度完成：需求已拆解，代码、SQL、测试、部署计划和日志分析均已归档。",
        )
        self.db.commit()
        return state


def execute_workflow(run_id: str) -> str:
    with SessionLocal() as db:
        service = WorkflowService(db)
        run = service.execute_run(run_id)
        return run.status
