from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Protocol

from app.core.config import settings


@dataclass(slots=True)
class AIUsage:
    model: str
    prompt_tokens: int
    completion_tokens: int

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


@dataclass(slots=True)
class AITextResult:
    content: str
    usage: AIUsage


@dataclass(slots=True)
class AIStructuredResult:
    data: dict[str, Any]
    usage: AIUsage


class AIProvider(Protocol):
    model: str

    def generate_text(self, system_prompt: str, user_prompt: str) -> AITextResult:
        ...

    def generate_structured(
        self, system_prompt: str, user_prompt: str, schema: dict[str, Any]
    ) -> AIStructuredResult:
        ...

    def embed(self, text: str) -> list[float]:
        ...

    def count_tokens(self, text: str) -> int:
        ...


class MockAIProvider:
    model = "mock-ai-provider"

    def count_tokens(self, text: str) -> int:
        return max(1, len(text) // 4)

    def _usage(self, prompt: str, completion: str) -> AIUsage:
        return AIUsage(
            model=self.model,
            prompt_tokens=self.count_tokens(prompt),
            completion_tokens=self.count_tokens(completion),
        )

    def generate_text(self, system_prompt: str, user_prompt: str) -> AITextResult:
        content = (
            "Mock 分析结果：已根据输入生成可执行建议。"
            f"\n\n输入摘要：{user_prompt[:240]}"
        )
        return AITextResult(content=content, usage=self._usage(system_prompt + user_prompt, content))

    def generate_structured(
        self, system_prompt: str, user_prompt: str, schema: dict[str, Any]
    ) -> AIStructuredResult:
        title = user_prompt.splitlines()[0][:80] if user_prompt else "需求"
        data: dict[str, Any] = {
            "summary": f"围绕「{title}」生成的 Mock Agent 输出。",
            "tasks": [
                {
                    "title": "梳理用户故事与验收标准",
                    "description": "明确业务目标、边界条件、数据对象和成功指标。",
                    "agent_role": "product_manager",
                },
                {
                    "title": "实现核心 API 与前端交互",
                    "description": "生成后端接口、前端页面和状态流转代码。",
                    "agent_role": "developer",
                },
                {
                    "title": "补充自动化测试与部署计划",
                    "description": "覆盖主流程、异常路径、数据库变更和上线回滚策略。",
                    "agent_role": "tester",
                },
            ],
            "code": (
                "from fastapi import APIRouter\n\n"
                "router = APIRouter()\n\n"
                "@router.get('/health')\n"
                "def health():\n"
                "    return {'status': 'ok'}\n"
            ),
            "sql": (
                "CREATE TABLE IF NOT EXISTS generated_feature_audit (\n"
                "  id uuid PRIMARY KEY,\n"
                "  event_name text NOT NULL,\n"
                "  created_at timestamptz NOT NULL DEFAULT now()\n"
                ");"
            ),
            "tests": (
                "def test_generated_health_endpoint(client):\n"
                "    response = client.get('/health')\n"
                "    assert response.status_code in {200, 404}\n"
            ),
            "deployment_plan": "1. 构建镜像\n2. 执行迁移\n3. 灰度发布\n4. 监控错误率并保留回滚窗口",
            "log_analysis": "未发现真实运行日志；建议上线后监控 5xx、数据库慢查询和 Celery 重试。",
        }
        completion = json.dumps(data, ensure_ascii=False)
        return AIStructuredResult(data=data, usage=self._usage(system_prompt + user_prompt, completion))

    def embed(self, text: str) -> list[float]:
        seed = sum(ord(char) for char in text) or 1
        return [((seed + index * 17) % 997) / 997 for index in range(settings.embedding_dimensions)]


class OpenAIProvider:
    def __init__(self) -> None:
        from openai import OpenAI

        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    def count_tokens(self, text: str) -> int:
        return max(1, len(text) // 4)

    def _usage_from_response(self, response: Any, prompt: str, completion: str) -> AIUsage:
        usage = getattr(response, "usage", None)
        prompt_tokens = getattr(usage, "input_tokens", None) or self.count_tokens(prompt)
        completion_tokens = getattr(usage, "output_tokens", None) or self.count_tokens(completion)
        return AIUsage(self.model, prompt_tokens, completion_tokens)

    def _output_text(self, response: Any) -> str:
        output_text = getattr(response, "output_text", None)
        if output_text:
            return output_text
        chunks: list[str] = []
        for item in getattr(response, "output", []) or []:
            for content in getattr(item, "content", []) or []:
                text = getattr(content, "text", None)
                if text:
                    chunks.append(text)
        return "\n".join(chunks)

    def generate_text(self, system_prompt: str, user_prompt: str) -> AITextResult:
        prompt = f"{system_prompt}\n\n{user_prompt}"
        response = self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = self._output_text(response)
        return AITextResult(content=content, usage=self._usage_from_response(response, prompt, content))

    def generate_structured(
        self, system_prompt: str, user_prompt: str, schema: dict[str, Any]
    ) -> AIStructuredResult:
        json_prompt = (
            f"{user_prompt}\n\n"
            "Return only strict JSON matching this JSON Schema:\n"
            f"{json.dumps(schema, ensure_ascii=False)}"
        )
        text_result = self.generate_text(system_prompt, json_prompt)
        try:
            data = json.loads(text_result.content)
        except json.JSONDecodeError:
            start = text_result.content.find("{")
            end = text_result.content.rfind("}")
            if start == -1 or end == -1:
                raise
            data = json.loads(text_result.content[start : end + 1])
        return AIStructuredResult(data=data, usage=text_result.usage)

    def embed(self, text: str) -> list[float]:
        response = self.client.embeddings.create(model=settings.openai_embedding_model, input=text)
        return list(response.data[0].embedding)


def get_ai_provider() -> AIProvider:
    mode = settings.ai_provider_mode.lower()
    has_key = bool(settings.openai_api_key or os.getenv("OPENAI_API_KEY"))
    if mode == "mock" or (mode == "auto" and not has_key):
        return MockAIProvider()
    return OpenAIProvider()

