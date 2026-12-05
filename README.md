# AI CV Screener

**Demo build by [Jawad Yaseen](https://jawadyaseen.vercel.app): an AI pipeline that reads every CV, scores it against the job description and hands the recruiter a ranked shortlist with reasons.**

Small recruiting teams spend hours a week opening CVs that were never a fit, and candidates often hear nothing back. This app does the first pass automatically, so a person only reviews the candidates worth a call.

![Ranked shortlist](docs/screenshots/3-dashboard-backend.png)

## What it does
1. A candidate applies through a web form (or any tool posts the CV to the API: n8n, Zapier, an email parser).
2. The CV is parsed (PDF, DOCX or TXT).
3. An LLM scores it against the job description with a **fixed rubric** (must-haves, nice-to-haves, experience, fit) and returns strict JSON.
4. Code, not the model, enforces the rules: a missing must-have caps the score at 59, and the recommendation always follows the score bands (shortlist 75+, maybe 60–74, reject under 60).
5. The result lands in a ranked **recruiter dashboard** and (optionally) a **Google Sheet** that re-sorts itself.
6. The candidate gets an automatic **acknowledgement email**.

## Architecture
```mermaid
flowchart LR
  A[Apply form / API / n8n] --> B[Parse CV<br/>pypdf, python-docx]
  B --> C[LLM scoring<br/>rubric to strict JSON]
  C --> D[Validate + enforce rules<br/>in Python]
  D --> E[(SQLite)]
  E --> F[Recruiter dashboard]
  D --> G[Apps Script web app]
  G --> H[Google Sheet<br/>ranked]
  G --> I[Gmail<br/>acknowledgement]
```

## Results from my own test runs
15 **synthetic** CVs (fictional people, PDF/DOCX/TXT) across 2 sample jobs. I set each CV's expected tier by hand before running the model.

| | Run 2 | Run 3 | Run 4 (Sheet + email on) |
|-|-|-|-|
| Agreement with my hand-set tiers | **13/15** | **12/15** | **12/15** |
| Every "shortlist" CV ranked above every "reject" | yes | yes | yes |
| Median time per CV (Groq free tier) | 9.8 s | 7.4 s | 8.6 s |

All disagreements were borderline "maybe" candidates (scores 55–78). In run 4 all 15 rows were written to the Google Sheet and all 15 acknowledgement emails were sent (redirected to my own inbox). Full log, including the first run and the prompt fix it led to: [results/RUNS.md](results/RUNS.md).

## Run it
```bash
python -m venv .venv && .venv/Scripts/activate      # Windows (source .venv/bin/activate on Mac/Linux)
pip install -r requirements.txt
cp .env.example .env                                 # add a free Groq key: https://console.groq.com/keys
python sample_data/make_cvs.py                       # creates the synthetic CVs
uvicorn app.main:app --port 8001                     # open http://localhost:8001
python scripts/run_batch.py --no-email --reset       # screen all test CVs and print the numbers
pytest -q                                            # offline tests, no key needed
```
Any OpenAI-compatible API works: change `LLM_BASE_URL` and `LLM_MODEL`.

**Google Sheet + email (optional):** paste [`apps_script/Code.gs`](apps_script/Code.gs) into a Google Sheet's Apps Script, set a `TOKEN` script property, deploy as a web app, and put the URL and token in `.env`. No Google Cloud project needed. `DEMO_REDIRECT_EMAIL` sends every acknowledgement to your own inbox while testing.

## API
`POST /api/screen` (multipart: `job_id`, `cv`, optional `name`, `email`, `source`) returns the full scored record as JSON. `GET /api/jobs` lists jobs. Jobs are Markdown files in [`jobs/`](jobs/).

## Fairness
The prompt tells the model to judge only on evidence in the CV and to ignore name, gender, age, nationality and other protected attributes. This is a first-pass sorting aid: a person makes every hiring decision, and borderline scores should always get a human look.

## Screenshots
| Apply form | Candidate confirmation | Mobile |
|-|-|-|
| ![](docs/screenshots/1-apply-form.png) | ![](docs/screenshots/2-thanks.png) | ![](docs/screenshots/5-dashboard-mobile.png) |

---
Built by Jawad Yaseen · Python, FastAPI, LLMs (Groq), Google Apps Script · [jawadyaseen.vercel.app](https://jawadyaseen.vercel.app)
