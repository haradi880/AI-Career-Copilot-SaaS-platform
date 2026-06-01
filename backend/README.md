# AI Career Copilot Backend

FastAPI backend for authentication, tenancy, job intelligence, AI workflows, browser automation, and analytics.

## Local setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn main:app --reload
```

Use Docker Compose from the repository root for PostgreSQL, Redis, API, worker, and frontend.

