# Run 1 (before prompt fix), 4 Dec 2026, model openai/gpt-oss-120b on Groq free tier

12 of 15 CVs scored before the free tier's 8,000 tokens/minute limit stopped the run.
Agreement with hand-set tiers: 8/12.
All 4 disagreements had the same cause: the model listed "code review" as a missing must-have
because the CV did not contain those exact words, and the code-level rule
"missing must-have caps the score at 59" turned them into rejects
(Priya Raman, Daniel Mensah, Sofia Rossi, Grace Liu).

Fixes: (1) prompt now defines "missing" as "no evidence at all, direct or indirect";
(2) rate-limit handling waits for the API's retry-after and retries up to 6 times.
