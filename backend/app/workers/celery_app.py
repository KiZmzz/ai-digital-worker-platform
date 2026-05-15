from __future__ import annotations

from celery import Celery

from app.core.config import settings


celery_app = Celery("ai_digital_workers", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(task_always_eager=settings.celery_task_always_eager)


@celery_app.task(name="workflows.execute")
def execute_workflow_task(run_id: str) -> str:
    from app.services.workflow import execute_workflow

    return execute_workflow(run_id)

