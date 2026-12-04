"""FastAPI app: candidate application form, recruiter dashboard and a JSON API (for n8n / email intake)."""
import logging
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile  # noqa: E402
from fastapi.responses import HTMLResponse, RedirectResponse  # noqa: E402
from fastapi.templating import Jinja2Templates  # noqa: E402

from . import integrations, store  # noqa: E402
from .jobs import list_jobs  # noqa: E402
from .parser import SUPPORTED  # noqa: E402
from .pipeline import process_cv  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
app = FastAPI(title="AI CV Screener", version="1.0")
templates = Jinja2Templates(directory=Path(__file__).resolve().parent / "templates")
MAX_BYTES = 5 * 1024 * 1024


async def _read(cv: UploadFile) -> bytes:
    if not cv.filename or not cv.filename.lower().endswith(SUPPORTED):
        raise HTTPException(400, f"Please upload a {', '.join(SUPPORTED)} file.")
    data = await cv.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(400, "File is larger than 5 MB.")
    return data


@app.get("/", response_class=HTMLResponse)
def apply_form(request: Request):
    return templates.TemplateResponse(request, "apply.html", {"jobs": list_jobs()})


@app.post("/apply", response_class=HTMLResponse)
async def apply(request: Request, job_id: str = Form(...), name: str = Form(...), email: str = Form(...),
                cv: UploadFile = File(...)):
    data = await _read(cv)
    try:
        rec = process_cv(cv.filename, data, job_id, name=name, email=email, source="web form")
    except ValueError as e:
        raise HTTPException(400, str(e))
    return templates.TemplateResponse(request, "thanks.html", {"rec": rec})


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, job: str | None = None):
    jobs = list_jobs()
    job = job or (jobs[0]["id"] if jobs else None)
    rows = store.ranked(job)
    counts = {k: sum(1 for r in rows if r["recommendation"] == k) for k in ("shortlist", "maybe", "reject")}
    return templates.TemplateResponse(request, "dashboard.html", {
        "jobs": jobs, "job": job, "rows": rows, "counts": counts, "sheets": integrations.enabled()})


@app.post("/api/screen")
async def api_screen(job_id: str = Form(...), cv: UploadFile = File(...), name: str | None = Form(None),
                     email: str | None = Form(None), source: str = Form("api"), send_email: bool = Form(True)):
    data = await _read(cv)
    try:
        return process_cv(cv.filename, data, job_id, name=name, email=email, source=source, send_email=send_email)
    except (ValueError, KeyError) as e:
        raise HTTPException(400, str(e))


@app.get("/api/jobs")
def api_jobs():
    return [{"id": j["id"], "title": j["title"]} for j in list_jobs()]


@app.get("/health")
def health():
    return {"ok": True, "sheets_enabled": integrations.enabled()}


@app.post("/reset")
def reset():
    """Clear the local demo database (the Google Sheet is left alone)."""
    store.clear()
    return RedirectResponse("/dashboard", status_code=303)
