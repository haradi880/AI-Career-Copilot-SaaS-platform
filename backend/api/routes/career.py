from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps import AuthContext, get_current_context
from database.session import get_db
from schemas.career import CareerProfileResponse, CareerProfileUpsert
from schemas.intelligence import CareerBrainRequest
from services.career_service import CareerService

router = APIRouter()


@router.get("", response_model=CareerProfileResponse)
def get_profile(ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    return CareerService(db).get_or_create(ctx.organization_id, ctx.user.id)


@router.put("", response_model=CareerProfileResponse)
def update_profile(
    payload: CareerProfileUpsert,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    return CareerService(db).update(ctx.organization_id, ctx.user.id, payload.career_profile_json.model_dump())


@router.post("/brain", response_model=CareerProfileResponse)
async def build_brain(
    payload: CareerBrainRequest,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    return await CareerService(db).build_brain(
        ctx.organization_id,
        ctx.user.id,
        payload.resume_text,
        payload.linkedin_url,
        payload.user_settings,
    )
