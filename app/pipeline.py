"""The whole flow for one CV: parse -> score -> save -> Google Sheet -> acknowledgement email."""
import logging
import time
from datetime import datetime, timezone

from . import integrations, store
from .jobs import get_job
from .parser import extract_text, find_email
from .scorer import screen_cv

log = logging.getLogger("screener")


def process_cv(filename: str, data: bytes, job_id: str, *, name: str | None = None,
               email: str | None = None, source: str = "form", send_email: bool = True) -> dict:
    timings: dict[str, float] = {}
    t = time.perf_counter()

    job = get_job(job_id)
    text = extract_text(filename, data)
    timings["parse_s"] = round(time.perf_counter() - t, 2)

    t = time.perf_counter()
    result = screen_cv(text, job["description"])
    timings["llm_s"] = round(time.perf_counter() - t, 2)

    rec = result.to_dict()
    # Form fields beat what the model read from the CV.
    if name:
        rec["candidate_name"] = name.strip()
    rec["candidate_email"] = (email or rec.get("candidate_email") or find_email(text) or "").strip() or None
    rec.update(job_id=job_id, job_title=job["title"], source=source, filename=filename,
               received_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"))

    store.save(rec)

    rec["sheet"] = rec["email_sent"] = None
    if integrations.enabled():
        t = time.perf_counter()
        try:
            rec["sheet"] = integrations.append_candidate(rec)
        except Exception as e:  # keep going: the CV is already saved locally
            log.warning("Sheet append failed: %s", e)
            rec["sheet"] = {"ok": False, "error": str(e)}
        timings["sheet_s"] = round(time.perf_counter() - t, 2)

        if send_email and rec["candidate_email"]:
            t = time.perf_counter()
            try:
                rec["email_sent"] = integrations.send_ack(rec["candidate_email"], rec["candidate_name"], job["title"])
            except Exception as e:
                log.warning("Ack email failed: %s", e)
                rec["email_sent"] = {"ok": False, "error": str(e)}
            timings["email_s"] = round(time.perf_counter() - t, 2)

    timings["total_s"] = round(sum(timings.values()), 2)
    rec["timings"] = timings
    log.info("Screened %s for %s: %s (%s) in %ss", rec["candidate_name"], job_id,
             rec["overall_score"], rec["recommendation"], timings["total_s"])
    return rec
