#!/usr/bin/env python3
"""Build the crawlable per-character reading-order pages from the JSON data.

Run from the repository root:  python3 tools/build_pages.py
It rewrites <id>-reading-order.html for every library and refreshes sitemap.xml.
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
        "id": "spider-man", "name": "Spider-Man", "kind": "Hero", "data": "data.json", "image": "spider-man.jpg",
        "description": "The complete Spider-Man reading order, from Amazing Fantasy #15 to today, with a free tracker to check off every issue.",
        "intro": [
            "Spider-Man first appeared in Amazing Fantasy #15 in 1962, created by Stan Lee and Steve Ditko, and got his own series, The Amazing Spider-Man, the following year. Sixty years of comics later, knowing where to start and what to read next is the hard part.",
            "This order follows Peter Parker's main Marvel continuity in sequence, folding in the spin-off series and crossovers where they fit the story. Entries marked optional can be skipped without losing the thread.",
        ],
        "start": "Start with Amazing Fantasy #15, then read The Amazing Spider-Man from #1. The Lee and Ditko issues, followed by John Romita Sr.'s run, are still the foundation everything else builds on.",
    },
    {
        "id": "ultimate-spider-man", "name": "Ultimate Spider-Man", "kind": "Alternate Universe", "data": "ultimate-spider-man-2000s.json", "image": "ultimate-spider-man.jpg",
        "description": "The original 2000s Ultimate Spider-Man reading order by Bendis and Bagley, with a free tracker to check off every issue.",
        "intro": [
            "Ultimate Spider-Man launched in 2000 as a fresh retelling of Peter Parker's story for a new generation, written by Brian Michael Bendis and drawn for its first hundred-plus issues by Mark Bagley.",
            "Because it sits outside Marvel's main continuity, it is one of the easiest places for a new reader to begin: no decades of backstory, just one long, self-contained run.",
        ],
        "start": "Begin with Ultimate Spider-Man #1 and read straight through. The order below adds the crossovers and tie-ins in the places they belong.",
    },
    {
        "id": "x-men", "name": "X-Men", "kind": "Team", "data": "x-men.json", "image": "x-men.jpeg",
        "description": "The complete X-Men reading order, from 1963 to today, with a free tracker to check off every issue as you go.",
        "intro": [
            "The X-Men debuted in 1963 from Stan Lee and Jack Kirby, but the team most readers know began with Giant-Size X-Men #1 in 1975, which introduced Storm, Colossus and Nightcrawler and kicked off Chris Claremont's legendary run on Uncanny X-Men.",
            "With dozens of spin-offs and crossovers, the X-Men are famously hard to read in order. This list puts the core titles and the essential side series into a single path.",
        ],
        "start": "Most readers start at Giant-Size X-Men #1 and the Claremont era of Uncanny X-Men. If you'd like the full history, begin with X-Men #1 (1963).",
    },
    {
        "id": "avengers", "name": "Avengers", "kind": "Team", "data": "avengers.json", "image": "avengers.jpg",
        "description": "The complete Avengers reading order, from 1963 to today, with a free tracker to check off every issue as you go.",
        "intro": [
            "Earth's Mightiest Heroes first assembled in The Avengers #1 in 1963, by Stan Lee and Jack Kirby, bringing together Iron Man, Thor, Hulk, Ant-Man and the Wasp, with Captain America joining soon after.",
            "Over the decades the team's roster and titles have multiplied. This order follows the main Avengers story across its volumes and major events.",
        ],
        "start": "Start with The Avengers #1 (1963) for the full story, or jump to the beginning of any later volume for a cleaner entry point.",
    },
    {
        "id": "fantastic-four", "name": "Fantastic Four", "kind": "Team", "data": "fantastic-four.json", "image": "fantastic-four.jpg",
        "description": "The complete Fantastic Four reading order, from 1961 to today, with a free tracker to check off every issue as you go.",
        "intro": [
            "Fantastic Four #1, by Stan Lee and Jack Kirby in 1961, is the comic that started the Marvel Age. Lee and Kirby's run that followed introduced Doctor Doom, the Silver Surfer, Galactus and much of the Marvel Universe.",
            "This order follows Marvel's First Family from that first issue through every volume since.",
        ],
        "start": "Start with Fantastic Four #1 (1961). The first hundred-odd issues by Lee and Kirby are essential reading for any Marvel fan.",
    },
    {
        "id": "daredevil", "name": "Daredevil", "kind": "Hero", "data": "daredevil.json", "image": "daredevil.webp",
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


CSS = """
:root{--bg:#080d19;--p:#111a2d;--p2:#17223a;--line:#293754;--text:#f7f8fc;--muted:#9aa8c2;--red:#e21b2d;--gold:#ffb000}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:var(--text);font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}
body{position:relative;overflow-x:hidden}body::before{content:"";position:fixed;inset:-20px;z-index:-2;background:url("background.jpg") center top/cover no-repeat;filter:brightness(.3)}
body::after{content:"";position:fixed;inset:0;z-index:-1;background:linear-gradient(rgba(5,9,18,.7),rgba(5,9,18,.9))}
a{color:#ff8a94}
.wrap{width:min(1000px,calc(100% - 32px));margin:auto;padding:20px 0 70px}
.top-nav{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:22px}.top-nav a{text-decoration:none;color:var(--text);background:var(--p);border:1px solid var(--line);border-radius:11px;padding:9px 13px;font-weight:800}
.eyebrow{color:#ff6875;font-weight:900;letter-spacing:.11em;text-transform:uppercase;font-size:12px}
h1,h2{font-family:Impact,"Arial Black",system-ui,sans-serif;text-transform:uppercase;letter-spacing:.015em;line-height:.95}
h1{font-size:clamp(38px,8vw,64px);margin:6px 0 14px}h2{font-size:clamp(24px,5vw,34px);margin:0 0 12px}
.hero{display:grid;grid-template-columns:1.4fr 1fr;gap:22px;align-items:center}
.hero img{width:100%;border-radius:18px;border:1px solid var(--line);display:block;aspect-ratio:4/3;object-fit:cover}
.lead{color:#d6dceb;font-size:17px}.muted{color:var(--muted)}
.stats{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}.stat{background:var(--p2);border:1px solid var(--line);border-radius:99px;padding:6px 12px;font-size:13px;font-weight:700}
.cta{display:inline-block;background:var(--red);color:#fff;text-decoration:none;font-weight:900;padding:13px 18px;border-radius:12px;margin:6px 8px 0 0}
.cta.alt{background:var(--p2);border:1px solid var(--line)}
.card{background:#111a2df2;border:1px solid var(--line);border-radius:18px;padding:18px;margin-top:18px}
.run{border-top:1px solid var(--line);padding:4px 0}.run:first-of-type{border-top:0}
.run summary{cursor:pointer;padding:11px 0;display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;list-style:none}.run summary::-webkit-details-marker{display:none}
.run summary::before{content:"▸";color:var(--red);font-weight:900}.run[open] summary::before{content:"▾"}
.run-name{font-weight:900}.run-range{color:var(--muted);font-size:13px}.run-count{margin-left:auto;font-size:12px;color:var(--muted)}
.run ol{margin:0 0 12px;padding-left:46px}.run li{padding:3px 0}.run li .note{display:block;color:var(--muted);font-size:13px}
.opt{font-size:11px;font-weight:800;color:#c9d2e6;background:var(--p2);border-radius:6px;padding:1px 6px;margin-left:6px}
.amz{display:inline-block;background:var(--gold);color:#111;text-decoration:none;font-weight:800;font-size:13px;padding:7px 11px;border-radius:9px;margin:0 0 12px 46px}
.others{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:10px}.others a{display:block;text-decoration:none;color:var(--text);background:var(--p2);border:1px solid var(--line);border-radius:12px;padding:12px;font-weight:800}
.small{font-size:12px;color:var(--muted)}
@media(max-width:720px){.hero{grid-template-columns:1fr}.hero img{max-height:240px}.run ol{padding-left:34px}.amz{margin-left:34px}}
"""


def build_page(lib, items):
    page = f"{lib['id']}-reading-order.html"
    url = f"{SITE}/{page}"
    tracker = f"tracker.html?library={lib['id']}"
    all_runs = runs(items)
    optional = sum(1 for x in items if x.get("statusType") == "optional")
    title = f"{lib['name']} Reading Order ({len(items):,} Issues) | Comic Orders"

    run_html = []
    for n, run in enumerate(all_runs):
        lis = []
        for idx, item in run["items"]:
            opt = '<span class="opt">Optional</span>' if item.get("statusType") == "optional" else ""
            note = f'<span class="note">{esc(item["note"])}</span>' if item.get("note") else ""
            lis.append(f"<li value=\"{idx}\">{esc(item.get('name'))}{opt}{note}</li>")
        count = len(run["items"])
        amz = "" if count < 3 else (f'<a class="amz" href="{esc(amazon_search(run["series"] + " Marvel collection"))}" '
               f'target="_blank" rel="noopener sponsored">Find {esc(run["series"])} collections on Amazon UK (paid link)</a>')
        run_html.append(
            f'<details class="run"{" open" if n == 0 else ""}><summary><span class="run-name">{esc(run["series"])}</span>'
            f'<span class="run-range">{esc(run_range(run))}</span><span class="run-count">{count} {"entry" if count == 1 else "entries"}</span></summary>'
            f'<ol>{"".join(lis)}</ol>{amz}</details>'
        )

    others = "".join(
        f'<a href="{o["id"]}-reading-order.html">{esc(o["name"])} reading order →</a>'
        for o in LIBRARIES if o["id"] != lib["id"]
    )
    intro = "".join(f"<p>{esc(p)}</p>" for p in lib["intro"])
    ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Reading Orders", "item": f"{SITE}/reading-orders.html"},
            {"@type": "ListItem", "position": 2, "name": f"{lib['name']} Reading Order", "item": url},
        ],
    }
    stats = [f"{len(items):,} entries", f"{len(all_runs)} series runs"]
    if optional:
        stats.append(f"{optional} optional")
    stats.append(f"Starts with {issue_label(items[0])}")

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#e21b2d">
<title>{esc(title)}</title>
<meta name="description" content="{esc(lib['description'])}">
<link rel="canonical" href="{url}">
<link rel="manifest" href="manifest.json">
<link rel="icon" href="icon-192.png">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(lib['name'])} Reading Order | Comic Orders">
<meta property="og:description" content="{esc(lib['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/{lib['image']}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<style>{CSS}</style>
</head>
<body>
<main class="wrap">
<nav class="top-nav"><a href="index.html">Home</a><a href="reading-orders.html">📚 Reading Orders</a><a href="profile.html">👤 Profile</a></nav>
<section class="hero">
<div>
<div class="eyebrow">{esc(lib['kind'])} · Marvel reading order</div>
<h1>{esc(lib['name'])} Reading Order</h1>
<p class="lead">{esc(lib['description'])}</p>
<div class="stats">{''.join(f'<span class="stat">{esc(s)}</span>' for s in stats)}</div>
<a class="cta" href="{tracker}">Track this reading order →</a>
</div>
<img src="{lib['image']}" alt="{esc(lib['name'])}" width="800" height="600">
</section>
<section class="card">
<h2>About this reading order</h2>
{intro}
<h2 style="margin-top:20px">Where to start</h2>
<p>{esc(lib['start'])}</p>
<p class="muted">Comic Orders is a free tracker: tick off issues as you read, rate them, set a goal and jump straight back to your next unread issue. Your progress is saved in your browser.</p>
<a class="cta" href="{tracker}">Start tracking {esc(lib['name'])} →</a>
</section>
<section class="card">
<h2>The full {esc(lib['name'])} reading order</h2>
<p class="muted">Every entry in order, grouped into runs of the same series. Tap a run to expand it.</p>
{''.join(run_html)}
<p class="small">As an Amazon Associate I earn from qualifying purchases. Comic Orders doesn't host any comics.</p>
</section>
<section class="card">
<h2>More reading orders</h2>
<div class="others">{others}</div>
</section>
</main>
</body>
</html>
"""


def main():
    for lib in LIBRARIES:
        items = json.loads((ROOT / lib["data"]).read_text(encoding="utf-8"))
        if isinstance(items, dict):
            items = items.get("issues", [])
        (ROOT / f"{lib['id']}-reading-order.html").write_text(build_page(lib, items), encoding="utf-8")
        print(f"{lib['id']}: {len(items)} entries")

    today = date.today().isoformat()
    pages = ["", "reading-orders.html"] + [f"{l['id']}-reading-order.html" for l in LIBRARIES]
    urls = "\n".join(f"  <url><loc>{SITE}/{p}</loc><lastmod>{today}</lastmod></url>" for p in pages)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8")


if __name__ == "__main__":
    main()
