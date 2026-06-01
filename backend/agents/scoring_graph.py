from pydantic import BaseModel, Field


class JobScore(BaseModel):
    score: int = Field(ge=0, le=100)
    confidence: float = Field(ge=0, le=1)
    reason: str
    factors_json: dict = {}


async def score_job_against_profile(job, career_profile: dict) -> JobScore:
    skills = {skill.lower() for skill in career_profile.get("skills", [])}
    text = f"{job.title} {job.description}".lower()
    overlap = [skill for skill in skills if skill in text]
    base = min(92, 55 + len(overlap) * 8)
    if career_profile.get("countries") and job.location:
        if any(country.lower() in job.location.lower() for country in career_profile["countries"]):
            base += 5
    score = max(20, min(100, base))
    return JobScore(
        score=score,
        confidence=0.82 if overlap else 0.55,
        reason=(
            f"Strong alignment with {', '.join(overlap[:5])}."
            if overlap
            else "Limited explicit skill overlap; review manually."
        ),
        factors_json={"skills_overlap": overlap, "heuristic": "fallback_local_scorer"},
    )

