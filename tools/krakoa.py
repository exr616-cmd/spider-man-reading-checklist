"""The Krakoa era (2019 to 2024) for the X-Men order.

The imported order skips these years, so Comic Orders adds them. import_reading_orders.py
calls add_krakoa() after every import, which keeps them in place.
Release order, with X of Swords in chapter order. A trailing ? marks an optional issue.
"""
import json
import re
from pathlib import Path

ERAS = [
("House of X and Powers of X", """
House of X 1 (2019)|Powers of X 1 (2019)|House of X 2|Powers of X 2-3|House of X 3-4|Powers of X 4|House of X 5|Powers of X 5|House of X 6|Powers of X 6
"""),
("Dawn of X", """
X-Men Vol. 5 1 (2019)|X-Men Vol. 5 2-6|Giant-Size X-Men: Jean Grey and Emma Frost 1 (2020)?|X-Men Vol. 5 7-9|Giant-Size X-Men: Nightcrawler 1 (2020)?
Giant-Size X-Men: Magneto 1 (2020)?|Empyre: X-Men 1 (2020)?|X-Men Vol. 5 10|Empyre: X-Men 2?|Giant-Size X-Men: Fantomex 1 (2020)?|Empyre: X-Men 3-4?
X-Men Vol. 5 11|Giant-Size X-Men: Storm 1 (2020)?|X-Men Vol. 5 12
"""),
("X of Swords", """
X of Swords: Creation 1 (2020)|X-Factor Vol. 4 4|Wolverine Vol. 7 6|X-Force Vol. 6 13|Marauders 13|Hellions 5|New Mutants Vol. 4 13|Cable Vol. 4 5
Excalibur Vol. 4 13|X-Men Vol. 5 13|X of Swords: Stasis 1 (2020)|X-Men Vol. 5 14|Marauders 14-15|Excalibur Vol. 4 14|Wolverine Vol. 7 7
X-Force Vol. 6 14|Hellions 6|Cable Vol. 4 6|X-Men Vol. 5 15|Excalibur Vol. 4 15|X of Swords: Destruction 1 (2020)
"""),
("Reign of X", """
S.W.O.R.D. Vol. 2 1 (2020)|X-Men Vol. 5 16|S.W.O.R.D. Vol. 2 2|X-Men Vol. 5 17|S.W.O.R.D. Vol. 2 3|X-Men Vol. 5 18|S.W.O.R.D. Vol. 2 4|X-Men Vol. 5 19
S.W.O.R.D. Vol. 2 5|X-Men Vol. 5 20-21|Planet-Size X-Men 1 (2021)|S.W.O.R.D. Vol. 2 6|X-Men Vol. 6 1 (2021)|S.W.O.R.D. Vol. 2 7|X-Men Vol. 6 2
X-Men: The Trial of Magneto 1 (2021)|X-Men: The Trial of Magneto 2|X-Men Vol. 6 3|S.W.O.R.D. Vol. 2 8|Inferno Vol. 2 1 (2021)|X-Men Vol. 6 4
X-Men: The Trial of Magneto 3|S.W.O.R.D. Vol. 2 9|Inferno Vol. 2 2|S.W.O.R.D. Vol. 2 10|X-Men Vol. 6 5|X-Men: The Trial of Magneto 4|Inferno Vol. 2 3
S.W.O.R.D. Vol. 2 11|X-Men: The Trial of Magneto 5|Inferno Vol. 2 4|X-Men Vol. 6 6|X Lives of Wolverine 1 (2022)?|X Deaths of Wolverine 1 (2022)?
X-Men Vol. 6 7|X Lives of Wolverine 2?|X Deaths of Wolverine 2?|X Lives of Wolverine 3?|X-Men Vol. 6 8|X Deaths of Wolverine 3?|X-Men Vol. 6 9
X Lives of Wolverine 4?|X Deaths of Wolverine 4?|X Lives of Wolverine 5?|X Deaths of Wolverine 5?
"""),
("Destiny of X", """
Immortal X-Men 1 (2022)|X-Men: Red Vol. 2 1 (2022)|X-Men Vol. 6 10-11|Immortal X-Men 2|X-Men: Red Vol. 2 2-3|Immortal X-Men 3|X-Men Vol. 6 12
X-Men: Red Vol. 2 4|Immortal X-Men 4|X-Men: Hellfire Gala 1 (2022)
"""),
("A.X.E.: Judgment Day", """
A.X.E.: Judgment Day 1 (2022)|Immortal X-Men 5|X-Men: Red Vol. 2 5|A.X.E.: Judgment Day 2|X-Men Vol. 6 13|A.X.E.: Judgment Day 3|X-Men Vol. 6 14
Immortal X-Men 6|A.X.E.: Judgment Day 4|X-Men: Red Vol. 2 6|A.X.E.: Judgment Day 5|X-Men: Red Vol. 2 7|Immortal X-Men 7|A.X.E.: Judgment Day 6
"""),
("Destiny of X", """
X-Men Vol. 6 15-16|X-Men: Red Vol. 2 8|Immortal X-Men 8|X-Men Vol. 6 17|Immortal X-Men 9|X-Men: Red Vol. 2 9-10|X-Men Vol. 6 18|Immortal X-Men 10
"""),
("Sins of Sinister", """
Sins of Sinister 1 (2023)|Storm & the Brotherhood of Mutants 1 (2023)|Nightcrawlers 1 (2023)|Immoral X-Men 1 (2023)|Nightcrawlers 2|Immoral X-Men 2
Storm & the Brotherhood of Mutants 2|Immoral X-Men 3|Storm & the Brotherhood of Mutants 3|Nightcrawlers 3|Sins of Sinister: Dominion 1 (2023)
"""),
("Before the Fall", """
X-Men Vol. 6 19-21|Immortal X-Men 11|X-Men: Before the Fall - Sons of X 1 (2023)|X-Men: Red Vol. 2 11|X-Men Vol. 6 22-23|Immortal X-Men 12
X-Men: Before the Fall - Mutant First Strike 1 (2023)|X-Men: Red Vol. 2 12|X-Men: Before the Fall - Heralds of Apocalypse 1 (2023)|X-Men Vol. 6 24
X-Men: Before the Fall - Sinister Four 1 (2023)|Immortal X-Men 13|X-Men: Red Vol. 2 13
"""),
("Fall of X", """
X-Men: Hellfire Gala 2023 1 (2023)|X-Men Vol. 6 25|Immortal X-Men 14|X-Men: Red Vol. 2 14|Immortal X-Men 15|X-Men Vol. 6 26|X-Men: Red Vol. 2 15
Immortal X-Men 16|X-Men Vol. 6 27|X-Men: Red Vol. 2 16|X-Men Vol. 6 28|X-Men: Red Vol. 2 17|Immortal X-Men 17|X-Men Vol. 6 29|X-Men: Red Vol. 2 18|Immortal X-Men 18
"""),
("Fall of the House of X", """
Fall of the House of X 1 (2024)|Rise of the Powers of X 1 (2024)|X-Men Vol. 6 30|Resurrection of Magneto 1 (2024)|Dead X-Men 1 (2024)|X-Men Vol. 6 31
Fall of the House of X 2|Rise of the Powers of X 2|Resurrection of Magneto 2|Dead X-Men 2|X-Men Vol. 6 32|Fall of the House of X 3|Dead X-Men 3
Resurrection of Magneto 3|X-Men: Forever 1 (2024)|Rise of the Powers of X 3|X-Men Vol. 6 33|Resurrection of Magneto 4|Fall of the House of X 4|Dead X-Men 4
Rise of the Powers of X 4|X-Men: Forever 2|X-Men Vol. 6 34|X-Men: Forever 3-4|Fall of the House of X 5|Rise of the Powers of X 5|X-Men Vol. 6 35
"""),
]

WRITERS = {
    "Jonathan Hickman": ["House of X", "Powers of X", "X-Men Vol. 5", "Inferno Vol. 2"],
    "Gerry Duggan": ["X-Men Vol. 6", "Planet-Size X-Men", "Fall of the House of X"],
    "Al Ewing": ["S.W.O.R.D. Vol. 2", "X-Men: Red Vol. 2", "Resurrection of Magneto", "Storm & the Brotherhood of Mutants"],
    "Kieron Gillen": ["Immortal X-Men", "Immoral X-Men", "A.X.E.: Judgment Day", "Sins of Sinister", "Rise of the Powers of X", "X-Men: Forever"],
    "Si Spurrier": ["Nightcrawlers"],
    "Benjamin Percy": ["X Lives of Wolverine", "X Deaths of Wolverine"],
    "Leah Williams": ["X-Men: The Trial of Magneto"],
}
WRITER = {title: who for who, titles in WRITERS.items() for title in titles}
DECADE = {"House of X and Powers of X": "2010s"}


def krakoa_issues():
    out = []
    for era, text in ERAS:
        for entry in re.split(r"[|\n]", text.strip()):
            m = re.match(r"(.+?) (\d+)(?:-(\d+))?(?: \((\d{4})\))?(\?)?$", entry.strip())
            title, first, last, year, optional = m.groups()
            for n in range(int(first), int(last or first) + 1):
                early = title == "X-Men Vol. 5" and n <= 3
                out.append({
                    "id": f"x-men-krakoa-{len(out) + 1:03d}", "name": f"{title} #{n}" + (f" ({year})" if year else ""), "title": title,
                    "issueNumber": n, "year": int(year) if year else None, "decade": "2010s" if early else DECADE.get(era, "2020s"),
                    "writer": WRITER.get(title, ""), "artist": "", "storyline": era, "note": "Optional" if optional else "",
                    "statusType": "optional" if optional else "essential", "universe": "main", "readLinks": [], "wikiUrl": ""})
    return out


def add_krakoa(records):
    """Put the era after Uncanny X-Men Vol. 5. Leaves out anything the imported order already has."""
    records = [r for r in records if "-krakoa-" not in r["id"]]
    have = {(r["title"].lower(), r["issueNumber"]) for r in records}
    new = [r for r in krakoa_issues() if (r["title"].lower(), r["issueNumber"]) not in have]
    at = max((i + 1 for i, r in enumerate(records) if r["title"] == "Uncanny X-Men Vol. 5"),
             default=next((i for i, r in enumerate(records) if r["title"] == "X-Men Vol. 7"), len(records)))
    return records[:at] + new + records[at:]


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "x-men.json"
    path.write_text(json.dumps(add_krakoa(json.loads(path.read_text(encoding="utf-8"))), ensure_ascii=False, indent=2), encoding="utf-8")
