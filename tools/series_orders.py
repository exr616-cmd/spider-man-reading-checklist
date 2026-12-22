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
        seg("Wolverine (2024)", 1, 30, 2024, 2026, "The current series."),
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
        seg("Wade Wilson: Deadpool", 1, 11, 2026, 2026, "The current series."),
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
        seg("Iron Man (2024)", 1, 10, 2024, 2025, "Spencer Ackerman's run."),
        seg("Iron Man (2026)", 1, 13, 2026, 2026, "The current series, by Joshua Williamson."),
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
        seg("Captain America (2025)", 1, 18, 2025, 2026, "The current series, by Chip Zdarsky."),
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
        seg("Thor (2026)", 800, 804, 2026, 2026, "The current series, with legacy numbering."),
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
        seg("The Totally Awesome Hulk", 1, 23, 2015, 2017, "Amadeus Cho becomes the Hulk.", optional=True),
        seg("The Incredible Hulk", 709, 717, 2017, 2018, "Back to legacy numbering."),
        seg("The Immortal Hulk", 1, 50, 2018, 2021, "Al Ewing's horror reinvention."),
        seg("Hulk (2022)", 1, 14, 2022, 2023),
        seg("The Incredible Hulk (2023)", 1, 30, 2023, 2025),
        seg("Infernal Hulk", 1, 10, 2025, 2026),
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
        seg("Venom", 250, 262, 2025, 2026, "All-New Venom returns to legacy numbering."),
        seg("Venom (2026)", 1, 2, 2026, 2026, "The current series."),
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
        seg("Miles Morales: Spider-Man (2022)", 1, 42, 2022, 2026, "Cody Ziglar's run."),
        seg("Miles Morales: Spider-Man (2026)", 1, 5, 2026, 2026, "The current series."),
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
        seg("Superman (2023)", 1, 44, 2023, 2026, "Starts with Joshua Williamson's run."),
    ],
    "wonder-woman": [
        seg("Wonder Woman (1942)", 1, 329, 1942, 1986),
        seg("Wonder Woman (1987)", 1, 226, 1987, 2006, "George Perez's relaunch."),
        seg("Wonder Woman (2006)", 1, 44, 2006, 2010),
        seg("Wonder Woman", 600, 614, 2010, 2011, "Back to legacy numbering."),
        seg("Wonder Woman (2011)", 1, 52, 2011, 2016, "Brian Azzarello and Cliff Chiang's run."),
        seg("Wonder Woman (2016)", 1, 83, 2016, 2019, "Greg Rucka's Rebirth run."),
        seg("Wonder Woman", 750, 800, 2020, 2023, "Back to legacy numbering."),
        seg("Wonder Woman (2023)", 1, 40, 2023, 2026, "Tom King and Daniel Sampere's run."),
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
        seg("The Flash (2023)", 1, 39, 2023, 2026, "Starts with Simon Spurrier's run, with Wally West."),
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
        seg("Green Lantern (2023)", 1, 41, 2023, 2026, "Starts with Jeremy Adams's run, with Hal Jordan."),
    ],
    "nightwing": [
        seg("Nightwing (1995)", 1, 4, 1995, 1995, "Dick Grayson's first solo limited series as Nightwing."),
        seg("Nightwing (1996)", 1, 153, 1996, 2009),
        seg("Nightwing (2011)", 1, 30, 2011, 2014),
        seg("Grayson", 1, 20, 2014, 2016, "Dick becomes a spy."),
        seg("Nightwing: Rebirth", None, None, 2016, 2016),
        seg("Nightwing (2016)", 1, 145, 2016, 2026, "Includes Tom Taylor and Bruno Redondo's run from #78."),
    ],
    "harley-quinn": [
        seg("Harley Quinn (2000)", 1, 38, 2000, 2004),
        seg("Harley Quinn (2013)", 0, 30, 2014, 2016, "Amanda Conner and Jimmy Palmiotti's run."),
        seg("Harley Quinn (2016)", 1, 75, 2016, 2020),
        seg("Harley Quinn (2021)", 1, 68, 2021, 2026),
    ],
    # ---------------- Independent ----------------
    "invincible": [seg("Invincible", 1, 144, 2003, 2018, "Robert Kirkman, Cory Walker and Ryan Ottley's complete series.")],
    "walking-dead": [seg("The Walking Dead", 1, 193, 2003, 2019, "Robert Kirkman and Charlie Adlard's complete series.")],
    "saga": [
        seg("Saga", 1, 54, 2012, 2018, "Brian K. Vaughan and Fiona Staples."),
        seg("Saga", 55, 72, 2022, 2025, "Saga returns after a three-year break."),
    ],
    "spawn": [seg("Spawn", 1, 381, 1992, 2026, "Todd McFarlane's series, still going.")],
    "the-boys": [seg("The Boys", 1, 72, 2006, 2012, "Garth Ennis and Darick Robertson's complete series.")],
    # ---------------- Batch two ----------------
    "punisher": [
        seg("The Punisher (1986)", 1, 5, 1986, 1986, "Frank Castle's first limited series."),
        seg("The Punisher (1987)", 1, 104, 1987, 1995),
        seg("The Punisher (1995)", 1, 18, 1995, 1997),
        seg("The Punisher (1998)", 1, 4, 1998, 1999, "The Purgatory limited series.", optional=True),
        seg("The Punisher (2000)", 1, 12, 2000, 2001, "Garth Ennis and Steve Dillon's Welcome Back, Frank."),
        seg("The Punisher (2001)", 1, 37, 2001, 2004),
        seg("The Punisher (2004)", 1, 75, 2004, 2009, "Garth Ennis's Punisher MAX, for adult readers."),
        seg("The Punisher (2009)", 1, 21, 2009, 2010, "Includes Franken-Castle.", optional=True),
        seg("PunisherMAX", 1, 22, 2010, 2012, "Jason Aaron and Steve Dillon, for adult readers."),
        seg("The Punisher (2011)", 1, 16, 2011, 2012, "Greg Rucka's run."),
        seg("The Punisher (2014)", 1, 20, 2014, 2015),
        seg("The Punisher (2016)", 1, 17, 2016, 2017),
        seg("The Punisher", 218, 228, 2017, 2018, "The 2016 series switches to its legacy numbering."),
        seg("The Punisher (2018)", 1, 16, 2018, 2019),
        seg("Punisher (2022)", 1, 12, 2022, 2023),
        seg("Punisher (2023)", 1, 4, 2023, 2024),
        seg("Punisher (2026)", 1, 11, 2026, 2026, "The current series."),
    ],
    "black-panther": [
        seg("Jungle Action", 6, 22, 1973, 1976, "Don McGregor's Panther's Rage (#6 to #18), then Panther vs. the Klan."),
        seg("Black Panther (1977)", 1, 15, 1977, 1979, "Jack Kirby's series."),
        seg("Black Panther (1988)", 1, 4, 1988, 1988),
        seg("Black Panther (1998)", 1, 62, 1998, 2003, "Christopher Priest's run."),
        seg("Black Panther (2005)", 1, 41, 2005, 2008, "Reginald Hudlin's run."),
        seg("Black Panther (2009)", 1, 12, 2009, 2010, "Shuri takes up the mantle."),
        seg("Black Panther (2016)", 1, 18, 2016, 2017, "Ta-Nehisi Coates's run begins."),
        seg("Black Panther", 166, 172, 2017, 2018, "The 2016 series switches to its legacy numbering."),
        seg("Black Panther (2018)", 1, 25, 2018, 2021, "The Intergalactic Empire of Wakanda."),
        seg("Black Panther (2021)", 1, 15, 2021, 2023, "John Ridley's run."),
        seg("Black Panther (2023)", 1, 10, 2023, 2024, "Eve L. Ewing's run."),
    ],
    "she-hulk": [
        seg("The Savage She-Hulk", 1, 25, 1980, 1982, "Jennifer Walters's first series."),
        seg("The Sensational She-Hulk", 1, 60, 1989, 1994, "John Byrne's fourth-wall-breaking run begins."),
        seg("She-Hulk (2004)", 1, 12, 2004, 2005, "Dan Slott's run."),
        seg("She-Hulk (2005)", 1, 38, 2005, 2009),
        seg("She-Hulk (2014)", 1, 12, 2014, 2015, "Charles Soule and Javier Pulido."),
        seg("Hulk (2016)", 1, 11, 2017, 2017, "Mariko Tamaki's series, with Jen as the Hulk."),
        seg("She-Hulk", 159, 163, 2018, 2018, "Continues Hulk (2016) under She-Hulk's legacy numbering."),
        seg("She-Hulk (2022)", 1, 15, 2022, 2023, "Rainbow Rowell's run."),
        seg("Sensational She-Hulk (2023)", 1, 10, 2023, 2024),
    ],
    "ms-marvel": [
        seg("Ms. Marvel (2014)", 1, 19, 2014, 2015, "Kamala Khan's first series, by G. Willow Wilson and Adrian Alphona."),
        seg("Ms. Marvel (2015)", 1, 38, 2015, 2019),
        seg("The Magnificent Ms. Marvel", 1, 18, 2019, 2021, "Saladin Ahmed's run."),
        seg("Ms. Marvel: Beyond the Limit", 1, 5, 2021, 2022),
    ],
    "justice-league": [
        seg("The Brave and the Bold", 28, 30, 1960, 1960, "The Justice League's first appearance."),
        seg("Justice League of America (1960)", 1, 261, 1960, 1987),
        seg("Justice League (1987)", 1, 6, 1987, 1987, "Keith Giffen and J.M. DeMatteis's run begins."),
        seg("Justice League International", 7, 25, 1987, 1989),
        seg("Justice League America", 26, 113, 1989, 1996),
        seg("JLA", 1, 125, 1997, 2006, "Grant Morrison and Howard Porter's relaunch."),
        seg("Justice League of America (2006)", 1, 60, 2006, 2011),
        seg("Justice League (2011)", 1, 52, 2011, 2016, "Geoff Johns and Jim Lee's relaunch."),
        seg("Justice League (2016)", 1, 43, 2016, 2018),
        seg("Justice League (2018)", 1, 75, 2018, 2022, "Starts with Scott Snyder's run."),
        seg("Justice League Unlimited (2024)", 1, 25, 2024, 2026, "Mark Waid's series."),
    ],
    "teen-titans": [
        seg("Teen Titans (1966)", 1, 53, 1966, 1978),
        seg("The New Teen Titans (1980)", 1, 40, 1980, 1984, "Marv Wolfman and George Perez's classic run."),
        seg("Tales of the Teen Titans", 41, 58, 1984, 1985, "From #59 this title only reprints the next series, so this order moves on."),
        seg("The New Teen Titans (1984)", 1, 49, 1984, 1988),
        seg("The New Titans", 50, 130, 1988, 1996),
        seg("Teen Titans (1996)", 1, 24, 1996, 1998, optional=True),
        seg("The Titans (1999)", 1, 50, 1999, 2003),
        seg("Teen Titans (2003)", 1, 100, 2003, 2011, "Geoff Johns's run begins."),
        seg("Titans (2008)", 1, 38, 2008, 2011, optional=True),
        seg("Teen Titans (2011)", 1, 30, 2011, 2014),
        seg("Teen Titans (2014)", 1, 24, 2014, 2016),
        seg("Titans (2016)", 1, 36, 2016, 2019),
        seg("Teen Titans (2016)", 1, 47, 2016, 2021),
        seg("Titans (2023)", 1, 32, 2023, 2026, "Starts with Tom Taylor's run."),
        seg("New Titans (2026)", 33, 42, 2026, 2026, "Titans (2023) under a new name, with the same numbering."),
    ],
    "hellboy": [
        seg("Hellboy: Seed of Destruction", 1, 4, 1994, 1994, "Hellboy's first story, by Mike Mignola and John Byrne."),
        seg("Hellboy: Wake the Devil", 1, 5, 1996, 1996),
        seg("Hellboy: Almost Colossus", 1, 2, 1997, 1997),
        seg("Hellboy: Box Full of Evil", 1, 2, 1999, 1999),
        seg("Hellboy: Conqueror Worm", 1, 4, 2001, 2001),
        seg("Hellboy: The Third Wish", 1, 2, 2002, 2002),
        seg("Hellboy: The Island", 1, 2, 2005, 2005),
        seg("Hellboy: Makoma", 1, 2, 2006, 2006),
        seg("Hellboy: Darkness Calls", 1, 6, 2007, 2007),
        seg("Hellboy: The Crooked Man", 1, 3, 2008, 2008),
        seg("Hellboy: The Wild Hunt", 1, 8, 2008, 2009),
        seg("Hellboy: The Storm", 1, 3, 2010, 2010),
        seg("Hellboy: The Sleeping and the Dead", 1, 2, 2010, 2011),
        seg("Hellboy: The Fury", 1, 3, 2011, 2011),
        seg("Hellboy in Hell", 1, 10, 2012, 2016, "The final chapter of Hellboy's story."),
    ],
    "sandman": [
        seg("The Sandman (1989)", 1, 75, 1989, 1996, "Neil Gaiman's complete series. For adult readers."),
        seg("The Sandman: Overture", 1, 6, 2013, 2015, "A prequel, best read after the main series.", optional=True),
    ],
    "y-the-last-man": [seg("Y: The Last Man", 1, 60, 2002, 2008, "Brian K. Vaughan and Pia Guerra's complete series. For adult readers.")],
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
