from pydantic import BaseModel, Field

from schemas.common import Timestamped


class CareerProfilePayload(BaseModel):
    target_job_titles: list[str] = []
    skills: list[str] = []
    countries: list[str] = []
    work_modes: list[str] = Field(default_factory=lambda: ["remote"])
    salary_expectations: dict = {}
    experience_level: str | None = None
    visa_sponsorship: bool | None = None
    job_sources: list[str] = []
    outreach_preferences: dict = {}


class CareerProfileUpsert(BaseModel):
    career_profile_json: CareerProfilePayload


class CareerProfileResponse(Timestamped):
    organization_id: str
    user_id: str
    career_profile_json: dict

