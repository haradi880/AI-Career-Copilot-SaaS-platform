from pydantic import BaseModel, Field

from schemas.common import Timestamped


class JobCreate(BaseModel):
    source: str
    title: str
    company: str
    description: str = ""
    location: str | None = None
    url: str
    salary: str | None = None
    posted_date: str | None = None


class ScoreResponse(BaseModel):
    score: int = Field(ge=0, le=100)
    confidence: float = Field(ge=0, le=1)
    reason: str
    category: str
    factors_json: dict = {}


class JobResponse(Timestamped):
    organization_id: str
    source: str
    title: str
    company: str
    description: str
    location: str | None
    url: str
    salary: str | None
    posted_date: str | None
    status: str


class BulkActionResponse(BaseModel):
    affected: int
