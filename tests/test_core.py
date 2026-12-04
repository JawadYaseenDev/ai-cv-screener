"""Offline tests (no API key needed): parsing, rubric enforcement, and the pipeline with a fake LLM."""
from pathlib import Path

import pytest

from app import scorer
from app.parser import extract_text, find_email

ROOT = Path(__file__).resolve().parent.parent
CVS = ROOT / "sample_data" / "cvs"


@pytest.mark.parametrize("name", ["amara_okafor.pdf", "priya_raman.docx", "sofia_rossi.txt"])
def test_extract_all_formats(name):
    text = extract_text(name, (CVS / name).read_bytes())
    assert "EXPERIENCE" in text.upper()
    assert find_email(text).endswith("@example.com")


def test_rejects_unknown_type():
    with pytest.raises(ValueError):
        extract_text("cv.exe", b"x" * 100)


def test_missing_must_have_caps_score():
    r = scorer.validate({"overall_score": 88, "missing_must_haves": ["PostgreSQL"], "candidate_name": "A"})
    assert r.overall_score == 59 and r.recommendation == "reject"


def test_bands_and_bad_types():
    assert scorer.validate({"overall_score": "80"}).recommendation == "shortlist"
    assert scorer.validate({"overall_score": 65}).recommendation == "maybe"
    r = scorer.validate({"overall_score": 140, "criteria": {"domain_fit": "x"}, "years_experience": "n/a"})
    assert r.overall_score == 100 and r.criteria["domain_fit"] == 0 and r.years_experience is None


def test_pipeline_with_fake_llm(monkeypatch, tmp_path):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.delenv("SHEETS_WEBHOOK_URL", raising=False)
    import importlib

    from app import pipeline, store
    importlib.reload(store)
    importlib.reload(pipeline)
    monkeypatch.setattr(pipeline, "screen_cv", lambda text, jd: scorer.validate(
        {"candidate_name": "Amara Okafor", "overall_score": 91, "matched_skills": ["FastAPI"]}))
    rec = pipeline.process_cv("amara_okafor.pdf", (CVS / "amara_okafor.pdf").read_bytes(), "python-backend-engineer")
    assert rec["recommendation"] == "shortlist"
    assert rec["candidate_email"] == "amara_okafor@example.com"
    assert store.ranked("python-backend-engineer")[0]["candidate_name"] == "Amara Okafor"
