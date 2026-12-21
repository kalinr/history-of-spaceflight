# Future events: brainstorm *(2026-12-20)*

Kalin's idea (2026-12-20): add the future to the timeline. That means missions in the works (the return to the Moon, SpaceX's data centers in space, bigger space telescopes) and long-term ones (Moon and asteroid mining, a space elevator, mass drivers on the Moon, generation ships, spin gravity, maybe even star mining; "probably not a Dyson sphere"). This was brainstormed in one chat, and nothing is built yet. His prompts are in `PROMPTS.md`.

Statuses below are as of 2026-12-20. Anything marked *(check)* comes from Claude's memory, not a source read that day; verify it when drafting.

## Kalin's calls so far

- **The items:** he liked every item Claude suggested except the deep-time ending (see "Dropped"). In its place he wants a couple of far-future events that are vague but meaningful, like Isaac Arthur's videos about humanity billions of years from now, spread across the galaxy or farther.
- **A debris cascade** as a possible near-term accident (his idea). He wants it to include how we're trying to prevent it and what we could do if it happens.
- **Ready to draft** once the questions at the end are settled.

## Structure (Claude's suggestion; placement waiting on Kalin)

- **One timeline, not a separate page.** The timeline runs past a "today" line into the future. Why: the project is about a story still being written; a separate page reads as an appendix most people never open; and when Artemis IV flies, it becomes history in place instead of moving between pages. The book and video would end on the future anyway.
- **A divider at today**, something like "Everything after this hasn't happened yet." Future entries are styled differently (lighter, or a dashed line), and each carries a label.
- **Four labels:**
  - **Planned** ("In the works"): hardware is built or flying, with a target date and an "as of" date. When it flies, it becomes an ordinary event in the same place. If it's cancelled, it drops to tier 0 with the reason, like any cut (soft delete).
  - **Could happen:** risks that aren't anyone's plan, like the debris cascade.
  - **Someday:** no dates. Real physics with a real history; each names its first dreamer, since most of these ideas are older than people think. These come after the dated events, ordered by how far off they seem (Moon ice before space elevators, generation ships near the end).
  - **Far future:** vague eras ("in about a billion years"), closing the timeline.
- **"What stands in the way"**: each future event gets a line on what could stop it, the way past events have "What went wrong" (probably the same `cause` field, with a different heading for future events). This keeps the no-sugarcoating rule: Musk's timelines slip (Mars "in 2026" is now "five or six years"); orbital data centers face cooling, radiation and debris problems; Starship's refueling hasn't been done.
- **The inclusion bar** (this bends Decision 4, "announcements that never happened: cut"): a Planned event needs hardware built or flying; a Someday event needs real physics and a real history behind it.

## Build notes

- **SCHEMA:** a status for future events (planned, possible, someday, far future), dates allowed after today only with that status, a looser `date_precision` for target dates, an order key for undated Someday events, and era text for the far future. `build_text.py` should check these.
- **Keep future events out of** the calendar feeds, This week and the counters (no anniversaries yet). One exception that would work: a countdown to Apophis on Right now, since that date can't slip.
- **Outputs:** near-term dates go stale within a year, so the print book (and probably the video) might take only Someday and the far future. Web, text and tweets would take everything. *(Open question below.)*
- **Upkeep:** each pass over the data should check the Planned events' "as of" dates.
- **Pictures:** NASA concept art is public domain, including the 1970s NASA Ames paintings of O'Neill colonies (Rick Guidice, Don Davis). People shots: the dreamers (Tsiolkovsky, O'Neill, Goddard, Kessler) and today's engineers and crews.
- **Watch rows:** Isaac Arthur's videos fit the Someday and far-future events (list below).
- **Teachers:** a lesson where students pick a future event and argue when (or whether) it happens could come later.

## The events

### Planned (in the works)

| Event | Target | Status and notes |
| --- | --- | --- |
| Starship refueling test | Q1 2027 | Two Starships, one launched from Florida and one from Texas, dock and move a "meaningful" amount of propellant. Every Starship Moon and Mars plan depends on it. (Ars Technica, 2026-11-20) |
| Artemis III | 2027 | No longer a landing. Bresnik, Rubio, Douglas and ESA's Parmitano fly Orion for 14 days in Earth orbit, docking with a Blue Moon Mk 2 test article (crew goes aboard) and then a Starship V3 test article (no entry). (NASA, 2026-10-23) |
| Uncrewed lunar landing demos (Starship and Blue Moon) | late 2027 or early 2028 | Each lander must land and take off from the Moon uncrewed before carrying people. Musk (2026-12-07): uncrewed landings in 2028, "a decent shot" at crewed ones at the end of 2028. |
| Artemis IV | by end of 2028 | The first people on the Moon since 1972, at the south pole: two of four astronauts, about four days on the surface. NASA hasn't picked the lander. (NASA, 2026-11-04; Ars, 2026-11-20) |
| China's first moonwalk | by 2030 | Long March 10 and Mengzhou flew a combined test on 2026-02-11; Mengzhou's first uncrewed orbital flight is expected in the first half of 2027; an uncrewed Lanyue landing comes before the crewed one. China merged its robotic and crewed Moon programs on 2026-05-23. (azmth, 2026-12-07; Xinhua) |
| Chang'e 7 | 2027 (partners' date, not China's) | South-pole orbiter, lander, rover and a hopper meant to jump into a shadowed crater looking for ice. Pulled from its 2026 window on 2026-08-23 with no reason given. (azmth) |
| Moon bases | 2029–2036 (NASA); basic model by 2035 (China) | NASA paused the Gateway in March 2026 and turned to a Moon Base program; the Gateway's power and propulsion element is being reused for Space Reactor-1 Freedom, a nuclear-electric spacecraft. China and Russia's International Lunar Research Station: basic model before 2035, extended before 2045. A fission reactor on the Moon *(check NASA's current target)*. |
| Orbital data centers | first flights 2027 | The FCC granted SpaceX's Starmind (up to 1,000,000 satellites) on 2026-11-25, but only for backup radio; deadlines run from one satellite by 2033 to all of them by 2040. SpaceX's prospectus says deployment "as early as 2028"; NVIDIA's Kyber Galaxy, built with SpaceX, is "launching in 2027". Others filed: Starcloud (88,000), Blue Origin (51,600). Google's Suncatcher: two linked satellites in 2027, a New Glenn launch of rack-sized ones in Q1 2029. (Orbit Economics; The Space Wiki) |
| Haven-1, the first commercial space station | 2027 *(Vast's last stated date was Q1 2027; its 2026-12-15 update gave none)* | Vast has also proposed Haven Station to succeed the ISS. Axiom and Starlab stations come later. |
| PLATO | Q2 2027 | ESA's 26-camera hunt for Earth-sized planets in habitable zones. (ESA) |
| Xuntian | *(check)* | China's Hubble-class survey telescope, meant to fly alongside Tiangong. |
| Apophis flyby | 2029-04-13 | An asteroid about 340 m across passes closer than geostationary satellites, visible without a telescope. OSIRIS-APEX meets it *(check ESA's Ramses)*. The one date here that can't slip. |
| Planetary arrivals | 2029–2034 *(check)* | Psyche (2029), Europa Clipper (2030), JUICE at Jupiter (2031), Dragonfly flying on Titan (launch 2028, arrival 2034). |
| First Starship to Mars (uncrewed) | late-2028 window at the earliest | Musk (2026-12-07): "probably" within five or six years. SpaceX made the Moon its priority in Feb 2026. (Space.com; Reuters) |
| The ISS comes down | end of 2030 or early 2031 | A SpaceX-built U.S. Deorbit Vehicle pushes it into a remote part of the Pacific; NASA decides in 2027 whether to go ahead or extend. A gap in America's presence in orbit is possible. (GAO, 2026-06-17) |
| Voyager goes quiet | early 2030s *(check)* | The last of the power runs out. |
| LISA | 2035 | Gravitational waves from space: three spacecraft millions of kilometers apart. (ESA) |
| NewAthena | late 2030s | X-rays; ESA gives 2037 on one page and 2039 on another. Adoption is due in Q1 2027. |
| Habitable Worlds Observatory | 2040s *(check)* | The first telescope designed to look for life on Earth-like planets around other stars. Roman's coronagraph, which worked in its first test (2026-12-07), is a stepping stone. |

Others worth a look when drafting: India's first crewed Gaganyaan flight, Tianwen-3 (Mars sample return), Japan's MMX (Phobos sample), Rosalind Franklin (ExoMars), Comet Interceptor, Tianwen-2 reaching comet 311P *(all check)*.

### Could happen

**A debris cascade ruins the orbits we depend on** (Kalin's idea). Facts gathered so far:

- **Not the movie version.** It wouldn't stop us from reaching orbit. Rockets pass through the debris zone in minutes, and debris below about 600 km falls back within a few years. The danger is slower: over decades, crowded altitudes become too dangerous to use. Researchers compare a major collision to an oil spill, not *Gravity*, and say the band from 520 to 1,000 km may already be past the threshold where debris keeps multiplying on its own. (IEEE Spectrum, 2026-01-21; Thiele et al.)
- **Teaser number:** the CRASH Clock. If every satellite suddenly lost steering (say, in a big solar storm), the first collision would come in about 5.5 days (June 2025), down from 164 days in 2018. (Thiele, Heiland, Boley and Lawler, *Acta Astronautica*, 2026)
- **History already in the timeline:** China's 2007 ASAT test (`2007-01-11-china-asat-test`) and the 2009 Iridium–Cosmos collision (`2009-02-10-iridium-cosmos-collision`). First warning: Donald Kessler and Burton Cour-Palais's 1978 paper.
- **Prevention, what's being done:** shorter disposal rules (the FCC's five-year rule for low orbit, 2022, replacing the old 25-year guideline); ESA's Zero Debris Charter, aiming for zero debris by 2030 (over 210 organizations and 21 governments had signed by Jan 2026); the EU Space Act (expected to apply around 2030); the U.S. moratorium on destructive ASAT tests (2022) and the UN General Assembly vote that followed (Dec 2022); tracking and coordination (the Office of Space Commerce); satellites that dodge on their own. Cleanup: Astroscale's ADRAS-J got within 15 m of a spent H-IIA upper stage (2024), the first close look at a real piece of junk; ADRAS-J2 is to grab and deorbit it (launch planned for Japan's fiscal 2027, on an Isar Aerospace rocket). ESA's ClearSpace-1 *(check status)*.
- **If it happens:** low orbits clean themselves over years, so operators ride it out, dodge more, move satellites to other altitudes and shield new ones; crews shelter in their capsules, as the ISS crew did after Russia's 2021 ASAT test *(check)*; cleanup missions; ground-based lasers nudging small debris down (a concept, *check*).
- The same event could include the solar storm, since that's the trigger the researchers use as their example.

### Someday (no dates; real physics, real history)

Each names its first dreamer *(dates to check when drafting)*:

- **Mining lunar ice for rocket fuel:** the first rocket fueled off Earth. Helium-3 too, with the skeptics.
- **Asteroid mining:** the first metal brought home. AstroForge tried in 2025 and failed. Tsiolkovsky wrote about it.
- **A mass driver on the Moon**, flinging cargo to orbit without rockets: Gerard O'Neill's group, 1970s; they built a working model, Mass Driver 1, at MIT in 1977.
- **Spin gravity:** the first rotating station. Tsiolkovsky; von Braun's 1952 wheel in *Collier's*; Vast lists artificial gravity among its goals.
- **O'Neill cylinders**, whole cities in space (O'Neill, 1974).
- **Space solar power** beamed to Earth.
- **A space elevator:** Tsiolkovsky, 1895, inspired by the Eiffel Tower; Artsutanov, 1960; Clarke's *The Fountains of Paradise*. One on the Moon is the likelier first.
- **The first child born off Earth**; the first person born on Mars; **the first Mars city**.
- **Terraforming Mars.**
- **Breakthrough Starshot:** gram-scale light-sail probes reaching Alpha Centauri in about 20 years at a fifth of light speed.
- **A telescope 550 AU out** using the Sun as a lens.
- **A generation ship:** Goddard wrote "The Ultimate Migration" in 1918 and sealed it away; Tsiolkovsky too.
- **Star lifting** ("star mining"): David Criswell, 1985.

### Far future (vague eras; Kalin wants "a couple")

- **Saving life from the Sun** (about a billion years): the Sun brightens until Earth's oceans boil, and moving Earth outward or leaving it are the only ways life from here survives. The strongest answer to "why go to space at all?" Tsiolkovsky's cradle line fits (check the wording and its 1911 source).
- **Settling the galaxy** (millions of years): even at slow speeds, filling the Milky Way takes a few million years, a blink in cosmic time.
- **Reaching another galaxy:** Andromeda is 2.5 million light-years away.
- **The last stars go out** (trillions of years), and is anyone left to see it?

Claude's suggestion: the Sun and the galaxy, maybe ending on the last stars.

**Isaac Arthur videos that match** (for these events' Watch rows):

- "Surviving the Death of the Sun – Moving Earth or Finding a New Home" (2025-12-07, 29:44, chapters)
- "Civilizations at the End of Time: Dying Earth" (2018-03-15)
- "Interstellar Colonization" and "Crawlonizing the Galaxy: Settling Space at Ultra-Low Speeds" (Colonizing Space playlist)
- "Intergalactic Colonization" (2017-12-28)
- "Civilizations at the End of Time – How Intelligence Survives the Death of the Universe" (2026-03-28, 3:42:39), with chapters such as "The Last Planet" (55:24) and "Iron Stars" (2:11:09)

### Possible additions to the history (they've already happened)

- **Starcloud-1** (November 2025): the first data-center GPU (an NVIDIA H100) in orbit. The seed of the orbital data center story.
- **Google's Suncatcher** (launched 2026-10-01): its first answer from orbit, on 2026-10-30, was a haiku about being in space, from a Gemma model on a TPU.
- **Kessler's 1978 warning**, the first dreamer, so to speak, of the cascade.
- **Russia's 2021 ASAT test**: the ISS crew sheltered in their spacecraft *(check)*.

## Dropped

- **The deep-time ending:** Voyager 1 passing 1.6 light-years from Gliese 445 (about 40,000 years), Pioneer 10 drifting toward Aldebaran (about 2 million years), LAGEOS falling back to Earth with Sagan's plaque (about 8.4 million years), the Golden Records lasting about a billion years. *Kalin, 2026-12-20: "They might have solid dates but I don't think they mean much to a human."*
- **A Dyson sphere** (Kalin: "probably not").

## Questions for Kalin

All answered on cards, 2026-12-20:

- [x] Placement: **one timeline**, continuing past a "today" line (as suggested).
- [x] Outputs: **split by output** (as suggested). Web, text and tweets get every future event; the book and video get only Someday and the far future, since target dates go stale in print.
- [x] Far future: **saving life from the Sun** and **settling the galaxy**. Another galaxy and the last stars stay out (keep them in the data at tier 0 if drafted, or leave them undrafted).
- [x] History additions: **all four**: Starcloud-1 (Nov 2025), Suncatcher's haiku (Oct 2026), Kessler and Cour-Palais's 1978 paper, and Russia's 2021 ASAT test (check the details).

## Next: drafting

1. [x] SCHEMA and `build_text.py`: the future status, dates past today, the order key, era text; keep future events out of the calendar feeds, This week and counters. *(2026-12-20: a `future` block with `kind`, `as_of`, `when`, `order` and `since`; `quarter` and `decade` precisions for targets; `sort_key()` used by every output; upkeep warnings; SCHEMA, "Future events".)*
2. [x] The four history additions, drafted like any event (goal, teaser, moments, sources, `content_notes` check). *(2026-12-20: `1978-06-01-kessler-debris-warning`, `2021-11-15-russia-asat-test` (content note: war), `2025-11-02-starcloud-1`, `2026-10-30-suncatcher-haiku`, all tier 4. New thread, "The junk we leave behind" (`orbital-debris`), with China's 2007 test and the Iridium–Cosmos collision.)*
3. [x] The future events, Planned first, then Could happen, Someday and the far future, each with a goal ("What they want"), a teaser, "What stands in the way" and sources; check every *(check)* above. *(2026-12-20: 42 events in `data/events/future.yaml`; see "Drafted" below.)*
4. [x] Web: the "today" divider, styling and labels for future entries; rebuild. *(2026-12-20: the timeline's decade bar ends in "Future", which jumps to the today line; future rows hang from a dashed line with hollow dots; each future page has a label above its date and a "This hasn't happened yet" line.)*
5. [x] Starter pictures (NASA concept art first) and Watch-row videos (Isaac Arthur for the far future). *(2026-12-20: 51 starter pictures on 30 events, all from NASA's library: the 1975–76 Ames settlement paintings by Don Davis and Rick Guidice, the Clementine south-pole map, the Artemis II crew's south-pole photo, Gemini 11's tethered Agena, the shuttle window chipped by debris, LDEF, the Gateway hardware that becomes SR-1 Freedom, EPIC's Earth and more. Six NASA-hosted company renderings (Blue Origin, SpaceX) and three ESA-credited pictures are `unknown` and show the tag; von Braun's 1952 wheel too, since it reproduces Collier's art. No pictures yet for the events NASA's library doesn't cover (Starcloud-1, Suncatcher, Haven-1, Gaganyaan, Xuntian, Chang'e-7, PLATO, the data centers, China's moonwalk, MMX, Tianwen-3, NewAthena, the Habitable Worlds Observatory, the first child born off Earth, the generation ship, the mass driver and space solar power): those need Commons (the relay) or permissions. People shots to find: `docs/notes/people-to-find-future.md`. Ten Isaac Arthur videos on seven Someday and far-future events, none watched; the brainstorm's 2026 "Civilizations at the End of Time" video was left out, since its chapters are about the last stars, which Kalin dropped.)* *(Done 2026-12-20, next chat: every future event has pictures, and the Coming up events and the debris cascade have Watch rows; `docs/notes/future-media-2026-12-20.md`.)*

## Drafted *(2026-12-20)*

Kalin: "Let's draft the future events." Everything is in `data/events/future.yaml`, ids starting `future-`, so pages keep their addresses when dates slip.

- **Coming up (25, tier 4):** Starship propellant transfer, Haven-1 (early 2027); Artemis III, Gaganyaan's first crew, Xuntian, Chang'e-7, PLATO, the first orbital data centers (2027); uncrewed Starship and Blue Moon landings (late 2027 or early 2028); Artemis IV (by the end of 2028); the first Starship to Mars (late 2028 at the earliest); SR-1 Freedom (December 2028); Apophis (13 April 2029); Psyche (August 2029); China's moonwalk and the Moon reactor (2030); Europa Clipper and Juice at Jupiter (2030–31); the station's deorbit (end of 2030 or early 2031); MMX's Phobos samples and Tianwen-3's Mars samples (2031); Dragonfly on Titan (late 2034); LISA (2035); the Voyagers going silent (by about 2036); NewAthena (late 2030s); the Habitable Worlds Observatory (2040s).
- **Could happen (1, tier 4):** the debris cascade, with how we're preventing it ("How we're trying to stop it") and what we could do ("If it happens"), as Kalin asked.
- **Someday (14):** lunar ice for fuel (since 1961), asteroid mining (1911), spin gravity (1883), space solar power (1968), a mass driver on the Moon (1950), the first child born off Earth, a city on Mars (1948), O'Neill cylinders (1974), a space elevator (1895), the Sun-lens telescope (1979), a probe to another star (2016), terraforming Mars (1973), a generation ship (1918), star lifting (1985). Ten at tier 6 (book and video); space solar power, the Sun-lens telescope, terraforming and star lifting at 4.
- **The far future (2, tier 6):** life from Earth escaping a brightening Sun (in about a billion years) and settling the galaxy (in millions of years).

**Calls Claude made** (in open questions, "Needs Kalin"): the label "Coming up" instead of "In the works", since Apophis, the Voyagers and the deorbit aren't projects; the PDF takes the Coming up events (tier 4), the book and video only Someday and the far future; the arrivals as separate events; Gaganyaan, SR-1 Freedom, the Moon reactor, Tianwen-3 and Dragonfly added from "worth a look"; Rosalind Franklin, Comet Interceptor and Tianwen-2 at 311P left out. "Moon bases" became the Moon reactor plus China's research station inside the moonwalk and Chang'e-7 entries. Ground-based lasers for small debris are left out until sourced.

**The *(check)* items:** NASA's reactor target is a 20 kW Lunar Reactor-1 ready by 2030 (the 2025 directive asked for 100 kW); Haven-1's latest stated target is Q1 2027 ("2027" on 2026-12-15); Xuntian, 2027 (CSST paper, no CMSA date); Ramses is approved and launches with JAXA's DESTINY+ in April–May 2028, arriving February 2029; Psyche arrives August 2029, Europa Clipper 11 April 2030, Juice July 2031, Dragonfly late 2034; the Voyagers could stay in contact until about 2036; the Habitable Worlds Observatory, 2040s; the ISS crew did shelter in Soyuz MS-19 and Crew Dragon in 2021; ClearSpace-1 now targets Proba-1, launching in 2030; MMX launched on 20 October 2026; the cradle quote is Tsiolkovsky's, but NASA's translation of his 1911–12 article words it differently from the famous version (noted on the quote). Starshot has been on hold since 2025.

**Still open** (open questions, "Future events"): Chang'e-7's and star lifting's sources, Goddard's publication date, Apophis's size, the Gateway's pause date, a source for the two-year Mars windows, and Vast's artificial-gravity goal.

## Sources (read 2026-12-20)

- NASA, [NASA's Artemis III mission to test future Moon lander operations](https://www.nasa.gov/missions/artemis/nasas-artemis-iii-mission-to-test-future-moon-lander-operations/) (2026-10-23)
- NASA, [NASA, partners accelerate lander development for 2028 Moon missions](https://www.nasa.gov/missions/artemis/nasa-partners-accelerate-lander-development-for-2028-moon-missions/) (2026-10-23)
- NASA, [NASA shares plans to accelerate Artemis, return to Moon](https://www.nasa.gov/missions/artemis/nasa-shares-plans-to-accelerate-artemis-return-to-moon/) (2026-11-04)
- Ars Technica, [NASA's new Moon plan is taking shape, but some big questions remain](https://arstechnica.com/space/2026/11/nasas-new-moon-plan-is-taking-shape-but-some-big-questions-remain/) (2026-11-20)
- ThePrint, [Musk says SpaceX has a "decent shot" at landing astronauts on the Moon by end of 2028](https://theprint.in/feature/elon-musk-spacex-astronauts-on-moon-2028/3119707/) (2026-12-07)
- Reuters, [SpaceX prioritizes lunar "self-growing city" over Mars project](https://www.reuters.com/science/musk-says-spacex-prioritise-building-self-growing-city-moon-2026-02-08/) (2026-02-08)
- Space.com, [SpaceX's Starship just turned 10 years old. When will it go to Mars?](https://www.space.com/space-exploration/launches-spacecraft/spacexs-starship-just-turned-10-years-old-when-will-it-go-to-mars) (2026-10-14)
- Orbit Economics, [SpaceX Starmind: FCC approval for 1 million satellites](https://orbiteconomics.com/spacex-starmind/) (2026-11-25)
- The Space Wiki, [Project Suncatcher](https://thespacewiki.com/wiki/project_suncatcher) (status as of December 2026)
- Chris Abraham, [Starlink's two-way laser mesh and orbital data centers](https://chrisabraham.net/2026/12/the-pipe-runs-both-ways.html) (2026-12-02; for Starcloud-1 and the 2027 schedule)
- azmth, [What is China doing on the Moon right now?](https://azmth.space/answers/china-moon-mission) (as of 2026-12-07)
- Xinhua, [China's lunar exploration program advances via successful tests of new rocket, spaceship](https://english.news.cn/20260211/7b5dd00e1480414c9d529d252be7962a/c.html) (2026-02-11)
- Wikipedia, [Lunar Gateway](https://en.wikipedia.org/wiki/Deep_Space_Gateway) (for the pause; confirm from NASA when drafting)
- GAO, [GAO-26-107805: NASA faces impending decisions for replacing the ISS](https://www.gao.gov/assets/gao-26-107805.pdf) (2026-06-17)
- Vast, [Vast submits proposal to NASA's Commercial LEO Destinations program](https://www.vastspace.com/updates/vast-submits-proposal-to-nasas-commercial-leo-destinations-cld-program) (2026-12-15) and [Vast advances Haven-1 into integration phase](https://www.vastspace.com/updates/vast-advances-haven-1-into-integration-phase) (2026-01-20)
- ESA, [ESA's highlights for 2026](https://www.esa.int/articles/news-media/esa-s-highlights-for-2026) (PLATO in Q2 2027) and [NewAthena factsheet](https://www.esa.int/missions/about-us/directorates/science/newathena-factsheet)
- Athena consortium, [Status and milestones](https://www.the-athena-x-ray-observatory.eu/en/mission/status-and-milestones)
- NASA, [NASA releases first images from Nancy Grace Roman Space Telescope](https://www.nasa.gov/news-release/nasa-releases-first-images-from-nancy-grace-roman-space-telescope/) (2026-12-07)
- IEEE Spectrum, [Kessler syndrome alert: satellites' 5.5-day countdown](https://spectrum.ieee.org/kessler-syndrome-crash-clock) (2026-01-21)
- Thiele, Heiland, Boley and Lawler, [An orbital house of cards: frequent satellite close conjunctions](https://arxiv.org/abs/2512.09643) (*Acta Astronautica*, 2026)
- ESA, [Zero Debris Charter](https://blogs.esa.int/spacesafety-community/zero-debris/zero-debris-charter/) and [Zero Debris webinar 3](https://blogs.esa.int/spacesafety-community/2026/02/19/zero-debris-webinar-3/) (2026-02-19)
- Astroscale, [ADRAS-J mission completes operations, begins deorbit](https://www.astroscale.com/en/news/astroscales-adras-j-mission-completes-operations-begins-deorbit) (2026-03-25) and [ADRAS-J2](https://www.astroscale.com/en/missions/adras-j2)
- Isaac Arthur, [Surviving the Death of the Sun](https://www.youtube.com/watch?v=1-ojYJqjd_0), [Civilizations at the End of Time (2026)](https://www.youtube.com/watch?v=y5VCAjI_pq8), [Dying Earth](https://isaacarthur.net/video/civilizations-at-the-end-of-time-dying-earth/), [Intergalactic Colonization](https://isaacarthur.net/video/intergalactic-colonization/), [Colonizing Space playlist](https://www.youtube.com/playlist?list=PLIIOUpOge0LufQYxcfYVqcVQOFOHFynMl)
