# Case study: AI CV Screener (demo build)

**Type:** Jawad's own demo / reference build for recruiting firms. Not a client project. All CVs are synthetic.
**Service pillar:** Business Automation (recruiting automation)
**Stack:** Python, FastAPI, LLM via Groq (openai/gpt-oss-120b, OpenAI-compatible), pypdf / python-docx, SQLite, Google Apps Script (Sheets + Gmail)

## Problem
A small recruiting firm gets dozens of CVs per role. Someone opens each one, compares it with the job by eye and copies the good ones into a sheet. Most applicants hear nothing back. That first pass is slow, inconsistent and doesn't bill.

## Solution
An automated first pass:
1. Candidates apply through a form; any other tool (n8n, Zapier, an email parser) can post CVs to the API.
2. The CV is parsed and scored by an LLM against the job description with a fixed rubric (must-haves, nice-to-haves, experience, fit), returned as strict JSON.
3. Python enforces the rules the model must not bend: a missing must-have caps the score at 59, and the recommendation always follows the score bands.
4. The recruiter gets a ranked dashboard (and a self-sorting Google Sheet) with matched skills, missing must-haves and a two-line summary per candidate.
5. Every candidate gets an acknowledgement email.

## Results (real test runs, 4 Dec 2026)
Test set: 15 synthetic CVs in PDF, DOCX and TXT across 2 sample jobs (Python Backend Engineer, Recruitment Coordinator). I labelled each CV shortlist / maybe / reject by hand before the first run.

| Measure | Result |
|-|-|
| Agreement with hand-set tiers | **13/15** (run 2), **12/15** (run 3) |
| Every hand-labelled "shortlist" ranked above every "reject" | **Yes**, in both runs |
| Median time per CV, end to end | **7.4–9.8 s** on Groq's free tier (includes rate-limit waits) |
| Tokens per CV | ~1,600 |
| Offline tests | 7/7 passing |

**What went wrong first, and the fix:** in run 1 the model marked 4 qualified candidates as missing "code review" just because the CV didn't contain those words, and the hard rule turned them into rejects (8/12). I rewrote the rubric so "missing" means no evidence at all, direct or indirect. Runs 2 and 3 have no qualified candidate rejected. The remaining misses are borderline "maybe" CVs (scores 55–75), which is why the dashboard shows the reasons for a human to check.

**Not yet measured:** the Google Sheet write and the acknowledgement email. The code is finished, but they need the Apps Script deployed on a Google account. This section gets updated after that test.

## Screenshots
- `docs/screenshots/3-dashboard-backend.png`: ranked shortlist with reasons
- `docs/screenshots/4-dashboard-recruiter.png`: second job
- `docs/screenshots/1-apply-form.png`, `2-thanks.png`: candidate side
- `docs/screenshots/5-dashboard-mobile.png`: mobile

## What a client version would add
Their ATS (Bullhorn, Greenhouse, Workable) instead of SQLite, their own job descriptions and rubric weights, email-inbox intake, and a calibration round on 20–30 of their past CVs before going live.
