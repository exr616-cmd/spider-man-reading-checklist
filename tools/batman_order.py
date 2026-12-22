#!/usr/bin/env python3
"""The Batman reading order, in collected editions (trades).

The order and descriptions follow MrBlonde267's "Batman Trade Reading Order" on the DC Database
(https://dc.fandom.com/wiki/User:MrBlonde267/Batman_Trade_Reading_Order), used under CC BY-SA.
"Collects" lines are only filled in where we're confident of the contents.

Run from the repository root:
    python3 tools/batman_order.py      (rewrites batman.json)
    python3 tools/build_pages.py       (rebuilds the pages)
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ISSUES = 6  # used for reading times when a book's issue count isn't listed

# (book title, what happens, collects, issue count)  -- grouped by era, in reading order
ERAS = [
    ("Before The New 52", 1987, [
        ("Batman: Year One", "Introduction of Batman", "Batman #404 to #407", 4),
        ("Batman and the Monster Men", "Introduction of Hugo Strange", "Batman and the Monster Men #1 to #6", 6),
        ("Batman and the Mad Monk", "Introduction of the Mad Monk", "Batman and the Mad Monk #1 to #6", 6),
        ("Batman: The Man Who Laughs", "Introduction of the Joker", "Batman: The Man Who Laughs", None),
        ("Batman: Four of a Kind", "Introduction of Poison Ivy, the Riddler, Scarecrow and Man-Bat", "", 4),
        ("Batman: Snow", "Introduction of Mr. Freeze", "Batman: Legends of the Dark Knight #192 to #196", 5),
        ("Batman: The Long Halloween", "Introduction of Two-Face", "Batman: The Long Halloween #1 to #13", 13),
        ("Batman: Dark Victory", "Introduction of Dick Grayson as Robin", "Batman: Dark Victory #0 to #13", 14),
        ("Batman Chronicles: The Gauntlet", "Dick's training as Robin", "Batman Chronicles: The Gauntlet", 1),
        ("Robin: Year One", "First year of Dick Grayson as Robin", "Robin: Year One #1 to #4", 4),
        ("Batgirl: Year One", "Introduction of Barbara Gordon as Batgirl", "Batgirl: Year One #1 to #9", 9),
        ("Batman: Tales of the Demon", "Introduction of Ra's al Ghul", "", None),
        ("Nightwing: Year One", "Introduction of Jason Todd as Robin; Dick Grayson becomes Nightwing", "Nightwing #101 to #106", 6),
        ("Batman: The Cult", "Gotham is taken over by Deacon Blackfire", "Batman: The Cult #1 to #4", 4),
        ("Batman: The Killing Joke", "End of Barbara Gordon as Batgirl", "Batman: The Killing Joke", 1),
        ("Batman: A Death in the Family", "End of Jason Todd as Robin", "Batman #426 to #429", 4),
        ("Arkham Asylum: A Serious House on Serious Earth", "", "Batman: Arkham Asylum", 1),
        ("Batman: A Lonely Place of Dying", "Introduction of Tim Drake as Robin", "Batman #440 to #442 and The New Titans #60 and #61", 5),
        ("Batman: Knightfall", "Introduction of Azrael and Bane", "", 19),
        ("Batman: Prodigal", "Dick Grayson briefly as Batman", "", None),
        ("JLA: New World Order", "Batman joins the new Justice League", "JLA #1 to #4", 4),
        ("Batman: Contagion", "Plague in Gotham City", "", None),
        ("Batman: Cataclysm", "Earthquake in Gotham City", "", None),
        ("Batman: No Man's Land", "Gotham City disowned by the U.S. government; introduction of Cassandra Cain", "", None),
        ("Batman: Officer Down", "James Gordon is shot", "", None),
        ("JLA: Tower of Babel", "The Justice League distrust Batman", "JLA #43 to #46", 4),
        ("Bruce Wayne: Fugitive", "Bruce Wayne framed for murder", "", None),
        ("Batman: Hush", "Introduction of Hush", "Batman #608 to #619", 12),
        ("Batman: Broken City", "Pulp noir story", "Batman #620 to #625", 6),
        ("Batman: Death and the Maidens", "Ra's al Ghul dies", "Batman: Death and the Maidens #1 to #9", 9),
        ("Batman: War Games", "Spoiler dies", "", None),
        ("Batman: Under the Hood", "Jason Todd returns as Red Hood", "Batman #635 to #641, #645 to #650 and Annual #25", 14),
        ("Batman: Face the Face", "Harvey Dent becomes Two-Face again", "Batman #651 to #654 and Detective Comics #817 to #820", 8),
        ("Batman and Son", "Introduction of Damian Wayne", "Batman #655 to #658 and #663 to #666", 8),
        ("Batman: The Resurrection of Ra's al Ghul", "Ra's al Ghul returns", "", None),
        ("Batman: The Black Glove", "Introduction of the Black Glove", "Batman #667 to #669 and #672 to #675", 7),
        ("Batman: Heart of Hush", "Hush returns", "Detective Comics #846 to #850", 5),
        ("Batman R.I.P.", "Bruce Wayne's final mission before he \"dies\" in Final Crisis", "Batman #676 to #681", 6),
        ("Final Crisis", "Batman is seemingly killed by Darkseid", "Final Crisis #1 to #7", 7),
        ("Batman: Whatever Happened to the Caped Crusader?", "Funeral of Bruce Wayne", "Batman #686 and Detective Comics #853", 2),
        ("Batman: Battle for the Cowl", "Gothamites battle to become Batman", "Batman: Battle for the Cowl #1 to #3", 3),
        ("Batman and Robin: Batman Reborn", "Dick Grayson as Batman, Damian Wayne as Robin", "Batman and Robin #1 to #6", 6),
        ("Batman: Long Shadows", "Dick Grayson solo as Batman", "Batman #687 to #691", 5),
        ("Batman and Robin: Batman vs. Robin", "Dick Grayson and Damian Wayne search for Bruce Wayne", "Batman and Robin #7 to #12", 6),
        ("Batman: The Return of Bruce Wayne", "Bruce Wayne travels through time", "Batman: The Return of Bruce Wayne #1 to #6", 6),
        ("Batman and Robin: Batman and Robin Must Die", "Bruce Wayne returns", "Batman and Robin #13 to #16", 4),
        ("Batman Incorporated (Vol. 1)", "Bruce Wayne establishes a worldwide Batman network", "Batman Incorporated #1 to #8", 8),
    ]),
    ("The New 52", 2011, [
        ("Batman Vol. 4: Zero Year - Secret City", "Origin story of Prime Earth's Batman", "Batman (2011) #21 to #24", 4),
        ("Batman Vol. 5: Zero Year - Dark City", "Introduction of Duke Thomas", "Batman (2011) #25 to #27 and #29 to #33", 8),
        ("Batman Vol. 1: The Court of Owls", "Batman confronts an ancient conspiracy; Harper Row is introduced", "Batman (2011) #1 to #7", 7),
        ("Batman: Night of the Owls", "Batman and Talon decide the fate of Gotham", "", None),
        ("Batman Vol. 2: The City of Owls", "", "Batman (2011) #8 to #12 and Annual #1", 6),
        ("Batman and Robin Vol. 1: Born to Kill", "Bruce and Damian struggle to connect", "Batman and Robin (2011) #1 to #8", 8),
        ("Batman and Robin Vol. 2: Pearl", "Damian reconciles his past and present", "", None),
        ("Batman Vol. 3: Death of the Family", "The Joker kidnaps every member of the Batman Family", "Batman (2011) #13 to #17", 5),
        ("Batman and Robin Vol. 3: Death of the Family", "Damian confronts the Joker", "", None),
        ("Batman Incorporated (Vol. 2)", "Damian Wayne falls in the line of duty", "Batman Incorporated (2012) #0 to #13", 14),
        ("Batman and Robin Vol. 4: Requiem for Damian", "", "", None),
        ("Batman Vol. 6: Graveyard Shift", "Bruce Wayne grieves over Damian's death", "", None),
        ("Batman Eternal Vol. 1", "", "Batman Eternal #1 to #21", 21),
        ("Batman Vol. 7: Endgame", "Batman and the Joker clash in a climactic confrontation", "Batman (2011) #35 to #40", 6),
        ("Batman Vol. 8: Superheavy", "Jim Gordon becomes Batman following Endgame", "Batman (2011) #41 to #45", 5),
        ("Batman Vol. 9: Bloom", "An amnesiac Bruce and Jim Gordon take on the mysterious Mister Bloom", "Batman (2011) #46 to #50", 5),
        ("Batman Vol. 10: Epilogue", "As Rebirth begins to unfold, Bruce Wayne remembers the past", "", None),
    ]),
    ("DC Rebirth", 2016, [
        ("Batman Vol. 1: I Am Gotham", "Introduction of Gotham Girl", "Batman: Rebirth #1 and Batman (2016) #1 to #6", 7),
        ("Batman: Night of the Monster Men", "", "", None),
        ("Batman Vol. 2: I Am Suicide", "", "Batman (2016) #9 to #15", 7),
        ("Batman Vol. 3: I Am Bane", "", "Batman (2016) #16 to #20, #23 and #24", 7),
        ("Batman/The Flash: The Button", "", "Batman (2016) #21 and #22 and The Flash (2016) #21 and #22", 4),
        ("Batman Vol. 4: The War of Jokes and Riddles", "", "Batman (2016) #25 to #32", 8),
        ("Batman Vol. 5: Rules of Engagement", "", "Batman (2016) #33 to #37 and Annual #2", 6),
        ("Batman Vol. 6: Bride or Burglar", "", "Batman (2016) #38 to #44", 7),
        ("Batman Vol. 7: The Wedding", "", "Batman (2016) #45 to #50", 6),
        ("Batman Vol. 8: Cold Days", "", "Batman (2016) #51 to #57", 7),
        ("Batman Vol. 9: The Tyrant Wing", "", "", None),
        ("Batman Vol. 10: Knightmares", "", "", None),
        ("Batman Vol. 11: The Fall and the Fallen", "", "", None),
        ("Batman Vol. 12: City of Bane Part 1", "", "", None),
        ("Batman Vol. 13: The City of Bane Part 2", "", "", None),
    ]),
    ("Alternate universes", 1986, [
        ("Batman: The Dark Knight Returns", "", "The Dark Knight Returns #1 to #4", 4),
        ("Batman: Gotham by Gaslight", "", "", None),
        ("Batman: Red Rain", "", "", None),
    ]),
]

# The books the guide marks in bold as essential reading; everything else is optional.
ESSENTIAL = {
    "Batman: Year One", "Batman: The Man Who Laughs", "Batman: The Long Halloween", "Batman: Dark Victory",
    "Batman: The Killing Joke", "Batman: A Death in the Family", "Batman: Knightfall", "Batman: No Man's Land",
    "Batman: Hush", "Batman: War Games", "Batman: Under the Hood", "Batman and Son", "Batman R.I.P.",
    "Batman: Battle for the Cowl", "Batman and Robin: Batman Reborn", "Batman Incorporated (Vol. 1)",
    "Batman Vol. 1: The Court of Owls", "Batman Vol. 2: The City of Owls", "Batman Incorporated (Vol. 2)",
}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def build():
    items = []
    for era, year, books in ERAS:
        for title, what, collects, count in books:
            note = what
            if collects:
                note = (note + ". " if note else "") + "Collects " + collects + "."
            items.append({
                "id": "batman-" + slug(title),
                "name": title,
                "title": era,
                "issueNumber": None,
                "issueCount": count or DEFAULT_ISSUES,
                "year": None,
                "decade": "",
                "writer": "",
                "artist": "",
                "storyline": what,
                "note": note,
                "statusType": "essential" if not ESSENTIAL or title in ESSENTIAL else "optional",
                "universe": "alternate" if era == "Alternate universes" else "main",
                "readLinks": [],
                "wikiUrl": "",
            })
    ids = [x["id"] for x in items]
    assert len(ids) == len(set(ids)), "duplicate ids"
    missing = ESSENTIAL - {x["name"] for x in items}
    assert not missing, f"essential titles not in the order: {missing}"
    return items


if __name__ == "__main__":
    data = build()
    (ROOT / "batman.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"batman.json: {len(data)} books, about {sum(x['issueCount'] for x in data)} issues")
