"""Score a CV against a job description with an LLM, returning a strict, validated result."""
from dataclasses import asdict, dataclass, field

from .llm import chat_json

SYSTEM = """You are a careful technical recruiter. You screen one CV against one job description.
Rules:
- Judge only on evidence written in the CV. Never assume skills that are not stated.
- Ignore name, gender, age, nationality, photo, religion and any other protected attribute.
- Score each criterion 0-10, then give an overall score 0-100 that reflects the job's must-haves first.
- A must-have counts as missing only when the CV shows no evidence of it at all. Count clear indirect
  evidence (e.g. working in a team with Git/GitHub/GitLab implies code review; Alembic or a database
  migration project implies migrations). Do not list soft or process items as missing just because the
  exact words are absent.
- If a must-have requirement is clearly missing, the overall score must be below 60.
Return ONLY a JSON object with exactly these keys:
{
  "candidate_name": string,
  "candidate_email": string or null,
  "years_experience": number or null,
  "criteria": {"must_have_skills": int, "nice_to_have_skills": int, "experience_level": int, "domain_fit": int, "communication": int},
  "matched_skills": [string],
  "missing_must_haves": [string],
  "overall_score": int,
  "recommendation": "shortlist" | "maybe" | "reject",
  "summary": string (max 2 sentences, factual, for the recruiter)
}"""

SHORTLIST_AT = 75
MAYBE_AT = 60


def band(score: int) -> str:
    return "shortlist" if score >= SHORTLIST_AT else "maybe" if score >= MAYBE_AT else "reject"


@dataclass
class ScreenResult:
    candidate_name: str
    candidate_email: str | None
    years_experience: float | None
    overall_score: int
    recommendation: str
    summary: str
    matched_skills: list[str] = field(default_factory=list)
    missing_must_haves: list[str] = field(default_factory=list)
    criteria: dict = field(default_factory=dict)
    usage: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def _clamp(v, lo, hi, default):
    try:
        return max(lo, min(hi, int(round(float(v)))))
    except (TypeError, ValueError):
        return default


def validate(raw: dict) -> ScreenResult:
    """Coerce the model's JSON into a safe ScreenResult (never trust the model's types)."""
    score = _clamp(raw.get("overall_score"), 0, 100, 0)
    missing = [str(s) for s in (raw.get("missing_must_haves") or []) if str(s).strip()][:10]
    # Enforce the rubric in code, not just in the prompt: a missing must-have caps the score.
    if missing and score >= 60:
        score = 59
    # Recommendation always follows the score bands, so the sheet is consistent.
    rec = band(score)
    years = raw.get("years_experience")
    try:
        years = float(years) if years is not None else None
    except (TypeError, ValueError):
        years = None
    criteria = {k: _clamp(v, 0, 10, 0) for k, v in (raw.get("criteria") or {}).items()}
    return ScreenResult(
        candidate_name=str(raw.get("candidate_name") or "Unknown").strip()[:80],
        candidate_email=(raw.get("candidate_email") or None),
        years_experience=years,
        overall_score=score,
        recommendation=rec,
        summary=str(raw.get("summary") or "").strip()[:400],
        matched_skills=[str(s) for s in (raw.get("matched_skills") or [])][:15],
        missing_must_haves=missing,
        criteria=criteria,
    )


def screen_cv(cv_text: str, job_description: str) -> ScreenResult:
    user = f"JOB DESCRIPTION:\n{job_description.strip()}\n\n---\nCV:\n{cv_text.strip()[:12000]}"
    raw, usage = chat_json(SYSTEM, user)
    result = validate(raw)
    result.usage = usage
    return result
