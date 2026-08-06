"""Celery application configuration for ManuscriptTrust AI.

Configures the Celery app with Redis broker/result backend and provides
reusable task base classes with retry policies.
"""

from __future__ import annotations

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "manuscripttrust",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    broker_connection_retry_on_startup=True,
    broker_connection_max_retries=10,
    result_expires=3600,
    task_default_retry_delay=5,
    task_max_retries=3,
    task_time_limit=600,
    task_soft_time_limit=540,
    # Retry policy for transient broker/backend failures
    task_publish_retry=True,
    task_publish_retry_policy={
        "max_retries": 5,
        "interval_start": 0,
        "interval_step": 0.2,
        "interval_max": 0.2,
    },
    # Scheduled cleanup tasks
    beat_schedule={
        "cleanup-audit-logs": {
            "task": "app.workers.tasks.cleanup_old_audit_logs",
            "schedule": crontab(hour=3, minute=0),
        },
        "cleanup-expired-refresh-tokens": {
            "task": "app.workers.tasks.cleanup_expired_refresh_tokens",
            "schedule": crontab(hour=4, minute=0),
        },
    },
)


def get_celery_app() -> Celery:
    """Return the configured Celery application instance.

    Returns:
        The Celery application.
    """
    return celery_app
