#!/usr/bin/env python3
"""Draw the link-preview images (og/*.png, 1200x630) for every public page.

Needs Playwright with Chromium:  pip install playwright && playwright install chromium
Run from the repository root:    python3 tools/build_og.py
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_pages as bp  # noqa: E402

LOGO = (ROOT / "favicon.svg").read_text()


def pages():
    yield "index", "Read comics in order.", "Free Marvel and DC reading orders and a tracker"
    yield "reading-orders", "Marvel and DC reading orders", "Spider-Man, X-Men, Avengers, Daredevil, Batman and more"
    for lib in bp.LIBRARIES:
        items = json.loads((ROOT / lib["data"]).read_text(encoding="utf-8"))
        yield f"{lib['id']}-reading-order", f"{lib['name']} reading order", f"{len(items):,} issues, with a free tracker"
    for key, guide in bp.GUIDES.items():
        yield f"where-to-start-{key}", guide["title"], f"The {len(guide['picks'])} best places to start"
    for ev in bp.EVENTS:
        total = sum(len(s["issues"]) for s in ev["sections"])
        yield f"{ev['id']}-reading-order", f"{ev['name']} reading order", f"{total} issues, {ev['year']}"


def card(title, sub, font_css):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{font_css}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:#fff;color:#000;font-family:OG,sans-serif;padding:64px 72px;display:flex;flex-direction:column}}
.top{{display:flex;align-items:center;gap:18px;padding-bottom:26px;border-bottom:8px solid #000}}
.top svg{{width:64px;height:64px}}
.brand{{font-size:52px;font-family:Head;letter-spacing:.03em}}
h1{{font-size:116px;line-height:.98;font-family:Head;font-weight:400;letter-spacing:.03em;margin-top:auto;max-width:1000px}}
p{{font-size:36px;color:#55554F;margin-top:22px}}
.foot{{display:flex;justify-content:space-between;align-items:center;margin-top:34px}}
.url{{font-size:30px;font-weight:700}}
.bar{{width:260px;height:28px;border:5px solid #000;background:linear-gradient(90deg,#FFD60A 0 62%,#fff 62%)}}
</style></head><body>
<div class="top">{LOGO}<span class="brand">Comic Orders</span></div>
<h1 style="font-size:{104 if len(title) <= 30 else 84}px">{html.escape(title)}</h1><p>{html.escape(sub)}</p>
<div class="foot"><span class="url">comicorders.com</span><span class="bar"></span></div>
</body></html>"""


def main():
    from playwright.sync_api import sync_playwright
    import base64
    font_css = "".join(
        f"@font-face{{font-family:{family};src:url(data:font/woff;base64,{base64.b64encode((ROOT / 'fonts' / file).read_bytes()).decode()});font-weight:{weight}}}"
        for family, file, weight in (("Head", "Bangers.woff", "400 900"), ("OG", "ComicNeue-Regular.woff", "400 500"), ("OG", "ComicNeue-Bold.woff", "600 900")))
    (ROOT / "og").mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        for slug, title, sub in pages():
            pg.set_content(card(title, sub, font_css))
            pg.wait_for_timeout(150)
            pg.screenshot(path=str(ROOT / "og" / f"{slug}.png"))
            print("og/" + slug + ".png")
        b.close()


if __name__ == "__main__":
    main()
