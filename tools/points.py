"""Starting and ending points for every reading order.

Each line is "issue name | why". The name must match an issue in that order's data
file (the year in brackets can be left off). Keep reasons short and don't give away
how a story ends. build_pages.py turns these into page sections and points.json.
"""
import re

POINTS = {
"spider-man": ("""
Amazing Fantasy #15 | Spider-Man's first appearance and origin.
Amazing Spider-Man Vol. 2 #30 | J. Michael Straczynski's run begins, with Peter as a teacher.
Amazing Spider-Man #546 | Brand New Day begins, a fresh start with a new supporting cast.
Superior Spider-Man #1 | Doctor Octopus takes over as Spider-Man. Read Amazing #700 first if you can.
Amazing Spider-Man Vol. 5 #1 | Nick Spencer's run begins, back to basics for Peter.
Amazing Spider-Man Vol. 6 #1 | Zeb Wells and John Romita Jr. begin a new run.
Amazing Spider-Man Vol. 7 #1 | Joe Kelly's 2025 relaunch, the newest place to jump on.
""", """
Amazing Spider-Man #122 | The end of the most famous Green Goblin story, and of Peter's early years.
Amazing Spider-Man #500 | An anniversary issue that looks back over Peter's whole life.
Amazing Spider-Man #700 | The last issue before Superior Spider-Man.
Amazing Spider-Man #801 | Dan Slott's farewell after ten years of writing Spider-Man.
Amazing Spider-Man Vol. 5 #93 | The end of the Beyond story and of the 2018 series.
Amazing Spider-Man Vol. 6 #60 | The last issue of Zeb Wells's run.
"""),
"ultimate-spider-man": ("""
Ultimate Spider-Man #1 | A new, modern Peter Parker from the very beginning. No other comics needed.
""", """
Ultimate Spider-Man #111 | Mark Bagley's last regular issue as artist, after the longest run of the series.
Ultimate Spider-Man #133 | The end of the original series.
"""),
"x-men": ("""
Uncanny X-Men #1 | The original five X-Men in 1963.
Giant-Size X-Men #1 | A new team with Storm, Wolverine, Colossus and Nightcrawler. The classic place to start.
X-Men Vol. 2 #1 | Chris Claremont and Jim Lee's 1991 relaunch.
New X-Men #114 | Grant Morrison and Frank Quitely's run begins.
Astonishing X-Men Vol. 3 #1 | Joss Whedon and John Cassaday's run, easy to follow on its own.
All-New X-Men #1 | The original five are brought to the present day. Brian Michael Bendis's run begins.
House of X #1 | Jonathan Hickman's 2019 relaunch and the start of the Krakoa era. Read it with Powers of X.
X-Men Vol. 7 #1 | Jed MacKay's 2024 relaunch, a new era for the team.
""", """
Uncanny X-Men #138 | A quiet goodbye after The Dark Phoenix Saga.
X-Men Vol. 2 #3 | The end of Chris Claremont's first run, after about 16 years.
New X-Men #154 | The last issue of Grant Morrison's run.
Giant-Size Astonishing X-Men #1 | The finale of Joss Whedon and John Cassaday's run.
Uncanny X-Men #600 | The end of Brian Michael Bendis's X-Men.
Inferno Vol. 2 #4 | The end of Jonathan Hickman's time on the X-Men.
X-Men Vol. 6 #35 | The end of the Krakoa era.
"""),
"avengers": ("""
Avengers #1 | The team forms for the first time in 1963.
Avengers Vol. 3 #1 | Kurt Busiek and George Pérez bring back the classic team in 1998.
New Avengers #1 | A new team with Spider-Man, Wolverine and Luke Cage. Brian Michael Bendis's run takes off.
Avengers Vol. 5 #1 | Jonathan Hickman's run begins. It builds up to Secret Wars.
Avengers Vol. 8 #1 | Jason Aaron's run begins with Captain America, Thor and Iron Man back together.
Avengers Vol. 9 #1 | Jed MacKay's 2023 relaunch, led by Captain Marvel.
""", """
Avengers #277 | The end of Under Siege, one of the best-loved Avengers stories.
Avengers Forever #12 | The end of a self-contained time-travel story by Busiek and Carlos Pacheco.
Avengers Vol. 5 #44 | The end of Jonathan Hickman's Avengers. Secret Wars (2015) finishes the story.
"""),
"fantastic-four": ("""
Fantastic Four #1 | The first issue, by Stan Lee and Jack Kirby.
Fantastic Four #232 | John Byrne's run begins and takes the team back to basics.
Fantastic Four Vol. 3 #60 | Mark Waid and Mike Wieringo's run begins.
Fantastic Four #570 | Jonathan Hickman's run begins.
Fantastic Four Vol. 6 #1 | Dan Slott brings the family back in 2018.
Fantastic Four Vol. 7 #1 | Ryan North's run begins, with short stories that are easy to pick up.
""", """
Fantastic Four #102 | The last issue of Jack Kirby's run with Stan Lee.
Fantastic Four #524 | The end of Waid and Wieringo's run.
Fantastic Four #611 | The end of Jonathan Hickman's main series. FF #23 is his last word on the family.
Fantastic Four #645 | The last issue of the series before Secret Wars and a three-year break.
Secret Wars #9 | The end of the story Hickman began in Fantastic Four #570.
Fantastic Four Vol. 6 #46 | The end of Dan Slott's run.
"""),
"daredevil": ("""
Daredevil #1 | Matt Murdock's first appearance and origin.
Daredevil: The Man Without Fear #1 | Frank Miller and John Romita Jr. retell the origin. Works on its own.
Daredevil #168 | Frank Miller takes over as writer, and Elektra first appears.
Daredevil Vol. 2 #1 | Kevin Smith and Joe Quesada's 1998 relaunch.
Daredevil Vol. 2 #26 | Brian Michael Bendis and Alex Maleev begin their run.
Daredevil Vol. 3 #1 | Mark Waid's brighter take on Matt.
Daredevil Vol. 6 #1 | Chip Zdarsky and Marco Checchetto's run begins.
Daredevil Vol. 8 #1 | Saladin Ahmed's 2023 relaunch.
""", """
Daredevil #191 | The end of Frank Miller's first run.
Daredevil #233 | The end of Born Again.
Daredevil Vol. 2 #81 | The end of Bendis and Maleev's run.
Daredevil #500 | The end of Ed Brubaker's run.
Daredevil Vol. 4 #18 | The end of Mark Waid's run.
Daredevil #612 | The end of Charles Soule's run.
Daredevil Vol. 7 #14 | The end of Chip Zdarsky's run.
"""),
"wolverine": ("""
Wolverine (1982) #1 | His first solo story, by Chris Claremont and Frank Miller.
Wolverine (1988) #1 | His first ongoing series begins, with Logan in Madripoor.
Wolverine (2003) #20 | Enemy of the State begins, by Mark Millar and John Romita Jr.
Wolverine (2010) #1 | Jason Aaron's Wolverine Goes to Hell begins.
Wolverine (2020) #1 | Benjamin Percy's run begins, in the Krakoa era.
Wolverine (2024) #1 | Saladin Ahmed's relaunch, the newest place to jump on.
""", """
Wolverine (1982) #4 | A complete story in four issues.
Wolverine (1988) #75 | A turning point for Logan, straight after the Fatal Attractions crossover.
Wolverine (1988) #189 | The end of his longest series.
Wolverine (2003) #31 | The end of Enemy of the State.
Death of Wolverine #4 | The end of Logan's story, until his return in 2018.
Wolverine (2020) #50 | The end of Benjamin Percy's run.
"""),
"deadpool": ("""
Deadpool: The Circle Chase #1 | His first solo series.
Deadpool (1997) #1 | Joe Kelly's run begins and sets the tone for the character.
Cable & Deadpool #1 | The start of a long-running double act by Fabian Nicieza.
Deadpool (2008) #1 | Daniel Way's run begins.
Deadpool (2012) #1 | Brian Posehn and Gerry Duggan's run begins with zombie presidents.
Deadpool (2024) #1 | Cody Ziglar's relaunch.
Wade Wilson: Deadpool #1 | The 2026 relaunch, the newest place to jump on.
""", """
Deadpool (1997) #33 | The end of Joe Kelly's run.
Cable & Deadpool #50 | The end of the double act.
Deadpool (2008) #63 | The end of Daniel Way's run.
Despicable Deadpool #300 | The end of Gerry Duggan's years on Deadpool.
"""),
"iron-man": ("""
Tales of Suspense #39 | Iron Man's first appearance and origin.
Iron Man (1968) #120 | The build-up to Demon in a Bottle begins.
Iron Man (2005) #1 | Extremis begins. A modern update of Tony and a big influence on the films.
Invincible Iron Man (2008) #1 | Matt Fraction and Salvador Larroca's run begins.
Invincible Iron Man (2015) #1 | Brian Michael Bendis's run begins.
Iron Man (2020) #1 | Christopher Cantwell takes Tony back to basics.
Invincible Iron Man (2022) #1 | Gerry Duggan's run begins.
Iron Man (2026) #1 | The 2026 relaunch, the newest place to jump on.
""", """
Iron Man (1968) #128 | The end of Demon in a Bottle.
Iron Man (1968) #232 | The epilogue to Armor Wars.
Iron Man (2005) #6 | The end of Extremis. A complete story in six issues.
Invincible Iron Man #527 | The end of Matt Fraction's run.
Invincible Iron Man #600 | The end of Brian Michael Bendis's run.
Iron Man (2020) #25 | The end of Christopher Cantwell's run.
Invincible Iron Man (2022) #20 | The end of Gerry Duggan's run.
"""),
"captain-america": ("""
Captain America (1968) #100 | Cap's first issue in his own Silver Age series.
Captain America (1968) #247 | Roger Stern and John Byrne's short, much-loved run begins.
Captain America (1968) #307 | Mark Gruenwald's ten-year run begins.
Captain America (2004) #1 | Ed Brubaker's run begins, leading into The Winter Soldier. The best modern start.
Captain America (2018) #1 | Ta-Nehisi Coates's run begins.
Captain America (2023) #1 | J. Michael Straczynski's run begins.
Captain America (2025) #1 | Chip Zdarsky's relaunch, the newest place to jump on.
""", """
Captain America (1968) #255 | The end of Stern and Byrne's run, with a retelling of Cap's origin.
Captain America (1968) #443 | The end of Mark Gruenwald's run.
Captain America (2004) #14 | The end of The Winter Soldier.
Captain America: Reborn #6 | Wraps up the big story that began in 2004.
Captain America (2011) #19 | Ed Brubaker's farewell to Cap.
Captain America (2018) #30 | The end of Ta-Nehisi Coates's run.
"""),
"thor": ("""
Journey into Mystery #83 | Thor's first appearance.
Thor (1966) #337 | Walter Simonson's run begins, with the first appearance of Beta Ray Bill.
Thor (2007) #1 | J. Michael Straczynski brings Thor back and rebuilds Asgard on Earth.
Thor: God of Thunder #1 | Jason Aaron's run begins with the God Butcher.
Thor (2014) #1 | A new Thor picks up the hammer.
Thor (2020) #1 | Donny Cates's run begins, with Thor as king.
Immortal Thor #1 | Al Ewing's run begins.
""", """
Thor (1966) #382 | The end of Walter Simonson's run.
Thor (1998) #85 | The end of the series, and of Ragnarok.
Thor: God of Thunder #11 | The end of the God Butcher story.
The Mighty Thor #706 | The end of Jane Foster's time as Thor.
King Thor #4 | The end of Jason Aaron's seven-year story.
Immortal Thor #25 | The end of the series. Mortal Thor carries on from here.
"""),
"hulk": ("""
The Incredible Hulk (1962) #1 | The Hulk's first appearance and origin.
The Incredible Hulk (1968) #331 | Peter David's long run begins.
The Incredible Hulk (2000) #34 | Bruce Jones's run begins, with Banner on the run.
The Incredible Hulk (2000) #92 | Planet Hulk begins.
Hulk (2008) #1 | The mystery of the Red Hulk begins.
The Immortal Hulk #1 | Al Ewing and Joe Bennett's horror take. The best modern start.
The Incredible Hulk (2023) #1 | Phillip Kennedy Johnson's monster-filled run begins.
""", """
The Incredible Hulk (1968) #467 | The end of Peter David's run after about 11 years.
The Incredible Hulk (2000) #105 | The end of Planet Hulk. World War Hulk carries on from here.
Incredible Hulks #635 | The end of Greg Pak's run.
The Immortal Hulk #50 | The end of Al Ewing's story.
The Incredible Hulk (2023) #30 | The end of the series. Infernal Hulk carries on from here.
"""),
"venom": ("""
Venom: Lethal Protector #1 | Eddie Brock's first solo series.
Venom (2011) #1 | Flash Thompson becomes Agent Venom.
Venom (2018) #1 | Donny Cates and Ryan Stegman's run begins. The best modern start.
Venom (2021) #1 | Al Ewing and Ram V's run begins, straight after King in Black.
All-New Venom #1 | A mystery over who the new Venom is.
""", """
Venom: Lethal Protector #6 | A complete story in six issues.
Venom (2011) #42 | The end of Flash Thompson's series.
Venom (2018) #35 | The end of Donny Cates's run.
Venom (2021) #39 | The end of the series.
"""),
"moon-knight": ("""
Moon Knight (1980) #1 | His first ongoing series, with his origin.
Moon Knight (2006) #1 | Charlie Huston and David Finch's darker return.
Moon Knight (2014) #1 | Warren Ellis and Declan Shalvey's run. Each issue is its own story.
Moon Knight (2016) #1 | Jeff Lemire and Greg Smallwood's run begins.
Moon Knight (2021) #1 | Jed MacKay's run begins at the Midnight Mission. The best modern start.
""", """
Moon Knight (1980) #38 | The end of the original series.
Moon Knight (2011) #12 | The end of Bendis and Maleev's run.
Moon Knight (2014) #6 | The end of Ellis and Shalvey's six issues.
Moon Knight (2016) #14 | The end of Lemire and Smallwood's story.
Moon Knight (2021) #30 | The end of the 2021 series.
"""),
"miles-morales": ("""
Ultimate Comics: Spider-Man (2011) #1 | Miles's origin, from the beginning.
Spider-Man (2016) #1 | Miles arrives in the main Marvel universe.
Miles Morales: Spider-Man (2018) #1 | Saladin Ahmed's run begins.
Miles Morales: Spider-Man (2022) #1 | Cody Ziglar's run begins.
Miles Morales: Spider-Man (2026) #1 | The newest place to jump on.
""", """
Ultimate Comics: Spider-Man (2011) #28 | The end of his first series.
Miles Morales: Ultimate Spider-Man #12 | The end of his time in the Ultimate universe.
Spider-Man #240 | The end of Brian Michael Bendis's run with the character he co-created.
Miles Morales: Spider-Man (2018) #42 | The end of Saladin Ahmed's run.
Miles Morales: Spider-Man (2022) #42 | The end of the 2022 series.
"""),
"punisher": ("""
The Punisher (1986) #1 | His first solo series.
The Punisher (1987) #1 | His first ongoing series.
The Punisher (2000) #1 | Garth Ennis and Steve Dillon's Welcome Back, Frank begins.
The Punisher (2004) #1 | Garth Ennis's MAX series, for adults. It stands on its own.
The Punisher (2011) #1 | Greg Rucka's run begins.
Punisher (2022) #1 | Jason Aaron's run begins, with Frank leading the Hand.
Punisher (2026) #1 | The newest place to jump on.
""", """
The Punisher (1986) #5 | A complete story in five issues.
The Punisher (2000) #12 | The end of Welcome Back, Frank.
The Punisher (2004) #60 | The end of Garth Ennis's MAX run.
PunisherMAX #22 | The end of Jason Aaron and Steve Dillon's MAX series.
Punisher (2022) #12 | The end of Jason Aaron's story.
"""),
"black-panther": ("""
Jungle Action #6 | Don McGregor's Panther's Rage begins.
Black Panther (1977) #1 | Jack Kirby's series begins.
Black Panther (1998) #1 | Christopher Priest's run begins.
Black Panther (2005) #1 | Reginald Hudlin and John Romita Jr. retell the origin.
Black Panther (2016) #1 | Ta-Nehisi Coates's run begins.
Black Panther (2021) #1 | John Ridley's run begins.
""", """
Jungle Action #18 | The epilogue to Panther's Rage.
Black Panther (1998) #62 | The end of Christopher Priest's series.
Black Panther (2005) #41 | The end of the 2005 series.
Black Panther (2018) #25 | The end of Ta-Nehisi Coates's run.
Black Panther (2021) #15 | The end of John Ridley's run.
"""),
"she-hulk": ("""
The Savage She-Hulk #1 | Jennifer Walters's first appearance and origin.
The Sensational She-Hulk #1 | John Byrne's funny series where she talks to the reader.
She-Hulk (2004) #1 | Dan Slott's superhero law comedy begins.
She-Hulk (2014) #1 | Charles Soule and Javier Pulido's short, complete run.
She-Hulk (2022) #1 | Rainbow Rowell's run begins.
""", """
The Savage She-Hulk #25 | The end of her first series.
The Sensational She-Hulk #60 | The end of the series.
She-Hulk (2005) #21 | The end of Dan Slott's run.
She-Hulk (2014) #12 | The end of Charles Soule's run.
Sensational She-Hulk (2023) #10 | The end of Rainbow Rowell's run.
"""),
"ms-marvel": ("""
Ms. Marvel (2014) #1 | Kamala Khan's origin, from the beginning.
The Magnificent Ms. Marvel #1 | Saladin Ahmed takes over as writer.
Ms. Marvel: Beyond the Limit #1 | A short series that's easy to try.
""", """
Ms. Marvel (2014) #19 | The end of the first series.
Ms. Marvel (2015) #38 | The end of G. Willow Wilson's run.
The Magnificent Ms. Marvel #18 | The end of Saladin Ahmed's run.
"""),
"batman": ("""
Batman: Year One | Bruce's first year as Batman. The usual place to start.
Batman: The Long Halloween | An early mystery that works on its own.
Batman: Hush | A tour of Batman's allies and enemies, with little needed first.
Batman and Son | Grant Morrison's run begins, and Damian Wayne arrives.
Batman Vol. 1: The Court of Owls | Scott Snyder and Greg Capullo's run begins. The best modern start.
Batman Vol. 1: I Am Gotham | Tom King's run begins.
""", """
Batman: Dark Victory | Finishes the story of The Long Halloween.
Batman: No Man's Land | The end of the big 1990s Gotham disasters.
Batman: Whatever Happened to the Caped Crusader? | Neil Gaiman's goodbye to Batman.
Batman Incorporated (Vol. 2) | The end of Grant Morrison's story.
Batman Vol. 10: Epilogue | The end of Scott Snyder and Greg Capullo's run.
Batman Vol. 13: The City of Bane Part 2 | The end of Tom King's run on the main series.
Batman: The Dark Knight Returns | A possible last Batman story, set in the future.
"""),
"superman": ("""
Superman (1939) #1 | Superman's first solo comic.
Superman (1987) #1 | John Byrne's fresh start after Crisis on Infinite Earths.
Superman (2016) #1 | Peter J. Tomasi and Patrick Gleason's run begins, with Clark as a dad.
Superman (2018) #1 | Brian Michael Bendis's run begins.
Superman: Son of Kal-El #1 | Jon Kent steps up as Superman.
Superman (2023) #1 | Joshua Williamson's run begins. The best modern start.
""", """
Superman (1939) #423 | Part one of Alan Moore's farewell to the classic Superman. It ends in Action Comics #583.
Superman (1987) #22 | The end of John Byrne's run.
Superman (1987) #75 | The famous last fight of The Death of Superman.
Superman (1987) #82 | The end of the story that began with The Death of Superman.
Superman (2011) #52 | The end of the New 52 Superman.
Superman (2016) #45 | The end of Tomasi and Gleason's run.
Superman (2018) #28 | The end of Brian Michael Bendis's run.
"""),
"wonder-woman": ("""
Wonder Woman (1942) #1 | Her first solo comic.
Wonder Woman (1987) #1 | George Pérez's fresh start and a new origin.
Wonder Woman (1987) #195 | Greg Rucka's first run begins.
Wonder Woman (2006) #14 | Gail Simone's run begins.
Wonder Woman (2011) #1 | Brian Azzarello and Cliff Chiang's run. It stands on its own.
Wonder Woman (2016) #1 | Greg Rucka returns.
Wonder Woman (2023) #1 | Tom King and Daniel Sampere's run begins. The newest place to jump on.
""", """
Wonder Woman (1942) #329 | The end of the original series.
Wonder Woman (1987) #62 | The end of George Pérez's run.
Wonder Woman (1987) #226 | The end of Greg Rucka's first run.
Wonder Woman (2006) #44 | The end of Gail Simone's run.
Wonder Woman (2011) #35 | The end of Azzarello and Chiang's story.
Wonder Woman (2016) #25 | The end of Greg Rucka's second run.
Wonder Woman #800 | The end of the series before the 2023 relaunch.
"""),
"flash": ("""
Showcase #4 | Barry Allen's first appearance.
The Flash (1987) #1 | Wally West takes over as the Flash.
The Flash (1987) #62 | Mark Waid's Year One story for Wally. A great place to meet him.
The Flash (1987) #164 | Geoff Johns's run begins.
The Flash (2011) #1 | Francis Manapul and Brian Buccellato's run begins with Barry.
The Flash (2016) #1 | Joshua Williamson's run begins.
The Flash #768 | Jeremy Adams's run begins and brings Wally back to the lead.
The Flash (2023) #1 | Si Spurrier's stranger, cosmic run begins.
""", """
The Flash (1959) #350 | The end of Barry's original series.
The Flash (1987) #100 | The end of Terminal Velocity.
The Flash (1987) #225 | The end of Geoff Johns's first run.
The Flash (2011) #25 | The end of Francis Manapul's run.
The Flash #762 | The end of Joshua Williamson's run.
The Flash #800 | The end of Jeremy Adams's run.
The Flash (2023) #25 | The end of Si Spurrier's run.
"""),
"green-lantern": ("""
Showcase #22 | Hal Jordan's first appearance.
Green Lantern (1960) #76 | Denny O'Neil and Neal Adams team Hal with Green Arrow.
Green Lantern (1990) #48 | Emerald Twilight begins, leading to a new Green Lantern, Kyle Rayner.
Green Lantern: Rebirth #1 | Geoff Johns brings Hal back. The best modern start.
Green Lantern (2005) #1 | The ongoing series that follows Rebirth.
The Green Lantern #1 | Grant Morrison and Liam Sharp's space-cop series. It mostly stands alone.
Green Lantern (2023) #1 | Jeremy Adams's run begins, with Hal back on Earth.
""", """
Green Lantern (1960) #224 | The end of the first series.
Green Lantern (1990) #181 | The end of Kyle Rayner's time in the lead.
Green Lantern (2005) #67 | The end of the 2005 series and War of the Green Lanterns.
Green Lantern (2011) #20 | The end of Geoff Johns's nine-year story.
Hal Jordan and the Green Lantern Corps #50 | The end of Robert Venditti's run.
The Green Lantern Season Two #12 | The end of Morrison and Sharp's story.
"""),
"nightwing": ("""
Nightwing (1995) #1 | His first solo miniseries.
Nightwing (1996) #1 | Chuck Dixon and Scott McDaniel move him to Blüdhaven.
Nightwing (2011) #1 | Kyle Higgins's New 52 run begins.
Grayson #1 | Dick becomes a spy. It works on its own.
Nightwing (2016) #1 | The Rebirth series begins.
Nightwing (2016) #78 | Tom Taylor and Bruno Redondo's run begins. The best modern start.
Nightwing (2016) #119 | Dan Watters's run begins.
""", """
Nightwing (1996) #70 | The end of Chuck Dixon's run.
Nightwing (1996) #153 | The end of the original series.
Nightwing (2011) #30 | The end of the New 52 series. Grayson carries on from here.
Grayson #20 | The end of the spy series.
Nightwing (2016) #118 | The end of Taylor and Redondo's run.
"""),
"harley-quinn": ("""
Harley Quinn (2000) #1 | Her first ongoing series, by Karl Kesel and Terry Dodson.
Harley Quinn (2013) #1 | Amanda Conner and Jimmy Palmiotti move her to Coney Island.
Harley Quinn (2016) #1 | Conner and Palmiotti's run carries on with a new #1.
Harley Quinn (2021) #1 | Stephanie Phillips's run begins, with Harley back in Gotham.
Harley Quinn (2021) #28 | Tini Howard's run begins.
""", """
Harley Quinn (2000) #38 | The end of her first series.
Harley Quinn (2016) #34 | The end of Conner and Palmiotti's run.
Harley Quinn (2016) #75 | The end of the 2016 series.
Harley Quinn (2021) #27 | The end of Stephanie Phillips's run.
"""),
"justice-league": ("""
The Brave and the Bold #28 | The team's first appearance.
Justice League (1987) #1 | The funny version, by Keith Giffen, J.M. DeMatteis and Kevin Maguire.
JLA #1 | Grant Morrison and Howard Porter bring back the biggest heroes.
Justice League (2011) #1 | Geoff Johns and Jim Lee's new origin. The easiest start.
Justice League (2018) #1 | Scott Snyder's run begins.
Justice League Unlimited (2024) #1 | Mark Waid and Dan Mora's relaunch. The newest place to jump on.
""", """
Justice League of America (1960) #261 | The end of the original series.
Justice League America #60 | The end of Giffen and DeMatteis's run.
JLA #41 | The end of Grant Morrison's run.
JLA #125 | The end of the 1997 series.
Justice League (2011) #50 | The end of Darkseid War and Geoff Johns's run.
Justice League (2018) #39 | The end of Scott Snyder's run. Dark Nights: Death Metal carries on from here.
Justice League (2018) #75 | The end of the 2018 series.
"""),
"teen-titans": ("""
Teen Titans (1966) #1 | The original team's first series.
The New Teen Titans (1980) #1 | Marv Wolfman and George Pérez's team. The classic place to start.
The Titans (1999) #1 | The original members reunite as adults.
Teen Titans (2003) #1 | Geoff Johns's run begins with a new generation.
Teen Titans (2016) #1 | Damian Wayne puts together a new team.
Titans (2023) #1 | Tom Taylor and Nicola Scott's run begins. The best modern start.
""", """
Tales of the Teen Titans #44 | Near the end of The Judas Contract, which finishes in Annual #3.
The New Titans #130 | The end of Marv Wolfman's 16-year run.
Teen Titans (2003) #100 | The end of the 2003 series.
Titans (2016) #36 | The end of the 2016 series.
Titans (2023) #15 | The end of Tom Taylor's run.
"""),
"sandman": ("""
The Sandman #1 | The beginning of Dream's story.
The Sandman #8 | A one-issue story that introduces Death. Many readers get hooked here.
The Sandman: Overture #1 | A prequel, best read after the main series.
""", """
The Sandman #16 | The end of The Doll's House. A good place to decide if it's for you.
The Sandman #75 | The end of the main series.
The Sandman: Overture #6 | The end of the prequel.
"""),
"y-the-last-man": ("""
Y: The Last Man #1 | One continuous story, so start at the beginning.
""", """
Y: The Last Man #60 | The end of the story.
"""),
"invincible": ("""
Invincible #1 | One continuous story, so start at the beginning.
""", """
Invincible #13 | The end of the first big story, and the fallout from it.
Invincible #144 | The end of the story.
"""),
"walking-dead": ("""
The Walking Dead #1 | One continuous story, so start at the beginning.
The Walking Dead #127 | A new chapter that begins after a jump forward in time.
""", """
The Walking Dead #48 | The end of the prison story.
The Walking Dead #126 | The end of All Out War, just before the jump forward in time.
The Walking Dead #193 | The end of the story.
"""),
"saga": ("""
Saga #1 | One continuous story, so start at the beginning.
Saga #55 | The story picks up again after a break of more than three years. Only for readers who know the first 54 issues.
""", """
Saga #54 | The halfway point, where the series took a break of more than three years.
"""),
"spawn": ("""
Spawn #1 | Al Simmons's origin, by Todd McFarlane.
Spawn #185 | A new Spawn takes over, so it works as a fresh start.
""", """
Spawn #184 | The last issue before a new Spawn takes over.
Spawn #300 | A big anniversary issue.
"""),
"the-boys": ("""
The Boys #1 | One continuous story, so start at the beginning.
""", """
The Boys #72 | The end of the story.
"""),
"hellboy": ("""
Hellboy: Seed of Destruction #1 | Hellboy's first miniseries and origin.
Hellboy: The Crooked Man #1 | A folk-horror story that stands on its own.
""", """
Hellboy: Conqueror Worm #4 | The end of Hellboy's early adventures with the B.P.R.D.
Hellboy: The Fury #3 | The end of the story that began in Darkness Calls.
Hellboy in Hell #10 | The end of Mike Mignola's main Hellboy story.
"""),
}


def _bare(name):
    return re.sub(r"\s*\(\d{4}\)", "", name).strip()


def resolve(lib_id, items):
    """[(index, item, 'start' or 'stop', why)] in reading order. Missing issues are reported and left out."""
    names, bare = {}, {}
    for i, x in enumerate(items):
        names.setdefault(x["name"], []).append(i)
        bare.setdefault(_bare(x["name"]), []).append(i)
    out = []
    for kind, block in zip(("start", "stop"), POINTS.get(lib_id, ("", ""))):
        for line in block.strip().splitlines():
            want, why = (s.strip() for s in line.split(" | ", 1))
            hits = names.get(want) or bare.get(want) or []
            year = re.search(r"\((\d{4})\)", want)
            if not hits and year:
                hits = [i for i in bare.get(_bare(want), []) if year[1] in str(items[i].get("title"))]
            if len(hits) != 1:
                print(f"  ! {lib_id}: '{want}' matches {len(hits)} issues, left out")
                continue
            out.append((hits[0], items[hits[0]], kind, why))
    out.sort(key=lambda p: p[0])
    ids = [p[1]["id"] for p in out]
    assert len(ids) == len(set(ids)), f"{lib_id}: an issue is listed twice"
    return out
