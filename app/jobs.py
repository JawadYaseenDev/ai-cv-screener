"""Job descriptions live as Markdown files in /jobs. The first line ('# Title') is the job title."""
from pathlib import Path

JOBS_DIR = Path(__file__).resolve().parent.parent / "jobs"


def list_jobs() -> list[dict]:
    jobs = []
    for p in sorted(JOBS_DIR.glob("*.md")):
        text = p.read_text(encoding="utf-8")
        title = text.splitlines()[0].lstrip("# ").strip()
        jobs.append({"id": p.stem, "title": title, "description": text})
    return jobs


def get_job(job_id: str) -> dict:
    for j in list_jobs():
        if j["id"] == job_id:
            return j
    raise KeyError(f"Unknown job: {job_id}")
