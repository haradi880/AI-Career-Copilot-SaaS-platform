from celery import Celery

from core.config import settings

celery_app = Celery("career_copilot", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.task_routes = {"workers.tasks.*": {"queue": "career"}}

