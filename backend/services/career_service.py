from sqlalchemy import select
from sqlalchemy.orm import Session

from agents.career_profile_agent import build_career_brain
from models.domain import CareerProfile, ResumeDocument
from schemas.intelligence import CareerBrain


class CareerService:
    def __init__(self, db: Session):
        self.db = db

    def get_or_create(self, organization_id: str, user_id: str) -> CareerProfile:
        profile = self.db.scalar(
            select(CareerProfile).where(
                CareerProfile.organization_id == organization_id,
                CareerProfile.user_id == user_id,
                CareerProfile.deleted_at.is_(None),
            )
        )
        if profile:
            return profile
        profile = CareerProfile(organization_id=organization_id, user_id=user_id, career_profile_json={})
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(profile)
        return profile

    def update(self, organization_id: str, user_id: str, payload: dict) -> CareerProfile:
        profile = self.get_or_create(organization_id, user_id)
        profile.career_profile_json = payload
        self.db.commit()
        self.db.refresh(profile)
        return profile

    async def build_brain(
        self, organization_id: str, user_id: str, resume_text: str | None, linkedin_url: str | None, user_settings: dict
    ) -> CareerProfile:
        current = self.get_or_create(organization_id, user_id).career_profile_json
        resume_text = resume_text or self.latest_resume_text(organization_id, user_id)
        brain: CareerBrain = await build_career_brain(resume_text, linkedin_url, {**current, **user_settings})
        merged = {**current, **brain.model_dump(), "linkedin_url": linkedin_url}
        return self.update(organization_id, user_id, merged)

    def latest_resume_text(self, organization_id: str, user_id: str) -> str | None:
        resume = self.db.scalar(
            select(ResumeDocument)
            .where(
                ResumeDocument.organization_id == organization_id,
                ResumeDocument.user_id == user_id,
                ResumeDocument.deleted_at.is_(None),
            )
            .order_by(ResumeDocument.created_at.desc())
        )
        if not resume:
            return None
        return resume.extracted_profile_json.get("text") or resume.extracted_profile_json.get("text_preview")
