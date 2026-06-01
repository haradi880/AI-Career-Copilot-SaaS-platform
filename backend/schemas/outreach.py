from pydantic import BaseModel

from schemas.common import Timestamped


class OutreachDraftCreate(BaseModel):
    job_id: str | None = None
    channel: str
    subject: str | None = None
    body: str


class OutreachDraftResponse(Timestamped):
    organization_id: str
    user_id: str
    job_id: str | None
    channel: str
    subject: str | None
    body: str
    status: str


class GenerateOutreachRequest(BaseModel):
    job_id: str
    channel: str = "email"

