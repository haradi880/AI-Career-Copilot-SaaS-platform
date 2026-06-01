from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.deps import AuthContext, get_current_context
from database.session import get_db
from models.domain import OutreachDraft
from schemas.outreach import GenerateOutreachRequest, OutreachDraftCreate, OutreachDraftResponse
from services.outreach_service import OutreachService

router = APIRouter()


@router.get("", response_model=list[OutreachDraftResponse])
def list_drafts(ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    return list(
        db.scalars(
            select(OutreachDraft).where(
                OutreachDraft.organization_id == ctx.organization_id, OutreachDraft.deleted_at.is_(None)
            )
        )
    )


@router.post("", response_model=OutreachDraftResponse)
def create_draft(
    payload: OutreachDraftCreate,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    draft = OutreachDraft(organization_id=ctx.organization_id, user_id=ctx.user.id, **payload.model_dump())
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return draft


@router.post("/generate", response_model=OutreachDraftResponse)
async def generate(
    payload: GenerateOutreachRequest,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    try:
        return await OutreachService(db).generate(ctx.organization_id, ctx.user.id, payload.job_id, payload.channel)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

