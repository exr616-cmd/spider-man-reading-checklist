#!/usr/bin/env python3
"""The Batman essential reading order, written by hand for Comic Orders.

Each story lists every issue in it, in reading order. Run from the repository root:
    python3 tools/batman_order.py
to rewrite batman.json, then python3 tools/build_pages.py to rebuild the pages.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rng(series, first, last):
    return [(series, n) for n in range(first, last + 1)]


# (storyline, year, writer, artist, universe, note, [(series, number or None), ...])
STORIES = [
    ("The Bat-Man arrives", 1939, "Bill Finger", "Bob Kane", "main",
     "Batman's first appearance.", [("Detective Comics", 27)]),
    ("The origin of Batman", 1939, "Bill Finger", "Bob Kane", "main",
     "The first telling of Bruce Wayne's origin.", [("Detective Comics", 33)]),
    ("Enter Robin", 1940, "Bill Finger", "Bob Kane and Jerry Robinson", "main",
     "Dick Grayson's debut as Robin.", [("Detective Comics", 38)]),
    ("Batman #1", 1940, "Bill Finger", "Bob Kane and Jerry Robinson", "main",
     "The first appearances of the Joker and Catwoman.", [("Batman", 1)]),
    ("Daughter of the Demon", 1971, "Denny O'Neil", "Neal Adams", "main",
     "Ra's al Ghul's first appearance.", [("Batman", 232)]),
    ("The Joker's Five-Way Revenge", 1973, "Denny O'Neil", "Neal Adams", "main",
     "The story that brought the Joker back as a killer.", [("Batman", 251)]),
    ("The Laughing Fish", 1978, "Steve Englehart", "Marshall Rogers", "main",
     "", rng("Detective Comics", 475, 476)),
    ("The Dark Knight Returns", 1986, "Frank Miller", "Frank Miller and Klaus Janson", "alternate",
     "An older Bruce Wayne comes out of retirement. Set outside the main timeline.", rng("The Dark Knight Returns", 1, 4)),
    ("Batman: Year One", 1987, "Frank Miller", "David Mazzucchelli", "main",
     "Bruce Wayne's first year as Batman, and Jim Gordon's first year in Gotham.", rng("Batman", 404, 407)),
    ("The Killing Joke", 1988, "Alan Moore", "Brian Bolland", "main",
     "A single graphic novel.", [("Batman: The Killing Joke", None)]),
    ("A Death in the Family", 1988, "Jim Starlin", "Jim Aparo", "main",
     "", rng("Batman", 426, 429)),
    ("A Lonely Place of Dying", 1989, "Marv Wolfman", "Jim Aparo and George Perez", "main",
     "Tim Drake's arrival. Alternates between Batman and The New Titans.",
     [("Batman", 440), ("The New Titans", 60), ("Batman", 441), ("The New Titans", 61), ("Batman", 442)]),
    ("Arkham Asylum: A Serious House on Serious Earth", 1989, "Grant Morrison", "Dave McKean", "main",
     "A single graphic novel.", [("Batman: Arkham Asylum", None)]),
    ("Knightfall", 1993, "Chuck Dixon and Doug Moench", "Jim Aparo, Graham Nolan and others", "main",
     "Bane breaks the Bat. This is the first part of the Knightfall saga.",
     [("Batman: Vengeance of Bane", 1), ("Batman", 491), ("Batman", 492), ("Detective Comics", 659), ("Batman", 493),
      ("Detective Comics", 660), ("Batman", 494), ("Detective Comics", 661), ("Batman", 495), ("Detective Comics", 662),
      ("Batman", 496), ("Detective Comics", 663), ("Batman", 497)]),
    ("The Long Halloween", 1996, "Jeph Loeb", "Tim Sale", "main",
     "A year-long murder mystery set early in Batman's career.", rng("Batman: The Long Halloween", 1, 13)),
    ("Dark Victory", 1999, "Jeph Loeb", "Tim Sale", "main",
     "The sequel to The Long Halloween.", rng("Batman: Dark Victory", 0, 13)),
    ("Hush", 2002, "Jeph Loeb", "Jim Lee", "main",
     "", rng("Batman", 608, 619)),
    ("Under the Hood", 2005, "Judd Winick", "Doug Mahnke and others", "main",
     "", rng("Batman", 635, 641) + rng("Batman", 645, 650) + [("Batman Annual", 25)]),
    ("Batman and Son", 2006, "Grant Morrison", "Andy Kubert", "main",
     "The start of Grant Morrison's run, and Damian Wayne's arrival.", rng("Batman", 655, 658)),
    ("Batman R.I.P.", 2008, "Grant Morrison", "Tony Daniel", "main",
     "", rng("Batman", 676, 681)),
    ("The Black Mirror", 2010, "Scott Snyder", "Jock and Francesco Francavilla", "main",
     "Dick Grayson as Batman.", rng("Detective Comics", 871, 881)),
    ("The Court of Owls", 2011, "Scott Snyder", "Greg Capullo", "main",
     "A fresh start: the first issues of the 2011 relaunch.", rng("Batman (2011)", 1, 11)),
    ("Death of the Family", 2012, "Scott Snyder", "Greg Capullo", "main",
     "", rng("Batman (2011)", 13, 17)),
    ("Zero Year", 2013, "Scott Snyder", "Greg Capullo", "main",
     "Batman's early years, retold. Issue #28 is a preview of another story and is skipped.",
     rng("Batman (2011)", 21, 27) + rng("Batman (2011)", 29, 33)),
    ("Endgame", 2015, "Scott Snyder", "Greg Capullo", "main",
     "", rng("Batman (2011)", 35, 40)),
    ("I Am Gotham", 2016, "Tom King", "David Finch", "main",
     "The start of Tom King's run.", [("Batman: Rebirth", 1)] + rng("Batman (2016)", 1, 6)),
    ("The War of Jokes and Riddles", 2017, "Tom King", "Mikel Janin", "main",
     "", rng("Batman (2016)", 25, 32)),
    ("Batman: White Knight", 2017, "Sean Murphy", "Sean Murphy", "alternate",
     "The Joker is cured and turns on Batman. Set outside the main timeline.", rng("Batman: White Knight", 1, 8)),
    ("Absolute Batman: The Zoo", 2024, "Scott Snyder", "Nick Dragotta", "alternate",
     "A reimagined Batman with no fortune, in DC's new Absolute line.", rng("Absolute Batman", 1, 6)),
]

ESSENTIAL = {"Batman: Year One", "The Killing Joke", "A Death in the Family", "The Dark Knight Returns", "The Long Halloween",
             "Hush", "Under the Hood", "The Court of Owls", "Batman #1", "The Bat-Man arrives", "Knightfall", "Batman R.I.P."}


def build():
    items, n = [], 0
    for story, year, writer, artist, universe, note, issues in STORIES:
        for i, (series, num) in enumerate(issues):
            n += 1
            name = series if num is None else f"{series} #{num}"
            items.append({
                "id": "batman-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"),
                "name": name,
                "title": series,
                "issueNumber": num,
                "year": year,
                "decade": f"{year // 10 * 10}s",
                "writer": writer,
                "artist": artist,
                "storyline": story,
                "note": note if i == 0 else "",
                "statusType": "essential" if story in ESSENTIAL else "optional",
                "universe": universe,
                "readLinks": [],
                "wikiUrl": "",
            })
    ids = [x["id"] for x in items]
    assert len(ids) == len(set(ids)), "duplicate issue ids"
    return items


if __name__ == "__main__":
    data = build()
    (ROOT / "batman.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"batman.json: {len(data)} issues in {len(STORIES)} stories, "
          f"{sum(1 for x in data if x['statusType'] == 'essential')} essential")
