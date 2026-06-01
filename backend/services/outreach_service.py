from sqlalchemy import select
from sqlalchemy.orm import Session

from agents.outreach_graph import generate_outreach_copy
from models.domain import Job, OutreachDraft


class OutreachService:
    def __init__(self, db: Session):
        self.db = db

    async def generate(self, organization_id: str, user_id: str, job_id: str, channel: str) -> OutreachDraft:
        job = self.db.scalar(select(Job).where(Job.id == job_id, Job.organization_id == organization_id))
        if not job:
            raise ValueError("Job not found")
        draft_payload = await generate_outreach_copy(job, channel)
        draft = OutreachDraft(organization_id=organization_id, user_id=user_id, job_id=job.id, **draft_payload)
        self.db.add(draft)
        self.db.commit()
        self.db.refresh(draft)
        return draft

