"""
build_final_report.py
=====================
Renders the final blog-post report (``reports/final_report.md``) to PDF with
Medium-like typography. Pipeline: markdown -> styled HTML -> headless Chromium
print (Playwright). Run from the repo root:

    python scripts/build_final_report.py

Requires ``markdown`` and ``playwright`` (plus ``playwright install chromium``).

Outputs:
    reports/Final_Report.pdf
"""
from __future__ import annotations

from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
MD_PATH = ROOT / "reports" / "final_report.md"
PDF_PATH = ROOT / "reports" / "Final_Report.pdf"

CSS = """
@page { size: A4; margin: 20mm 19mm; }
* { box-sizing: border-box; }
body {
  font-family: Georgia, 'Times New Roman', serif;
  color: #242424; font-size: 11.5pt; line-height: 1.65; margin: 0;
}
h1, h2, h3 {
  font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
  color: #1b3a5b; line-height: 1.25; break-after: avoid;
}
h1 { font-size: 21pt; margin: 0 0 4pt; }
h1 + p em, h1 + p { color: #6c757d; }          /* subtitle deck */
h2 { font-size: 15pt; margin: 18pt 0 6pt; border-bottom: 1.5pt solid #e9a13b;
     padding-bottom: 3pt; }
h3 { font-size: 12.5pt; margin: 12pt 0 4pt; }
p { margin: 6pt 0; text-align: justify; }
strong { color: #1b3a5b; }
hr { border: none; border-top: 0.75pt solid #d0d7de; margin: 14pt 0; }
img { display: block; margin: 10pt auto 2pt; max-width: 100%;
      max-height: 225mm; width: auto; break-inside: avoid;
      border: 0.5pt solid #d0d7de; border-radius: 3pt; }
p:has(img) em {                                 /* image caption line */
  display: block; text-align: center; font-size: 9.5pt; color: #6c757d;
  margin-top: 0; }
table { border-collapse: collapse; margin: 8pt auto; break-inside: avoid;
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        font-size: 9.5pt; }
th, td { border: 0.5pt solid #c9d7e4; padding: 3pt 8pt; }
th { background: #eef2f5; color: #1b3a5b; }
td:first-child, th:first-child { text-align: left; }
code { font-family: 'DejaVu Sans Mono', Menlo, monospace; font-size: 9.5pt;
       background: #f4f6f8; padding: 0 2pt; border-radius: 2pt; }
pre { background: #f4f6f8; border: 0.5pt solid #d0d7de; border-radius: 3pt;
      padding: 8pt 10pt; break-inside: avoid; }
pre code { background: none; }
ul, ol { margin: 6pt 0; padding-left: 18pt; }
li { margin: 2.5pt 0; }
blockquote { border-left: 2.5pt solid #e9a13b; margin: 8pt 0;
             padding: 2pt 12pt; color: #495057; }
"""


def build() -> None:
    body = markdown.markdown(
        MD_PATH.read_text(encoding="utf-8"),
        extensions=["tables", "smarty", "fenced_code"],
    )
    html = (f"<!doctype html><html><head><meta charset='utf-8'>"
            f"<style>{CSS}</style></head><body><article>{body}</article>"
            f"</body></html>")
    tmp = MD_PATH.with_suffix(".tmp.html")   # next to the md so images resolve
    tmp.write_text(html, encoding="utf-8")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(tmp.resolve().as_uri(), wait_until="networkidle")
            page.pdf(path=str(PDF_PATH), format="A4", print_background=True,
                     display_header_footer=True,
                     header_template="<span></span>",
                     footer_template=(
                         "<div style='font-size:8px;color:#6c757d;width:100%;"
                         "text-align:center;font-family:Helvetica,Arial;'>"
                         "Forecasting Financial Inclusion in Ethiopia · "
                         "Selam Analytics · page "
                         "<span class='pageNumber'></span>/"
                         "<span class='totalPages'></span></div>"),
                     margin={"top": "20mm", "bottom": "16mm",
                             "left": "0", "right": "0"})
            browser.close()
    finally:
        tmp.unlink(missing_ok=True)
    print(f"wrote {PDF_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    build()
