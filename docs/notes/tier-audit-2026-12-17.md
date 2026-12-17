# Tier audit, 2026-12-17

Kalin asked (2026-12-17) whether some of the 31 text-only (tier 2) events deserve the web, whether the rest should be cut, and whether some web events should go too. A first for every country, group and kind of task would swamp the timeline, so the cutoff is how interesting the event is and how likely it is to catch a reader. That rule is now in VISION, "Not every first makes the web".

Claude went through all 31 tier 2 events and all 174 at tier 4 (tier 6 is the book set and was left alone, apart from the Columbus and Kibo merge already flagged). The suggestions are in the review sheet's new **Claude suggests**, **Why** and **OK?** columns, with a key on its Key sheet. Nothing in the data changes until Kalin ticks them and asks for the sheet to be applied.

- **Cuts go to tier 1, not 0.** Tier 0 removes an event from the tweets too, and "first person from your country, on this day" posts suit the tweets; a tier 1 event needs nothing but a source and, later, a tweet.
- **If Kalin takes every firm suggestion**, the web goes from 328 events to 326 (13 up, 15 off). With every "maybe" as well, it's 321 (17 up, 24 off). Every tier 2 event has a suggestion, up or down, so taking them all would empty tier 2 and make the text timeline and the web the same set.
- **Promoted events need the usual web work:** a goal (none of the tier 2 events has one), a moment check, and starter images.
- **Still open:** the other 1980–81 Interkosmos firsts (Farkas, Gürragchaa, Prunariu) aren't in the data. Under the new rule they'd go in at tier 1, if Kalin wants them.

## Result (applied 2026-12-17)

Kalin set the tiers in the sheet himself rather than ticking OK?, and put everything leaving the web at **tier 2**, not 1: it stays in the text timeline and the tweets. VISION's rule says so now.

- **Up to the web (16):** every suggestion but one, the four "maybe" events included. SOHO lost and found stayed at tier 2 (asked Kalin whether he meant to).
- **Off the web, to tier 2 (21):** all the firm cuts, 8 of the 9 "maybe" cuts and 7 merges.
- **Kept on the web:** two of the laws (the Communications Satellite Act and the 1984 Commercial Space Launch Act) and Bumper 5. The 14 tier 2 events marked for tier 1 simply stay at 2.
- **Merges done** (Kalin agreed to all of them): the first N1 into the second, Pioneer 10's belt crossing into its Jupiter flyby, Skylab's launch into the Skylab 2 rescue (retitled), the 2004 Amendments into SpaceShipOne, COTS into the CRS contract, Kibo into Columbus (one entry, retitled, with Kibo's teaser leading) and Voyager 2's crossing into Voyager 1's. Each partner took the merged event's main lines as `meaning`, with its moments and sources; Skylab 2 also took the launch's `cause`. Both sides have a `notes` line.
- **The web is now 323 events** (153 at tier 6, 170 at tier 4); 36 events are at tier 2.
- **Pages to delete on the server:** `build_web.py` removed these 21 folders from `outputs/web/`, but an FTP upload won't delete them from kalinflash.com: `1946-05-10-v2-cosmic-radiation`, `1950-08-31-first-mouse`, `1958-12-13-gordo`, `1960-03-11-pioneer-5`, `1962-03-07-oso-1`, `1968-01-22-apollo-5`, `1969-02-21-n1-first-launch`, `1969-12-23-juan-the-monkey`, `1972-07-15-pioneer-10-asteroid-belt`, `1973-05-14-skylab-launch`, `1980-03-26-arianespace`, `1997-10-15-cassini-launch`, `1999-11-20-shenzhou-1`, `2001-02-10-destiny-lab`, `2004-12-23-commercial-space-launch-amendments`, `2006-08-18-cots`, `2007-10-24-change-1`, `2007-11-07-kaguya-earthrise`, `2008-03-14-kibo`, `2016-09-01-amos-6-explosion`, `2018-11-05-voyager-2-interstellar`. The Argentine flag (`assets/flags/ar.svg`) went too.
- **Next:** the 16 promoted events need goals (teaser and goal pass) and starter images.

## Applying the sheet

1. Read the sheet: Tier, Claude suggests, OK?, the exception columns and Your comments, by header name (the ID column is now R).
2. A ticked row takes Claude's suggestion; an unticked row takes whatever is in Tier.
3. Run `review_sheet.py apply`, then do the merges by hand: move the merged event's lines, moments and sources to its partner, retitle the partner if needed, and add a `notes` line on both.
4. Promoted events join the teaser and goal pass. `review_sheet.py export` doesn't know the three audit columns, so a fresh export drops them.

## Up to the web: tier 2 to 4 (13)

Strong enough to earn a page.

| Event | Why |
|---|---|
| Phạm Tuân of Vietnam becomes the first person from Asia in space (`1980-07-23-pham-tuan`) | First person from Asia, five years after the war in Vietnam ended; "home became the Earth" is one of the best lines we have. |
| Arnaldo Tamayo Méndez of Cuba becomes the first person from Latin America, and the first of African descent, in space (`1980-09-18-tamayo-mendez`) | First Latin American and first person of African descent in space; an orphaned shoeshine boy who became a cosmonaut. |
| Rakesh Sharma becomes the first Indian in space (`1984-04-03-rakesh-sharma`) | First Indian; his "better than the whole world" answer to Indira Gandhi is famous across India. |
| Sultan bin Salman Al Saud becomes the first Arab and first Muslim in space (`1985-06-17-sultan-bin-salman`) | First Arab and first Muslim; the crew pointing out countries, then continents, then the whole Earth. |
| Richard Feynman drops a piece of O-ring into ice water and shows the world what went wrong (`1986-02-11-feynman-o-ring`) | One of the most famous scenes in the whole history, plus Sally Ride's secret clue. |
| The first Afghan in space is stranded in orbit for a day when his capsule won't come home (`1988-09-06-soyuz-tm-5-stranded`) | First Afghan, 26 hours stuck in a tiny capsule, and a Soviet commander who took the blame. |
| Helen Sharman, a chemist who answered a radio ad, becomes the first Briton in space (`1991-05-18-helen-sharman`) | A chemist at a candy company answers a radio ad and flies to space. |
| The Sun-watching SOHO spacecraft goes silent, and is found again by radar a month later (`1998-06-25-soho-lost-and-found`) | A lost observatory found by bouncing radar off it, then brought back to life. |
| Mark Shuttleworth becomes the first African in space (`2002-04-25-mark-shuttleworth`) | First African in space, Mandela's "Afronaut". |
| John Herrington, an enrolled member of the Chickasaw Nation, becomes the first Native American in space (`2002-11-23-john-herrington`) | First Native American; the eagle feather and the Chickasaw flag. |
| Barbara Morgan, Christa McAuliffe's backup, flies 21 years after Challenger (`2007-08-08-barbara-morgan`) | McAuliffe's backup finally teaches from space, 21 years after Challenger. |
| Malaysia's first astronaut flies during Ramadan, with a guidebook on how to pray in orbit (`2007-10-10-muszaphar-shukor`) | How do you face Mecca at 27,000 km an hour? A question readers can't resist. |
| Ed Dwight, America's first Black astronaut candidate, finally flies to space at 90 (`2024-05-19-ed-dwight`) | A 60-year wait, and VISION's "Who gets to go" arc already names him. |

## Maybe up to the web (4)

Borderline calls.

| Event | Why |
|---|---|
| Rodolfo Neri Vela becomes the first Mexican in space, and brings tortillas (`1985-11-26-neri-vela`) | Borderline: a national first, but tortillas in orbit, still eaten today, is a great hook. |
| NASA scientists announce possible signs of ancient life in a meteorite from Mars (`1996-08-07-alh84001`) | Borderline: a famous claim most scientists came to doubt, which revived the search for life on Mars. |
| Anousheh Ansari becomes the first woman to pay her own way to space, and the first Iranian-born person in orbit (`2006-09-18-anousheh-ansari`) | Borderline: first woman to pay her own way; she blogged it all, and space smelled like a burnt almond cookie. |
| Christina Koch and Jessica Meir make the first spacewalk by an all-woman team (`2019-10-18-all-woman-spacewalk`) | Borderline: the first try was called off for lack of a spacesuit that fit, which made headlines. |

## Down to tweets: tier 2 to 1 (11)

They leave the text timeline too; the tweets keep them.

| Event | Why |
|---|---|
| Sigmund Jähn of East Germany becomes the first German in space (`1978-08-26-sigmund-jahn`) | A national first; Remek (1978) already tells the Interkosmos story. |
| Marc Garneau becomes the first Canadian in space (`1984-10-05-marc-garneau`) | A national first without a strong hook; Alouette 1 carries Canada. |
| For the first time, a crew cuts a mission short because one of them is sick (`1985-11-21-vasyutin-illness`) | A real first with little story; the TASS quote makes a good tweet. |
| Ellen Ochoa becomes the first Hispanic woman in space (`1993-04-08-ellen-ochoa`) | A group first with no hook from the flight; the flute makes a good tweet. |
| Shannon Lucid comes home after six months on Mir, an American record (`1996-09-26-shannon-lucid`) | A record broken many times since; the Shuttle-Mir docking carries the partnership. |
| The first memorial spaceflight carries the ashes of Gene Roddenberry, Timothy Leary and 22 others into orbit (`1997-04-21-celestis-founders-flight`) | Shoemaker on the Moon and Tombaugh on New Horizons already tell the ashes-in-space story. |
| Kalpana Chawla becomes the first Indian-born woman in space (`1997-11-19-kalpana-chawla`) | She's named and remembered on the Columbia page. |
| Liu Yang becomes the first Chinese woman in space, on China's first crewed docking (`2012-06-16-liu-yang`) | A national first without a hook; China already has many web events. |
| Hazzaa Al Mansouri becomes the first Emirati in space (`2019-09-25-hazzaa-al-mansouri`) | The Hope Mars probe carries the UAE's story. |
| Rayyanah Barnawi becomes the first Saudi woman in space (`2023-05-21-rayyanah-barnawi`) | A national first with no hook from the flight. |
| Astronauts from India, Poland and Hungary return their countries to space after four decades (`2025-06-25-axiom-4`) | Shukla's return can be a line on Rakesh Sharma's page. |

## Maybe down to tweets, from tier 2 (3)

Borderline calls.

| Event | Why |
|---|---|
| Kathryn Sullivan becomes the first American woman to walk in space (`1984-10-11-kathryn-sullivan`) | Borderline: good moments, but Savitskaya's spacewalk already marks the first woman outside. |
| The first balloons on another planet drift through the clouds of Venus, tracked from around the world (`1985-06-11-vega-balloons`) | Borderline: a lovely first, but Venus already has seven web events. |
| Franklin Chang-Díaz becomes the first Hispanic American astronaut in space (`1986-01-12-chang-diaz`) | Borderline: a strong life story, but nothing from the flight itself. |

## Off the web: tier 4 to 1 (6)

| Event | Why |
|---|---|
| The first successful American V-2 flight carries science instruments to space (`1946-05-10-v2-cosmic-radiation`) | The October 1946 V-2 photos already show a captured weapon turned to science. |
| A mouse is filmed in weightlessness during a V-2 flight (`1950-08-31-first-mouse`) | Fruit flies, Albert II and the dogs cover the early animal flights. |
| Pioneer 5 maps the space between the planets (`1960-03-11-pioneer-5`) | A science first without a hook. |
| OSO-1, the first orbiting solar observatory (`1962-03-07-oso-1`) | A science first without a hook; SOHO and Parker carry the Sun. |
| China sends its first probe to the Moon, Chang'e 1 (`2007-10-24-change-1`) | China's Moon program has four more web events; this one has no hook. |
| Japan's Kaguya films Earth rising over the Moon in high definition (`2007-11-07-kaguya-earthrise`) | An HD remake of Apollo 8's Earthrise. |

## Merge, then tier 1 (9)

The event's best lines (a sentence, a moment, its sources) move to the event named, which may need a new title; the merged event drops to tier 1 and keeps its own tweet. Kibo is the only tier 6 event in the audit.

| Event | Why |
|---|---|
| Kennedy signs the Communications Satellite Act (`1962-08-31-communications-satellite-act`) | A law. Comsat, the company it created, managed Early Bird: fold a line into Early Bird (1965). |
| The Soviet N1 Moon rocket fails on its first flight (`1969-02-21-n1-first-launch`) | Merge into the second N1 failure (July 1969), the dramatic one. |
| Pioneer 10 enters the asteroid belt (`1972-07-15-pioneer-10-asteroid-belt`) | Merge into Pioneer 10's Jupiter flyby (1973); four Pioneer 10 events is a lot. |
| Skylab, America's first space station, reaches orbit badly damaged (`1973-05-14-skylab-launch`) | Merge into Skylab 2's rescue 11 days later, retitled to name Skylab as America's first station. |
| The Commercial Space Launch Act lets private companies launch rockets under one license (`1984-10-30-commercial-space-launch-act`) | A law. Move its best line (18 agencies) to Conestoga I, which could open VISION's "Opening space" arc instead. |
| A new US law opens the door to paying passengers on private rockets (`2004-12-23-commercial-space-launch-amendments`) | A law, already flagged: merge into SpaceShipOne. |
| NASA hires private companies to build cargo ships for the space station (`2006-08-18-cots`) | Merge into the 2008 CRS contract, which tells the same story with a better hook. |
| The first piece of Japan's Kibo laboratory is attached to the space station (`2008-03-14-kibo`) | Already flagged: one entry with Columbus, the station becomes truly international. |
| Voyager 2 follows its twin out of the Sun's bubble and into interstellar space (`2018-11-05-voyager-2-interstellar`) | Merge into Voyager 1's crossing (2012); the plasma instrument line moves there. |

## Maybe off the web, tier 4 to 1 (9)

Borderline calls.

| Event | Why |
|---|---|
| Bumper 5, a small rocket riding on a captured V-2, climbs 393 kilometers, higher than anything before (`1949-02-24-bumper-5`) | Borderline: staging matters, but it's engineering without a human hook. |
| Gordo the squirrel monkey is lost at sea after a flight 600 miles up (`1958-12-13-gordo`) | Borderline: Able and Baker came home alive months later and make the same point. |
| Apollo 5, the first test flight of the lunar module (`1968-01-22-apollo-5`) | Borderline: an uncrewed test between Apollo 4 and Apollo 7. |
| Argentina sends Juan the monkey to the edge of space and brings him home (`1969-12-23-juan-the-monkey`) | Borderline: a national first without much story. |
| Arianespace, the world's first commercial launch company, is founded (`1980-03-26-arianespace`) | Borderline: a company's founding; Ariane 1 (1979) could carry it. |
| Cassini and its Huygens probe launch for Saturn, carrying 616,400 signatures from Earth (`1997-10-15-cassini-launch`) | Borderline: Cassini has four other web events; the signatures could move to its Saturn arrival. |
| China flies its first Shenzhou spacecraft, uncrewed, on a 21-hour test (`1999-11-20-shenzhou-1`) | Borderline: an uncrewed test; Yang Liwei (2003) is the milestone. |
| The American laboratory Destiny is added to the space station (`2001-02-10-destiny-lab`) | Borderline: one more station module; Zarya, Unity, Columbus and Kibo show the assembly. |
| A Falcon 9 explodes on the pad, destroying a satellite meant to bring internet to Africa (`2016-09-01-amos-6-explosion`) | Borderline: a pad explosion with no one hurt, in a long run of SpaceX events. |
