from schemas.intelligence import MatchDecision


def decide_match(career_profile: dict, job, analysis: dict | None = None) -> MatchDecision:
    analysis = analysis or {}
    profile_skills = {str(skill).lower() for skill in career_profile.get("skills", [])}
    if not profile_skills:
        profile_skills = {str(skill).lower() for skill in career_profile.get("career_profile_json", {}).get("skills", [])}
    job_skills = {str(skill).lower() for skill in analysis.get("skills", analysis.get("skills_json", []))}
    text = f"{job.title} {job.description}".lower()
    if not job_skills:
        job_skills = {skill for skill in profile_skills if skill in text}
    overlap = sorted(profile_skills & job_skills)
    score = 50 + min(35, len(overlap) * 8)
    if career_profile.get("roles") and any(str(role).lower() in job.title.lower() for role in career_profile["roles"]):
        score += 10
    if analysis.get("remote") and "remote" in [str(mode).lower() for mode in career_profile.get("work_modes", [])]:
        score += 5
    score = max(0, min(100, score))
    action = "apply" if score >= 90 else "review" if score >= 70 else "ignore"
    return MatchDecision(
        score=score,
        confidence=0.9 if overlap else 0.58,
        action=action,
        reason=f"{len(overlap)} matching skills: {', '.join(overlap[:6])}" if overlap else "No strong skill overlap found.",
        factors={"skills_overlap": overlap, "remote_fit": bool(analysis.get("remote"))},
    )

