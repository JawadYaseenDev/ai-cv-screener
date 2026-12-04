# All test runs (real, 4 Dec 2026, Groq free tier, model openai/gpt-oss-120b, temperature 0)

| Run | Prompt | Agreement with hand-set tiers | Shortlist always above reject | Median s/CV | Note |
|-|-|-|-|-|-|
| 1 | v1 | 8/12 | yes | ~3 s (first 6), then rate-limited | Stopped at CV 13 by the 8,000 tokens/min free-tier limit. All 4 misses: "code review" wrongly listed as missing. |
| 2 | v2 | **13/15** | yes | 9.8 s | After the prompt fix + rate-limit handling. Misses: Sofia Rossi (59 vs maybe), Ahmed Raza (55 vs maybe). |
| 3 | v2 | **12/15** | yes | 7.4 s | Same setup, run again. Misses: Sofia Rossi (59), Ahmed Raza (55), Grace Liu (75 vs maybe). |

Takeaways
- Every disagreement in runs 2–3 is at the "maybe" border (scores 55–75). No strong candidate was ever rejected and no weak one shortlisted.
- Same input can move a borderline CV by a few points between runs even at temperature 0, so borderline candidates should get a human look (the dashboard shows the reasons).
- Times include the free tier's rate-limit waits; a paid key would be faster.
- Not yet tested: the Google Sheet write and acknowledgement email (code is done, waiting on the Apps Script deployment).
