# AI Career Copilot

Production-oriented monorepo for an AI Career Copilot SaaS platform. It includes a FastAPI backend, React 19 frontend, PostgreSQL, Redis, Celery, Alembic, JWT auth, provider-based AI orchestration, and approval-gated browser automation foundations.

## What is included

- Organization-based tenancy with users, memberships, JWT auth, password reset tokens, and user settings.
- Career preference profiles stored as structured JSON.
- Resume upload metadata and LinkedIn import queue endpoints.
- Job discovery storage, search, AI relevance scoring categories, and recruiter/outreach foundations.
- Outreach draft generation and approval request records.
- Browser workflow run records and Playwright page inspection service.
- Analytics summary endpoint.
- React SaaS UI with landing, auth, dashboard, wizard, resume, jobs, job details, outreach, analytics, and settings pages.
- Docker Compose for PostgreSQL, Redis, backend, worker, and frontend.

## Run with Docker

```bash
copy .env.example .env
docker compose up --build
```

Open:

- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000/api/v1/health`
- OpenAPI docs: `http://localhost:8000/docs`

## Backend local development

Python 3.12+ is recommended.

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn main:app --reload
```

Start a worker:

```bash
cd backend
celery -A workers.celery_app.celery_app worker --loglevel=INFO
```

Install Chromium for browser automation:

```bash
playwright install chromium
```

## Frontend local development

```bash
cd frontend
npm install
npm run dev
```

## Tests

Backend:

```bash
cd backend
pytest
```

Frontend:

```bash
cd frontend
npm run build
```

## Environment

Copy `.env.example` to `.env` and set:

- `SECRET_KEY` to a long random value.
- `GEMINI_API_KEY` for live Gemini calls.
- `GEMINI_MODEL` defaults to `gemini-2.5-flash`; change it if your API key exposes a different model.
- `DATABASE_URL` and `REDIS_URL` for your environment.
- `VITE_API_BASE_URL` for frontend API routing.
- `LINKEDIN_EMAIL` and `LINKEDIN_PASSWORD` are optional. Without them, the LinkedIn agent runs in public/sessionless mode and may extract fewer results.

## LinkedIn Google Login

If you use Google/SSO/2FA for LinkedIn, do not put a password in `.env`. Capture a browser session once:

```bash
cd backend
python -m playwright install chromium
python utils/linkedin_session_login.py
```

Log in with Google in the browser window, return to the terminal, and press Enter. The agent will reuse `storage/linkedin/state.json` for LinkedIn searches.

## Automation policy

The browser automation layer is approval-gated. V1 supports page inspection, DOM extraction, screenshots, workflow logging, and approval request creation. External submissions and outreach sending are intentionally disabled by default.
