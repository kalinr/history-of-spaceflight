# Fact checks before the book (2026-12-21)

*Kalin: "I heard there was like 87 facts to check that you can do without me? can you go ahead and do that?"*

All 87 open fact checks in `open-questions.md` are settled: 27 conflicts between sources, 4 data updates and 56 unsourced claims from the events' notes. Each item there is ticked with what was found; each event's `notes` line says the same, and the sources are on the events.

**What changed:** 101 sources, 38 new moments, 36 wording changes on 28 events (a Claude batch in the current edit round, so `?edit` → "What changed" shows the old text), new "Why it mattered" lines, one date and one credit. Audited against a snapshot: no moment, quote or source was lost, and nothing changed on events outside the list except the 1984 launch act, which shares the Space Services item.

## What was wrong on the pages

- **Eileen Collins (STS-63):** the shuttle came within 33 feet of Mir, not 37 (its commander's oral history). Eight of the eleven Mercury 13 women then living came to the launch; the famous photo shows seven.
- **Shenzhou-24:** the pilot is the first Pakistani in *orbit*, not in space. Namira Salim took a short flight with Virgin Galactic in October 2023.
- **Soyuz MS-10:** the escape tower had already dropped. Motors on the shroud pulled the crew clear.
- **Baikonur, 2025:** 17 tonnes was the weight of one truss, not the platform. The page now gives the platform's length, 19 meters.
- **Vanguard 1:** a little over 3 pounds, not 4 (the 4 includes the separation device).
- **Hiten:** its little orbiter's radio failed before release, not after.
- **Blue Origin:** the secret came out through Newsweek in May 2003. Bezos's visit to the Van Horn paper was January 2005.
- **GIRD-09:** a hybrid (jellied gasoline and liquid oxygen), so not the first liquid-*fueled* Soviet rocket. New title and teaser.
- **Mars Pathfinder:** "at least 15" bounces. **STS-1:** "no crew bound for orbit" has ridden an untried rocket since. **LIFE's contract** was the astronauts' own, cleared by NASA. **Conestoga and the launch act:** Hannah founded and chaired Space Services; Slayton was president. **Europe-America 500:** title fits its launch date. **Rocket Lab:** founded 29 June 2006, so it now has an exact date and joins the calendar feeds. **Galileo:** Germany credited for the propulsion module.
- **Labeled as somebody's account, because it is one:** Belbruno on his firing, the X-15 radio transcript, Venera 14's lens cover, who spoke from Zond 5.
- **Only in our notes, never on a page:** Wally Funk's death was down as 2025; she died on 8 July 2026, at 87, the last of the Mercury 13 (now a moment).

## Kept off the pages

- The N1 as "the largest non-nuclear explosion": most of its fuel never exploded.
- Bangladesh as "the 57th country with its own satellite": no primary source, and lists count differently.
- Chris Hadfield's "75 million views": YouTube showed about 56.5 million in July 2026.

## Settled as far as it can be

- **Zond 5's voice:** Popovich said he did it live; Jodrell Bank says it could have been a recording. The page gives both. Siddiqi's *Challenge to Apollo* couldn't be reached.
- **Venera 14's soil probe:** NASA's chronicle says it hit the cover; Don Mitchell thinks it may have reached the rock. The page gives both.
- **Michael Adams's X-15:** the 1968 accident report isn't public. The transcript used matches the lines NASA quotes.

## Look again just before printing

These were true in December 2026 and will date: the Starlink count (over 11,000), Chandra's funding, and whether Voyager 1 is sending *science* data again (engineering data came back on 8 December). They're one item in `open-questions.md`.

## Method

Exa for finding and reading pages (only nasa.gov answers from the workspace's shell). Primary or official sources first, then the best newspaper or historian's account; Some sources are not in English; their titles say so where it matters. Wording went through `apply_edits.py --continue`; moments, meanings and sources through `set_text.py`.
