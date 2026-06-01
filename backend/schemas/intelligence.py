from pydantic import BaseModel, Field

from schemas.common import Timestamped


class LinkedInSearchRequest(BaseModel):
    keywords: str
    location: str = "Remote"
    limit: int = Field(default=10, ge=1, le=50)


class ExtractedJob(BaseModel):
    title: str
    company: str
    location: str | None = None
    url: str
    description: str = ""
    salary: str | None = None
    posted_date: str | None = None


class LinkedInSearchResponse(BaseModel):
    jobs_saved: int
    jobs: list[ExtractedJob]
    screenshot_path: str | None = None
    mode: str


class LinkedInDMRequest(BaseModel):
    limit: int = Field(default=10, ge=1, le=50)
    message_template: str = (
        "Hi {name}, thanks for connecting. I am exploring AI/ML engineering opportunities "
        "and would be glad to stay in touch."
    )


class LinkedInDMWorkflowResponse(BaseModel):
    approvals_created: int
    candidates: list[dict]
    mode: str


class JobUnderstanding(BaseModel):
    skills: list[str] = []
    experience: str | None = None
    salary: str | None = None
    sponsorship: str | None = None
    remote: bool = False
    seniority: str | None = None
    domain: str | None = None
    summary: str


class JobUnderstandingResponse(Timestamped):
    organization_id: str
    job_id: str
    skills_json: list
    experience: str | None
    salary: str | None
    sponsorship: str | None
    remote: bool
    analysis_json: dict


class CareerBrainRequest(BaseModel):
    resume_text: str | None = None
    linkedin_url: str | None = None
    user_settings: dict = {}


class CareerBrain(BaseModel):
    roles: list[str] = []
    countries: list[str] = []
    skills: list[str] = []
    seniority: str | None = None
    work_modes: list[str] = []
    salary_expectations: dict = {}
    visa_sponsorship: bool | None = None


class MatchDecision(BaseModel):
    score: int = Field(ge=0, le=100)
    confidence: float = Field(ge=0, le=1)
    action: str
    reason: str
    factors: dict = {}


class RecruiterLead(BaseModel):
    name: str | None = None
    title: str | None = None
    linkedin: str | None = None
    email: str | None = None
    source: str | None = None


class ApprovalCenterItem(BaseModel):
    id: str
    action_type: str
    status: str
    payload_json: dict
    created_at: str
