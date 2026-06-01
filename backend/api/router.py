from fastapi import APIRouter

from api.routes import analytics, auth, automation, career, jobs, outreach, resumes, settings

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(career.router, prefix="/career-profile", tags=["career profile"])
api_router.include_router(resumes.router, prefix="/resumes", tags=["resume intelligence"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
api_router.include_router(outreach.router, prefix="/outreach", tags=["outreach"])
api_router.include_router(automation.router, prefix="/automation", tags=["browser automation"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(settings.router, prefix="/settings", tags=["settings"])


@api_router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

