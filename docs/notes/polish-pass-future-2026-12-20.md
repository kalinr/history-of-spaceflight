# Wording polish pass on the future events, 2026-12-20

*(Kalin, 2026-12-20: "can you do another timeline event text polish like we did in a recent chat, focusing on the new events that were added when we added the future events")*

Same method and rules as the first pass (`docs/notes/polish-pass-2026-12-19.md`; house style in VISION, "Voice"), on the 46 events added with the future events: the 42 in `data/events/future.yaml` and the four history additions (Kessler's 1978 warning, Russia's 2021 ASAT test, Starcloud-1, Suncatcher's haiku). Every title, teaser, goal, cause, meaning and moment was read: 199 pieces, about 6,900 words.

**86 pieces changed on 41 events** (33 goals, 25 teasers, 20 causes, 6 moments, 2 meanings; no titles). They went in as two Claude batches in the current edit round (`data/edits/batches/2026-12-21-010315-claude.json`, the polish, and `2026-12-21-010507-claude.json`, three of the fact fixes below). A script compared every edit's numbers, names and quotations with the old text; nothing was dropped.

## What changed

- **Run-ons split**, mostly in goals and causes: semicolon chains in the orbital data centers, debris cascade, spin gravity, Mars city and uncrewed landings entries, among others.
- **Unclear references fixed**: Haven Station "as the station's successor" (which station?), "Johnson's center director", the data centers' "only for backup radio so far" (the FCC license covers only the satellites' backup control radios; their normal links are lasers), Artemis IV's lighter suit "to move faster" (NASA's schedule, not the astronauts), Peter Glaser's satellites "beyond the reach of clouds, night and dust" (the clause sat on the ground stations), Dragonfly's "about once every 16 Earth days" stranded mid-sentence, MMX dropping its rover "on the way", the 2019 galaxy calculation's stranded "a small fraction of its age", the debris teaser's bare "164".
- **The teaser never repeats the title**: Chang'e-7's teaser retold its title (a hopper, a dark crater, ice); it now leads with why bases want the ice.
- **Credit and full names** on first mention, since goals, causes and moments can appear alone: Elon Musk, Konstantin Tsiolkovsky, Robert Goddard, David Criswell, Donald Kessler, Philip Johnston, Travis Beals.
- **House style**: "the United States" for "America" (SR-1, ISS deorbit); "Defense Ministry" to match "Defense Minister".
- **One sentence moved**: Artemis III's "NASA changed it from a landing into this Earth-orbit test in 2026" went from "What stands in the way" (it isn't an obstacle) to the start of "What they want".
- **Four fact fixes**, checked against sources and recorded in each event's `notes`:
  - Debris cascade: the 2009 example was called a crash of "two big dead objects"; the Iridium satellite was working (as the project's own 2009 page says). Now "two big objects, like the 2009 crash of a working Iridium satellite into a dead Cosmos".
  - Asteroid mining: Odin was AstroForge's second spacecraft, not its first (the Brokkr-1 cubesat flew in 2023; Space.com, added as a source). Now its "first deep-space spacecraft".
  - Mars city: von Braun's novel did come out under his name, in 2006, 29 years after his death (Smithsonian, already a source). The teaser now says only the appendix came out "in his lifetime".
  - Interstellar probe: Proxima b was found four months after Starshot was announced (Breakthrough Initiatives, added), so the goal no longer has the 2016 announcement aiming at it.

Not touched: quotes (people's own words), `notes` (apart from the fix records), sources, `when` labels.

## A small change to edit mode

The round's "What changed" view compares the data with the commit the round began from (19 December), and these 46 events didn't exist then, so it could only say "Whole event added". `data/edits/round.json` now has an optional `later_base` (here `1dfacea`, the drafted future events): an event added after the round began is still listed as added, and its changes since that commit are listed too, with the old text. `scripts/edit_mode.py`, SCHEMA "Edit rounds". A new round drops it.

## Worth a look (not changed)

1. **"Why it would matter" is missing on 39 of the 42 future events.** Only Haven-1, the debris cascade and the Sun event have a `meaning`. Some teasers carry it (the Habitable Worlds Observatory's, Gaganyaan's), but most are hooks: a slipped date, a 1918 envelope, a camera drifting in Gemini 11. VISION's first question is what an event means to people, and for a future event that's most of the point. *Suggestion: a short pass writing one or two sentences of "Why it would matter" for each, credited where it's someone's hope, Someday and far-future first, since those make the book.*
2. **38 of the 42 future events have no moments,** 11 of them at tier 6 (the book). VISION aims for one on every PDF event. Candidates are easy to find for the Someday ideas, whose dreamers left good stories (O'Neill's students, Clarke, Goddard, Artsutanov). *Suggestion: fold it into the moments pass.*
3. **The same thing twice on one page:** Kessler's teaser and a moment both tell how a friend at NORAD named the Kessler syndrome; Haven-1's teaser and cause both give the August 2025 target; Starcloud-1's title and teaser both mention Shakespeare (the teaser adds that it was a small model, the complete works, within weeks).

## Follow-up: "Why it would matter" and moments *(2026-12-20)*

*(Kalin, 2026-12-20: "yes, please, lets improve these future pages.")*

- **"Why it would matter" on all 42 future events** (39 new, as Claude batch `data/edits/batches/2026-12-21-011846-claude.json`, so edit mode's "What changed" shows them). One or two sentences each, saying what the event would mean for people rather than what it is, without cheerleading or scoffing (VISION, "The future"). Hopes are credited (AstroForge's Matt Gialich, Caltech's Ali Hajimiri, "supporters" of a Mars city). Where a line leans on a fact the page didn't have, the fact got a source (22 new): India the fourth country to launch its own people (PIB), Apophis's 2.7 percent scare in 2004 and its all-clear in 2021 (JPL), Psyche as a possible core (NASA), Europa's ocean twice Earth's (NASA), Titan's rain and seas (NASA), Martian grains on Phobos (JAXA ISAS), Apollo 17's 75 hours (NASA), the twelve moonwalkers (NASA), ESA's "no Earth-like planets around Sun-like stars yet" (PLATO), Hubble's last service call, the Pale Blue Dot's distance. Several tie the future back to the history: the Pale Blue Dot, ALH84001, Ingenuity, Expedition 1, the debris cascade.
- **Lines left out on purpose:** none of the meanings claims a first that wasn't checked (no "first airborne science on another world", since the Vega balloons flew at Venus in 1985), and Tiangong is why the ISS line doesn't say people would stop living in space.
- **The three repeats** are gone (see open questions).
- **A moment on each of the 11 book events** (tier 6) that had none, each sourced: the LCROSS impact that showed nothing and then "Indeed, yes, we found water" (CBC); AstroForge's debrief titled "Odin't"; the first Skylab crew running laps around the lockers to win Pete Conrad's bet, and controllers seeing the station turn (NASA SP-4208, Allen 1973); Mass Driver 1 built by MIT students from about $3,000 of scrounged parts (NASA NTRS, SSI); the medaka fish that mated on Columbia in 1994, and Chiaki Mukai spotting the first hatchling (NASA IML-2 report, JAXA); the Martian leader called "Elon" in von Braun's novel (Snopes); Artsutanov's 1960 newspaper article (ISEC); Starshot announced on Gagarin's 55th anniversary, with Hawking's "Sooner or later, we must look to the stars" (Breakthrough Initiatives); Goddard's frozen travelers (Centauri Dreams); the Moon lost by the asteroid plan (the 2001 paper); Fermi's "Where is everybody?" (Los Alamos, 1985).
- **Still open:** moments on the 27 Coming up events (done the same day; next section).

## Moments on the Coming up events *(2026-12-20)*

*(Kalin, 2026-12-20: "sure, go ahead with the moments.")*

One sourced moment on each of the 27 future events that had none (24 Coming up and 3 Someday), so every future event now has one. Quotes are under 15 words, one per source. Leads already used elsewhere on the timeline were skipped (Taco Bell's Mir target is on Mir's page, Qu Yuan's poem on Tianwen-1's).

| Event | Moment | Source |
|---|---|---|
| Haven-1 | maple-wood slats and a queen-size inflatable sleep system | Vast (2024), WIRED |
| Starship refueling | Progress 1 refueled Salyut 6 in 1978, after the mail and fruit were unpacked | NASA History |
| Artemis III | Frank Rubio's 371-day record, stretched by a Soyuz coolant leak | NASA |
| Chang'e-7 | a Swiss-Chinese instrument will measure Earth's energy budget from the Moon | CNSA |
| Gaganyaan | Shukla's "saare jahan se achha", echoing Rakesh Sharma | Hindustan Times |
| Orbital data centers | Bezos's 2025 prediction: "no clouds and no rain, no weather" | Reuters |
| Xuntian | Li Ran's flock of sheep | CAS (Xinhua) |
| PLATO | Pierre Royer on how optimistic he had been about building 26 cameras | KU Leuven |
| Uncrewed landings | Blue Origin's Endurance, grounded by the May 2026 pad explosion | Aerospace America, Orbit Economics |
| Artemis IV | Artemis, Apollo's twin sister | NASA |
| First Starship to Mars | Musk's 2001 Mars greenhouse and the trips to Russia that led to SpaceX | WIRED, Smithsonian Air & Space |
| SR-1 Freedom | SNAP-10A, 43 days in 1965, still in orbit | DOE |
| Apophis | Tholen's name, and Stargate as "icing on the cake" | NASA |
| Psyche | Taters the cat, streamed by laser from 31 million km | JPL |
| China's moonwalk | Mengzhou, Lanyue and Wangyu, named from public proposals | Xinhua |
| Moon reactor | KRUSTY "passed with flying colors" | NASA |
| Jupiter's ocean moons | Juice's stuck antenna freed by a jolt | ESA |
| ISS deorbit | the ship's bell and logs; Bowersox's "emotional part of me" | AP, collectSPACE |
| MMX | Idefix, named after Asterix's dog, 60 years after the Astérix satellite | CNES |
| Tianwen-3 | "hardest since Apollo", and 20 kg set aside for partners | CNSA, Xinhua |
| Dragonfly | Ralph Lorenz's idea, sketched over dinner in Texas | Eos, Aerospace America |
| LISA | LISA Pathfinder hit its target on day one | ESA |
| NewAthena | Hasinger's letter on the "turbulence" of the redesign | ESA |
| Habitable Worlds Observatory | OSIRIS-APEX catches Earth's ocean glint, "Pale Blue Dot science" (Dec 2026) | NASA |
| Solar-lens telescope | Claudio Maccone's decades of advocacy: "the roads of their cities" | Centauri Dreams, Acta Astronautica |
| Terraforming Mars | Sagan's 1961 plan to seed Venus with algae | Science (1961) |
| Star lifting | David Criswell, "a man ahead of his time" | AAS DPS |

## Cleanup pass *(2026-12-20)*

*(Kalin, 2026-12-20: "Let's do the cleanup pass now".)* The seven open fact checks on the future events, all settled (details in open-questions and each event's `notes`):

- **Chang'e-7:** Xinhua confirms the orbiter, lander, rover and hopper; Xinhua, SpaceNews and Ars confirm the delay, called off hours before launch in August 2026 with only "does not meet launch conditions". The cause no longer leans on azmth's "partners' date"; the label reads "Probably 2027". Verified.
- **Star lifting:** three peer-reviewed accounts of Criswell's idea; the goal adds the 1983 Los Alamos conference and the 2023 Scoggins and Kipping result (up to 3 billion more years for a Sun-like star, which still swells in the end). Verified.
- **Goddard's notes:** first specific publication The Goddard Biblio Log, 11 November 1972 (cited by O'Neill and a 1984 law review); the Smithsonian's 1963 is unexplained; the page's "after his death" holds. Verified.
- **Apophis:** NASA's 340 m mean diameter fits "more than 300 meters"; NASA's naked-eye visibility from the Eastern Hemisphere is a new moment.
- **The Gateway's pause:** NASA release, 24 March 2026.
- **Mars launch windows:** NASA, about every 26 months, on both Mars pages.
- **Vast:** its 2022 and 2023 announcements, added to spin gravity's goal.

Wording changes went in as Claude batch `data/edits/batches/2026-12-21-015350-claude.json`. Still waiting on Kalin: Claude's four drafting calls (open questions).

