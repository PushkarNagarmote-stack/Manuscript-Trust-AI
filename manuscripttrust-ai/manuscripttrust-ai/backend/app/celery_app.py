import os
from celery import Celery

# Optional Celery wiring. If no broker is configured, the app falls back to
# an in-process background runner (see services/job_runner.py) so the system
# still works without Redis during development / demo.
BROKER_URL = os.getenv("CELERY_BROKER_URL", "")
RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "")

celery_app = None
if BROKER_URL:
    celery_app = Celery(
        "manuscripttrust",
        broker=BROKER_URL,
        backend=RESULT_BACKEND or BROKER_URL,
    )
    celery_app.conf.task_routes = {"app.tasks.*": {"queue": "ai-jobs"}}
    celery_app.conf.update(task_track_started=True, result_expires=3600)


def celery_enabled() -> bool:
    return celery_app is not None
