import asyncio

from agents.scoring_graph import score_job_against_profile
from services.job_service import score_category


class JobStub:
    title = "Senior Python FastAPI Engineer"
    description = "Build GenAI services with Python, FastAPI, PostgreSQL, and LangGraph."
    location = "United States Remote"


def test_local_scorer_returns_structured_score():
    result = asyncio.run(score_job_against_profile(JobStub(), {"skills": ["Python", "FastAPI", "Redis"]}))
    assert result.score >= 70
    assert 0 <= result.confidence <= 1
    assert result.reason


def test_score_category_thresholds():
    assert score_category(92).value == "recommended"
    assert score_category(80).value == "good_match"
    assert score_category(65).value == "review"
    assert score_category(20).value == "ignored"
