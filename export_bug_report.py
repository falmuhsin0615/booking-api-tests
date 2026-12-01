"""Render BUGS.md as a styled PDF bug report for clients.

Needs `markdown` and `playwright` (run with the accessibility-audit environment, or pip install them).
Usage:  python export_bug_report.py
"""
from __future__ import annotations

from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
CSS = """
body{font-family:system-ui,'Segoe UI',sans-serif;color:#1f2328;max-width:820px;margin:0 auto;line-height:1.5;font-size:13px}
h1{border-bottom:3px solid #0b5cad;padding-bottom:.4rem} h2{margin-top:1.6rem;color:#0b5cad;break-after:avoid}
table{border-collapse:collapse;width:100%;margin:.6rem 0} th,td{border:1px solid #d1d9e0;padding:.35rem .5rem;text-align:left}
th{background:#f6f8fa} code{background:#f6f8fa;padding:.05rem .25rem;border-radius:3px;font-size:12px}
pre{background:#f6f8fa;padding:.6rem;border-radius:6px;white-space:pre-wrap;break-inside:avoid}
hr{border:0;border-top:1px solid #d1d9e0;margin:1.4rem 0}
"""


def main() -> None:
    body = markdown.markdown((HERE / "BUGS.md").read_text(encoding="utf-8"), extensions=["tables", "fenced_code"])
    html = f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Defect report</title><style>{CSS}</style></head><body>{body}</body></html>"
    out = HERE / "reports" / "defect-report.pdf"
    out.parent.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html, wait_until="load")
        page.pdf(path=str(out), format="A4", print_background=True,
                 margin={"top": "14mm", "bottom": "14mm", "left": "14mm", "right": "14mm"})
        browser.close()
    print(f"PDF written to {out}")


if __name__ == "__main__":
    main()
