# 60-second demo video: AI CV Screener

**Setup before recording:** server running (`uvicorn app.main:app --port 8001`), dashboard already holds the 15 test CVs (`python scripts/run_batch.py --no-email --reset`), one CV file ready on the desktop. Screen at 1280×800, browser zoom 110%.

| Time | Screen | Jawad says |
|-|-|-|
| 0:00–0:07 | Face cam or dashboard | "Recruiters lose hours every week opening CVs that were never a fit. I built a tool that does the first pass for you." |
| 0:07–0:20 | Apply form: pick the role, type name and email, upload a CV, submit | "A candidate applies like normal. The CV is read, and an AI scores it against the job description with a fixed rubric." |
| 0:20–0:25 | Thanks page | "The candidate gets an instant confirmation, so nobody is left waiting." |
| 0:25–0:45 | Dashboard: point at the scores, the green/amber/red labels, matched and missing skills, the summary | "The recruiter gets a ranked shortlist. Every score comes with the reasons: what matched, which must-haves are missing, and a two-line summary. A missing must-have can never be shortlisted; that rule is in code, not left to the AI." |
| 0:45–0:55 | `results/RUNS.md` or a slide with the numbers | "On my 15-CV test set it matched my own judgement on 12 to 13 of 15, and every strong candidate ranked above every weak one." |
| 0:55–1:00 | Face cam / website | "It can plug into your ATS or Google Sheets. If you'd like this for your open roles, the link is below." |

Notes: say "test CVs", never "client CVs". Keep the mouse slow. Record twice and keep the cleaner take.
