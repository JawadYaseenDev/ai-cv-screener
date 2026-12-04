# Batch test results (real run)

- Date (UTC): 2026-12-04 20:51
- Model: `openai/gpt-oss-120b` via OpenAI-compatible API
- CVs: 15 synthetic CVs (PDF, DOCX, TXT) across 2 sample jobs
- Agreement with my hand-set tiers (shortlist / maybe / reject): **12/15**
- Every hand-labelled "shortlist" CV ranked above every "reject" CV: **yes**
- Time per CV, end to end: median **7.4 s**, max 14.0 s (LLM call median 7.4 s)
- Whole batch wall time: 119.1 s
- Tokens per CV: median 1632
- Google Sheet rows written: 0/15 (sync off)
- Acknowledgement emails sent: 0/15

Disagreements:
- Sofia Rossi: expected maybe, model said reject (59)
- Grace Liu: expected maybe, model said shortlist (75)
- Ahmed Raza: expected maybe, model said reject (55)