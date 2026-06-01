from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps import AuthContext, get_current_context
from database.session import get_db

router = APIRouter()


@router.get("")
def get_settings(ctx: AuthContext = Depends(get_current_context)):
    return ctx.user.settings_json


@router.put("")
def update_settings(
    payload: dict,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    ctx.user.settings_json = payload
    db.commit()
    return ctx.user.settings_json

