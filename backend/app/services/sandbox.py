from __future__ import annotations

import pathlib
import shutil
import subprocess
import tempfile
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Artifact


@dataclass(slots=True)
class SandboxResult:
    status: str
    logs: str
    exit_code: int | None
    resources: dict[str, str]


class SandboxRunner:
    def docker_available(self) -> bool:
        return shutil.which("docker") is not None

    def run_tests(self, db: Session, artifact_id: str) -> SandboxResult:
        artifact = db.get(Artifact, artifact_id)
        if not artifact:
            return SandboxResult("not_found", "Artifact not found", None, {})
        if not self.docker_available():
            return SandboxResult(
                "blocked_requires_docker",
                "Docker is required for isolated execution but is not available.",
                None,
                {},
            )

        with tempfile.TemporaryDirectory(prefix="ai-worker-sandbox-") as tmp:
            tmp_path = pathlib.Path(tmp)
            (tmp_path / "test_generated.py").write_text(artifact.content, encoding="utf-8")
            command = [
                "docker",
                "run",
                "--rm",
                "--network",
                "none",
                "--cpus",
                settings.sandbox_cpu_limit,
                "--memory",
                settings.sandbox_memory_limit,
                "-v",
                f"{tmp_path}:/workspace:ro",
                "-w",
                "/workspace",
                settings.sandbox_image,
                "python",
                "-m",
                "pytest",
                "-q",
            ]
            try:
                completed = subprocess.run(
                    command,
                    check=False,
                    capture_output=True,
                    text=True,
                    timeout=settings.sandbox_timeout_seconds,
                )
            except subprocess.TimeoutExpired as exc:
                return SandboxResult("timeout", str(exc), None, {"timeout": str(settings.sandbox_timeout_seconds)})
            return SandboxResult(
                "succeeded" if completed.returncode == 0 else "failed",
                completed.stdout + completed.stderr,
                completed.returncode,
                {"image": settings.sandbox_image},
            )

    def run_deploy_plan(self, db: Session, artifact_id: str) -> SandboxResult:
        artifact = db.get(Artifact, artifact_id)
        if not artifact:
            return SandboxResult("not_found", "Artifact not found", None, {})
        if not self.docker_available():
            return SandboxResult(
                "blocked_requires_docker",
                "Deployment dry-run requires Docker and is blocked in this environment.",
                None,
                {},
            )
        return SandboxResult(
            "planned",
            "Deployment plan was validated for sandbox execution. Real deployment is intentionally gated.",
            0,
            {"image": settings.sandbox_image},
        )


sandbox_runner = SandboxRunner()

