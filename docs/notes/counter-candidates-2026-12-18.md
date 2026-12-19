# Counter candidates *(2026-12-18)*

Kalin asked: "can you look for more events and things that could be added to the counters page?" This is the shortlist, nothing built yet. Counts are as of 18 December 2026, worked out with `scripts/counters.py`. Labels and notes follow SCHEMA, "Counters": elapsed time only, and anything that could go stale (a craft "still working") stays out of the wording. A counter that can end (like "since anyone walked on the Moon") gets an `until` the day it does.

**The grid:** the Right now page has four counters, two by two. Two more makes it three by two; five more makes three by three.

## A. For the Right now page

Ranked. **My pick for two more: 1 and 2.** For five: add 3, 4, and either 5 (needs a new event) or 6.

**Picked (Kalin, 2026-12-19): 1 and 3**, robots at Mars and Landsat, added the same day. Landsat's label says "Landsat satellites" and its note "Satellite after satellite, it's the longest unbroken record of Earth's land from space", because Landsat is a series, not one satellite (Kalin asked). On the page they sit after the space station, so the first row is the three "without a break" counts.

1. **Robots at Mars without a break** on `1997-07-04-mars-pathfinder` (tier 6)
   - `from: 1997-07-04`, label "of robots at work on or around Mars without a break", note "Anyone younger than {years} has never lived a day when no robot was working at Mars."
   - Reads: **29 years, 5 months and 14 days.**
   - Why: it's the robot twin of the space station counter. Since Pathfinder landed, at least one spacecraft has been working on or around Mars at all times, counting every country's.
   - Sources: [NASA History, 25 Years of Continuous Robotic Mars Exploration (2022)](https://www.nasa.gov/history/25-years-of-continuous-robotic-mars-exploration-from-pathfinder-to-perseverance); [JPL, Why no one under 20 has experienced a day without NASA at Mars (2017)](https://www.jpl.nasa.gov/news/why-no-one-under-20-has-experienced-a-day-without-nasa-at-mars/) (the note borrows that headline's idea).
2. **The Space Age** on `1957-10-04-sputnik-1` (tier 6)
   - `from: 1957-10-04`, label "since the Space Age began", note "Its first beeps, moving at the speed of light, are now more than {years} light-years from Earth."
   - Reads: **69 years, 2 months and 14 days** (so: more than 69 light-years).
   - Why: the count everything else on the page sits inside. The note is plain arithmetic (a light-year is how far light goes in a year), so it never goes stale, and "more than" stays true because `{years}` counts whole years.
   - Sources: the event's own (the date).
3. **Landsat's unbroken record** on `1972-07-23-landsat-1` (tier 6)
   - `from: 1972-07-23`, label "of Landsat watching Earth's land without a break".
   - Reads: **54 years, 4 months and 25 days.**
   - Why: it's the longest unbroken record of Earth's land from space, and it fits the "how we saw our home" thread. The event's teaser already says its successors have watched "without a break ever since".
   - Sources: [NASA Science, Landsat](https://science.nasa.gov/mission/landsat/) ("the longest continuous space-based record of Earth's land surface"); [USGS, Landsat 2025 milestones](https://www.usgs.gov/landsat-missions/news/landsat-2025-milestones-continue-missions-legacy) ("the world's longest uninterrupted record of land imagery").
4. **China's station, always lived in** on `2021-04-29-tiangong-tianhe` (tier 6)
   - `from: 2022-06-05` (the day the Shenzhou-14 crew moved in), label "of people living on China's space station without a break".
   - Reads: **4 years, 6 months and 13 days.**
   - Why: next to the space station card it quietly shows two stations lived in at once. The `from` date isn't the event's date, so its source has to be added to the event.
   - Sources: [CBS News, China launches fresh crew to Tiangong (2023)](https://www.cbsnews.com/news/china-new-crew-tiangong-space-station) ("permanently staffed since June 2022 with the arrival of the Shenzhou-14 crew"); the handovers kept it up through 2026: Shenzhou-21 to -23 in May ([Xinhua via People's Daily, 2026-05-25](https://en.people.cn/n3/2026/0525/c90000-20459676.html)), -23 to -24 in November ([Xinhua via People's Daily, 2026-11-28](https://en.people.cn/n3/2026/1129/c90000-20524151.html)).
5. **The Arecibo message**: needs a **new event**, `1974-11-16-arecibo-message` (suggested tier 4)
   - `from: 1974-11-16`, label "since the Arecibo message left for the stars", note "It has crossed {years} of the roughly 25,000 light-years to the star cluster it was aimed at."
   - Reads: **52 years, 1 month and 2 days** (52 of 25,000 light-years).
   - Why: the best counter of the lot, and it fits the message-to-the-stars thread (Pioneer plaque, Golden Record, SETI@home). On 16 November 1974 the Arecibo telescope in Puerto Rico beamed a 1,679-bit picture (numbers, DNA, a human figure, the solar system, the telescope) at the globular cluster M13. Moments: Frank Drake tested it first on Carl Sagan, who hadn't seen it; as the warbling tone played at the ceremony, much of the audience got up and walked out of the tent to gaze up at the dish.
   - Sources: [Cornell Chronicle (1999)](https://news.cornell.edu/index.php/node/282623); [Nadia Drake, National Geographic (2014)](https://www.nationalgeographic.com/science/article/40-years-ago-earth-beamed-its-first-postcard-to-the-stars); [The Staff at the NAIC, Icarus 26 (1975)](https://ui.adsabs.harvard.edu/abs/10.1016/0019-1035(75)90116-5/abstract). Wikipedia says M13 is "more than 25,000" light-years away, Cornell and Nat Geo say 25,000; "roughly" covers both.
6. **Since anyone died in space** on `1971-06-30-soyuz-11` (tier 6)
   - `from: 1971-06-30`, label "since anyone died in space".
   - Reads: **55 years, 5 months and 18 days.**
   - Why: honest and sobering, in the spirit of "no sugarcoating". Your call on tone: it's the one card about loss. It would also settle the event's open note ("confirm that wording with a source").
   - Sources: [Astronomy, How many astronauts have died in space?](https://www.astronomy.com/space-exploration/how-many-astronauts-have-died-in-space/) ("the first (and, so far, only) deaths to occur in space"); [Amy Shira Teitel, Discover, Only Three People Have Died in Space (2017)](https://www.discovermagazine.com/the-sciences/only-three-people-have-died-in-space). No NASA page says it outright; "in space" means above the Kármán line, 100 km up, and the crew died well above it.

**A note for a counter you already have:** Apollo 17's could take "Anyone younger than {years} was born after the last footstep on the Moon. That's most people alive today." The world's median age is about 30 ([Our World in Data, from UN World Population Prospects 2024](https://ourworldindata.org/data-insights/how-old-are-you-compared-to-most-people)), and the UN projects it passing 40 only by 2100, always well under the count, so "most people" stays true.

## B. Sidebar counters only (event pages, not the Right now page)

These read well at the top of their own page but would crowd the Right now page. All use the event's date and sources.

| Event | Label | Reads |
|---|---|---|
| `1958-03-17-vanguard-1` | in orbit | 68 years, 9 months and 1 day |
| `1961-04-12-gagarin-vostok-1` | since the first person went to space | 65 years, 8 months and 6 days |
| `1969-07-20-apollo-11-moon-landing` | since the first footstep on the Moon | 57 years, 4 months and 28 days |
| `2003-02-01-columbia` | since Columbia and her crew were lost | 23 years, 10 months and 17 days |
| `2011-07-21-last-shuttle-flight` | since a space shuttle last flew | 15 years, 4 months and 27 days |
| `2012-08-05-curiosity-lands` | since Curiosity landed on Mars | 14 years, 4 months and 13 days |
| `2012-08-25-voyager-1-interstellar` | since anything made by people first reached interstellar space | 14 years, 3 months and 23 days |
| `2021-12-25-jwst-launch` | in space | 4 years, 11 months and 23 days |

Vanguard 1's is the oldest thing in orbit (its title says so already). For Columbia, "since a crew was last lost" would be stronger, but I didn't find a source that says no crew has been lost on an orbital flight since; SpaceShipTwo's 2014 crash killed a pilot on a suborbital test flight, which complicates the wording.

## C. Final counts (event pages, frozen with `until`)

The schema already supports these: a counter with `until` shows "The final count" and stops. They belong on their pages, not the Right now page, whose lead is "Some of this story isn't over."

| Event | `from` → `until` | Reads | Label and note |
|---|---|---|---|
| `2004-01-24-opportunity-lands` | 2004-01-24 → 2018-06-10 | 14 years, 4 months and 17 days | "of work on Mars"; note "It was built to last 90 Martian days." ([NASA, 2019](https://www.nasa.gov/news-release/nasas-record-setting-opportunity-rover-mission-on-mars-comes-to-end): final communication 10 June 2018, designed for 90 Martian days) |
| `2021-04-19-ingenuity-first-flight` | 2021-04-19 → 2024-01-18 | 2 years, 8 months and 30 days | "of flying on Mars"; note "It was meant to fly up to five times. It flew 72." ([JPL, 2024](https://www.jpl.nasa.gov/news/after-three-years-on-mars-nasas-ingenuity-helicopter-mission-ends/)) |
| `2020-05-30-crew-dragon-demo-2` | 2011-07-08 → 2020-05-30 | 8 years, 10 months and 22 days | "with no astronaut launched from American soil" ([NASA, STS-135](https://www.nasa.gov/mission/sts-135): last shuttle launch 8 July 2011) |
| `2026-04-01-artemis-ii` | 1972-12-19 → (date to check) | about 53 years, 3 months | "with no one beyond Earth orbit". Needs the day Artemis II left Earth orbit (its translunar burn), not the launch day; Apollo 17 splashed down 19 Dec 1972 |
| `1986-02-20-mir` | 1986-02-20 → 2001-03-23 | 15 years, 1 month and 3 days | "in orbit" (dates in the event's sources) |
| `2004-06-30-cassini-saturn` | 2004-06-30 → 2017-09-15 | 13 years, 2 months and 16 days | "at Saturn" |
| `1972-03-02-pioneer-10-plaque` | 1972-03-02 → 2003-01-23 | 30 years, 10 months and 21 days | "of calling home" (the teaser already says nearly 31 years, so this one may be redundant) |

## D. New kinds of counter (need code)

- **Voyager 1, live.** A ticking distance ("25.9 billion km from Earth, 17 km farther every second") or signal time ("a signal takes 1 day and N minutes to reach us"), tied to the light-day event of 18 November (`2026-11-18-voyager-1-light-day`). The catch: Voyager 1 is about 35° above the plane of Earth's orbit, and by my arithmetic Earth's motion around the Sun swings the Earth–Voyager distance by about seven light-minutes either way over a year, so from about late January to late April each year it actually gets *closer* to Earth. A straight-line formula would be minutes off, and a signal time that runs backwards would confuse. Two ways round it: count from the Sun, which only ever grows (about 17 km/s, 3.5 AU a year, per [NASA](https://science.nasa.gov/mission/voyager1)), or bake a daily table from JPL's Horizons ephemeris into the build. Either is a small change to `counters.py` and `site.js`. I'd do the Sun version.
- **People in space right now.** Not recommended: it needs a third-party live feed, which breaks the site's "plain static pages, nothing loads from elsewhere" approach and quietly goes wrong when the feed stalls.
- **Running totals** (people who've flown, people who've walked on the Moon). Not recommended: they're facts that go stale, which SCHEMA keeps out of counters.

## Considered and set aside

- **Polyakov's 437 days:** a final count would read "1 year, 2 months and 14 days", weaker than "437 days", and the note's `{days}` would say 438, because it counts calendar days and the flight was 437 days and 18 hours.
- **The first GPS satellite (1978):** "anyone younger than N has never lived without GPS" isn't true; the public got it much later.
- **Two stations lived in at once:** the first overlap was June 2021, then a gap, then unbroken since June 2022. Too fiddly for a label; candidate 4 implies it.
- **Spirit:** Pathfinder's counter covers Mars, and Opportunity is the better final count.
- **The Outer Space Treaty, NASA's founding, Star Trek's premiere:** true, but there's not much to feel in the count.
