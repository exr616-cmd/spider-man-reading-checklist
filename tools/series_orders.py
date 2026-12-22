#!/usr/bin/env python3
"""Main-series reading orders, written for Comic Orders.

Each order lists a character's main series volume by volume, with every issue, in publication order.
Issue ranges were checked against each title's publication history on Wikipedia (December 2026).
Ongoing series stop at the last issue we've confirmed; extend the range when new issues come out.

Run from the repository root:
    python3 tools/series_orders.py     (rewrites the JSON file for every order below)
    python3 tools/build_pages.py       (rebuilds the pages)

A segment is (series, first issue, last issue, start year, end year) with optional extras:
    note="..."      shown on the first issue of the segment
    optional=True   marks the whole segment as optional
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def seg(series, first, last, y1, y2, note="", optional=False):
    return {"series": series, "first": first, "last": last, "y1": y1, "y2": y2, "note": note, "optional": optional}


ORDERS = {
    # ---------------- Marvel ----------------
    "wolverine": [
        seg("Wolverine (1982)", 1, 4, 1982, 1982, "The limited series by Chris Claremont and Frank Miller."),
        seg("Wolverine (1988)", 1, 189, 1988, 2003),
        seg("Wolverine (2003)", 1, 74, 2003, 2009, "From #75 the title follows Daken as Dark Wolverine, so this order stops at #74."),
        seg("Wolverine (2010)", 1, 20, 2010, 2012),
        seg("Wolverine", 300, 317, 2012, 2012, "The 2010 series switches to its legacy numbering."),
        seg("Wolverine (2013)", 1, 13, 2013, 2014),
        seg("Wolverine (2014)", 1, 12, 2014, 2014),
        seg("Death of Wolverine", 1, 4, 2014, 2014),
        seg("Return of Wolverine", 1, 5, 2018, 2019),
        seg("Wolverine (2020)", 1, 50, 2020, 2024),
    ],
    "deadpool": [
        seg("Deadpool: The Circle Chase", 1, 4, 1993, 1993, "Deadpool's first solo limited series."),
        seg("Deadpool (1994)", 1, 4, 1994, 1994, "The Sins of the Past limited series."),
        seg("Deadpool (1997)", 1, 69, 1997, 2002),
        seg("Cable & Deadpool", 1, 50, 2004, 2008),
        seg("Deadpool (2008)", 1, 63, 2008, 2012),
        seg("Deadpool (2012)", 1, 45, 2012, 2015),
        seg("Deadpool (2015)", 1, 36, 2015, 2017),
        seg("Despicable Deadpool", 287, 300, 2017, 2018),
        seg("Deadpool (2018)", 1, 15, 2018, 2019),
        seg("Deadpool (2019)", 1, 10, 2020, 2020),
        seg("Deadpool (2022)", 1, 10, 2022, 2023),
        seg("Deadpool (2024)", 1, 15, 2024, 2025),
    ],
    "iron-man": [
        seg("Tales of Suspense", 39, 99, 1963, 1968, "Iron Man's first appearance. From #59 he shares the book with Captain America."),
        seg("Iron Man (1968)", 1, 332, 1968, 1996),
        seg("Iron Man (1996)", 1, 13, 1996, 1997),
        seg("Iron Man (1998)", 1, 89, 1998, 2004),
        seg("Iron Man (2005)", 1, 35, 2005, 2009),
        seg("Invincible Iron Man (2008)", 1, 33, 2008, 2011),
        seg("Invincible Iron Man", 500, 527, 2011, 2012),
        seg("Iron Man (2013)", 1, 28, 2013, 2014),
        seg("Superior Iron Man", 1, 9, 2015, 2015),
        seg("Invincible Iron Man (2015)", 1, 14, 2015, 2016),
        seg("Invincible Iron Man (2016)", 1, 11, 2016, 2017, "Riri Williams takes over as Ironheart while Tony is out of action.", optional=True),
        seg("Invincible Iron Man", 593, 600, 2017, 2018, "Back to legacy numbering for Tony's return."),
        seg("Tony Stark: Iron Man", 1, 19, 2018, 2019),
        seg("Iron Man (2020)", 1, 25, 2020, 2022),
        seg("Invincible Iron Man (2022)", 1, 20, 2022, 2024),
    ],
    "captain-america": [
        seg("Tales of Suspense", 59, 99, 1964, 1968, "Captain America's solo stories begin, sharing the book with Iron Man."),
        seg("Captain America (1968)", 100, 454, 1968, 1996, "Tales of Suspense is renamed Captain America and keeps its numbering."),
        seg("Captain America (1996)", 1, 13, 1996, 1997),
        seg("Captain America (1998)", 1, 50, 1998, 2002),
        seg("Captain America (2002)", 1, 32, 2002, 2004),
        seg("Captain America (2004)", 1, 50, 2005, 2009, "The start of Ed Brubaker's run."),
        seg("Captain America", 600, 600, 2009, 2009, "Back to legacy numbering."),
        seg("Captain America: Reborn", 1, 6, 2009, 2010),
        seg("Captain America", 601, 619, 2009, 2011),
        seg("Captain America (2011)", 1, 19, 2011, 2012),
        seg("Captain America (2012)", 1, 25, 2013, 2014, "Rick Remender's run."),
        seg("All-New Captain America", 1, 6, 2015, 2015, "Sam Wilson takes up the shield.", optional=True),
        seg("Captain America: Steve Rogers", 1, 19, 2016, 2017),
        seg("Captain America", 695, 704, 2017, 2018, "Mark Waid's legacy-numbered run."),
        seg("Captain America (2018)", 1, 30, 2018, 2021, "Ta-Nehisi Coates's run."),
        seg("Captain America: Sentinel of Liberty (2022)", 1, 13, 2022, 2023),
        seg("Captain America (2023)", 1, 16, 2023, 2024, "J. Michael Straczynski's run."),
    ],
    "thor": [
        seg("Journey into Mystery", 83, 125, 1962, 1966, "Thor's first appearance."),
        seg("Thor (1966)", 126, 502, 1966, 1996, "Journey into Mystery is renamed Thor and keeps its numbering."),
        seg("Thor (1998)", 1, 85, 1998, 2004),
        seg("Thor (2007)", 1, 12, 2007, 2009),
        seg("Thor", 600, 621, 2009, 2011, "Back to legacy numbering."),
        seg("The Mighty Thor (2011)", 1, 22, 2011, 2012),
        seg("Thor: God of Thunder", 1, 25, 2013, 2014, "Jason Aaron's run begins."),
        seg("Thor (2014)", 1, 8, 2014, 2015, "Jane Foster becomes Thor."),
        seg("The Mighty Thor (2016)", 1, 23, 2016, 2017),
        seg("The Mighty Thor", 700, 706, 2017, 2018),
        seg("Thor (2018)", 1, 16, 2018, 2019),
        seg("King Thor", 1, 4, 2019, 2020),
        seg("Thor (2020)", 1, 35, 2020, 2023, "Donny Cates's run."),
        seg("Immortal Thor", 1, 25, 2023, 2025),
        seg("Mortal Thor", 1, 13, 2025, 2026),
        seg("Thor (2026)", 800, 801, 2026, 2026, "The current series, with legacy numbering."),
    ],
    "hulk": [
        seg("The Incredible Hulk (1962)", 1, 6, 1962, 1963, "The Hulk's first appearance."),
        seg("Tales to Astonish", 60, 101, 1964, 1968, "The Hulk's stories in Tales to Astonish."),
        seg("The Incredible Hulk (1968)", 102, 474, 1968, 1999, "Tales to Astonish becomes The Incredible Hulk."),
        seg("Hulk (1999)", 1, 11, 1999, 2000),
        seg("The Incredible Hulk (2000)", 12, 111, 2000, 2007, "Continues Hulk (1999)'s numbering. Includes Planet Hulk."),
        seg("Hulk (2008)", 1, 24, 2008, 2010, "The Red Hulk mystery."),
        seg("The Incredible Hulk", 600, 611, 2009, 2010),
        seg("Incredible Hulks", 612, 635, 2010, 2011),
        seg("Hulk (2008)", 25, 57, 2010, 2012, "Red Hulk's own series continues.", optional=True),
        seg("The Incredible Hulk (2011)", 1, 15, 2011, 2012),
        seg("Indestructible Hulk", 1, 20, 2013, 2014),
        seg("Hulk (2014)", 1, 16, 2014, 2015),
        seg("The Incredible Hulk", 709, 717, 2017, 2018, "Back to legacy numbering."),
        seg("The Immortal Hulk", 1, 50, 2018, 2021, "Al Ewing's horror reinvention."),
        seg("Hulk (2022)", 1, 14, 2022, 2023),
        seg("The Incredible Hulk (2023)", 1, 30, 2023, 2025),
        seg("Infernal Hulk", 1, 1, 2026, 2026, "The current series."),
    ],
    "venom": [
        seg("Venom: Lethal Protector", 1, 6, 1993, 1993,
            "Venom's first series. Eighteen more limited series followed until 1998; this order picks up with the 2003 ongoing."),
        seg("Venom (2003)", 1, 18, 2003, 2004),
        seg("Venom (2011)", 1, 42, 2011, 2013, "Flash Thompson becomes Agent Venom."),
        seg("Venom: Space Knight", 1, 13, 2016, 2016, optional=True),
        seg("Venom (2016)", 1, 6, 2017, 2017),
        seg("Venom", 150, 165, 2017, 2018, "The 2016 series switches to its legacy numbering."),
        seg("Venom (2018)", 1, 35, 2018, 2021, "Donny Cates's run."),
        seg("Venom (2021)", 1, 39, 2021, 2024),
        seg("All-New Venom", 1, 10, 2024, 2025),
        seg("Venom", 250, 257, 2025, 2026, "All-New Venom returns to legacy numbering."),
    ],
    "moon-knight": [
        seg("Moon Knight (1980)", 1, 38, 1980, 1984),
        seg("Moon Knight (1985)", 1, 6, 1985, 1985, "The Fist of Khonshu limited series."),
        seg("Marc Spector: Moon Knight", 1, 60, 1989, 1994),
        seg("Moon Knight (2006)", 1, 30, 2006, 2009),
        seg("Vengeance of the Moon Knight", 1, 10, 2009, 2010),
        seg("Moon Knight (2011)", 1, 12, 2011, 2012),
        seg("Moon Knight (2014)", 1, 17, 2014, 2015, "Warren Ellis and Declan Shalvey's run begins."),
        seg("Moon Knight (2016)", 1, 14, 2016, 2017, "Jeff Lemire's run."),
        seg("Moon Knight", 188, 200, 2017, 2018, "The 2016 series switches to its legacy numbering."),
        seg("Moon Knight (2021)", 1, 30, 2021, 2023),
        seg("Vengeance of the Moon Knight (2024)", 1, 9, 2024, 2024),
        seg("Moon Knight: Fist of Khonshu (2024)", 1, 15, 2024, 2025),
        seg("Marc Spector: Moon Knight (2026)", 1, 10, 2026, 2026, "The current series."),
    ],
    "miles-morales": [
        seg("Ultimate Comics: Spider-Man (2011)", 1, 28, 2011, 2013, "Miles Morales's first series."),
        seg("Spider-Men", 1, 5, 2012, 2012, "Miles meets Peter Parker."),
        seg("Cataclysm: Ultimate Spider-Man", 1, 3, 2013, 2014),
        seg("Miles Morales: Ultimate Spider-Man", 1, 12, 2014, 2015),
        seg("Spider-Man (2016)", 1, 21, 2016, 2017, "Miles joins the main Marvel Universe."),
        seg("Spider-Men II", 1, 5, 2017, 2018),
        seg("Spider-Man", 234, 240, 2018, 2018, "The 2016 series switches to its legacy numbering."),
        seg("Miles Morales: Spider-Man (2018)", 1, 42, 2018, 2022, "Saladin Ahmed's run."),
    ],
    # ---------------- DC ----------------
    "superman": [
        seg("Superman (1939)", 1, 423, 1939, 1986, "Superman's own title. He first appeared in Action Comics #1, which this order doesn't include."),
        seg("Superman (1987)", 1, 226, 1987, 2006, "John Byrne's relaunch. The original series continued alongside it as The Adventures of Superman."),
        seg("Superman", 650, 714, 2006, 2011, "The original numbering returns under the Superman title."),
        seg("Superman (2011)", 1, 52, 2011, 2016),
        seg("Superman (2016)", 1, 45, 2016, 2018, "Peter Tomasi and Patrick Gleason's run."),
        seg("Superman (2018)", 1, 32, 2018, 2021, "Brian Michael Bendis's run."),
        seg("Superman: Son of Kal-El", 1, 18, 2021, 2022, "Jon Kent wears the cape.", optional=True),
        seg("Superman (2023)", 1, 19, 2023, 2024, "Joshua Williamson's run."),
    ],
    "wonder-woman": [
        seg("Wonder Woman (1942)", 1, 329, 1942, 1986),
        seg("Wonder Woman (1987)", 1, 226, 1987, 2006, "George Perez's relaunch."),
        seg("Wonder Woman (2006)", 1, 44, 2006, 2010),
        seg("Wonder Woman", 600, 614, 2010, 2011, "Back to legacy numbering."),
        seg("Wonder Woman (2011)", 1, 52, 2011, 2016, "Brian Azzarello and Cliff Chiang's run."),
        seg("Wonder Woman (2016)", 1, 83, 2016, 2019, "Greg Rucka's Rebirth run."),
        seg("Wonder Woman", 750, 800, 2020, 2023, "Back to legacy numbering."),
        seg("Wonder Woman (2023)", 1, 37, 2023, 2026, "Tom King and Daniel Sampere's run."),
    ],
    "flash": [
        seg("Showcase", 4, 4, 1956, 1956, "Barry Allen's first appearance as the Flash."),
        seg("Showcase", 8, 8, 1957, 1957),
        seg("Showcase", 13, 14, 1958, 1958),
        seg("The Flash (1959)", 105, 350, 1959, 1985, "Barry Allen's series, continuing the numbering of the 1940s Flash Comics."),
        seg("The Flash (1987)", 1, 247, 1987, 2009, "Wally West becomes the Flash."),
        seg("The Flash (2010)", 1, 12, 2010, 2011, "Barry Allen returns."),
        seg("The Flash (2011)", 1, 52, 2011, 2016),
        seg("The Flash (2016)", 1, 88, 2016, 2020, "Joshua Williamson's Rebirth run."),
        seg("The Flash", 750, 800, 2020, 2023, "Back to legacy numbering."),
        seg("The Flash (2023)", 1, 31, 2023, 2026, "Simon Spurrier's run, with Wally West."),
    ],
    "green-lantern": [
        seg("Showcase", 22, 24, 1959, 1960, "Hal Jordan's first appearance."),
        seg("Green Lantern (1960)", 1, 224, 1960, 1988, "Includes the Green Lantern/Green Arrow era (#76 to #89)."),
        seg("Green Lantern (1990)", 1, 181, 1990, 2004, "Kyle Rayner takes over from #51."),
        seg("Green Lantern: Rebirth", 1, 6, 2004, 2005, "Hal Jordan returns. The start of Geoff Johns's saga."),
        seg("Green Lantern (2005)", 1, 67, 2005, 2011),
        seg("Green Lantern (2011)", 1, 52, 2011, 2016),
        seg("Hal Jordan and the Green Lantern Corps", 1, 50, 2016, 2018),
        seg("The Green Lantern", 1, 12, 2018, 2019, "Grant Morrison and Liam Sharp."),
        seg("The Green Lantern Season Two", 1, 12, 2020, 2021),
        seg("Green Lantern (2021)", 1, 12, 2021, 2022, "John Stewart and the Corps.", optional=True),
        seg("Green Lantern (2023)", 1, 10, 2023, 2024, "Jeremy Adams's run, with Hal Jordan."),
    ],
    "nightwing": [
        seg("Nightwing (1995)", 1, 4, 1995, 1995, "Dick Grayson's first solo limited series as Nightwing."),
        seg("Nightwing (1996)", 1, 153, 1996, 2009),
        seg("Nightwing (2011)", 1, 30, 2011, 2014),
        seg("Grayson", 1, 20, 2014, 2016, "Dick becomes a spy."),
        seg("Nightwing: Rebirth", None, None, 2016, 2016),
        seg("Nightwing (2016)", 1, 135, 2016, 2026, "Includes Tom Taylor and Bruno Redondo's run from #78."),
    ],
    "harley-quinn": [
        seg("Harley Quinn (2000)", 1, 38, 2000, 2004),
        seg("Harley Quinn (2013)", 0, 30, 2014, 2016, "Amanda Conner and Jimmy Palmiotti's run."),
        seg("Harley Quinn (2016)", 1, 75, 2016, 2020),
        seg("Harley Quinn (2021)", 1, 56, 2021, 2025),
    ],
    # ---------------- Independent ----------------
    "invincible": [seg("Invincible", 1, 144, 2003, 2018, "Robert Kirkman, Cory Walker and Ryan Ottley's complete series.")],
    "walking-dead": [seg("The Walking Dead", 1, 193, 2003, 2019, "Robert Kirkman and Charlie Adlard's complete series.")],
    "saga": [
        seg("Saga", 1, 54, 2012, 2018, "Brian K. Vaughan and Fiona Staples."),
        seg("Saga", 55, 72, 2022, 2025, "Saga returns after a three-year break."),
    ],
    "spawn": [seg("Spawn", 1, 350, 1992, 2024, "Todd McFarlane's series, still going.")],
    "the-boys": [seg("The Boys", 1, 72, 2006, 2012, "Garth Ennis and Darick Robertson's complete series.")],
}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def build(order_id):
    items = []
    for s in ORDERS[order_id]:
        numbers = [None] if s["first"] is None else list(range(s["first"], s["last"] + 1))
        for i, n in enumerate(numbers):
            span = max(1, len(numbers) - 1)
            year = round(s["y1"] + (s["y2"] - s["y1"]) * i / span)
            name = s["series"] if n is None else f'{s["series"]} #{n}'
            items.append({
                "id": f"{order_id}-{slug(name)}",
                "name": name,
                "title": s["series"],
                "issueNumber": n,
                "year": year,
                "decade": f"{year // 10 * 10}s",
                "writer": "",
                "artist": "",
                "storyline": "",
                "note": s["note"] if i == 0 else "",
                "statusType": "optional" if s["optional"] else "essential",
                "universe": "main",
                "readLinks": [],
                "wikiUrl": "",
            })
    ids = [x["id"] for x in items]
    dupes = {x for x in ids if ids.count(x) > 1}
    assert not dupes, f"{order_id}: repeated issues {sorted(dupes)[:5]}"
    return items


if __name__ == "__main__":
    for order_id in ORDERS:
        data = build(order_id)
        (ROOT / f"{order_id}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{order_id}.json: {len(data)} issues")
