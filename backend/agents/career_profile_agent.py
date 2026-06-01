import re

from agents.providers import provider_registry
from schemas.intelligence import CareerBrain


def heuristic_career_brain(resume_text: str | None, linkedin_url: str | None, settings: dict) -> CareerBrain:
    text = f"{resume_text or ''} {settings}".lower()
    skills = []
    for skill in ["Python", "FastAPI", "React", "TypeScript", "PostgreSQL", "TensorFlow", "PyTorch", "LLM", "LangGraph"]:
        if skill.lower() in text:
            skills.append(skill)
    roles = settings.get("target_job_titles") or settings.get("roles") or []
    if not roles:
        roles = ["AI Engineer"] if any(token in text for token in ["ai", "llm", "machine learning"]) else ["Software Engineer"]
    countries = settings.get("countries") or ["Remote"]
    work_modes = settings.get("work_modes") or ["remote"]
    seniority = "senior" if re.search(r"senior|lead|staff|principal", text) else settings.get("experience_level")
    return CareerBrain(
        roles=roles,
        countries=countries,
        skills=skills or settings.get("skills", []),
        seniority=seniority,
        work_modes=work_modes,
        salary_expectations=settings.get("salary_expectations", {}),
        visa_sponsorship=settings.get("visa_sponsorship"),
    )


async def build_career_brain(resume_text: str | None, linkedin_url: str | None, user_settings: dict) -> CareerBrain:
    prompt = (
        "Create a durable career profile brain from resume text, LinkedIn URL, and user settings. "
        "Return target roles, countries, skills, seniority, work modes, salary expectations, and visa needs.\n\n"
        f"LinkedIn URL: {linkedin_url}\nSettings: {user_settings}\nResume:\n{(resume_text or '')[:14000]}"
    )
    try:
        brain = await provider_registry.get().structured_json(prompt, CareerBrain)
    except Exception:
        brain = heuristic_career_brain(resume_text, linkedin_url, user_settings)
    return normalize_career_brain(brain, resume_text, user_settings)


def normalize_career_brain(brain: CareerBrain, resume_text: str | None, settings: dict) -> CareerBrain:
    fallback = heuristic_career_brain(resume_text, None, settings)
    if not brain.roles:
        brain.roles = fallback.roles
    if not brain.skills:
        brain.skills = fallback.skills
    if not brain.countries:
        brain.countries = settings.get("countries") or ["Remote"]
    if not brain.work_modes:
        brain.work_modes = settings.get("work_modes") or ["remote"]
    if brain.visa_sponsorship is None:
        brain.visa_sponsorship = settings.get("visa_sponsorship")
    return brain
