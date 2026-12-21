#!/usr/bin/env python3
"""Build the crawlable per-character reading-order pages from the JSON data.

Run from the repository root:  python3 tools/build_pages.py
It rewrites <id>-reading-order.html for every library, reading-orders.html and sitemap.xml.
"""
import html
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://comicorders.com"
AMAZON_TAG = "exr616-21"

LIBRARIES = [
    {
        "id": "spider-man", "line": "Peter Parker from Amazing Fantasy #15 to today.", "name": "Spider-Man", "kind": "Hero", "data": "data.json", "image": "spider-man.jpg",
        "description": "The complete Spider-Man reading order, from Amazing Fantasy #15 to today, with a free tracker to check off every issue.",
        "intro": [
            "Spider-Man first appeared in Amazing Fantasy #15 in 1962, created by Stan Lee and Steve Ditko, and got his own series, The Amazing Spider-Man, the following year. Sixty years of comics later, knowing where to start and what to read next is the hard part.",
            "This order follows Peter Parker's main Marvel continuity in sequence, folding in the spin-off series and crossovers where they fit the story. Entries marked optional can be skipped without losing the thread.",
        ],
        "start": "Start with Amazing Fantasy #15, then read The Amazing Spider-Man from #1. The Lee and Ditko issues, followed by John Romita Sr.'s run, are still the foundation everything else builds on.",
    },
    {
        "id": "ultimate-spider-man", "line": "The self-contained 2000s run by Bendis and Bagley. A good first read.", "name": "Ultimate Spider-Man", "kind": "Alternate Universe", "data": "ultimate-spider-man-2000s.json", "image": "ultimate-spider-man.jpg",
        "description": "The original 2000s Ultimate Spider-Man reading order by Bendis and Bagley, with a free tracker to check off every issue.",
        "intro": [
            "Ultimate Spider-Man launched in 2000 as a fresh retelling of Peter Parker's story for a new generation, written by Brian Michael Bendis and drawn for its first hundred-plus issues by Mark Bagley.",
            "Because it sits outside Marvel's main continuity, it is one of the easiest places for a new reader to begin: no decades of backstory, just one long, self-contained run.",
        ],
        "start": "Begin with Ultimate Spider-Man #1 and read straight through. The order below adds the crossovers and tie-ins in the places they belong.",
    },
    {
        "id": "x-men", "line": "Marvel's mutants, from 1963 through the Claremont era and every spin-off.", "name": "X-Men", "kind": "Team", "data": "x-men.json", "image": "x-men.jpeg",
        "description": "The complete X-Men reading order, from 1963 to today, with a free tracker to check off every issue as you go.",
        "intro": [
            "The X-Men debuted in 1963 from Stan Lee and Jack Kirby, but the team most readers know began with Giant-Size X-Men #1 in 1975, which introduced Storm, Colossus and Nightcrawler and kicked off Chris Claremont's legendary run on Uncanny X-Men.",
            "With dozens of spin-offs and crossovers, the X-Men are famously hard to read in order. This list puts the core titles and the essential side series into a single path.",
        ],
        "start": "Most readers start at Giant-Size X-Men #1 and the Claremont era of Uncanny X-Men. If you'd like the full history, begin with X-Men #1 (1963).",
    },
    {
        "id": "avengers", "line": "Earth's Mightiest Heroes across every volume and major event.", "name": "Avengers", "kind": "Team", "data": "avengers.json", "image": "avengers.jpg",
        "description": "The complete Avengers reading order, from 1963 to today, with a free tracker to check off every issue as you go.",
        "intro": [
            "Earth's Mightiest Heroes first assembled in The Avengers #1 in 1963, by Stan Lee and Jack Kirby, bringing together Iron Man, Thor, Hulk, Ant-Man and the Wasp, with Captain America joining soon after.",
            "Over the decades the team's roster and titles have multiplied. This order follows the main Avengers story across its volumes and major events.",
        ],
        "start": "Start with The Avengers #1 (1963) for the full story, or jump to the beginning of any later volume for a cleaner entry point.",
    },
    {
        "id": "fantastic-four", "line": "Marvel's First Family, starting with the comic that began the Marvel Age.", "name": "Fantastic Four", "kind": "Team", "data": "fantastic-four.json", "image": "fantastic-four.jpg",
        "description": "The complete Fantastic Four reading order, from 1961 to today, with a free tracker to check off every issue as you go.",
        "intro": [
            "Fantastic Four #1, by Stan Lee and Jack Kirby in 1961, is the comic that started the Marvel Age. Lee and Kirby's run that followed introduced Doctor Doom, the Silver Surfer, Galactus and much of the Marvel Universe.",
            "This order follows Marvel's First Family from that first issue through every volume since.",
        ],
        "start": "Start with Fantastic Four #1 (1961). The first hundred-odd issues by Lee and Kirby are essential reading for any Marvel fan.",
    },
    {
        "id": "daredevil", "line": "Matt Murdock, from Lee and Everett through Frank Miller and beyond.", "name": "Daredevil", "kind": "Hero", "data": "daredevil.json", "image": "daredevil.webp",
        "description": "The complete Daredevil reading order, from 1964 to today, with a free tracker to check off every issue as you go.",
        "intro": [
            "Daredevil #1 arrived in 1964, created by Stan Lee and Bill Everett. The character was redefined by Frank Miller's run in the late 1970s and early 1980s, and his story Born Again remains one of the most acclaimed in comics.",
            "This order follows Matt Murdock through every volume of his series and the key stories around them.",
        ],
        "start": "Start with Daredevil #1 (1964), or begin with Frank Miller's run if you'd like to dive straight into the stories that made the character famous.",
    },
]


def esc(s):
    return html.escape(str(s or ""), quote=True)


def amazon_search(query):
    return f"https://www.amazon.co.uk/s?k={quote_plus(query)}&tag={AMAZON_TAG}"


def series_of(item):
    title = (item.get("title") or "").strip()
    if title:
        return title
    return re.split(r"\s+#", item.get("name", ""), maxsplit=1)[0].strip()


def runs(items):
    out = []
    for i, item in enumerate(items, start=1):
        s = series_of(item)
        if out and out[-1]["series"] == s:
            out[-1]["items"].append((i, item))
        else:
            out.append({"series": s, "items": [(i, item)]})
    return out


def issue_label(item):
    return re.sub(r"\s*\(\d{4}\)\s*$", "", item.get("name", ""))


def run_range(run):
    first, last = issue_label(run["items"][0][1]), issue_label(run["items"][-1][1])
    def short(label):
        return label[len(run["series"]):].strip() if label.startswith(run["series"]) else label
    if first == last:
        return short(first)
    return f"{short(first)} – {short(last)}"


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&display=swap" rel="stylesheet">')


def head(title, description, url, extra=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#000000">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="manifest.json">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
{FONTS}
<link rel="stylesheet" href="site.css">
{extra}
</head>"""


def header(current=""):
    def link(href, label):
        cur = ' aria-current="page"' if href == current else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return ('<header class="site-header"><a class="brand" href="index.html"><img src="favicon.svg" alt="" width="32" height="32">Comic Orders</a>'
            f'<nav class="site-nav" aria-label="Main">{link("reading-orders.html", "Reading orders")}{link("profile.html", "Profile")}</nav></header>')


FOOTER = ('<footer class="site-footer"><p>Comic Orders is an independent, fan-made tracker. It is not affiliated with Marvel and doesn\'t host any comics. '
          'As an Amazon Associate I earn from qualifying purchases.</p></footer>')


def facts(lib, items):
    all_runs = runs(items)
    optional = sum(1 for x in items if x.get("statusType") == "optional")
    out = [("Entries", f"{len(items):,}"), ("Series runs", f"{len(all_runs):,}")]
    if optional:
        out.append(("Optional", f"{optional:,}"))
    return out


def build_page(lib, items):
    page = f"{lib['id']}-reading-order.html"
    url = f"{SITE}/{page}"
    tracker = f"tracker.html?library={lib['id']}"
    all_runs = runs(items)
    title = f"{lib['name']} Reading Order ({len(items):,} Issues) | Comic Orders"

    run_html = []
    for n, run in enumerate(all_runs):
        lis = []
        for idx, item in run["items"]:
            opt = '<span class="tag">Optional</span>' if item.get("statusType") == "optional" else ""
            note = f'<span class="note">{esc(item["note"])}</span>' if item.get("note") else ""
            lis.append(f'<li><span class="num">{idx:,}</span><span>{esc(item.get("name"))}{opt}{note}</span></li>')
        count = len(run["items"])
        buy = "" if count < 3 else (f'<a class="buy-link" href="{esc(amazon_search(run["series"] + " Marvel collection"))}" '
                                    f'target="_blank" rel="noopener sponsored">{esc(run["series"])} collections on Amazon UK (paid link)</a>')
        run_html.append(
            f'<details class="run"{" open" if n == 0 else ""}><summary><span><span class="run-name">{esc(run["series"])}</span>'
            f'<span class="run-range">{esc(run_range(run))}</span></span><span class="run-count">{count}</span></summary>'
            f'<ol>{"".join(lis)}</ol>{buy}</details>'
        )

    others = "".join(f'<li><a href="{o["id"]}-reading-order.html">{esc(o["name"])}</a></li>'
                     for o in LIBRARIES if o["id"] != lib["id"])
    ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Reading orders", "item": f"{SITE}/reading-orders.html"},
            {"@type": "ListItem", "position": 2, "name": f"{lib['name']} reading order", "item": url},
        ],
    }
    fact_html = "".join(f"<li><span>{esc(k)}</span><b>{esc(v)}</b></li>" for k, v in facts(lib, items))
    fact_html += f"<li><span>Starts with</span><b>{esc(issue_label(items[0]))}</b></li>"
    intro = "".join(f"<p>{esc(p)}</p>" for p in lib["intro"])
    extra = f'<meta property="og:image" content="{SITE}/icon-512.png"><script type="application/ld+json">{json.dumps(ld)}</script>'

    return f"""{head(title, lib['description'], url, extra)}
<body>
<div class="wrap">
{header()}
<main>
<section class="page-intro">
<div>
<p class="muted"><a href="reading-orders.html">Reading orders</a> / {esc(lib['kind'])}</p>
<h1>{esc(lib['name'])} reading order</h1>
<p class="lead">{esc(lib['description'])}</p>
<div class="button-row"><a class="cta" href="{tracker}">Track your progress</a><a class="cta secondary" href="#order">See the full order</a></div>
</div>
<ul class="fact-list">{fact_html}</ul>
</section>
<section class="section">
<h2>Where to start</h2>
<p class="lead">{esc(lib['start'])}</p>
<div class="prose">{intro}</div>
</section>
<section class="section" id="order">
<div class="section-head"><h2>The full order</h2><span class="small">Grouped into runs of the same series</span></div>
{''.join(run_html)}
<div class="button-row" style="margin-top:20px"><a class="cta" href="{tracker}">Track {esc(lib['name'])} issue by issue</a></div>
<p class="disclosure">Tick issues off as you read, rate them and jump back to your next unread issue. Your progress is saved in this browser.</p>
</section>
<section class="section">
<h2>More reading orders</h2>
<ul class="other-orders">{others}</ul>
</section>
</main>
{FOOTER}
</div>
</body>
</html>
"""


def build_index(libs_items):
    rows = []
    for lib, items in libs_items:
        rows.append(
            f'<li><a href="{lib["id"]}-reading-order.html"><span class="order-name">{esc(lib["name"])}</span>'
            f'<span class="order-facts">{len(items):,} entries</span><span class="order-line">{esc(lib["line"])}</span></a></li>')
    desc = ("Free Marvel reading orders for Spider-Man, X-Men, Avengers, Fantastic Four, Daredevil and Ultimate Spider-Man, "
            "with a tracker to check off every issue.")
    return f"""{head("Marvel Reading Orders and Tracker | Comic Orders", desc, SITE + "/reading-orders.html")}
<body>
<div class="wrap">
{header("reading-orders.html")}
<main>
<h1>Reading orders</h1>
<p class="lead">Every issue in order, from the first appearance to the latest run. Pick one to see where to start, then track it issue by issue.</p>
<section class="section">
<ul class="order-index">{''.join(rows)}</ul>
</section>
</main>
{FOOTER}
</div>
</body>
</html>
"""


def main():
    built = []
    for lib in LIBRARIES:
        items = json.loads((ROOT / lib["data"]).read_text(encoding="utf-8"))
        if isinstance(items, dict):
            items = items.get("issues", [])
        (ROOT / f"{lib['id']}-reading-order.html").write_text(build_page(lib, items), encoding="utf-8")
        built.append((lib, items))
        print(f"{lib['id']}: {len(items)} entries")
    (ROOT / "reading-orders.html").write_text(build_index(built), encoding="utf-8")

    today = date.today().isoformat()
    pages = ["", "reading-orders.html"] + [f"{l['id']}-reading-order.html" for l in LIBRARIES]
    urls = "\n".join(f"  <url><loc>{SITE}/{p}</loc><lastmod>{today}</lastmod></url>" for p in pages)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8")


if __name__ == "__main__":
    main()
