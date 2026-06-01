async def generate_outreach_copy(job, channel: str) -> dict:
    if channel == "connection":
        return {
            "channel": channel,
            "subject": None,
            "body": f"Hi, I saw the {job.title} role at {job.company} and would love to connect.",
        }
    return {
        "channel": channel,
        "subject": f"Interest in {job.title} at {job.company}",
        "body": (
            f"Hi,\n\nI am interested in the {job.title} role at {job.company}. "
            "My background aligns with the role, and I would welcome the chance to discuss how I can help.\n\nBest,"
        ),
    }

