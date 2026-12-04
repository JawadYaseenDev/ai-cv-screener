"""Google Sheet + Gmail via the Apps Script web app (see apps_script/Code.gs). Optional: the app works without it."""
import os

import httpx

SHEET_HEADERS = [
    "Score", "Recommendation", "Candidate", "Email", "Job", "Years exp.",
    "Matched skills", "Missing must-haves", "Summary", "Source", "Received (UTC)",
]


def _webhook():
    return os.getenv("SHEETS_WEBHOOK_URL"), os.getenv("SHEETS_WEBHOOK_TOKEN")


def enabled() -> bool:
    url, token = _webhook()
    return bool(url and token)


def _post(payload: dict) -> dict:
    url, token = _webhook()
    # Apps Script answers with a 302 to the result; follow it.
    r = httpx.post(url, json={"token": token, **payload}, timeout=30, follow_redirects=True)
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(f"Apps Script error: {data.get('error')}")
    return data


def append_candidate(rec: dict) -> dict:
    row = [
        rec["overall_score"], rec["recommendation"], rec["candidate_name"], rec.get("candidate_email") or "",
        rec["job_title"], rec.get("years_experience") or "", ", ".join(rec["matched_skills"]),
        ", ".join(rec["missing_must_haves"]), rec["summary"], rec["source"], rec["received_at"],
    ]
    return _post({"action": "append", "sheet": "Candidates", "headers": SHEET_HEADERS, "row": row, "sortByHeader": "Score"})


def send_ack(to: str, candidate_name: str, job_title: str) -> dict:
    company = os.getenv("COMPANY_NAME", "Demo Recruiting Co.")
    redirect = os.getenv("DEMO_REDIRECT_EMAIL")  # demo mode: never email synthetic addresses
    actual_to = redirect or to
    first = candidate_name.split()[0] if candidate_name and candidate_name != "Unknown" else "there"
    subject = f"We received your application: {job_title}"
    text = (
        f"Hi {first},\n\nThanks for applying for the {job_title} role at {company}. "
        "We have received your CV and our team is reviewing it now. "
        "If your profile matches, we will contact you within 5 working days to arrange a short call.\n\n"
        f"Best regards,\nThe {company} hiring team"
    )
    if redirect:
        text = f"[DEMO: this acknowledgement was addressed to {to}]\n\n" + text
    html = "<p>" + text.replace("\n\n", "</p><p>").replace("\n", "<br>") + "</p>"
    return _post({"action": "email", "to": actual_to, "subject": subject, "text": text, "html": html, "name": f"{company} Hiring"})
