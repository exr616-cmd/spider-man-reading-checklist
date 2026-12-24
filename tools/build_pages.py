#!/usr/bin/env python3
"""Build the crawlable per-character reading-order pages from the JSON data.

Run from the repository root:  python3 tools/build_pages.py
It rewrites <id>-reading-order.html for every library, reading-orders.html and sitemap.xml.
"""
import html
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote, quote_plus

from points import resolve as resolve_points

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://comicorders.com"
AMAZON_TAG = "exr616-21"

LIBRARIES = [
    {
        "id": "spider-man", "code": "sm", "group": "Marvel", "theme": ('#A3302B', '#FFFFFF', '#2B3D5E', 'rgba(255,255,255,.08)'), "line": "Peter Parker from Amazing Fantasy #15 to today.", "name": "Spider-Man", "kind": "Hero", "data": "data.json",
        "description": "The Spider-Man reading order: the essential and recommended issues from Amazing Fantasy #15 to today, with a free tracker to check them off.",
        "intro": [
            "Spider-Man first appeared in Amazing Fantasy #15 in 1962, created by Stan Lee and Steve Ditko, and got his own series, The Amazing Spider-Man, the following year. Sixty years of comics later, knowing where to start and what to read next is the hard part.",
            "This order follows Peter Parker's main Marvel continuity in sequence, folding in the spin-off series and crossovers where they fit the story. Entries marked optional can be skipped without losing the thread.",
        ],
        "start": "Start with Amazing Fantasy #15, then read The Amazing Spider-Man from #1. The Lee and Ditko issues, followed by John Romita Sr.'s run, are still the foundation everything else builds on.",
    },
    {
        "id": "ultimate-spider-man", "code": "us", "group": "Marvel", "theme": ('#2E3D5C', '#FFFFFF', '#7A2E2B', 'rgba(0,0,0,.18)'), "line": "The self-contained 2000s run by Bendis and Bagley. A good first read.", "name": "Ultimate Spider-Man", "kind": "Alternate Universe", "data": "ultimate-spider-man-2000s.json",
        "description": "The original 2000s Ultimate Spider-Man reading order by Bendis and Bagley, with a free tracker to check off every issue.",
        "intro": [
            "Ultimate Spider-Man launched in 2000 as a fresh retelling of Peter Parker's story for a new generation, written by Brian Michael Bendis and drawn for its first hundred-plus issues by Mark Bagley.",
            "Because it sits outside Marvel's main continuity, it is one of the easiest places for a new reader to begin: no decades of backstory, just one long, self-contained run.",
        ],
        "start": "Begin with Ultimate Spider-Man #1 and read straight through. Two companion series, Ultimate Marvel Team-Up and Ultimate Six, are listed at the end.",
    },
    {
        "id": "x-men", "code": "xm", "group": "Marvel", "theme": ('#2D4878', '#FFFFFF', '#B3934A', 'rgba(0,0,0,.12)'), "line": "Marvel's mutants, from 1963 through the Claremont era and every spin-off.", "name": "X-Men", "kind": "Team", "data": "x-men.json",
        "description": "The X-Men reading order: the essential and recommended issues from 1963 to today, with a free tracker to check them off as you go.",
        "intro": [
            "The X-Men debuted in 1963 from Stan Lee and Jack Kirby, but the team most readers know began with Giant-Size X-Men #1 in 1975, which introduced Storm, Colossus and Nightcrawler and kicked off Chris Claremont's legendary run on Uncanny X-Men.",
            "With dozens of spin-offs and crossovers, the X-Men are famously hard to read in order. This list puts the core titles and the essential side series into a single path.",
        ],
        "start": "Most readers start at Giant-Size X-Men #1 and the Claremont era of Uncanny X-Men. If you'd like the full history, begin with X-Men #1 (1963).",
    },
    {
        "id": "avengers", "code": "av", "group": "Marvel", "theme": ('#AE8A45', '#000000', '#3C4048', 'rgba(255,255,255,.07)'), "line": "Earth's Mightiest Heroes across every volume and major event.", "name": "Avengers", "kind": "Team", "data": "avengers.json",
        "description": "The Avengers reading order: the essential and recommended issues from 1963 to today, with a free tracker to check them off as you go.",
        "intro": [
            "Earth's Mightiest Heroes first assembled in The Avengers #1 in 1963, by Stan Lee and Jack Kirby, bringing together Iron Man, Thor, Hulk, Ant-Man and the Wasp, with Captain America joining soon after.",
            "Over the decades the team's roster and titles have multiplied. This order follows the main Avengers story across its volumes and major events.",
        ],
        "start": "Start with The Avengers #1 (1963) for the full story, or jump to the beginning of any later volume for a cleaner entry point.",
    },
    {
        "id": "fantastic-four", "code": "ff", "group": "Marvel", "theme": ('#2F6890', '#FFFFFF', '#C3CAD3', 'rgba(0,0,0,.08)'), "line": "Marvel's First Family, starting with the comic that began the Marvel Age.", "name": "Fantastic Four", "kind": "Team", "data": "fantastic-four.json",
        "description": "The Fantastic Four reading order: the essential and recommended issues from 1961 to today, with a free tracker to check them off as you go.",
        "intro": [
            "Fantastic Four #1, by Stan Lee and Jack Kirby in 1961, is the comic that started the Marvel Age. Lee and Kirby's run that followed introduced Doctor Doom, the Silver Surfer, Galactus and much of the Marvel Universe.",
            "This order follows Marvel's First Family from that first issue through every volume since.",
        ],
        "start": "Start with Fantastic Four #1 (1961). The first hundred-odd issues by Lee and Kirby are essential reading for any Marvel fan.",
    },
    {
        "id": "daredevil", "code": "dd", "group": "Marvel", "theme": ('#7B2026', '#FFFFFF', '#2A2223', 'rgba(255,255,255,.06)'), "line": "Matt Murdock, from Lee and Everett through Frank Miller and beyond.", "name": "Daredevil", "kind": "Hero", "data": "daredevil.json",
        "description": "The Daredevil reading order: the essential and recommended issues from 1964 to today, with a free tracker to check them off as you go.",
        "intro": [
            "Daredevil #1 arrived in 1964, created by Stan Lee and Bill Everett. The character was redefined by Frank Miller's run in the late 1970s and early 1980s, and his story Born Again remains one of the most acclaimed in comics.",
            "This order follows Matt Murdock through every volume of his series and the key stories around them.",
        ],
        "start": "Start with Daredevil #1 (1964), or begin with Frank Miller's run if you'd like to dive straight into the stories that made the character famous.",
    },
    {
        "id": "batman", "code": "bm", "group": "DC", "theme": ('#2A2D34', '#F1D77A', '#7E7046', 'rgba(0,0,0,.14)'), "line": "Batman in collected editions, from Year One to City of Bane, in story order.", "name": "Batman", "kind": "DC hero",
        "publisher": "DC", "unit": "books", "data": "batman.json",
        "credit": ('This order follows <a href="https://dc.fandom.com/wiki/User:MrBlonde267/Batman_Trade_Reading_Order" rel="noopener">'
                   'MrBlonde267\'s Batman Trade Reading Order</a> on the DC Database, used under '
                   '<a href="https://creativecommons.org/licenses/by-sa/3.0/" rel="noopener">CC BY-SA</a>. '
                   'This reading order is shared under the same licence.'),
        "description": "The Batman reading order in collected editions: every main Batman book from Year One to City of Bane, in story order, with a free tracker.",
        "intro": [
            "Batman first appeared in Detective Comics #27 in 1939. Most readers today read him in collected editions, the books that gather a run of issues into one story, so this order lists those books rather than single issues.",
            "The books are in the order the story happens, not the order they came out, so stories set early in his career, like The Long Halloween, come first. Three alternate-universe classics are at the end.",
        ],
        "start": "Start with Batman: Year One. It's four issues, it tells you who Batman and Jim Gordon are, and almost everything after it builds on it. Then read The Long Halloween and Dark Victory.",
    },
    {
        "id": "wolverine", "code": "wv", "group": "Marvel", "publisher": "Marvel", "theme": ('#B8942F', '#000000', '#24324F', 'rgba(255,255,255,.07)'),
        "line": "Logan's solo series, from the 1982 limited series to Wolverine (2024).", "name": 'Wolverine', "kind": 'Marvel hero', "data": "wolverine.json",
        "description": "The Wolverine reading order: every issue of Logan's main solo series, from the 1982 limited series to today, with a free tracker.",
        "intro": ["Wolverine first appeared in The Incredible Hulk #180 and #181 in 1974 and became the X-Men's breakout star. His first solo story, the 1982 limited series by Chris Claremont and Frank Miller, is still one of his best.", "This order follows his main solo series volume by volume. It doesn't include his many appearances in X-Men books; see the X-Men reading order for those."],
        "start": "Start with the 1982 limited series. It's four issues, it reads on its own, and it set up everything about the character that followed.",
    },
    {
        "id": "deadpool", "code": "dp", "group": "Marvel", "publisher": "Marvel", "theme": ('#8E2A2A', '#FFFFFF', '#1F1F22', 'rgba(255,255,255,.06)'),
        "line": "Wade Wilson's solo series, from The Circle Chase to Wade Wilson: Deadpool.", "name": 'Deadpool', "kind": 'Marvel hero', "data": "deadpool.json",
        "description": "The Deadpool reading order: every issue of Deadpool's main solo series, from 1993 to today, with a free tracker.",
        "intro": ['Deadpool first appeared in The New Mutants #98 in 1991 as a villain. His 1997 series by Joe Kelly turned him into the fourth-wall-breaking antihero fans know today.', "This order follows his solo series volume by volume, including Cable & Deadpool, which is as much his book as anyone's."],
        "start": "Start with Deadpool (1997) #1. Joe Kelly's run defined the character's voice. For something more recent, Gerry Duggan's Deadpool (2012) #1 is a good jumping-on point.",
    },
    {
        "id": "iron-man", "code": "im", "group": "Marvel", "publisher": "Marvel", "theme": ('#9C2F2A', '#FFFFFF', '#7A6230', 'rgba(0,0,0,.14)'),
        "line": "Tony Stark's solo series, from Tales of Suspense #39 to Iron Man (2026).", "name": 'Iron Man', "kind": 'Marvel hero', "data": "iron-man.json",
        "description": "The Iron Man reading order: every issue of Tony Stark's main solo series, from Tales of Suspense #39 in 1963 to today, with a free tracker.",
        "intro": ["Iron Man first appeared in Tales of Suspense #39 in 1963 and got his own series in 1968. Six decades later, he's had more volumes and relaunches than almost any other Marvel hero.", 'This order follows his solo series volume by volume, including the legacy-numbered issues that tie the volumes together.'],
        "start": "Start with Iron Man (1968) #120 for Demon in a Bottle, or with Iron Man (2005) #1 for Warren Ellis and Adi Granov's Extremis, the story the first film borrowed from.",
    },
    {
        "id": "captain-america", "code": "ca", "group": "Marvel", "publisher": "Marvel", "theme": ('#2E4A7D', '#FFFFFF', '#8C2F2C', 'rgba(0,0,0,.14)'),
        "line": "Steve Rogers's solo series, from Tales of Suspense #59 to Captain America (2025).", "name": 'Captain America', "kind": 'Marvel hero', "data": "captain-america.json",
        "description": "The Captain America reading order: every issue of Captain America's main solo series, from his 1964 return to today, with a free tracker.",
        "intro": ['Captain America first appeared in 1941. After being revived in Avengers #4 in 1964, he got his own stories in Tales of Suspense, which became Captain America with #100 in 1968.', 'This order follows his main series from that point, volume by volume, including Captain America: Reborn and the legacy-numbered issues.'],
        "start": "Start with Ed Brubaker's run in Captain America (2004) #1. It introduces the Winter Soldier and is the best modern starting point.",
    },
    {
        "id": "thor", "code": "th", "group": "Marvel", "publisher": "Marvel", "theme": ('#3D5B86', '#FFFFFF', '#5E626B', 'rgba(255,255,255,.07)'),
        "line": 'The God of Thunder, from Journey into Mystery #83 to Thor (2026).', "name": 'Thor', "kind": 'Marvel hero', "data": "thor.json",
        "description": "The Thor reading order: every issue of Thor's main solo series, from Journey into Mystery #83 in 1962 to today, with a free tracker.",
        "intro": ['Thor first appeared in Journey into Mystery #83 in 1962, created by Stan Lee, Larry Lieber and Jack Kirby. The book became Thor with #126 and has run, in one volume or another, ever since.', "This order follows the main series volume by volume, including Jane Foster's time as Thor."],
        "start": "Start with Walt Simonson's run from Thor (1966) #337, or with Jason Aaron's Thor: God of Thunder #1 for a modern starting point.",
    },
    {
        "id": "hulk", "code": "hk", "group": "Marvel", "publisher": "Marvel", "theme": ('#4B6B37', '#FFFFFF', '#4E3A5C', 'rgba(255,255,255,.07)'),
        "line": "Bruce Banner's series, from The Incredible Hulk #1 to Infernal Hulk.", "name": 'Hulk', "kind": 'Marvel hero', "data": "hulk.json",
        "description": "The Hulk reading order: every issue of the Hulk's main solo series, from The Incredible Hulk #1 in 1962 to today, with a free tracker.",
        "intro": ['The Hulk first appeared in The Incredible Hulk #1 in 1962. After six issues his series was cancelled, and he moved to Tales to Astonish until the book was renamed after him in 1968.', "This order follows Bruce Banner's main series volume by volume, from the beginning to the current run."],
        "start": "Start with Al Ewing's The Immortal Hulk #1. It's widely considered one of the best Hulk stories ever told, and it works as a fresh start.",
    },
    {
        "id": "venom", "code": "ve", "group": "Marvel", "publisher": "Marvel", "theme": ('#1E1E22', '#FFFFFF', '#6A7079', 'rgba(0,0,0,.12)'),
        "line": "The symbiote's series, from Lethal Protector to Venom (2026).", "name": 'Venom', "kind": 'Marvel antihero', "data": "venom.json",
        "description": "The Venom reading order: every issue of Venom's main solo series, from Lethal Protector to today, with a free tracker.",
        "intro": ['Venom first appeared in full in The Amazing Spider-Man #300 in 1988 and got the first of many limited series in 1993. Eddie Brock, Flash Thompson and others have worn the symbiote since.', "This order follows Venom's main series volume by volume, starting with Lethal Protector."],
        "start": "Start with Donny Cates's Venom (2018) #1. It reinvents the symbiote's history and needs no background.",
    },
    {
        "id": "moon-knight", "code": "mk", "group": "Marvel", "publisher": "Marvel", "theme": ('#D9D6CC', '#000000', '#23262E', 'rgba(255,255,255,.06)'),
        "line": "Marc Spector's series, from Moon Knight (1980) to Marc Spector: Moon Knight (2026).", "name": 'Moon Knight', "kind": 'Marvel hero', "data": "moon-knight.json",
        "description": "The Moon Knight reading order: every issue of Moon Knight's main solo series, from 1980 to today, with a free tracker.",
        "intro": ["Moon Knight first appeared in Werewolf by Night #32 in 1975 and got his own series in 1980. He's been relaunched many times since, often by some of Marvel's most inventive creators.", 'This order follows his solo series volume by volume, including the legacy-numbered issues #188 to #200.'],
        "start": "Start with Warren Ellis and Declan Shalvey's Moon Knight (2014) #1. The first six issues are self-contained and a perfect introduction.",
    },
    {
        "id": "miles-morales", "code": "mm", "group": "Marvel", "publisher": "Marvel", "theme": ('#1F1F22', '#E2574C', '#7A2A2A', 'rgba(0,0,0,.15)'),
        "line": 'Miles Morales as Spider-Man, from Ultimate Comics: Spider-Man to Miles Morales: Spider-Man (2026).', "name": 'Miles Morales', "kind": 'Marvel hero', "data": "miles-morales.json",
        "description": "The Miles Morales reading order: every issue of Miles Morales's Spider-Man series, from 2011 to today, with a free tracker.",
        "intro": ['Miles Morales first appeared in Ultimate Fallout #4 in 2011, created by Brian Michael Bendis and Sara Pichelli, and took over as Spider-Man in the Ultimate Universe. He later joined the main Marvel Universe.', 'This order follows his series in publication order, including the Spider-Men crossovers with Peter Parker.'],
        "start": "Start with Ultimate Comics: Spider-Man (2011) #1. Bendis and Pichelli's first arc tells Miles's origin from the beginning.",
    },
    {
        "id": "superman", "code": "su", "group": "DC", "publisher": "DC", "theme": ('#A63330', '#FFFFFF', '#33599A', 'rgba(255,255,255,.07)'),
        "line": 'The Superman title, from Superman #1 in 1939 to Superman (2023).', "name": 'Superman', "kind": 'DC hero', "data": "superman.json",
        "description": 'The Superman reading order: every issue of the Superman comic, from 1939 to today, with a free tracker.',
        "intro": ['Superman first appeared in Action Comics #1 in 1938, the comic that started the superhero genre, and got his own title a year later.', "This order follows the Superman title volume by volume. Action Comics and The Adventures of Superman ran alongside it for decades and aren't included yet."],
        "start": "Start with Superman (1987) #1 for John Byrne's modern reboot, or with Superman (2016) #1 for a newer, family-centred starting point.",
    },
    {
        "id": "wonder-woman", "code": "ww", "group": "DC", "publisher": "DC", "theme": ('#B08A3C', '#000000', '#7E2A2D', 'rgba(0,0,0,.14)'),
        "line": "Diana's series, from Wonder Woman #1 in 1942 to Wonder Woman (2023).", "name": 'Wonder Woman', "kind": 'DC hero', "data": "wonder-woman.json",
        "description": "The Wonder Woman reading order: every issue of Wonder Woman's own series, from 1942 to today, with a free tracker.",
        "intro": ['Wonder Woman first appeared in All Star Comics #8 in 1941, created by William Moulton Marston and H.G. Peter, and got her own series in 1942.', 'This order follows that series volume by volume, including the legacy-numbered runs at #600 and #750.'],
        "start": "Start with George Perez's Wonder Woman (1987) #1, the reboot that defined the modern Diana, or with Greg Rucka's Wonder Woman (2016) #1.",
    },
    {
        "id": "flash", "code": "fl", "group": "DC", "publisher": "DC", "theme": ('#A8302A', '#FFFFFF', '#A88834', 'rgba(0,0,0,.14)'),
        "line": 'Barry Allen and Wally West, from Showcase #4 to The Flash (2023).', "name": 'The Flash', "kind": 'DC hero', "data": "flash.json",
        "description": "The Flash reading order: every issue of the Flash's main series, from Barry Allen's debut in 1956 to today, with a free tracker.",
        "intro": ["Barry Allen's debut in Showcase #4 in 1956 launched the Silver Age of comics. His series picked up the numbering of the 1940s Flash Comics at #105.", "This order follows the Flash's main series volume by volume, through Wally West's long run and Barry's return."],
        "start": "Start with Mark Waid's run on The Flash (1987) from #62, or with Joshua Williamson's The Flash (2016) #1 for a modern starting point.",
    },
    {
        "id": "green-lantern", "code": "gl", "group": "DC", "publisher": "DC", "theme": ('#2F6B45', '#FFFFFF', '#1F2622', 'rgba(255,255,255,.06)'),
        "line": "Hal Jordan's series, from Showcase #22 to Green Lantern (2023).", "name": 'Green Lantern', "kind": 'DC hero', "data": "green-lantern.json",
        "description": "The Green Lantern reading order: every issue of Green Lantern's main series, from Hal Jordan's debut in 1959 to today, with a free tracker.",
        "intro": ['Hal Jordan first appeared in Showcase #22 in 1959 and got his own series the following year. Kyle Rayner carried the title through the 1990s before Geoff Johns brought Hal back in Green Lantern: Rebirth.', 'This order follows the main Green Lantern series volume by volume.'],
        "start": "Start with Green Lantern: Rebirth #1. It brings Hal back and begins Geoff Johns's saga, one of the most popular runs of the 2000s.",
    },
    {
        "id": "nightwing", "code": "nw", "group": "DC", "publisher": "DC", "theme": ('#2F5F99', '#FFFFFF', '#1C1E24', 'rgba(255,255,255,.06)'),
        "line": "Dick Grayson's solo series, from the 1995 limited series to Nightwing (2016).", "name": 'Nightwing', "kind": 'DC hero', "data": "nightwing.json",
        "description": "The Nightwing reading order: every issue of Dick Grayson's solo series as Nightwing, from 1995 to today, with a free tracker.",
        "intro": ['Dick Grayson was the first Robin and became Nightwing in Tales of the Teen Titans #44 in 1984. His first solo series as Nightwing came in 1995.', 'This order follows his solo series volume by volume, including his time as a spy in Grayson.'],
        "start": "Start with Tom Taylor and Bruno Redondo's run from Nightwing (2016) #78. It's a fresh start and one of DC's best recent runs.",
    },
    {
        "id": "harley-quinn", "code": "hq", "group": "DC", "publisher": "DC", "theme": ('#A3343A', '#FFFFFF', '#2A2A2E', 'rgba(255,255,255,.06)'),
        "line": "Harley's solo series, from Harley Quinn (2000) to Harley Quinn (2021).", "name": 'Harley Quinn', "kind": 'DC antihero', "data": "harley-quinn.json",
        "description": "The Harley Quinn reading order: every issue of Harley Quinn's solo series, from 2000 to today, with a free tracker.",
        "intro": ['Harley Quinn first appeared in Batman: The Animated Series in 1992 and joined the comics a year later. Her first solo series launched in 2000.', 'This order follows her solo series volume by volume.'],
        "start": "Start with Harley Quinn (2013) #0 for Amanda Conner and Jimmy Palmiotti's run, which made her a star in her own right.",
    },
    {
        "id": "invincible", "code": "in", "group": "Independent", "publisher": "Image", "theme": ('#C9A23D', '#000000', '#2F5E8A', 'rgba(0,0,0,.12)'),
        "line": "Mark Grayson's complete story, all 144 issues.", "name": 'Invincible', "kind": 'Image series', "data": "invincible.json",
        "description": "The Invincible reading order: all 144 issues of Robert Kirkman's Invincible, from 2003 to 2018, with a free tracker.",
        "intro": ["Invincible ran for 144 issues from 2003 to 2018, written by Robert Kirkman and drawn by Cory Walker and Ryan Ottley. It follows Mark Grayson, the teenage son of the world's most powerful superhero.", "It's one complete series, so the reading order is simply issue #1 to #144."],
        "start": 'Start with Invincible #1 and read straight through.',
    },
    {
        "id": "walking-dead", "code": "wd", "group": "Independent", "publisher": "Image", "theme": ('#3E4A33', '#FFFFFF', '#6B5E4A', 'rgba(0,0,0,.12)'),
        "line": "Rick Grimes's complete story, all 193 issues.", "name": 'The Walking Dead', "kind": 'Image series', "data": "walking-dead.json",
        "description": 'The Walking Dead reading order: all 193 issues of the comic, from 2003 to 2019, with a free tracker.',
        "intro": ["The Walking Dead ran for 193 issues from 2003 to 2019, written by Robert Kirkman and drawn by Charlie Adlard after Tony Moore's first six issues. It inspired the TV series but goes its own way.", "It's one complete series, so the reading order is simply issue #1 to #193."],
        "start": 'Start with The Walking Dead #1 and read straight through. The final issue, #193, was a surprise ending that the series had kept secret.',
    },
    {
        "id": "saga", "code": "sa", "group": "Independent", "publisher": "Image", "theme": ('#8A3E57', '#FFFFFF', '#2D2A3E', 'rgba(255,255,255,.07)'),
        "line": "Brian K. Vaughan and Fiona Staples's space opera, from #1.", "name": 'Saga', "kind": 'Image series', "data": "saga.json",
        "description": "The Saga reading order: every issue of Brian K. Vaughan and Fiona Staples's Saga, from 2012 to #72, with a free tracker.",
        "intro": ['Saga is a space opera about a family on the run, written by Brian K. Vaughan and drawn by Fiona Staples. It launched in 2012, paused after #54 in 2018 and returned in 2022.', "It's one ongoing series, so the reading order is simply issue #1 onward. Saga is for adult readers."],
        "start": 'Start with Saga #1 and read straight through.',
    },
    {
        "id": "spawn", "code": "sp", "group": "Independent", "publisher": "Image", "theme": ('#7E1F1F', '#FFFFFF', '#151515', 'rgba(255,255,255,.05)'),
        "line": "Todd McFarlane's series, from #1 in 1992 to #381.", "name": 'Spawn', "kind": 'Image series', "data": "spawn.json",
        "description": 'The Spawn reading order: every issue of Spawn, from 1992 to #381, with a free tracker.',
        "intro": ['Spawn launched in 1992 as one of the first Image Comics titles, created by Todd McFarlane. It became the longest-running creator-owned superhero comic.', 'This order lists the main Spawn series from #1 to #381.'],
        "start": 'Start with Spawn #1 and read straight through.',
    },
    {
        "id": "the-boys", "code": "tb", "group": "Independent", "publisher": "Dynamite", "theme": ('#1E1E1E', '#FFFFFF', '#6E2626', 'rgba(0,0,0,.15)'),
        "line": "Garth Ennis and Darick Robertson's complete series, all 72 issues.", "name": 'The Boys', "kind": 'Independent series', "data": "the-boys.json",
        "description": "The Boys reading order: all 72 issues of Garth Ennis and Darick Robertson's The Boys, from 2006 to 2012, with a free tracker.",
        "intro": ['The Boys ran for 72 issues from 2006 to 2012, written by Garth Ennis and drawn mostly by Darick Robertson. It inspired the TV series, but the comic is darker and goes further.', "It's one complete series, so the reading order is simply issue #1 to #72. The Boys is for adult readers."],
        "start": 'Start with The Boys #1 and read straight through.',
    },
    {
        "id": "punisher", "code": "pu", "group": "Marvel", "publisher": "Marvel", "theme": ('#ECEAE2', '#000000', '#33402F', 'rgba(255,255,255,.06)'),
        "line": "Frank Castle's solo series, from the 1986 limited series to Punisher (2026).", "name": 'The Punisher', "kind": 'Marvel antihero', "data": "punisher.json",
        "description": "The Punisher reading order: every issue of Frank Castle's main solo series, from 1986 to today, with a free tracker.",
        "intro": ["The Punisher first appeared in The Amazing Spider-Man #129 in 1974 as a villain, and got his first limited series in 1986. Garth Ennis's runs from 2000 onward are widely seen as the definitive take.", "This order follows his main solo series volume by volume. Two of them, Garth Ennis's Punisher MAX and Jason Aaron's PunisherMAX, are for adult readers."],
        "start": "Start with Garth Ennis and Steve Dillon's The Punisher (2000) #1, known as Welcome Back, Frank.",
    },
    {
        "id": "black-panther", "code": "bp", "group": "Marvel", "publisher": "Marvel", "theme": ('#4B3A6B', '#FFFFFF', '#1C1B22', 'rgba(255,255,255,.06)'),
        "line": "T'Challa's series, from Jungle Action to Black Panther (2023).", "name": 'Black Panther', "kind": 'Marvel hero', "data": "black-panther.json",
        "description": "The Black Panther reading order: every issue of Black Panther's main solo series, from Jungle Action in 1973 to Black Panther (2023), with a free tracker.",
        "intro": ["Black Panther first appeared in Fantastic Four #52 in 1966, created by Stan Lee and Jack Kirby. His first solo stories came in Jungle Action, where Don McGregor's Panther's Rage is often called Marvel's first graphic novel.", "This order follows his solo series volume by volume. It skips his 2011 to 2012 stories, which ran under Daredevil's numbering."],
        "start": "Start with Christopher Priest's Black Panther (1998) #1, or with Ta-Nehisi Coates's Black Panther (2016) #1 for a modern starting point.",
    },
    {
        "id": "she-hulk", "code": "sh", "group": "Marvel", "publisher": "Marvel", "theme": ('#5F8238', '#FFFFFF', '#5C4470', 'rgba(255,255,255,.07)'),
        "line": "Jennifer Walters's series, from The Savage She-Hulk to Sensational She-Hulk (2023).", "name": 'She-Hulk', "kind": 'Marvel hero', "data": "she-hulk.json",
        "description": "The She-Hulk reading order: every issue of She-Hulk's solo series, from 1980 to Sensational She-Hulk (2023), with a free tracker.",
        "intro": ["She-Hulk first appeared in The Savage She-Hulk #1 in 1980, created by Stan Lee and John Buscema. John Byrne's Sensational She-Hulk gave her the comedic, fourth-wall-breaking voice she's known for.", "This order follows her solo series volume by volume, including Mariko Tamaki's Hulk series starring Jen."],
        "start": "Start with Dan Slott's She-Hulk (2004) #1. It's funny, self-contained and sets up her job as a superhuman lawyer.",
    },
    {
        "id": "ms-marvel", "code": "ms", "group": "Marvel", "publisher": "Marvel", "theme": ('#2E4C8A', '#FFFFFF', '#9E3B35', 'rgba(0,0,0,.14)'),
        "line": "Kamala Khan's series, from Ms. Marvel (2014) to Beyond the Limit.", "name": 'Ms. Marvel', "kind": 'Marvel hero', "data": "ms-marvel.json",
        "description": "The Ms. Marvel reading order: every issue of Kamala Khan's solo series, from 2014 to Ms. Marvel: Beyond the Limit, with a free tracker.",
        "intro": ['Kamala Khan became Ms. Marvel in 2014, created by Sana Amanat, G. Willow Wilson and Adrian Alphona. Her first series was a critical and sales hit and led to the Disney+ show.', 'This order follows her solo series in publication order.'],
        "start": 'Start with Ms. Marvel (2014) #1 and read straight through.',
    },
    {
        "id": "justice-league", "code": "jl", "group": "DC", "publisher": "DC", "theme": ('#1F3B6E', '#FFFFFF', '#858A93', 'rgba(0,0,0,.1)'),
        "line": "DC's flagship team, from The Brave and the Bold #28 to Justice League Unlimited.", "name": 'Justice League', "kind": 'DC team', "data": "justice-league.json",
        "description": "The Justice League reading order: every issue of the Justice League's main series, from 1960 to today, with a free tracker.",
        "intro": ['The Justice League first appeared in The Brave and the Bold #28 in 1960, created by Gardner Fox and Mike Sekowsky, and got its own series months later.', "This order follows the team's main series volume by volume, including the Justice League International years."],
        "start": "Start with Grant Morrison and Howard Porter's JLA #1, or with Keith Giffen and J.M. DeMatteis's Justice League (1987) #1 for something funnier.",
    },
    {
        "id": "teen-titans", "code": "tt", "group": "DC", "publisher": "DC", "theme": ('#3E2E6B', '#FFFFFF', '#A88A3E', 'rgba(0,0,0,.12)'),
        "line": "The Titans' main series, from Teen Titans (1966) to New Titans (2026).", "name": 'Teen Titans', "kind": 'DC team', "data": "teen-titans.json",
        "description": "The Teen Titans reading order: every issue of the Teen Titans' and Titans' main series, from 1966 to today, with a free tracker.",
        "intro": ["The Teen Titans first teamed up in The Brave and the Bold #54 in 1964 and got their own series in 1966. Marv Wolfman and George Perez's New Teen Titans made them one of DC's biggest books in the 1980s.", "This order follows the team's main series in publication order. Some volumes ran at the same time; they're listed one after the other."],
        "start": 'Start with The New Teen Titans (1980) #1. The Judas Contract, in Tales of the Teen Titans #42 to #44, is the high point.',
    },
    {
        "id": "hellboy", "code": "hb", "group": "Independent", "publisher": "Dark Horse", "theme": ('#8C2E1F', '#FFFFFF', '#2B2420', 'rgba(255,255,255,.06)'),
        "line": "Mike Mignola's main Hellboy stories, from Seed of Destruction to Hellboy in Hell.", "name": 'Hellboy', "kind": 'Dark Horse series', "data": "hellboy.json",
        "description": "The Hellboy reading order: every issue of Mike Mignola's main Hellboy stories, from Seed of Destruction to Hellboy in Hell, with a free tracker.",
        "intro": ['Hellboy was created by Mike Mignola and first appeared in 1993. His story is told across a series of limited series and one-shots, ending with Hellboy in Hell.', "This order lists the main limited series in publication order. It doesn't include the one-shots or the B.P.R.D. books."],
        "start": "Start with Seed of Destruction. It's four issues and introduces everything.",
    },
    {
        "id": "sandman", "code": "sd", "group": "DC", "publisher": "DC", "theme": ('#1B1B22', '#E9E2CF', '#3A3550', 'rgba(255,255,255,.07)'),
        "line": "Neil Gaiman's complete series, all 75 issues, plus Overture.", "name": 'The Sandman', "kind": 'DC Vertigo series', "data": "sandman.json",
        "description": "The Sandman reading order: all 75 issues of Neil Gaiman's The Sandman, from 1989 to 1996, plus the Overture prequel, with a free tracker.",
        "intro": ['The Sandman ran for 75 issues from 1989 to 1996, written by Neil Gaiman and drawn by a rotating team of artists. It follows Dream of the Endless and became one of the most acclaimed comics ever published.', "It's one complete series, so the reading order is simply issue #1 to #75. Overture, a later prequel, is listed after it as optional. The Sandman is for adult readers."],
        "start": 'Start with The Sandman #1. If the first few issues feel more like horror than you expected, keep going: the series widens out from there.',
    },
    {
        "id": "y-the-last-man", "code": "yl", "group": "DC", "publisher": "DC", "theme": ('#A33A2F', '#FFFFFF', '#D3CEC3', 'rgba(0,0,0,.08)'),
        "line": "Brian K. Vaughan and Pia Guerra's complete series, all 60 issues.", "name": 'Y: The Last Man', "kind": 'DC Vertigo series', "data": "y-the-last-man.json",
        "description": 'The Y: The Last Man reading order: all 60 issues, from 2002 to 2008, with a free tracker.',
        "intro": ['Y: The Last Man ran for 60 issues from 2002 to 2008, written by Brian K. Vaughan and drawn by Pia Guerra. It follows Yorick Brown, the last man alive after a plague kills every other male mammal.', "It's one complete series, so the reading order is simply issue #1 to #60. It's for adult readers."],
        "start": 'Start with Y: The Last Man #1 and read straight through.',
    },
]

MINUTES_PER_ISSUE = 10


def reading_time(count):
    hours = count * MINUTES_PER_ISSUE / 60
    if hours < 1:
        return "Under an hour"
    if hours < 10:
        return f"About {hours:.0f} hours" if round(hours) != 1 else "About an hour"
    return f"About {round(hours, -1 if hours >= 100 else 0):,.0f} hours"


def issue_total(items):
    return sum(int(x.get("issueCount") or 1) for x in items)


def unit(lib):
    return lib.get("unit", "issues")


def publisher(lib):
    return lib.get("publisher", "Marvel")


# "Where to start" guides. Each pick lists the issues, why it matters, an Amazon search and
# (when the issue is in the reading order) the tracker entry to jump to.
GUIDES = {
    "spider-man": {
        "title": "Where to start reading Spider-Man",
        "description": "The ten best places to start reading Spider-Man comics, in publication order, with links to buy each story and track it issue by issue.",
        "lead": "Sixty years of Spider-Man comics is a lot. These ten stories are the best way in: read them in this order and you'll know Peter Parker, his world and his greatest villains.",
        "short": "Start with Amazing Fantasy #15 and the first issues of The Amazing Spider-Man. If you'd rather begin somewhere modern and self-contained, start Ultimate Spider-Man #1 instead.",
        "picks": [
            {"name": "Amazing Fantasy #15 and the Lee and Ditko years", "issues": "Amazing Fantasy #15, The Amazing Spider-Man #1 to #38", "year": "1962 to 1966",
             "by": "Stan Lee and Steve Ditko", "query": "Amazing Spider-Man Lee Ditko collection", "track": "sp-0001",
             "why": "Where it all begins: the spider bite, Uncle Ben and the lesson about power and responsibility. Most of Spider-Man's classic villains debut here, and the stories still hold up."},
            {"name": "The Master Planner saga", "issues": "The Amazing Spider-Man #31 to #33", "year": "1965 to 1966",
             "by": "Stan Lee and Steve Ditko", "query": "Amazing Spider-Man Master Planner", "track": "sp-0059",
             "why": "The high point of the Ditko era. Issue #33's sequence of Peter trapped under tons of machinery is one of the most famous moments in comics."},
            {"name": "The Night Gwen Stacy Died", "issues": "The Amazing Spider-Man #121 and #122", "year": "1973",
             "by": "Gerry Conway and Gil Kane", "query": "Night Gwen Stacy Died", "track": "sp-0131",
             "why": "A two-part story that changed superhero comics for good. It's the moment Spider-Man's world stopped being safe."},
            {"name": "Nothing Can Stop the Juggernaut", "issues": "The Amazing Spider-Man #229 and #230", "year": "1982",
             "by": "Roger Stern and John Romita Jr.", "query": "Nothing Can Stop the Juggernaut Spider-Man", "track": "sp-0166",
             "why": "Spider-Man against an enemy he can't possibly beat, and refuses to stop fighting anyway. A perfect short read."},
            {"name": "The Death of Jean DeWolff", "issues": "Peter Parker, The Spectacular Spider-Man #107 to #110", "year": "1985 to 1986",
             "by": "Peter David and Rich Buckler", "query": "Death of Jean DeWolff Spider-Man", "track": "sp-0204",
             "why": "A dark crime story that tests where Spider-Man draws the line, with Daredevil as his conscience."},
            {"name": "Kraven's Last Hunt", "issues": "Six parts across Web of Spider-Man, The Amazing Spider-Man and The Spectacular Spider-Man", "year": "1987",
             "by": "J.M. DeMatteis and Mike Zeck", "query": "Kraven's Last Hunt", "track": None,
             "why": "Often named the best Spider-Man story ever. It isn't part of this reading order's main path, but it reads perfectly on its own."},
            {"name": "The arrival of Venom", "issues": "The Amazing Spider-Man #298 to #300", "year": "1988",
             "by": "David Michelinie and Todd McFarlane", "query": "Amazing Spider-Man 300 Venom", "track": "sp-0214",
             "why": "Todd McFarlane's art redefined how Spider-Man looks, and issue #300 gives Venom his full debut."},
            {"name": "J. Michael Straczynski's run", "issues": "The Amazing Spider-Man Vol. 2 #30 onward", "year": "2001",
             "by": "J. Michael Straczynski and John Romita Jr.", "query": "Amazing Spider-Man Straczynski Romita", "track": "sp-0294",
             "why": "A fresh start for a new century, with Peter working as a teacher and a new mystery about where his powers came from. A good jumping-on point if the older issues feel dated."},
            {"name": "Spider-Man: Blue", "issues": "Six issues", "year": "2002 to 2003",
             "by": "Jeph Loeb and Tim Sale", "query": "Spider-Man Blue Loeb Sale", "track": "sp-0358",
             "why": "Peter looks back on falling in love with Gwen Stacy. A gentle, beautiful book, and a great way to feel the classic era without reading every issue."},
            {"name": "Dying Wish and Superior Spider-Man", "issues": "The Amazing Spider-Man #698 to #700, then Superior Spider-Man #1 onward", "year": "2012 to 2013",
             "by": "Dan Slott and others", "query": "Superior Spider-Man", "track": "sp-0654",
             "why": "The boldest twist in years: Doctor Octopus takes over Peter's life. Divisive when it came out, now a modern favourite."},
        ],
        "fresh": ("ultimate-spider-man", "Prefer a clean start? Ultimate Spider-Man retells Peter's story from the beginning, with no backstory needed."),
    },
    "x-men": {
        "title": "Where to start reading X-Men",
        "description": "The ten best places to start reading X-Men comics, in publication order, with links to buy each story and track it issue by issue.",
        "lead": "The X-Men have the most tangled history in comics, but you don't need to read all of it. These ten stories, read in this order, cover the characters and moments everything else builds on.",
        "short": "Start with Giant-Size X-Men #1 and Chris Claremont's run on Uncanny X-Men from #94. For a modern starting point, try Astonishing X-Men #1 from 2004.",
        "picks": [
            {"name": "The original X-Men", "issues": "X-Men #1", "year": "1963",
             "by": "Stan Lee and Jack Kirby", "query": "X-Men Lee Kirby Masterworks", "track": "x-men-00001",
             "why": "Professor X, his first five students and Magneto. The early issues are of their time, but issue #1 sets up the idea that drives every X-Men story since."},
            {"name": "Giant-Size X-Men #1", "issues": "Giant-Size X-Men #1", "year": "1975",
             "by": "Len Wein and Dave Cockrum", "query": "Giant-Size X-Men 1", "track": "x-men-00002",
             "why": "The new, international team: Storm, Colossus, Nightcrawler and Wolverine. This is where the modern X-Men begin."},
            {"name": "The Dark Phoenix Saga", "issues": "Uncanny X-Men #129 to #137", "year": "1980",
             "by": "Chris Claremont and John Byrne", "query": "X-Men Dark Phoenix Saga", "track": "x-men-00151",
             "why": "Jean Grey's transformation and its consequences. The most famous X-Men story, and the peak of Claremont and Byrne's partnership."},
            {"name": "Days of Future Past", "issues": "Uncanny X-Men #141 and #142", "year": "1981",
             "by": "Chris Claremont and John Byrne", "query": "X-Men Days of Future Past", "track": "x-men-00163",
             "why": "A two-issue glimpse of a dark future for mutants. Short, tight and endlessly influential."},
            {"name": "God Loves, Man Kills", "issues": "Marvel Graphic Novel #5", "year": "1982",
             "by": "Chris Claremont and Brent Anderson", "query": "X-Men God Loves Man Kills", "track": "x-men-00194",
             "why": "A standalone story about prejudice that shows exactly why the X-Men matter. A great single-volume read."},
            {"name": "Wolverine", "issues": "Wolverine #1 to #4 (limited series)", "year": "1982",
             "by": "Chris Claremont and Frank Miller", "query": "Wolverine Claremont Miller", "track": None,
             "why": "The story that made Wolverine a star, set in Japan. It isn't part of this reading order's main path, but it reads perfectly on its own."},
            {"name": "Age of Apocalypse", "issues": "A crossover event across the X-Men titles", "year": "1995",
             "by": "Scott Lobdell, Mark Waid and others", "query": "X-Men Age of Apocalypse", "track": None,
             "why": "Every X-Men book is replaced by a nightmare alternate world for four months. Big, ambitious and a fan favourite. It's sold as its own set of collections."},
            {"name": "Grant Morrison's New X-Men", "issues": "New X-Men #114 onward", "year": "2001",
             "by": "Grant Morrison and Frank Quitely", "query": "New X-Men Grant Morrison", "track": "x-men-00003",
             "why": "A bold reinvention that threw out the old formula. Strange, smart and still one of the best runs the team has had."},
            {"name": "Astonishing X-Men", "issues": "Astonishing X-Men #1 onward", "year": "2004",
             "by": "Joss Whedon and John Cassaday", "query": "Astonishing X-Men Whedon Cassaday", "track": "x-men-00595",
             "why": "The friendliest modern starting point: classic characters, sharp dialogue and a self-contained 24-issue story."},
            {"name": "House of X and Powers of X", "issues": "Two six-issue series, read together", "year": "2019",
             "by": "Jonathan Hickman, Pepe Larraz and R.B. Silva", "query": "House of X Powers of X", "track": "x-men-krakoa-001",
             "why": "The start of the Krakoa era, which rebuilt the X-Men's whole world. Dense but rewarding, and the gateway to the books that followed."},
        ],
    },
    "daredevil": {
        "title": "Where to start reading Daredevil",
        "description": "The ten best places to start reading Daredevil comics, in publication order, with links to buy each story and track it issue by issue.",
        "lead": "Daredevil has had more great runs than almost any other Marvel hero. These ten stories, read in this order, take you from his first issue to the modern classics.",
        "short": "Start with Frank Miller's run from Daredevil #158, then read Born Again. For a modern starting point, begin with Mark Waid's Daredevil #1 from 2011.",
        "picks": [
            {"name": "Daredevil #1", "issues": "Daredevil #1", "year": "1964",
             "by": "Stan Lee and Bill Everett", "query": "Daredevil Masterworks Volume 1", "track": "daredevil-00001",
             "why": "Matt Murdock's origin: the accident, the radar sense and his father's last fight."},
            {"name": "Frank Miller's first run", "issues": "Daredevil #158 to #191", "year": "1979 to 1983",
             "by": "Frank Miller and Klaus Janson", "query": "Daredevil Frank Miller Klaus Janson", "track": "daredevil-00015",
             "why": "The run that turned Daredevil into a noir classic and introduced Elektra. Where most fans start."},
            {"name": "Born Again", "issues": "Daredevil #227 to #233", "year": "1986",
             "by": "Frank Miller and David Mazzucchelli", "query": "Daredevil Born Again", "track": "daredevil-00056",
             "why": "The Kingpin learns Daredevil's secret identity and takes Matt's life apart. Widely considered the best Daredevil story."},
            {"name": "The Man Without Fear", "issues": "Five issues", "year": "1993",
             "by": "Frank Miller and John Romita Jr.", "query": "Daredevil The Man Without Fear Miller Romita", "track": "daredevil-00003",
             "why": "A retelling of Matt's early years that fills in his origin. Easy to read on its own."},
            {"name": "Guardian Devil", "issues": "Daredevil Vol. 2 #1 to #8", "year": "1998",
             "by": "Kevin Smith and Joe Quesada", "query": "Daredevil Guardian Devil", "track": "daredevil-00002",
             "why": "A relaunch that tests Matt's faith and brought Daredevil back to the top of the sales charts."},
            {"name": "Daredevil: Yellow", "issues": "Six issues", "year": "2001",
             "by": "Jeph Loeb and Tim Sale", "query": "Daredevil Yellow Loeb Sale", "track": "daredevil-00129",
             "why": "Matt remembers his first days in costume and his love for Karen Page. A warm, beautifully drawn introduction."},
            {"name": "Bendis and Maleev", "issues": "Daredevil Vol. 2 #26 onward", "year": "2001",
             "by": "Brian Michael Bendis and Alex Maleev", "query": "Daredevil Bendis Maleev", "track": "daredevil-00135",
             "why": "A long crime saga in which Matt's secret identity goes public. Gritty, grounded and hugely influential."},
            {"name": "Brubaker and Lark", "issues": "Daredevil Vol. 2 #82 onward", "year": "2006",
             "by": "Ed Brubaker and Michael Lark", "query": "Daredevil Brubaker Lark", "track": "daredevil-00191",
             "why": "Picks up straight after Bendis, with Matt in prison. A tense, dark continuation."},
            {"name": "Mark Waid's run", "issues": "Daredevil Vol. 3 #1 onward", "year": "2011",
             "by": "Mark Waid, Paolo Rivera and Marcos Martin", "query": "Daredevil Mark Waid", "track": "daredevil-00239",
             "why": "After years of tragedy, Matt decides to enjoy being a hero again. Bright, clever and the best modern starting point."},
            {"name": "Zdarsky and Checchetto", "issues": "Daredevil Vol. 6 #1 onward", "year": "2019",
             "by": "Chip Zdarsky and Marco Checchetto", "query": "Daredevil Zdarsky Checchetto", "track": "daredevil-00356",
             "why": "Matt questions whether Daredevil should exist at all. One of the most acclaimed runs of recent years."},
        ],
    },
    "avengers": {
        "title": "Where to start reading Avengers",
        "description": "The ten best places to start reading Avengers comics, in publication order, with links to buy each story and track it issue by issue.",
        "lead": "The Avengers have had dozens of line-ups and hundreds of issues. These ten stories, read in this order, give you the team's biggest moments without reading everything.",
        "short": "Start with Avengers #1 from 1963, then jump to Kurt Busiek and George Perez's run from 1998. For a modern starting point, try Jonathan Hickman's Avengers #1 from 2012.",
        "picks": [
            {"name": "Avengers #1", "issues": "Avengers #1", "year": "1963",
             "by": "Stan Lee and Jack Kirby", "query": "Avengers Masterworks Volume 1", "track": "avengers-00001",
             "why": "Iron Man, Thor, Hulk, Ant-Man and the Wasp team up for the first time against Loki."},
            {"name": "Captain America returns", "issues": "Avengers #4", "year": "1964",
             "by": "Stan Lee and Jack Kirby", "query": "Avengers 4 Captain America returns", "track": "avengers-00006",
             "why": "The Avengers find Captain America frozen in ice and bring him into the modern world."},
            {"name": "The Kree-Skrull War", "issues": "Avengers #89 to #97", "year": "1971 to 1972",
             "by": "Roy Thomas, Neal Adams and John and Sal Buscema", "query": "Avengers Kree-Skrull War", "track": "avengers-00083",
             "why": "Marvel's first cosmic epic, with Earth caught between two alien empires. The template for every big event since."},
            {"name": "The Korvac Saga", "issues": "Avengers #167 to #177", "year": "1977 to 1978",
             "by": "Jim Shooter, George Perez and others", "query": "Avengers Korvac Saga", "track": "avengers-00155",
             "why": "The team faces a being who could remake the universe, in one of the great 1970s superhero stories."},
            {"name": "Under Siege", "issues": "Avengers #270 to #277", "year": "1986 to 1987",
             "by": "Roger Stern and John Buscema", "query": "Avengers Under Siege", "track": "avengers-00234",
             "why": "Baron Zemo's Masters of Evil take Avengers Mansion. The team at its most outmatched, and its most heroic."},
            {"name": "Busiek and Perez", "issues": "Avengers Vol. 3 #1 onward", "year": "1998",
             "by": "Kurt Busiek and George Perez", "query": "Avengers Busiek Perez", "track": "avengers-00002",
             "why": "A celebration of everything the Avengers can be, with a huge cast and classic villains. Many fans' favourite run."},
            {"name": "Avengers Disassembled", "issues": "Avengers #500 to #503", "year": "2004",
             "by": "Brian Michael Bendis and David Finch", "query": "Avengers Disassembled", "track": None,
             "why": "The old team is torn apart in a single disastrous day. It ends one era and sets up the next. It's sold as its own collection."},
            {"name": "New Avengers", "issues": "New Avengers #1 onward", "year": "2005",
             "by": "Brian Michael Bendis and David Finch", "query": "New Avengers Bendis", "track": "avengers-00350",
             "why": "A new line-up with Spider-Man and Wolverine. The book at the centre of Marvel for most of the 2000s."},
            {"name": "Jonathan Hickman's Avengers", "issues": "Avengers Vol. 5 #1 onward", "year": "2012",
             "by": "Jonathan Hickman, Jerome Opena and others", "query": "Avengers Hickman", "track": "avengers-00456",
             "why": "A vast, carefully plotted saga that builds towards 2015's Secret Wars. The best modern starting point."},
            {"name": "Jason Aaron's Avengers", "issues": "Avengers Vol. 8 #1 onward", "year": "2018",
             "by": "Jason Aaron, Ed McGuinness and others", "query": "Avengers Jason Aaron", "track": "avengers-00716",
             "why": "Big, loud and fun: the classic heroes reunite to face a threat from the dawn of time."},
        ],
    },
    "fantastic-four": {
        "title": "Where to start reading Fantastic Four",
        "description": "The ten best places to start reading Fantastic Four comics, in publication order, with links to buy each story and track it issue by issue.",
        "lead": "Fantastic Four #1 started the Marvel Age, and the family has had brilliant runs ever since. These ten stories, read in this order, are the best way in.",
        "short": "Start with Fantastic Four #1 and read Lee and Kirby's run as far as you enjoy it, making sure to reach the Galactus Trilogy. For a modern starting point, try Ryan North's Fantastic Four #1 from 2022.",
        "picks": [
            {"name": "Fantastic Four #1", "issues": "Fantastic Four #1", "year": "1961",
             "by": "Stan Lee and Jack Kirby", "query": "Fantastic Four Masterworks Volume 1", "track": "fantastic-four-00001",
             "why": "The comic that launched the Marvel Universe: four friends, a rocket and cosmic rays."},
            {"name": "The origin of Doctor Doom", "issues": "Fantastic Four Annual #2", "year": "1964",
             "by": "Stan Lee and Jack Kirby", "query": "Fantastic Four Annual 2 Doctor Doom", "track": "fantastic-four-00035",
             "why": "How Victor von Doom became Marvel's greatest villain."},
            {"name": "The Galactus Trilogy", "issues": "Fantastic Four #48 to #50", "year": "1966",
             "by": "Stan Lee and Jack Kirby", "query": "Fantastic Four Galactus Trilogy", "track": "fantastic-four-00054",
             "why": "Galactus comes to devour Earth, and the Silver Surfer turns against him. The peak of Lee and Kirby's run."},
            {"name": "This Man... This Monster!", "issues": "Fantastic Four #51", "year": "1966",
             "by": "Stan Lee and Jack Kirby", "query": "Fantastic Four This Man This Monster", "track": "fantastic-four-00057",
             "why": "A single-issue story about the Thing that's often called the best one-off in Marvel history."},
            {"name": "John Byrne's run", "issues": "Fantastic Four #232 to #293", "year": "1981 to 1986",
             "by": "John Byrne", "query": "Fantastic Four John Byrne", "track": "fantastic-four-00136",
             "why": "Byrne wrote and drew five years of inventive, family-centred adventures. The best run since Lee and Kirby."},
            {"name": "Fantastic Four: 1234", "issues": "Four issues", "year": "2001",
             "by": "Grant Morrison and Jae Lee", "query": "Fantastic Four 1234 Morrison", "track": None,
             "why": "A short, moody story with Doctor Doom pulling the family apart. It isn't part of this reading order's main path, but it reads perfectly on its own."},
            {"name": "Waid and Wieringo", "issues": "Fantastic Four Vol. 3 #60 onward", "year": "2002",
             "by": "Mark Waid and Mike Wieringo", "query": "Fantastic Four Waid Wieringo", "track": "fantastic-four-00002",
             "why": "The family as imaginative explorers again, plus Unthinkable, one of the great Doom stories."},
            {"name": "Jonathan Hickman's run", "issues": "Fantastic Four #570 onward", "year": "2009",
             "by": "Jonathan Hickman, Dale Eaglesham, Steve Epting and others", "query": "Fantastic Four Hickman", "track": "fantastic-four-00250",
             "why": "Reed Richards sets out to solve everything. Ambitious, emotional and the foundation for Hickman's later Avengers."},
            {"name": "Fantastic Four: Grand Design", "issues": "Two oversized issues", "year": "2019",
             "by": "Tom Scioli", "query": "Fantastic Four Grand Design Scioli", "track": None,
             "why": "Decades of Fantastic Four history retold in two dense, playful issues. A great primer before diving in."},
            {"name": "Ryan North's run", "issues": "Fantastic Four Vol. 7 #1 onward", "year": "2022",
             "by": "Ryan North, Iban Coello and others", "query": "Fantastic Four Ryan North", "track": "fantastic-four-00464",
             "why": "Mostly self-contained adventures that are clever, funny and kind. The best modern starting point."},
        ],
    },
}


def issue_range(series, first, last):
    return [f"{series} #{n}" for n in range(first, last + 1)]


# Event reading orders: the core issues only. Each section is read in order.
# "Time Runs Out" alternates between two series; this is the order to read them in.
_A, _N = "Avengers Vol. 5 #", "New Avengers Vol. 3 #"
TIME_RUNS_OUT = [_A + "35", _N + "24", _N + "25", _A + "36", _A + "37", _N + "26", _A + "38", _N + "27", _A + "39", _N + "28",
                 _A + "40", _N + "29", _A + "41", _N + "30", _A + "42", _N + "31", _A + "43", _N + "32", _A + "44", _N + "33"]
NAMED = "Named by the filmmakers"
PICK = "Our pick for background"

EVENTS = [
    {
        "id": "avengers-doomsday", "name": "Avengers: Doomsday", "year": "1962 to 2016",
        "title": "Avengers: Doomsday Reading Order: The Comics Behind the Film | Comic Orders",
        "description": "The comics behind Avengers: Doomsday in story order, from Doctor Doom's first appearance to Secret Wars, with a free checklist. No film spoilers.",
        "lead": "The film isn't a straight adaptation of one comic. These are the stories the people making it have named, plus a little background, in the order they happen.",
        "how": ('Joe Russo said in <a href="https://collider.com/avengers-doomsday-comic-book-inspiration-jonathan-hickman-secret-wars/" rel="noopener">March 2025</a> '
                'that both Secret Wars stories are &quot;loose inspiration&quot;, and Kevin Feige has '
                '<a href="https://en.wikipedia.org/wiki/Production_of_Avengers:_Doomsday_and_Avengers:_Secret_Wars" rel="noopener">named Time Runs Out</a> as another. '
                'Those three are marked &quot;Named by the filmmakers&quot;. The rest is our own pick to help them make sense.'),
        "tips": ["<b>No film spoilers here.</b> The comics share ideas with the film, though, so save them until afterwards if you want to go in knowing nothing.",
                 "<b>Short on time?</b> Read parts 4 to 6. That's the main story, in 35 issues.",
                 '<b>Want all of it?</b> The <a href="secret-wars-2015-reading-order.html">Secret Wars (2015) reading order</a> has every issue of both Avengers series.'],
        "sections": [
            {"heading": "1. Meet Doctor Doom", "by": "Stan Lee and Jack Kirby", "query": "Fantastic Four Epic Collection Lee Kirby Doctor Doom", "basis": PICK,
             "note": "His first appearance, then his origin story.",
             "issues": ["Fantastic Four #5", "Fantastic Four Annual #2"]},
            {"heading": "2. Secret Wars (1984)", "by": "Jim Shooter, Mike Zeck and Bob Layton", "query": "Marvel Super Heroes Secret Wars 1984", "basis": NAMED,
             "note": "Heroes and villains are dropped on a patchwork world and told to fight. Doom has bigger plans.",
             "issues": issue_range("Marvel Super Heroes Secret Wars", 1, 12)},
            {"heading": "3. Everything Dies", "by": "Jonathan Hickman and Steve Epting", "query": "New Avengers Everything Dies Hickman", "basis": PICK,
             "note": "Universes start colliding, and a secret group of heroes has to decide what to do about it.",
             "issues": issue_range("New Avengers Vol. 3", 1, 6)},
            {"heading": "4. A Perfect World", "by": "Jonathan Hickman, Valerio Schiti and others", "query": "New Avengers A Perfect World Hickman", "basis": PICK,
             "note": "The hardest choice yet. It skips ahead from part 3, but leads straight into part 5.",
             "issues": issue_range("New Avengers Vol. 3", 18, 23)},
            {"heading": "5. Time Runs Out", "by": "Jonathan Hickman and others", "query": "Avengers Time Runs Out Hickman", "basis": NAMED,
             "note": "The countdown to the end of everything. It switches between two series, so follow the order below.",
             "issues": TIME_RUNS_OUT},
            {"heading": "6. Secret Wars (2015)", "by": "Jonathan Hickman and Esad Ribic", "query": "Secret Wars Hickman Ribic", "basis": NAMED,
             "note": "The finale, and one of the great Doctor Doom stories.",
             "issues": issue_range("Secret Wars", 1, 9)},
        ],
    },
    {
        "id": "civil-war", "name": "Civil War", "year": "2006 to 2007",
        "description": "The Civil War reading order: the seven-issue main series plus the tie-ins worth reading, with a checklist that saves your progress.",
        "lead": "A new law forces superheroes to register with the government, and Iron Man and Captain America end up on opposite sides. Read the main series first, then the tie-ins that matter most.",
        "sections": [
            {"heading": "The main series", "by": "Mark Millar and Steve McNiven", "query": "Civil War Millar McNiven",
             "issues": issue_range("Civil War", 1, 7)},
            {"heading": "Spider-Man's side of the story", "by": "J. Michael Straczynski and Ron Garney", "query": "Civil War Amazing Spider-Man",
             "note": "Peter's choice about his secret identity is one of the event's biggest moments.",
             "issues": issue_range("Amazing Spider-Man", 532, 538)},
            {"heading": "Front Line", "by": "Paul Jenkins and Ramon Bachs", "query": "Civil War Front Line",
             "note": "The war seen through the eyes of two reporters.",
             "issues": issue_range("Civil War: Front Line", 1, 11)},
            {"heading": "Fantastic Four", "by": "J. Michael Straczynski and Mike McKone", "query": "Civil War Fantastic Four",
             "issues": issue_range("Fantastic Four", 538, 543)},
            {"heading": "The aftermath", "by": "Ed Brubaker and Steve Epting", "query": "Captain America 25 Brubaker",
             "issues": ["Captain America #25"]},
        ],
    },
    {
        "id": "secret-wars-1984", "name": "Secret Wars (1984)", "year": "1984 to 1985",
        "description": "The original Secret Wars reading order: all twelve issues of Marvel's first big crossover, with a checklist that saves your progress.",
        "lead": "A cosmic being drops Marvel's heroes and villains on an alien world and tells them to fight. This is where Spider-Man gets his black costume.",
        "sections": [
            {"heading": "The main series", "by": "Jim Shooter, Mike Zeck and Bob Layton", "query": "Marvel Super Heroes Secret Wars 1984",
             "issues": issue_range("Marvel Super Heroes Secret Wars", 1, 12)},
            {"heading": "Back home", "by": "Tom DeFalco and Ron Frenz", "query": "Amazing Spider-Man black costume",
             "note": "Spider-Man returns to New York in his new black costume.",
             "issues": ["Amazing Spider-Man #252"]},
        ],
    },
    {
        "id": "secret-wars-2015", "name": "Secret Wars (2015)", "year": "2012 to 2016",
        "description": "The Secret Wars (2015) reading order: Jonathan Hickman's Avengers and New Avengers, then the nine-issue event, with a checklist that saves your progress.",
        "lead": "Jonathan Hickman spent three years building to the end of the Marvel Universe. Read his two Avengers series side by side, then the event itself.",
        "sections": [
            {"heading": "Avengers", "by": "Jonathan Hickman and others", "query": "Avengers Hickman",
             "note": "Read this alongside New Avengers. The stories cross over more and more as they go.",
             "issues": issue_range("Avengers Vol. 5", 1, 44)},
            {"heading": "New Avengers", "by": "Jonathan Hickman and others", "query": "New Avengers Hickman",
             "issues": issue_range("New Avengers Vol. 3", 1, 33)},
            {"heading": "The main series", "by": "Jonathan Hickman and Esad Ribic", "query": "Secret Wars Hickman Ribic",
             "issues": issue_range("Secret Wars", 1, 9)},
        ],
    },
    {
        "id": "infinity-gauntlet", "name": "Infinity Gauntlet", "year": "1990 to 1991",
        "description": "The Infinity Gauntlet reading order: Thanos's return, his quest for the Infinity Gems and the six-issue event, with a checklist that saves your progress.",
        "lead": "Thanos gathers the Infinity Gems and wipes out half the universe. Jim Starlin's story is the one the films were built on.",
        "sections": [
            {"heading": "Thanos returns", "by": "Jim Starlin and Ron Lim", "query": "Silver Surfer Starlin Lim Thanos",
             "note": "Optional background, but it sets up why Thanos wants the gems.",
             "issues": issue_range("Silver Surfer Vol. 3", 34, 38)},
            {"heading": "The Thanos Quest", "by": "Jim Starlin and Ron Lim", "query": "Thanos Quest Starlin",
             "issues": issue_range("The Thanos Quest", 1, 2)},
            {"heading": "The main series", "by": "Jim Starlin, George Perez and Ron Lim", "query": "Infinity Gauntlet Starlin Perez",
             "issues": issue_range("The Infinity Gauntlet", 1, 6)},
        ],
    },
    {
        "id": "house-of-x", "name": "House of X and Powers of X", "year": "2019",
        "description": "The House of X and Powers of X reading order: all twelve issues in the order they were released, with a checklist that saves your progress.",
        "lead": "Two six-issue series that rebuilt the X-Men's world and started the Krakoa era. They were released alternately and should be read that way.",
        "sections": [
            {"heading": "Both series, in release order", "by": "Jonathan Hickman, Pepe Larraz and R.B. Silva", "query": "House of X Powers of X",
             "issues": ["House of X #1", "Powers of X #1", "House of X #2", "Powers of X #2", "Powers of X #3", "House of X #3",
                        "House of X #4", "Powers of X #4", "House of X #5", "Powers of X #5", "House of X #6", "Powers of X #6"]},
        ],
    },
]


EVENT_JS = """<script>
(function(){
  var key='comicEvents:'+document.body.dataset.event,state={};
  try{state=JSON.parse(localStorage.getItem(key)||'{}')}catch(e){}
  var boxes=[].slice.call(document.querySelectorAll('.event-issue input'));
  function update(){
    var n=boxes.filter(function(b){return b.checked}).length;
    document.getElementById('eventCount').textContent=n+' of '+boxes.length+' read';
    document.getElementById('eventFill').style.width=(boxes.length?n/boxes.length*100:0)+'%';
  }
  boxes.forEach(function(b){
    b.checked=!!state[b.value];
    b.addEventListener('change',function(){state[b.value]=b.checked;if(!b.checked)delete state[b.value];try{localStorage.setItem(key,JSON.stringify(state))}catch(e){}update()});
  });
  update();
})();
</script>"""


def build_event(ev):
    page = f"{ev['id']}-reading-order.html"
    url = f"{SITE}/{page}"
    total = sum(len(sec["issues"]) for sec in ev["sections"])
    n = 0
    secs = []
    for sec in ev["sections"]:
        lis = []
        for name in sec["issues"]:
            n += 1
            lis.append(f'<li class="event-issue"><label><input class="issue-checkbox" type="checkbox" value="{esc(name)}">'
                       f'<span class="spider-check" aria-hidden="true"></span><span class="num">{n}</span><span>{esc(name)}</span></label></li>')
        note = f'<p>{esc(sec["note"])}</p>' if sec.get("note") else ""
        basis = f'<p class="basis{" named" if sec["basis"] == NAMED else ""}">{esc(sec["basis"])}</p>' if sec.get("basis") else ""
        secs.append(f'<div class="event-section panel"><h2>{esc(sec["heading"])}</h2>{basis}<p class="pick-meta">By {esc(sec["by"])}</p>{note}'
                    f'<ol class="event-list">{"".join(lis)}</ol>'
                    f'<a class="buy-link" href="{esc(amazon_search(sec["query"]))}" target="_blank" rel="noopener sponsored">Find it collected on Amazon UK (paid link)</a></div>')
    others = "".join(f'<li><a href="{o["id"]}-reading-order.html">{esc(o["name"])}</a></li>' for o in EVENTS if o["id"] != ev["id"])
    title = ev.get("title") or f"{ev['name']} Reading Order | Comic Orders"
    tips = "".join(f"<p>{t}</p>" for t in ev.get("tips", []))
    tips = f'<div class="event-tips">{tips}</div>' if tips else ""
    return f"""{head(title, ev['description'], url)}
<body data-event="{ev['id']}" data-theme="{ev['id']}">
<div class="wrap">
{header()}
<main class="comic-page">
<header class="panel title-panel w4">
<p class="caption"><a href="reading-orders.html#events">Events</a> / {esc(ev['year'])}</p>
<h1>{esc(ev['name'])} reading order</h1>
<p class="lead">{esc(ev['lead'])}</p>
</header>
<aside class="panel w2">
<h2>Your progress</h2>
<ul class="fact-list"><li><span>Issues</span><b>{total}</b></li><li><span>Reading time</span><b>{reading_time(total)}</b></li><li><span>Published</span><b>{esc(ev['year'])}</b></li></ul>
<div class="bar"><div class="fill" id="eventFill"></div></div>
<p class="small" id="eventCount" aria-live="polite"></p>
<p class="small">Tick issues off as you read. Your progress is saved in this browser.</p>
</aside>
<section class="panel-set">
<div class="section-head"><h2>The reading order</h2></div>
<div class="panel">{tips}{order_note(ev["name"], ev.get("how", ""))}</div>
<div class="event-sections">{''.join(secs)}</div>
</section>
<section class="panel">
<h2>More events</h2>
<ul class="other-orders">{others}</ul>
<p class="disclosure">Links to Amazon are paid links: as an Amazon Associate I earn from qualifying purchases, at no extra cost to you.</p>
</section>
</main>
{FOOTER}
</div>
{EVENT_JS}
</body>
</html>
"""


def build_guide(lib, items, guide):
    page = f"where-to-start-{lib['id']}.html"
    url = f"{SITE}/{page}"
    ids = {x["id"] for x in items}
    picks = []
    for n, pk in enumerate(guide["picks"], start=1):
        track = ""
        if pk["track"] and pk["track"] in ids:
            track = f'<a class="cta secondary" href="tracker.html?library={lib["id"]}&amp;issue={pk["track"]}">Track these issues</a>'
        picks.append(
            f'<li class="pick panel"><span class="pick-num">{n}</span><div><h3>{esc(pk["name"])}</h3>'
            f'<p class="pick-meta">{esc(pk["issues"])}<br>{esc(pk["year"])}, by {esc(pk["by"])}</p>'
            f'<p>{esc(pk["why"])}</p>'
            f'<div class="button-row"><a class="cta buy" href="{esc(amazon_search(pk["query"]))}" target="_blank" rel="noopener sponsored">Find it on Amazon UK (paid link)</a>{track}</div></div></li>')
    fresh = ""
    if guide.get("fresh"):
        fresh_id, fresh_text = guide["fresh"]
        fresh_name = next(o["name"] for o in LIBRARIES if o["id"] == fresh_id)
        fresh = f' {esc(fresh_text)} <a href="{fresh_id}-reading-order.html">See the {esc(fresh_name)} reading order</a>.'
    count = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve"][len(guide["picks"])]
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": guide["title"], "description": guide["description"], "url": url}
    return f"""{head(guide['title'] + ' | Comic Orders', guide['description'], url, '<script type="application/ld+json">' + json.dumps(ld) + '</script>')}
<body data-theme="{lib['id']}">
<div class="wrap">
{header()}
<main class="comic-page">
<header class="panel title-panel w4">
<p class="caption"><a href="{lib['id']}-reading-order.html">{esc(lib['name'])} reading order</a> / Where to start</p>
<h1>{esc(guide['title']).replace('-', '\u2011')}</h1>
<p class="lead">{esc(guide['lead'])}</p>
</header>
<aside class="panel short-answer w2"><h2>The short answer</h2><p>{esc(guide['short'])}</p></aside>
<section class="panel-set">
<div class="section-head"><h2>{count} stories, in the order they came out</h2></div>
<ol class="picks">{''.join(picks)}</ol>
</section>
<section class="panel">
<h2>Then what?</h2>
<p>Once you've read a few of these, the <a href="{lib['id']}-reading-order.html">full {esc(lib['name'])} reading order</a> fills in everything between them.{fresh}</p>
<div class="button-row"><a class="cta" href="tracker.html?library={lib['id']}">Track the full order</a></div>
<p class="disclosure">Links to Amazon are paid links: as an Amazon Associate I earn from qualifying purchases, at no extra cost to you.</p>
</section>
</main>
{{FOOTER}}
</div>
</body>
</html>
""".replace("{FOOTER}", FOOTER)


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


FONTS = ('<link rel="preload" href="fonts/Bangers.woff" as="font" type="font/woff" crossorigin>'
         '<link rel="preload" href="fonts/ComicNeue-Regular.woff" as="font" type="font/woff" crossorigin>')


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
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="icon-96.png" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="manifest.json">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og/{(url.rsplit('/', 1)[-1] or 'index.html').replace('.html', '')}.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{FONTS}
<script src="mode.js"></script>
<link rel="stylesheet" href="site.css">
<link rel="stylesheet" href="themes.css">
<script src="libraries.js"></script>
<script src="sync.js" defer></script>
{extra}
</head>"""


GEAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="M10 1h4l.6 3 1.7.7 2.5-1.7 2.8 2.8L19.9 8.300l.7 1.700L23.500 10.600v3.800l-2.900.6-.7 1.700 1.700 2.500-2.800 2.800-2.500-1.700-1.700.7L14 24h-4l-.6-3-1.700-.7-2.500 1.700-2.800-2.800 1.700-2.500-.7-1.700L.500 14.400v-3.800l2.900-.6.7-1.700L2.400 5.800 5.200 3l2.500 1.700L9.400 4zM12 8.200a4.200 4.200 0 1 0 0 8.400 4.200 4.200 0 0 0 0-8.400z"/></svg>'

# The bar at the bottom of the screen on phones. index, tracker, profile, compare and 404 carry their own copy.
TAB_BAR = '<nav class="tab-bar" aria-label="Main menu"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path class="tab-shape" d="M-3 3L50 42L103 3V110H-3Z"/></svg><a class="tab-side" href="reading-orders.html"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M3 3h5v18H3zM9.500 3h5v18h-5zM16 4.300l4.200-1.100 3.300 16.900-4.200 1.100z"/></svg>Orders</a><a href="./"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2L1.500 11.500H4.500V22H10V15H14V22H19.500V11.500H22.500Z"/></svg>Home</a><a class="tab-side" href="profile.html"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="7" r="5" fill="currentColor"/><path fill="currentColor" d="M2.500 22C2.500 16 6.500 13.500 12 13.500S21.500 16 21.500 22Z"/></svg>Profile</a></nav>'


def header(current=""):
    def link(href, label):
        cur = ' aria-current="page"' if href == current else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return ('<header class="site-header"><a class="brand" href="./"><img src="favicon.svg" alt="" width="32" height="32">Comic Orders</a>'
            f'<nav class="site-nav" aria-label="Main">{link("reading-orders.html", "Reading orders")}{link("profile.html", "Profile")}</nav>'
            f'<a class="gear" href="settings.html" aria-label="Settings"{" aria-current=" + chr(34) + "page" + chr(34) if current == "settings.html" else ""}>{GEAR}</a></header>')


FOOTER = ('<footer class="site-footer"><p>Comic Orders is an independent, fan-made tracker. It is not affiliated with Marvel, DC or any other publisher and doesn\'t host any comics. '
          'As an Amazon Associate I earn from qualifying purchases. <a href="privacy.html">Privacy</a></p></footer>\n' + TAB_BAR)


REPO = "https://github.com/exr616-cmd/spider-man-reading-checklist"
CBRO = "https://comicbookreadingorders.com/marvel/characters/"
CHECKED = "December 2026"
FROM_CBRO = {"spider-man", "x-men", "avengers", "fantastic-four", "daredevil"}
ONE_SERIES = {"invincible", "walking-dead", "saga", "spawn", "the-boys", "sandman", "y-the-last-man"}


def how_made(lib):
    """Plain statement of where an order came from. Shown on its page."""
    if lib.get("credit"):
        return lib["credit"]
    if lib["id"] in FROM_CBRO:
        extra = " Comic Orders added the newest Amazing Spider-Man issues." if lib["id"] == "spider-man" else (
            " Comic Orders added the main Krakoa era story (2019 to 2024) in release order. Side series like Marauders, X-Force and Excalibur only appear "
            "where they're part of the X of Swords crossover." if lib["id"] == "x-men" else "")
        return (f'This order is based on the <a href="{CBRO}{lib["id"]}-reading-order/" rel="noopener">{esc(lib["name"])} reading order</a> '
                'by Comic Book Reading Orders. It picks out the essential and recommended issues, so some issues are left out on purpose. '
                'Comic Orders isn\'t connected to that site.' + extra)
    if lib["id"] == "ultimate-spider-man":
        return "This order lists the original 2000s series by issue number, with Ultimate Marvel Team-Up and Ultimate Six after it."
    if lib["id"] in ONE_SERIES:
        return f"This order is the main series in the order it was published. The latest issue numbers were checked in {CHECKED}."
    if lib["id"] == "hellboy":
        return "This order lists the main Hellboy miniseries in the order they were published. Most short stories and one-shots are left out."
    return ("This order lists the main series in the order they were published. It isn't a fan-picked story order. Most crossovers, team-ups and "
            f"spin-offs are left out, so some stories carry on in other books. The latest issue numbers were checked in {CHECKED}.")


def points_section(lib, points):
    """Starting and ending points: where to hop on and where to hop off."""
    if not points:
        return ""
    def column(kind, heading, intro):
        lis = "".join(
            f'<li><a href="tracker.html?library={lib["id"]}&amp;issue={esc(item["id"])}">{esc(item["name"])}</a>'
            f'<span class="point-why">{esc(why)}</span><span class="small">Number {i + 1:,} in this order</span></li>'
            for i, item, k, why in points if k == kind)
        return f'<div class="point-col {kind}"><h3>{heading}</h3><p class="small">{intro}</p><ul class="point-list">{lis}</ul></div>'
    return f"""<section class="panel" id="points">
<h2>Starting and ending points</h2>
<p>You don't have to read all of {esc(lib["name"])}. Pick a place to hop on, and stop at any ending point after it.</p>
<div class="point-cols">
{column("start", "Hop on", "Good places to begin.")}
{column("stop", "Hop off", "Good places to stop.")}
</div>
</section>"""


def order_note(name, how=""):
    body = "What's wrong?\n\n\nWhat should it be? (A link helps, but isn't needed.)\n"
    url = f"{REPO}/issues/new?title={quote(f'Mistake in the {name} reading order')}&body={quote(body)}"
    first = f'<p><b>How this order was made.</b> {how}</p>' if how else ""
    return (f'<div class="order-note">{first}<p><a href="{esc(url)}" target="_blank" rel="noopener">Spotted a mistake?</a> '
            'Reports go on GitHub, which needs a free account.</p></div>')


def facts(lib, items):
    all_runs = runs(items)
    optional = sum(1 for x in items if x.get("statusType") == "optional")
    out = [(unit(lib).capitalize(), f"{len(items):,}")]
    if unit(lib) != "issues":
        out.append(("Issues collected", f"About {issue_total(items):,}"))
    if optional:
        out.append(("Essential", f"{len(items) - optional:,}"))
    out.append(("Reading time", reading_time(issue_total(items))))
    if optional:
        out.append(("Essential only", reading_time(issue_total([x for x in items if x.get("statusType") != "optional"]))))
    out.append(("Series runs", f"{len(all_runs):,}"))
    return out


def faqs(lib, items):
    all_runs = runs(items)
    optional = sum(1 for x in items if x.get("statusType") == "optional")
    name = lib["name"]
    start = lib["start"]
    if lib["id"] in GUIDES:
        start += f" For ten of the best places to jump in, see the where-to-start guide for {name}."
    if optional:
        every = (f"No. {optional:,} entries are marked optional and can be skipped without losing the story. "
                 "Most readers also pick a run that interests them and start there rather than at issue #1.")
    else:
        every = ("No. Most readers pick a run that interests them and start there rather than at issue #1. "
                 "The where-to-start section above suggests good jumping-on points.")
    return [
        (f"How many {name} comics are in this reading order?",
         (f"This reading order has {len(items):,} {unit(lib)} across {len(all_runs):,} runs of different series, "
          if len(all_runs) > 1 else f"This reading order has {len(items):,} {unit(lib)}, ") +
         f"starting with {issue_label(items[0])} and running to {issue_label(items[-1])}."),
        (f"Where should I start reading {name}?", start),
        (f"Do I need to read every {name} issue?", every),
        (f"Where can I read {name} comics?",
         ("Many of these issues are on Marvel Unlimited, Marvel's digital comics subscription. " if publisher(lib) == "Marvel" else
          "Many of these issues are on DC Universe Infinite, DC's digital comics subscription. " if publisher(lib) == "DC" else
          "Digital issues are sold on Kindle, which includes ComiXology. ") +
         "You can also buy collected editions, which gather several issues into one book, from bookshops and Amazon."),
        ("How do I keep track of what I've read?",
         f"Open the {name} tracker on Comic Orders and tick issues off as you read. It's free, needs no account and "
         "saves your progress in your browser. You can download a backup from your profile page."),
    ]


def build_page(lib, items, points):
    point_kind = {item["id"]: kind for _, item, kind, _ in points}
    page = f"{lib['id']}-reading-order.html"
    url = f"{SITE}/{page}"
    tracker = f"tracker.html?library={lib['id']}"
    all_runs = runs(items)
    title = f"{lib['name']} Reading Order ({len(items):,} {unit(lib).capitalize()}) | Comic Orders"

    run_html = []
    for n, run in enumerate(all_runs):
        lis = []
        for idx, item in run["items"]:
            opt = '<span class="tag">Optional</span>' if item.get("statusType") == "optional" else ""
            opt += {"start": '<span class="tag start">Starting point</span>', "stop": '<span class="tag stop">Ending point</span>'}.get(point_kind.get(item["id"]), "")
            note = f'<span class="note">{esc(item["note"])}</span>' if item.get("note") else ""
            book_buy = ""
            if unit(lib) == "books":
                book_buy = (f' <a class="book-buy" href="{esc(amazon_search(item.get("name", "") + " " + publisher(lib)))}" '
                            f'target="_blank" rel="noopener sponsored">Find it on Amazon UK (paid link)</a>')
            lis.append(f'<li><span class="num">{idx:,}</span><span>{esc(item.get("name"))}{opt}{note}{book_buy}</span></li>')
        count = len(run["items"])
        buy = "" if count < 3 or unit(lib) == "books" else (f'<a class="buy-link" href="{esc(amazon_search(run["series"] + " " + publisher(lib) + " collection"))}" '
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
    qa = faqs(lib, items)
    faq_html = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in qa)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    fact_html = "".join(f"<li><span>{esc(k)}</span><b>{esc(v)}</b></li>" for k, v in facts(lib, items))
    fact_html += f"<li><span>Starts with</span><b>{esc(issue_label(items[0]))}</b></li>"
    intro = "".join(f"<p>{esc(p)}</p>" for p in lib["intro"])
    extra = f'<script type="application/ld+json">{json.dumps(ld)}</script><script type="application/ld+json">{json.dumps(faq_ld)}</script>'

    return f"""{head(title, lib['description'], url, extra)}
<body data-theme="{lib['id']}">
<div class="wrap">
{header()}
<main class="comic-page">
<header class="panel title-panel w4">
<p class="caption"><a href="reading-orders.html">Reading orders</a> / {esc(lib['kind'])}</p>
<h1>{esc(lib['name'])} reading order</h1>
<p class="lead">{esc(lib['description'])}</p>
<div class="button-row"><a class="cta" href="{tracker}">Track your progress</a><a class="cta secondary" href="#points">Starting and ending points</a><a class="cta secondary" href="#order">See the full order</a></div>
</header>
<aside class="panel w2"><h2>At a glance</h2><ul class="fact-list">{fact_html}</ul><p class="small">Reading times assume about {MINUTES_PER_ISSUE} minutes an issue.</p></aside>
<section class="panel w3">
<h2>Where to start</h2>
<p class="lead">{esc(lib['start'])}</p>
{f'<p><a class="cta secondary" href="where-to-start-{lib["id"]}.html">Read the ten best places to start</a></p>' if lib['id'] in GUIDES else ''}
<div class="prose">{intro}</div>
</section>
<section class="panel faq w3">
<h2>Questions</h2>
{faq_html}
</section>
{points_section(lib, points)}
<section class="panel" id="order">
<div class="section-head"><h2>The full order</h2><span class="small">Grouped into runs of the same series</span></div>
{order_note(lib["name"], how_made(lib))}
{''.join(run_html)}
<div class="button-row" style="margin-top:20px"><a class="cta" href="{tracker}">Track {esc(lib['name'])} issue by issue</a></div>
<p class="disclosure">Tick issues off as you read, rate them and jump back to your next unread issue. Your progress is saved in this browser.</p>
</section>
<section class="panel">
<h2>More reading orders</h2>
<ul class="other-orders">{others}</ul>
</section>
</main>
{FOOTER}
</div>
</body>
</html>
"""


# Pictures for the reading orders page. A 420x630 crop saved as art/<order id>.jpg is used first.
# Until an order has one, it uses character pictures from the superhero-api project (github.com/akabab/superhero-api), loaded from its own hosts.
# One name is a portrait, two are stacked, four make a team. Orders that aren't listed show their name instead.
ART = {
    "spider-man": ["620-spider-man"],
    "ultimate-spider-man": ["620-spider-man"],
    "x-men": ["196-cyclops", "638-storm", "517-phoenix", "185-colossus"],
    "avengers": ["346-iron-man", "149-captain-america", "659-thor", "107-black-widow"],
    "fantastic-four": ["456-mister-fantastic", "344-invisible-woman", "333-human-torch", "658-thing"],
    "daredevil": ["201-daredevil"],
    "wolverine": ["717-wolverine"],
    "deadpool": ["213-deadpool"],
    "iron-man": ["346-iron-man"],
    "captain-america": ["149-captain-america"],
    "thor": ["659-thor"],
    "hulk": ["332-hulk"],
    "venom": ["687-venom"],
    "moon-knight": ["470-moon-knight"],
    "miles-morales": ["622-spider-man"],
    "punisher": ["530-punisher"],
    "black-panther": ["106-black-panther"],
    "she-hulk": ["589-she-hulk"],
    "batman": ["70-batman"],
    "superman": ["644-superman"],
    "wonder-woman": ["720-wonder-woman"],
    "flash": ["266-flash-iii"],
    "green-lantern": ["306-hal-jordan"],
    "nightwing": ["491-nightwing"],
    "harley-quinn": ["309-harley-quinn"],
    "justice-league": ["70-batman", "644-superman", "720-wonder-woman", "265-flash-ii"],
    "teen-titans": ["561-robin", "632-starfire", "542-raven", "76-beast-boy"],
    "spawn": ["612-spawn"],
    "hellboy": ["322-hellboy"],
    "avengers-doomsday": ["222-doctor-doom"],
    "civil-war": ["149-captain-america", "346-iron-man"],
    "secret-wars-1984": ["80-beyonder"],
    "secret-wars-2015": ["222-doctor-doom", "456-mister-fantastic"],
    "infinity-gauntlet": ["655-thanos"],
    "house-of-x": ["527-professor-x", "423-magneto"],
}
ART_HOST = "https://cdn.jsdelivr.net/gh/akabab/superhero-api@0.3.0/api/images"
# If a picture fails, try the project's second host, then show the order's name.
ART_SCRIPT = """<script>
function artFail(i){const a='https://cdn.jsdelivr.net/gh/akabab/superhero-api@0.3.0/';
 if(i.src.startsWith(a)){i.src=i.src.replace(a,'https://akabab.github.io/superhero-api/');return}
 const t=i.closest('.cover-tile');if(!t)return;t.querySelectorAll('img').forEach(x=>x.remove());t.classList.add('no-art')}
</script>"""


def tile(key, name, meta, href, count=0):
    """A character or team picture with the name under it."""
    own = ROOT / "art" / f"{key}.jpg"
    pics = ART.get(key, [])
    size = "md" if len(pics) < 3 else "sm"
    imgs = "".join(f'<img src="{ART_HOST}/{size}/{p}.jpg" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="artFail(this)">' for p in pics)
    if own.exists():  # our own crop of a cover or panel wins; the ?v changes when the picture does
        pics = [key]
        imgs = f'<img src="art/{key}.jpg?v={hashlib.md5(own.read_bytes()).hexdigest()[:6]}" alt="" width="420" height="630" loading="lazy" decoding="async" onerror="artFail(this)">'
    track = f' data-order="{key}" data-count="{count}"' if count else ""
    return (f'<li data-theme="{key}"{track}><a class="cover-tile{"" if pics else " no-art"}" href="{href}"><span class="cover-art art-{len(pics)}{" art-close" if key == "ultimate-spider-man" and not own.exists() else ""}">'
            f'<span class="cover-title" aria-hidden="true">{esc(name)}</span>{imgs}</span>'
            f'<span class="cover-name">{esc(name)}</span><span class="cover-meta">{esc(meta)}</span></a></li>')


def build_index(libs_items):
    def fold(slug, title, count, tiles, is_open=False):
        return (f'<details class="panel fold" id="{slug}"{" open" if is_open else ""}><summary class="section-head"><h2>{title}</h2>'
                f'<span class="small">{count}</span></summary><ul class="cover-grid">{"".join(tiles)}</ul></details>')
    rows = {}
    for lib, items in libs_items:
        rows.setdefault(lib["group"], []).append(
            tile(lib["id"], lib["name"], f"{len(items):,} {unit(lib)}", f'{lib["id"]}-reading-order.html', len(items)))
    titles = {"Marvel": "Marvel", "DC": "DC", "Independent": "Independent"}
    folds = [fold(g.lower(), titles[g], len(rows[g]), rows[g], g == "Marvel") for g in titles]
    folds.append(fold("events", "Events", len(EVENTS), [
        tile(e["id"], e["name"], f'{sum(len(x["issues"]) for x in e["sections"])} issues', f'{e["id"]}-reading-order.html') for e in EVENTS]))
    folds.append(fold("guides", "Where to start", len(GUIDES), [
        tile(k, next(l["name"] for l in LIBRARIES if l["id"] == k), "Ten stories", f"where-to-start-{k}.html") for k in GUIDES]))
    desc = ("Free Marvel, DC and independent reading orders for Spider-Man, X-Men, Batman, Superman, Invincible, The Walking Dead and more, "
            "with a tracker to check off every issue.")
    here = 'href="reading-orders.html"'
    return f"""{head("Marvel and DC Reading Orders and Tracker | Comic Orders", desc, SITE + "/reading-orders.html", ART_SCRIPT)}
<body class="fold-page">
<div class="wrap">
{header("reading-orders.html")}
<main class="comic-page">
<header class="panel title-panel">
<h1>Reading orders</h1>
<p class="lead">Tap a section to open it, then pick a character or team.</p>
</header>
{"".join(folds)}
</main>
{FOOTER.replace(here, here + ' aria-current="page"').replace('<a href="privacy.html">', 'The art belongs to its publishers. Some pictures come from <a href="https://github.com/akabab/superhero-api" rel="noopener">superhero-api</a>. <a href="privacy.html">')}
</div>
<script>
// Links like reading-orders.html#events open that section
function openHash(){{const d=location.hash&&document.getElementById(location.hash.slice(1));if(d&&d.tagName==='DETAILS'){{d.open=true;d.scrollIntoView()}}}}
addEventListener('hashchange',openHash);openHash();
// Show how far you've got on the orders you've started
document.querySelectorAll('[data-order]').forEach(li=>{{try{{
 const done=(JSON.parse(localStorage.getItem('marvelProgress:'+li.dataset.order)||'{{}}').done)||{{}},n=Object.values(done).filter(Boolean).length,t=Number(li.dataset.count);
 if(!n)return;const p=Math.min(100,n/t*100);
 li.querySelector('.cover-meta').textContent=(p<1?'Under 1':Math.floor(p))+'% read';
 li.querySelector('.cover-tile').insertAdjacentHTML('beforeend','<span class="bar"><span class="fill" style="width:'+p+'%"></span></span>');
}}catch(e){{}}}});
</script>
</body>
</html>
"""


def write_shared_files(built):
    """libraries.js: the one list every page reads. themes.css: each order's colours."""
    codes = [l["code"] for l in LIBRARIES]
    assert len(codes) == len(set(codes)), "two reading orders share a compare code"
    entries = []
    group_order = {"Marvel": 0, "DC": 1, "Independent": 2}
    for lib, items in sorted(built, key=lambda b: group_order.get(b[0]["group"], 9)):
        entries.append({"id": lib["id"], "code": lib["code"], "name": lib["name"], "kind": lib["kind"], "group": lib["group"],
                        "publisher": publisher(lib), "unit": unit(lib), "data": lib["data"], "count": len(items),
                        "description": lib["line"]})
    (ROOT / "libraries.js").write_text(
        "// Generated by tools/build_pages.py. Edit LIBRARIES there, not this file.\n"
        "window.COMIC_LIBRARIES = " + json.dumps(entries, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    css = ["/* Generated by tools/build_pages.py: each reading order's colours. */"]
    for lib in LIBRARIES:
        primary, on, bg, dot = lib["theme"]
        css.append(f'[data-theme="{lib["id"]}"]{{--t-primary:{primary};--t-on:{on};--t-bg:{bg};--t-dot:{dot}}}')
    (ROOT / "themes.css").write_text("\n".join(css) + "\n", encoding="utf-8")


def main():
    built, all_points = [], {}
    for lib in LIBRARIES:
        items = json.loads((ROOT / lib["data"]).read_text(encoding="utf-8"))
        if isinstance(items, dict):
            items = items.get("issues", [])
        points = resolve_points(lib["id"], items)
        all_points[lib["id"]] = {item["id"]: [kind, why] for _, item, kind, why in points}
        (ROOT / f"{lib['id']}-reading-order.html").write_text(build_page(lib, items, points), encoding="utf-8")
        built.append((lib, items))
        print(f"{lib['id']}: {len(items)} entries")
    (ROOT / "points.json").write_text(json.dumps(all_points, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "reading-orders.html").write_text(build_index(built), encoding="utf-8")
    write_shared_files(built)
    account = head("Your account | Comic Orders", "Sign in to sync your Comic Orders progress across devices.", SITE + "/account.html",
                   '<meta name="robots" content="noindex"><script src="account.js" defer></script>')
    (ROOT / "account.html").write_text(account + f"""
<body data-page="account">
<div class="wrap">
{header()}
<main class="comic-page">
<header class="panel title-panel">
<p class="caption">Account</p>
<h1 id="accountTitle">Sign in</h1>
<p class="lead" id="accountLead">Sign in to keep your progress on every device and add your ratings to the community averages. Your progress is still saved in this browser either way.</p>
<p id="accountStatus" class="account-status" role="status" aria-live="polite"></p>
</header>

<section class="panel w4" id="signedOut" hidden>
<div class="view-toggle account-tabs" role="tablist" aria-label="Account">
<button type="button" class="view-btn" role="tab" data-tab="signIn">Sign in</button>
<button type="button" class="view-btn" role="tab" data-tab="signUp">Create account</button>
</div>
<form id="signInForm" class="account-form" novalidate>
<label for="signInEmail">Email</label><input id="signInEmail" class="input" type="email" autocomplete="email" required>
<label for="signInPassword">Password</label><input id="signInPassword" class="input" type="password" autocomplete="current-password" required>
<div class="button-row"><button class="btn primary" type="submit">Sign in</button><button class="link-button" type="button" data-tab="reset">Forgot your password?</button></div>
</form>
<form id="signUpForm" class="account-form" novalidate hidden>
<label for="signUpName">Username</label><input id="signUpName" class="input" autocomplete="username" maxlength="20" required>
<p class="small">3 to 20 lowercase letters, numbers or underscores. Other readers may see it later.</p>
<label for="signUpEmail">Email</label><input id="signUpEmail" class="input" type="email" autocomplete="email" required>
<label for="signUpPassword">Password</label><input id="signUpPassword" class="input" type="password" autocomplete="new-password" minlength="8" required>
<p class="small">At least 8 characters.</p>
<div class="button-row"><button class="btn primary" type="submit">Create account</button></div>
</form>
<form id="resetForm" class="account-form" novalidate hidden>
<p>Enter your email and we'll send you a link to choose a new password.</p>
<label for="resetEmail">Email</label><input id="resetEmail" class="input" type="email" autocomplete="email" required>
<div class="button-row"><button class="btn primary" type="submit">Send reset link</button><button class="link-button" type="button" data-tab="signIn">Back to sign in</button></div>
</form>
</section>

<section class="panel w4" id="recovery" hidden>
<form id="recoveryForm" class="account-form" novalidate>
<label for="newPassword">New password</label><input id="newPassword" class="input" type="password" autocomplete="new-password" minlength="8" required>
<div class="button-row"><button class="btn primary" type="submit">Save new password</button></div>
</form>
</section>

<section class="panel" id="signedIn" hidden>
<h2>Syncing</h2>
<div class="figures account-figures">
<div class="figure"><b id="accountName">…</b><span id="accountEmail"></span></div>
<div class="figure"><b id="lastSynced">…</b><span>Last synced</span></div>
</div>
<p>Your progress, ratings and favourites sync automatically whenever you tick something off. Sign in with the same account on your other devices to pick up where you left off.</p>
<div class="button-row"><button class="btn" id="syncNow" type="button">Sync now</button><button class="btn" id="signOut" type="button">Sign out</button></div>
<section class="sub-section">
<h3>Delete your account</h3>
<p>This removes your account, synced progress and ratings for good. Progress saved in this browser stays.</p>
<button class="btn danger" id="deleteAccount" type="button">Delete account</button>
</section>
</section>
</main>
{FOOTER}
</div>
</body>
</html>
""", encoding="utf-8")
    compare = head("Compare reading progress | Comic Orders", "Compare your comic reading progress with a friend.", SITE + "/compare.html",
                   '<meta name="robots" content="noindex"><script src="compare.js" defer></script>')
    (ROOT / "compare.html").write_text(compare + f"""
<body>
<div class="wrap">
{header()}
<main class="comic-page">
<header class="panel title-panel">
<p class="caption">Compare</p>
<h1 id="compareTitle">Compare with a friend</h1>
<div id="compareIntro"></div>
</header>
<div id="compareRoot"></div>
</main>
{FOOTER}
</div>
<script>document.addEventListener('DOMContentLoaded',function(){{renderCompare()}})</script>
</body>
</html>
""", encoding="utf-8")
    page404 = head("Page not found | Comic Orders", "This page doesn't exist on Comic Orders.", SITE + "/404.html", '<meta name="robots" content="noindex">')
    page404 = page404.replace("<head>", '<head>\n<base href="/">', 1)
    (ROOT / "404.html").write_text(page404 + f"""
<body>
<div class="wrap">
{header()}
<main class="comic-page">
<header class="panel title-panel">
<p class="balloon">Wait, where am I?</p>
<h1>That page isn't here</h1>
<p class="lead">The link may be old or mistyped. Everything on Comic Orders is a tap away from the reading orders page.</p>
<div class="button-row"><a class="cta" href="reading-orders.html">See all reading orders</a><a class="cta secondary" href="./">Search for an issue</a></div>
</header>
</main>
{FOOTER}
</div>
</body>
</html>
""", encoding="utf-8")
    settings = head("Settings | Comic Orders", "Light or dark, your account and your data.", SITE + "/settings.html", '<meta name="robots" content="noindex">')
    (ROOT / "settings.html").write_text(settings + f"""
<body>
<div class="wrap">
{header("settings.html")}
<main class="comic-page">
<header class="panel title-panel">
<h1>Settings</h1>
</header>
<section class="panel w3">
<h2>Light or dark</h2>
<fieldset class="mode-pick" id="modePick" aria-label="Light or dark"><label><input type="radio" name="mode" value="auto">Match my device</label><label><input type="radio" name="mode" value="light">Light</label><label><input type="radio" name="mode" value="dark">Dark</label></fieldset>
</section>
<section class="panel w3">
<h2>Account</h2>
<p id="accountLine">Sign in to keep your progress on every device. It's free, and you don't need one to use the site.</p>
<div class="button-row"><a class="btn primary" href="account.html" id="accountButton">Sign in or create an account</a></div>
</section>
<section class="panel w3" id="christmas" hidden>
<h2>Christmas decorations</h2>
<p>Up from 1 to 26 December.</p>
</section>
<section class="panel w3">
<h2>Your data</h2>
<p>Download a copy of your progress, or bring one back from a file.</p>
<div class="button-row"><a class="btn" href="profile.html#backup">Back up or restore</a></div>
</section>
<section class="panel w3">
<h2>About</h2>
<ul class="other-orders stacked"><li><a href="{REPO}/issues/new?title=Mistake%20on%20Comic%20Orders" rel="noopener">Report a mistake</a></li><li><a href="privacy.html">Privacy</a></li></ul>
</section>
</main>
{FOOTER}
</div>
<script>
document.querySelectorAll('#modePick input').forEach(i=>{{i.checked=i.value===comicMode.get();i.addEventListener('change',()=>comicMode.set(i.value))}});
addEventListener('load',()=>{{const a=document.getElementById('accountLink');if(!a||a.textContent==='Sign in')return;
 document.getElementById('accountLine').textContent='Signed in'+(a.textContent[0]==='@'?' as '+a.textContent:'')+'. Your progress is on every device you sign in to.';
 document.getElementById('accountButton').textContent='Your account'}});
</script>
</body>
</html>
""", encoding="utf-8")
    privacy = head("Privacy | Comic Orders", "What Comic Orders stores, where it's kept and how to delete it.", SITE + "/privacy.html")
    (ROOT / "privacy.html").write_text(privacy + f"""
<body>
<div class="wrap">
{header()}
<main class="comic-page">
<header class="panel title-panel">
<h1>Privacy</h1>
<p class="lead">Comic Orders works without an account. If you make one, it keeps only what it needs to sync your reading. Last updated 23 December 2026.</p>
</header>
<section class="panel w3 prose">
<h2>On your device</h2>
<p>The issues you've marked as read, your ratings, favourites and reading goals are saved in your browser, or in the app on your phone. Without an account they never leave your device.</p>
<p>To remove them, clear this site's data in your browser settings, or uninstall the app.</p>
</section>
<section class="panel w3 prose">
<h2>If you make an account</h2>
<p>An account stores your username, email address and password, plus your reading progress and ratings so they sync between devices. Sign-in and storage are handled by Supabase. Passwords are stored as a secure hash, never as plain text.</p>
<p>Your ratings also count towards the community averages shown on each issue. Those averages never show who rated what.</p>
<p>To delete your account and everything stored with it, sign in and choose Delete account on the <a href="account.html">account page</a>.</p>
</section>
<section class="panel w3 prose">
<h2>Other services the site uses</h2>
<ul>
<li>GitHub Pages hosts the site and keeps standard server logs.</li>
<li>jsDelivr supplies the pictures on the reading orders page, and the sign-in code if you use an account. It sees your IP address when they load.</li>
<li>GoatCounter counts visits to the website, without cookies. It records the page, the site that linked to it, and general details such as browser, screen size and country. The app isn't counted.</li>
<li>Amazon, only if you tap a buy link. Comic Orders is an Amazon Associate, so Amazon may use cookies to credit a purchase.</li>
</ul>
</section>
<section class="panel w3 prose">
<h2>What Comic Orders doesn't do</h2>
<p>There are no ads and no tracking across other sites, and your data is never sold or shared for marketing.</p>
<h2>Questions</h2>
<p>Ask on <a href="https://github.com/exr616-cmd/spider-man-reading-checklist/issues">the project's GitHub page</a>.</p>
</section>
</main>
{FOOTER}
</div>
</body>
</html>
""", encoding="utf-8")
    for ev in EVENTS:
        (ROOT / f"{ev['id']}-reading-order.html").write_text(build_event(ev), encoding="utf-8")
    for lib, items in built:
        if lib["id"] in GUIDES:
            (ROOT / f"where-to-start-{lib['id']}.html").write_text(build_guide(lib, items, GUIDES[lib["id"]]), encoding="utf-8")

    today = date.today().isoformat()
    pages = ["", "reading-orders.html", "privacy.html"] + [f"{l['id']}-reading-order.html" for l in LIBRARIES] + [f"where-to-start-{k}.html" for k in GUIDES] + [f"{e['id']}-reading-order.html" for e in EVENTS]
    urls = "\n".join(f"  <url><loc>{SITE}/{p}</loc><lastmod>{today}</lastmod></url>" for p in pages)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8")


if __name__ == "__main__":
    main()
