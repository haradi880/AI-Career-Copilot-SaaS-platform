from pathlib import Path

from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.deps import AuthContext, get_current_context
from core.config import settings
from database.session import get_db
from models.domain import LinkedInProfileImport, ResumeDocument
from services.career_service import CareerService
from utils.resume_parser import extract_resume_text, structured_resume_profile

router = APIRouter()


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    Path(settings.uploads_dir).mkdir(parents=True, exist_ok=True)
    target = Path(settings.uploads_dir) / f"{ctx.user.id}-{file.filename}"
    target.write_bytes(await file.read())
    extracted_text = extract_resume_text(str(target), file.content_type or "application/octet-stream")
    doc = ResumeDocument(
        organization_id=ctx.organization_id,
        user_id=ctx.user.id,
        filename=file.filename or "resume",
        content_type=file.content_type or "application/octet-stream",
        storage_path=str(target),
        extracted_profile_json=structured_resume_profile(extracted_text),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("")
def list_resumes(ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    return list(
        db.scalars(
            select(ResumeDocument)
            .where(
                ResumeDocument.organization_id == ctx.organization_id,
                ResumeDocument.user_id == ctx.user.id,
                ResumeDocument.deleted_at.is_(None),
            )
            .order_by(ResumeDocument.created_at.desc())
        )
    )


@router.post("/{resume_id}/merge-profile")
def merge_resume_to_profile(
    resume_id: str,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    resume = db.scalar(
        select(ResumeDocument).where(
            ResumeDocument.id == resume_id,
            ResumeDocument.organization_id == ctx.organization_id,
            ResumeDocument.user_id == ctx.user.id,
            ResumeDocument.deleted_at.is_(None),
        )
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    profile = CareerService(db).get_or_create(ctx.organization_id, ctx.user.id)
    existing = profile.career_profile_json
    resume_profile = resume.extracted_profile_json
    merged_skills = sorted(set(existing.get("skills", [])) | set(resume_profile.get("skills", [])))
    profile.career_profile_json = {
        **existing,
        "skills": merged_skills,
        "resume_profile": {
            "resume_id": resume.id,
            "filename": resume.filename,
            "text_preview": resume_profile.get("text_preview", ""),
            "skills": resume_profile.get("skills", []),
        },
    }
    db.commit()
    db.refresh(profile)
    return profile


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: str,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    resume = db.scalar(
        select(ResumeDocument).where(
            ResumeDocument.id == resume_id,
            ResumeDocument.organization_id == ctx.organization_id,
            ResumeDocument.user_id == ctx.user.id,
            ResumeDocument.deleted_at.is_(None),
        )
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    resume.deleted_at = datetime.utcnow()
    db.commit()
    return {"affected": 1}


@router.post("/linkedin-import")
def import_linkedin(
    profile_url: str,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    item = LinkedInProfileImport(
        organization_id=ctx.organization_id,
        user_id=ctx.user.id,
        profile_url=profile_url,
        extracted_profile_json={"status": "queued_for_browser_import"},
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
