"""Capture README/case-study screenshots from the running app (python -m uvicorn app.main:app --port 8001)."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"
BASE = "http://localhost:8001"
step = sys.argv[1] if len(sys.argv) > 1 else "all"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=2)
        if step in ("all", "form"):
            pg.goto(BASE + "/")
            pg.select_option("#job_id", "recruitment-coordinator")
            pg.fill("#name", "Chloe Bennett")
            pg.fill("#email", "chloe_bennett@example.com")
            pg.set_input_files("#cv", str(ROOT / "sample_data" / "cvs" / "chloe_bennett.pdf"))
            pg.screenshot(path=OUT / "1-apply-form.png")
            pg.click("button[type=submit]")
            pg.wait_for_url("**/apply", timeout=90000)
            pg.screenshot(path=OUT / "2-thanks.png")
        if step in ("all", "dash"):
            pg.goto(BASE + "/dashboard?job=python-backend-engineer")
            pg.screenshot(path=OUT / "3-dashboard-backend.png", full_page=True)
            pg.goto(BASE + "/dashboard?job=recruitment-coordinator")
            pg.screenshot(path=OUT / "4-dashboard-recruiter.png", full_page=True)
            m = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            m.goto(BASE + "/dashboard?job=python-backend-engineer")
            m.screenshot(path=OUT / "5-dashboard-mobile.png")
        b.close()
    print("saved to", OUT)


if __name__ == "__main__":
    main()
