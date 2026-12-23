import json
import re
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from krakoa import add_krakoa

ROOT = Path(__file__).resolve().parents[1]

SOURCES = {
    "x-men": "https://comicbookreadingorders.com/marvel/characters/x-men-reading-order/",
    "avengers": "https://comicbookreadingorders.com/marvel/characters/avengers-reading-order/",
    "fantastic-four": "https://comicbookreadingorders.com/marvel/characters/fantastic-four-reading-order/",
    "daredevil": "https://comicbookreadingorders.com/marvel/characters/daredevil-reading-order/",
}

# Matches the issue/one-shot/graphic-novel style lines used by the source.
ISSUE_RE = re.compile(
    r"^(?P<title>.+?)\s+#(?P<number>\d+)"
    r"(?:\s+\((?P<year>19\d{2}|20\d{2})\))?"
    r"(?:\s+-\s+(?P<note>.*))?$"
)

def clean(s):
    return re.sub(r"\s+", " ", s or "").strip()

def parse_page(slug, url):
    response = requests.get(
        url,
        timeout=45,
        headers={"User-Agent": "MarvelReadingTracker/1.0 (+GitHub Actions)"}
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # The reading-order content is represented as text in the page. Using the
    # rendered text rather than brittle CSS classes makes the importer resilient
    # to minor theme changes.
    lines = [clean(x) for x in soup.get_text("\n").splitlines()]
    lines = [x for x in lines if x]

    records = []

    for line in lines:
        match = ISSUE_RE.match(line)
        if not match:
            continue

        title = clean(match.group("title"))
        number = int(match.group("number"))
        year = match.group("year")
        note = clean(match.group("note"))

        # Avoid navigation/header false positives.
        if title.lower() in {
            "ongoing series", "limited series", "one-shots",
            "single issues", "comments"
        }:
            continue

        decade = f"{int(year)//10*10}s" if year else ""

        records.append({
            "id": f"{slug}-{len(records)+1:05d}",
            "name": line,
            "title": title,
            "issueNumber": number,
            "year": int(year) if year else None,
            "decade": decade,
            "writer": "",
            "artist": "",
            "storyline": "",
            "note": note,
            "statusType": "optional" if "optional" in note.lower() else "essential",
            "universe": "alternate" if "alternate universe" in note.lower() else "main",
            "readLinks": [],
            "wikiUrl": ""
        })

    if not records:
        raise RuntimeError(f"No issues parsed from {url}")

    return tidy(slug, records)


def same_issue(r):
    return (r["title"].lower(), r["issueNumber"])


def tidy(slug, records):
    """Drop the page's "alternate starting points" and repeats.

    The source lists starting points above the order itself. They used to be read as the first
    entries, which put them in the wrong place and dropped them from the right one.
    """
    if slug == "x-men":
        for r in records:  # the page's intro uses the comic's original title
            if r["title"] == "X-Men" and r["issueNumber"] == 1 and r["year"] == 1963:
                r["title"], r["name"] = "Uncanny X-Men", "Uncanny X-Men #1 (1963)"
    kept = [r for i, r in enumerate(records)
            if not (i < 6 and any(same_issue(r) == same_issue(o) for o in records[i + 1:]))]
    out, seen = [], set()
    for r in kept:
        key = (*same_issue(r), r["year"] or "", r["note"].lower())
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def keep_ids(slug, records, existing):
    """Readers' ticks are stored by id, so an issue must keep its id even when the order changes."""
    def keyed(items):
        count = {}
        for r in items:
            k = same_issue(r)
            count[k] = count.get(k, 0) + 1
            yield (*k, count[k]), r
    existing = [r for r in existing if "-krakoa-" not in r["id"]]
    old = {k: r["id"] for k, r in keyed(existing)}
    nxt = max([int(r["id"].rsplit("-", 1)[1]) for r in existing], default=0)
    for k, r in keyed(records):
        if k in old:
            r["id"] = old[k]
        else:
            nxt += 1
            r["id"] = f"{slug}-{nxt:05d}"
    return records

def main():
    library_path = ROOT / "library.json"
    library = json.loads(library_path.read_text(encoding="utf-8"))

    for entry in library:
        slug = entry["id"]
        if slug == "spider-man" or slug not in SOURCES:
            continue  # hand-made orders (like Batman) are never overwritten

        path = ROOT / entry["data"]
        existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        data = keep_ids(slug, parse_page(slug, SOURCES[slug]), existing)
        if slug == "x-men":
            data = add_krakoa(data)
        if len(data) < len(existing) * 0.9:
            raise RuntimeError(f"{slug}: only {len(data)} issues found, had {len(existing)}. Not overwriting.")
        (ROOT / entry["data"]).write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        entry["ready"] = True
        entry["count"] = len(data)
        entry["lastImportedSource"] = SOURCES[slug]

    library_path.write_text(
        json.dumps(library, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

if __name__ == "__main__":
    main()
