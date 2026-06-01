from workers.celery_app import celery_app


@celery_app.task(name="workers.tasks.healthcheck")
def healthcheck() -> str:
    return "ok"

