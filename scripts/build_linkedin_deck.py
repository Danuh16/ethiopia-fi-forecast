"""
build_linkedin_deck.py
======================
Builds the weekly LinkedIn-profile slide deck as a PDF for Tenx submission:
a title slide, one slide per profile-section screenshot, and a final slide
with the URL of this week's LinkedIn post.

Inputs (in ``reports/linkedin/``):
    01_top.png … 07_recommendations.png   section screenshots (missing ones
                                          are skipped with a warning)
    post_url.txt                          the LinkedIn post URL (one line)

Run from the repo root:

    python scripts/build_linkedin_deck.py

Outputs:
    reports/LinkedIn_Deck.pdf
"""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "reports" / "linkedin"
PDF_PATH = ROOT / "reports" / "LinkedIn_Deck.pdf"
URL_FILE = IMG_DIR / "post_url.txt"

NAME = "Danait Hishe"
DECK_TITLE = "LinkedIn Profile Review"
SUBTITLE = "10 Academy · Tenx weekly submission · July 2026"

# (filename, slide title) — order defines slide order; two-part sections OK.
SECTIONS = [
    ("01_top.png", "Profile — Top Matter"),
    ("02_about.png", "About"),
    ("03_experience.png", "Experience"),
    ("04_education.png", "Education"),
    ("05_featured.png", "Featured"),
    ("06_skills_1.png", "Skills (1 of 2)"),
    ("06_skills_2.png", "Skills (2 of 2)"),
    ("07_recommendations.png", "Recommendations"),
]

NAVY, AMBER, GREY = "#1b3a5b", "#e9a13b", "#6c757d"

CSS = f"""
@page {{ size: 338.7mm 190.5mm; margin: 0; }}       /* 16:9 (1280x720 pt) */
* {{ margin: 0; box-sizing: border-box; }}
body {{ font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; }}
.slide {{ width: 338.7mm; height: 190.5mm; page-break-after: always;
          display: flex; flex-direction: column; overflow: hidden; }}
.head {{ display: flex; align-items: baseline; justify-content: space-between;
         padding: 9mm 14mm 4mm; }}
.head h2 {{ color: {NAVY}; font-size: 20pt; }}
.head span {{ color: {GREY}; font-size: 10pt; }}
.rule {{ height: 1.2mm; background: {AMBER}; margin: 0 14mm; }}
.body {{ flex: 1; display: flex; align-items: center; justify-content: center;
         padding: 5mm 14mm 8mm; min-height: 0; }}
.body img {{ max-width: 100%; max-height: 100%; object-fit: contain;
             border: 0.4mm solid #d0d7de; border-radius: 1.5mm;
             box-shadow: 0 1mm 3mm rgba(27,58,91,.18); }}
.title, .final {{ justify-content: center; align-items: center;
                  background: linear-gradient(135deg, #eef2f5 55%, #d3dde6); }}
.title h1 {{ color: {NAVY}; font-size: 40pt; margin-bottom: 6mm; }}
.title p, .final p {{ color: {GREY}; font-size: 15pt; }}
.title .bar, .final .bar {{ width: 60mm; height: 1.6mm; background: {AMBER};
                            margin: 8mm auto; }}
.center {{ text-align: center; }}
.final h2 {{ color: {NAVY}; font-size: 28pt; margin-bottom: 4mm; }}
.final a {{ color: #1b6ca8; font-size: 16pt; word-break: break-all; }}
"""


def build() -> None:
    post_url = (URL_FILE.read_text(encoding="utf-8").strip()
                if URL_FILE.exists() else "")
    slides = [
        f"<div class='slide title'><div class='center'>"
        f"<h1>{DECK_TITLE}</h1><div class='bar'></div>"
        f"<p><b>{NAME}</b></p><p>{SUBTITLE}</p></div></div>"
    ]
    for i, (fname, title) in enumerate(SECTIONS, start=2):
        if not (IMG_DIR / fname).exists():
            print(f"WARNING: {fname} missing — '{title}' slide skipped")
            continue
        slides.append(
            f"<div class='slide'><div class='head'><h2>{title}</h2>"
            f"<span>{NAME} · LinkedIn</span></div><div class='rule'></div>"
            f"<div class='body'><img src='linkedin/{fname}'></div></div>")
    if not post_url:
        print("WARNING: reports/linkedin/post_url.txt missing — URL slide "
              "will show a placeholder")
    url_html = (f"<a href='{post_url}'>{post_url}</a>" if post_url
                else f"<p style='color:{GREY}'>(post URL to be added — put it "
                     f"in reports/linkedin/post_url.txt and rebuild)</p>")
    slides.append(
        f"<div class='slide final'><div class='center'>"
        f"<h2>This Week's LinkedIn Post</h2><div class='bar'></div>"
        f"{url_html}</div></div>")

    html = (f"<!doctype html><html><head><meta charset='utf-8'>"
            f"<style>{CSS}</style></head><body>{''.join(slides)}</body></html>")
    tmp = ROOT / "reports" / "linkedin_deck.tmp.html"
    tmp.write_text(html, encoding="utf-8")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(tmp.resolve().as_uri(), wait_until="networkidle")
            page.pdf(path=str(PDF_PATH), prefer_css_page_size=True,
                     print_background=True)
            browser.close()
    finally:
        tmp.unlink(missing_ok=True)
    print(f"wrote {PDF_PATH.relative_to(ROOT)} "
          f"({len(slides)} slides)")


if __name__ == "__main__":
    build()
