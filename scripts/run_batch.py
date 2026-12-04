"""Screen every synthetic CV through the full pipeline and report real numbers.

Usage: python scripts/run_batch.py [--no-email] [--reset]
Writes results/batch_results.csv and results/summary.md
"""
import argparse
import csv
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from app import integrations, store  # noqa: E402
from app.pipeline import process_cv  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-email", action="store_true", help="skip acknowledgement emails")
    ap.add_argument("--reset", action="store_true", help="clear the local DB first")
    args = ap.parse_args()
    if args.reset:
        store.clear()

    labels = list(csv.DictReader(open(ROOT / "sample_data" / "labels.csv", encoding="utf-8")))
    rows, t_all = [], time.perf_counter()
    for lab in labels:
        path = ROOT / "sample_data" / "cvs" / lab["file"]
        rec = process_cv(path.name, path.read_bytes(), lab["job_id"], source="batch test",
                         send_email=not args.no_email)
        ok = rec["recommendation"] == lab["expected"]
        rows.append({
            "file": lab["file"], "job": lab["job_id"], "candidate": rec["candidate_name"],
            "expected": lab["expected"], "model": rec["recommendation"], "score": rec["overall_score"],
            "match": ok, "llm_s": rec["timings"].get("llm_s"), "total_s": rec["timings"]["total_s"],
            "tokens": rec["usage"].get("total_tokens"), "sheet_ok": (rec["sheet"] or {}).get("ok"),
            "email_ok": (rec["email_sent"] or {}).get("ok"),
        })
        print(f"{'OK ' if ok else 'DIFF'} {rec['overall_score']:>3} {rec['recommendation']:<9} "
              f"(expected {lab['expected']:<9}) {rec['candidate_name']:<16} {rec['timings']['total_s']}s")
    wall = round(time.perf_counter() - t_all, 1)

    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    with open(out / "batch_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    n = len(rows)
    agree = sum(r["match"] for r in rows)
    totals = [r["total_s"] for r in rows]
    llm = [r["llm_s"] for r in rows if r["llm_s"]]
    toks = [r["tokens"] for r in rows if r["tokens"]]
    rec0 = store.ranked()[0] if store.ranked() else {}
    model = rec0.get("usage", {}).get("model", "?")
    # Is every hand-labelled shortlist candidate ranked above every hand-labelled reject?
    order_ok = []
    for job in sorted({r["job"] for r in rows}):
        js = [r for r in rows if r["job"] == job]
        s = [r["score"] for r in js if r["expected"] == "shortlist"]
        rj = [r["score"] for r in js if r["expected"] == "reject"]
        order_ok.append(min(s) > max(rj) if s and rj else True)
    summary = f"""# Batch test results (real run)

- Date (UTC): {time.strftime('%Y-%m-%d %H:%M', time.gmtime())}
- Model: `{model}` via OpenAI-compatible API
- CVs: {n} synthetic CVs (PDF, DOCX, TXT) across 2 sample jobs
- Agreement with my hand-set tiers (shortlist / maybe / reject): **{agree}/{n}**
- Every hand-labelled "shortlist" CV ranked above every "reject" CV: **{'yes' if all(order_ok) else 'no'}**
- Time per CV, end to end: median **{statistics.median(totals):.1f} s**, max {max(totals):.1f} s (LLM call median {statistics.median(llm):.1f} s)
- Whole batch wall time: {wall} s
- Tokens per CV: median {int(statistics.median(toks)) if toks else '?'}
- Google Sheet rows written: {sum(1 for r in rows if r['sheet_ok'])}/{n} (sync {'on' if integrations.enabled() else 'off'})
- Acknowledgement emails sent: {sum(1 for r in rows if r['email_ok'])}/{n}

Disagreements:
""" + ("\n".join(f"- {r['candidate']}: expected {r['expected']}, model said {r['model']} ({r['score']})"
               for r in rows if not r["match"]) or "- none")
    (out / "summary.md").write_text(summary, encoding="utf-8")
    print("\n" + summary)


if __name__ == "__main__":
    main()
