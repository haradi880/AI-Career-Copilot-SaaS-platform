from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api.deps import AuthContext, get_current_context
from database.session import get_db
from models.domain import Job, OutreachDraft

router = APIRouter()


@router.get("/summary")
def summary(ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    jobs = db.scalar(select(func.count()).select_from(Job).where(Job.organization_id == ctx.organization_id)) or 0
    drafts = (
        db.scalar(select(func.count()).select_from(OutreachDraft).where(OutreachDraft.organization_id == ctx.organization_id))
        or 0
    )
    return {
        "jobs_discovered": jobs,
        "jobs_reviewed": 0,
        "applications_tracked": 0,
        "outreach_drafts_created": drafts,
        "responses_received": 0,
        "interview_pipeline": 0,
    }

