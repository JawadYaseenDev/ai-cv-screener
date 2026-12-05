# Batch test results (real run)

- Date (UTC): 2026-12-05 08:53
- Model: `openai/gpt-oss-120b` via OpenAI-compatible API
- CVs: 15 synthetic CVs (PDF, DOCX, TXT) across 2 sample jobs
- Agreement with my hand-set tiers (shortlist / maybe / reject): **12/15**
- Every hand-labelled "shortlist" CV ranked above every "reject" CV: **yes**
- Time per CV, end to end: median **8.6 s**, max 10.5 s (LLM call median 2.4 s)
- Whole batch wall time: 131.9 s
- Tokens per CV: median 1603
- Google Sheet rows written: 15/15 (sync on)
- Acknowledgement emails sent: 15/15

Disagreements:
- Daniel Mensah: expected maybe, model said shortlist (78)
- Sofia Rossi: expected maybe, model said reject (55)
- Ahmed Raza: expected maybe, model said reject (55)