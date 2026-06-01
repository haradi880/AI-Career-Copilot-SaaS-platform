from sqlalchemy import select
from sqlalchemy.orm import Session

from agents.job_understanding_agent import understand_job
from agents.match_engine import decide_match
from agents.recruiter_discovery_agent import discover_recruiter
from agents.scoring_graph import score_job_against_profile
from models.domain import ApprovalRequest, Job, JobAnalysis, JobStatus, RecruiterIntelligence, RelevanceScore
from schemas.jobs import JobCreate, ScoreResponse
from schemas.intelligence import JobUnderstandingResponse, MatchDecision, RecruiterLead


def score_category(score: int) -> JobStatus:
    if score >= 90:
        return JobStatus.recommended
    if score >= 75:
        return JobStatus.good_match
    if score >= 60:
        return JobStatus.review
    return JobStatus.ignored


class JobService:
    def __init__(self, db: Session):
        self.db = db

    def create_job(self, organization_id: str, payload: JobCreate) -> Job:
        job = Job(organization_id=organization_id, **payload.model_dump())
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def get_job(self, organization_id: str, job_id: str) -> Job:
        job = self.db.scalar(
            select(Job).where(Job.id == job_id, Job.organization_id == organization_id, Job.deleted_at.is_(None))
        )
        if not job:
            raise ValueError("Job not found")
        return job

    def list_jobs(self, organization_id: str, q: str | None = None) -> list[Job]:
        stmt = select(Job).where(Job.organization_id == organization_id, Job.deleted_at.is_(None))
        if q:
            like = f"%{q}%"
            stmt = stmt.where((Job.title.ilike(like)) | (Job.company.ilike(like)))
        return list(self.db.scalars(stmt.order_by(Job.created_at.desc()).limit(200)))

    def set_saved(self, organization_id: str, job_id: str, saved: bool) -> Job:
        job = self.get_job(organization_id, job_id)
        job.status = JobStatus.saved if saved else JobStatus.discovered
        self.db.commit()
        self.db.refresh(job)
        return job

    def delete_job(self, organization_id: str, job_id: str) -> None:
        from datetime import datetime

        job = self.get_job(organization_id, job_id)
        job.deleted_at = datetime.utcnow()
        self.db.commit()

    def clear_discovered(self, organization_id: str, include_saved: bool = False) -> int:
        from datetime import datetime

        stmt = select(Job).where(Job.organization_id == organization_id, Job.deleted_at.is_(None))
        if not include_saved:
            stmt = stmt.where(Job.status != JobStatus.saved)
        jobs = list(self.db.scalars(stmt))
        now = datetime.utcnow()
        for job in jobs:
            job.deleted_at = now
        self.db.commit()
        return len(jobs)

    async def score_job(self, organization_id: str, job_id: str, career_profile: dict) -> ScoreResponse:
        job = self.db.scalar(
            select(Job).where(Job.id == job_id, Job.organization_id == organization_id, Job.deleted_at.is_(None))
        )
        if not job:
            raise ValueError("Job not found")
        result = await score_job_against_profile(job, career_profile)
        category = score_category(result.score)
        job.status = category
        self.db.add(
            RelevanceScore(
                organization_id=organization_id,
                job_id=job.id,
                score=result.score,
                confidence=result.confidence,
                reason=result.reason,
                factors_json=result.factors_json,
            )
        )
        self.db.commit()
        return ScoreResponse(**result.model_dump(), category=category.value)

    async def understand(self, organization_id: str, job_id: str) -> JobAnalysis:
        job = self.db.scalar(
            select(Job).where(Job.id == job_id, Job.organization_id == organization_id, Job.deleted_at.is_(None))
        )
        if not job:
            raise ValueError("Job not found")
        result = await understand_job(job)
        analysis = JobAnalysis(
            organization_id=organization_id,
            job_id=job.id,
            skills_json=result.skills,
            experience=result.experience,
            salary=result.salary,
            sponsorship=result.sponsorship,
            remote=result.remote,
            analysis_json=result.model_dump(),
        )
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)
        return analysis

    async def match(self, organization_id: str, user_id: str, job_id: str, career_profile: dict) -> MatchDecision:
        job = self.db.scalar(
            select(Job).where(Job.id == job_id, Job.organization_id == organization_id, Job.deleted_at.is_(None))
        )
        if not job:
            raise ValueError("Job not found")
        analysis = self.db.scalar(
            select(JobAnalysis)
            .where(JobAnalysis.job_id == job.id, JobAnalysis.organization_id == organization_id)
            .order_by(JobAnalysis.created_at.desc())
        )
        if not analysis:
            analysis = await self.understand(organization_id, job_id)
        decision = decide_match(career_profile, job, analysis.analysis_json)
        self.db.add(
            RelevanceScore(
                organization_id=organization_id,
                job_id=job.id,
                score=decision.score,
                confidence=decision.confidence,
                reason=decision.reason,
                factors_json=decision.factors,
            )
        )
        job.status = score_category(decision.score)
        if decision.action in {"apply", "review"}:
            self.db.add(
                ApprovalRequest(
                    organization_id=organization_id,
                    user_id=user_id,
                    action_type=f"job_{decision.action}",
                    payload_json={
                        "job_id": job.id,
                        "title": job.title,
                        "company": job.company,
                        "score": decision.score,
                        "reason": decision.reason,
                    },
                )
            )
        self.db.commit()
        return decision

    def discover_recruiter(self, organization_id: str, job_id: str, company_text: str = "") -> RecruiterLead:
        job = self.db.scalar(select(Job).where(Job.id == job_id, Job.organization_id == organization_id))
        if not job:
            raise ValueError("Job not found")
        lead = discover_recruiter(job.description, company_text)
        self.db.add(
            RecruiterIntelligence(
                organization_id=organization_id,
                job_id=job.id,
                recruiter_name=lead.name,
                hiring_manager=lead.name if lead.title and "manager" in lead.title.lower() else None,
                contact_json=lead.model_dump(),
            )
        )
        self.db.commit()
        return lead
