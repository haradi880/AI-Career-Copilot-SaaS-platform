import re

from schemas.intelligence import RecruiterLead


def discover_recruiter(job_text: str, company_text: str = "") -> RecruiterLead:
    text = f"{job_text}\n{company_text}"
    linkedin = re.search(r"https?://(?:www\.)?linkedin\.com/in/[A-Za-z0-9_\-/%]+", text)
    email = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    name = None
    name_match = re.search(r"(?:recruiter|hiring manager|talent acquisition)[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", text)
    if name_match:
        name = name_match.group(1)
    return RecruiterLead(
        name=name,
        title="Recruiter" if name or linkedin or email else None,
        linkedin=linkedin.group(0) if linkedin else None,
        email=email.group(0) if email else None,
        source="job_or_company_page" if name or linkedin or email else None,
    )

