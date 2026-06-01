from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from api.deps import AuthContext, get_current_context
from database.session import get_db
from schemas.jobs import BulkActionResponse, JobCreate, JobResponse, ScoreResponse
from schemas.intelligence import JobUnderstandingResponse, MatchDecision, RecruiterLead
from services.career_service import CareerService
from services.job_service import JobService

router = APIRouter()


@router.get("", response_model=list[JobResponse])
def list_jobs(
    q: str | None = Query(default=None),
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    return JobService(db).list_jobs(ctx.organization_id, q)


@router.post("", response_model=JobResponse)
def create_job(payload: JobCreate, ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    return JobService(db).create_job(ctx.organization_id, payload)


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: str, ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    try:
        return JobService(db).get_job(ctx.organization_id, job_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{job_id}/save", response_model=JobResponse)
def save_job(job_id: str, ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    try:
        return JobService(db).set_saved(ctx.organization_id, job_id, True)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{job_id}/unsave", response_model=JobResponse)
def unsave_job(job_id: str, ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    try:
        return JobService(db).set_saved(ctx.organization_id, job_id, False)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/{job_id}", response_model=BulkActionResponse)
def delete_job(job_id: str, ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    try:
        JobService(db).delete_job(ctx.organization_id, job_id)
        return BulkActionResponse(affected=1)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("", response_model=BulkActionResponse)
def clear_jobs(
    include_saved: bool = Query(default=False),
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    affected = JobService(db).clear_discovered(ctx.organization_id, include_saved)
    return BulkActionResponse(affected=affected)


@router.post("/{job_id}/score", response_model=ScoreResponse)
async def score_job(job_id: str, ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    profile = CareerService(db).get_or_create(ctx.organization_id, ctx.user.id)
    try:
        return await JobService(db).score_job(ctx.organization_id, job_id, profile.career_profile_json)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{job_id}/understand", response_model=JobUnderstandingResponse)
async def understand_job(job_id: str, ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    try:
        return await JobService(db).understand(ctx.organization_id, job_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{job_id}/match", response_model=MatchDecision)
async def match_job(job_id: str, ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    profile = CareerService(db).get_or_create(ctx.organization_id, ctx.user.id)
    try:
        return await JobService(db).match(ctx.organization_id, ctx.user.id, job_id, profile.career_profile_json)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{job_id}/recruiter", response_model=RecruiterLead)
def recruiter(job_id: str, company_text: str = "", ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    try:
        return JobService(db).discover_recruiter(ctx.organization_id, job_id, company_text)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
