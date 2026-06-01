import re

from agents.providers import provider_registry
from schemas.intelligence import JobUnderstanding

KNOWN_SKILLS = [
    "Python",
    "FastAPI",
    "Django",
    "React",
    "TypeScript",
    "PostgreSQL",
    "Redis",
    "AWS",
    "Docker",
    "Kubernetes",
    "LangGraph",
    "LLM",
    "Gemini",
    "TensorFlow",
    "PyTorch",
    "SQL",
]


def heuristic_job_understanding(title: str, description: str, location: str | None, salary: str | None) -> JobUnderstanding:
    text = f"{title}\n{description}\n{location or ''}".lower()
    skills = [skill for skill in KNOWN_SKILLS if skill.lower() in text]
    experience_match = re.search(r"(\d+\+?\s*(?:years|yrs)[^.,;\n]*)", text)
    remote = any(word in text for word in ["remote", "work from home", "distributed"])
    sponsorship = "available" if "sponsor" in text and "no sponsor" not in text else "unknown"
    seniority = "senior" if any(word in text for word in ["senior", "staff", "lead", "principal"]) else "mid"
    return JobUnderstanding(
        skills=skills,
        experience=experience_match.group(1) if experience_match else None,
        salary=salary or _extract_salary(description),
        sponsorship=sponsorship,
        remote=remote,
        seniority=seniority,
        domain="AI/Software" if any(word in text for word in ["ai", "llm", "machine learning"]) else "Software",
        summary=f"{title} role with {', '.join(skills[:5]) or 'general software'} requirements.",
    )


def _extract_salary(text: str) -> str | None:
    match = re.search(r"(\$|USD)\s?[\d,]+(?:\s?-\s?(\$|USD)?\s?[\d,]+)?", text, flags=re.I)
    return match.group(0) if match else None


async def understand_job(job) -> JobUnderstanding:
    prompt = (
        "Analyze this job for career matching. Extract skills, experience, salary, "
        "sponsorship, remote status, seniority, domain, and a concise summary.\n\n"
        f"Title: {job.title}\nCompany: {job.company}\nLocation: {job.location}\n"
        f"Salary: {job.salary}\nDescription:\n{job.description[:12000]}"
    )
    try:
        result = await provider_registry.get().structured_json(prompt, JobUnderstanding)
    except Exception:
        result = heuristic_job_understanding(job.title, job.description, job.location, job.salary)
    fallback = heuristic_job_understanding(job.title, job.description, job.location, job.salary)
    if not result.skills:
        result.skills = fallback.skills
    if not result.experience:
        result.experience = fallback.experience
    if not result.salary:
        result.salary = fallback.salary
    if result.sponsorship is None:
        result.sponsorship = fallback.sponsorship
    if not result.remote:
        result.remote = fallback.remote
    if not result.seniority:
        result.seniority = fallback.seniority
    if not result.domain:
        result.domain = fallback.domain
    return result
