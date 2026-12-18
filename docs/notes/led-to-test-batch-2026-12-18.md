# Cause and effect: the `led_to` test batch *(2026-12-18)*

Kalin, 2026-12-18: *"Let's do the what it led to part now."* (PLAN, Phase 3, "Setting the site apart": a test batch of about 15 events from different eras for Kalin to react to, then a pass decade by decade.)

## What's built

- **The field** (SCHEMA, "Cause and effect"): an event's `led_to` lists up to three later events it led to, each with `id`, `how` (one or two sentences) and `source` (a URL in the event's own `sources` that makes the connection). `build_text.py` checks it: ids exist, links point forward in time, no self-links or repeats, the source is listed, three at most.
- **On the pages:** two short sections after "Voices": **What led to it** (worked out by the build from other events' `led_to`) and **What it led to**. Each item is the other event's year and title, linked, with the how-line under it. A rail with arrows runs down the left, the way time runs on the page. The facts box gets a "Cause and effect" jump link. Links show only between events that both have pages.
- **Elsewhere:** the text timeline lists "What it led to" under each event; `data/events.json` has `led_to` and `led_from` (ids and how-lines); `events.csv` has a `led_to` column (titles); the teachers' AI text has both directions, so a lesson can follow a chain.
- **Writing them:** `scripts/set_text.py` takes `led_to` in its spec (a link to an id already listed is replaced, others appended), and puts it after `moments`.

## The rules used *(Claude's, for Kalin to confirm; also in VISION, "Cause and effect")*

- **A link needs a source that makes the connection.** Not two facts side by side that we join ourselves: someone credible has to say the one led to the other (Tsiolkovsky on Verne, Neufeld on Ham's extra test, Porco on redoing the Pale Blue Dot).
- **Few and strong:** one to three per event. Cause events are often famous (Sputnik, Challenger), so the limit falls on the cause's side; an effect can have any number of causes pointing at it.
- **Both kinds count:** hard causes (a redesigned hatch, a docking system's ancestry, an extra test that cost a launch date) and inspiration (Verne for Oberth, Uhura for Mae Jemison), because inspiration is the human side of the story.
- **The how-line reads the same from both pages.** It names the people and things on both sides instead of "this" or "it", says how in concrete terms, and doesn't just repeat the other event's title or teaser.
- **Labels for judgment calls,** as in VISION's "Truth over legend": the Falcon 1 link is Ars Technica's account, and says so.
- **Not counted: a mission's own later milestones** (Hubble's launch → its repair, Voyager's launch → the Pale Blue Dot), which the reader can follow by date. Hubble's repair → the Deep Field is in because the idea for the Deep Field came from the repaired telescope's first deep images. *(Open for Kalin; see below.)*

## The batch: 29 links from 19 events, 1865–2022

Every era from the prologue to the 2020s; US, Soviet, Japanese and European; triumphs and losses. Two short chains show how a reader can walk them: Gagarin → Kennedy's Moon goal → Apollo 11, and the repaired Hubble → the Deep Field, with Webb beside it.

**Jules Verne's novel "From the Earth to the Moon" fires three men at the Moon from Florida** (`1865-verne-from-the-earth-to-the-moon`)
- → Konstantin Tsiolkovsky works out the mathematics of reaching space (1903): Konstantin Tsiolkovsky wrote that he owed his interest in space travel to Jules Verne, who "caused my mind to work in this direction." *Source: [Tsiolkovsky, Works on Rocket Technology (NASA technical translation)](https://www.tsiolkovsky.org/wp-content/uploads/2021/10/286-tsiolkovsky-works-on-rocket-technology-nasa-technical-translation-english-1947.pdf)*
- → Hermann Oberth publishes "The Rocket into Interplanetary Space" (1923): Hermann Oberth's mother gave him Verne's two Moon novels when he was 11, and three years later he designed his first spacecraft. *Source: [New Mexico Museum of Space History, Hermann J. Oberth](https://www.nmspacemuseum.dca.nm.gov/inductee/hermann-j-oberth/)*

**Wernher von Braun's rocket team surrenders to the U.S. Army** (`1945-05-02-von-braun-surrenders`)
- → Explorer 1, America's first satellite, discovers the Van Allen radiation belts (1958): Moved to the Army's Redstone Arsenal in Alabama in 1950, von Braun's team built the Jupiter-C rocket that carried Explorer 1 to orbit. *Source: [NASA, Wernher von Braun](https://www.nasa.gov/people/wernher-von-braun/)*
- → Apollo 4, the first flight of the Saturn V Moon rocket (1967): Von Braun's group moved to NASA in 1960 as the Marshall Space Flight Center and designed the Saturn V, with von Braun as its chief architect. *Source: [NASA, Wernher von Braun](https://www.nasa.gov/people/wernher-von-braun/)*

**Sputnik 1, the first artificial satellite, orbits the Earth** (`1957-10-04-sputnik-1`)
- → Explorer 1, America's first satellite, discovers the Van Allen radiation belts (1958): Sputnik sent the United States racing to orbit a satellite of its own, and von Braun's Army team and JPL got there first, before the Navy's Vanguard. *Source: [NASA, 65 Years Ago, Sputnik Ushers in the Space Age](https://www.nasa.gov/history/65-years-ago-sputnik-ushers-in-the-space-age/)*
- → President Eisenhower signs the law creating NASA, a civilian space agency (1958): Sputnik caught the United States by surprise, and within ten months Congress and President Eisenhower had answered it with NASA. *Source: [NASA, 65 Years Ago, Sputnik Ushers in the Space Age](https://www.nasa.gov/history/65-years-ago-sputnik-ushers-in-the-space-age/)*
- → Transit 1B, the first navigation satellite, lets ships find where they are from space (1960): Listening to Sputnik's beeps, two scientists at the Johns Hopkins Applied Physics Laboratory hit on the idea that became satellite navigation. *Source: [Smithsonian National Air and Space Museum, Time and Navigation, The First Satellite Navigation System](https://timeandnavigation.si.edu/satellite-navigation/reliable-global-navigation/first-satellite-navigation-system)*

**Ham the chimpanzee flies a Mercury capsule and splashes down safely** (`1961-01-31-ham`)
- → Alan Shepard becomes the first American in space (1961): Ham's booster burned too long and flew him higher than planned, so von Braun's engineers insisted on one more test without a crew. It cost Alan Shepard a launch date in March, weeks before Gagarin flew. *Source: [Smithsonian National Air and Space Museum, First American In Space (Michael Neufeld, 2021)](https://airandspace.si.edu/stories/editorial/first-american-space-flight-alan-b-shepard)*

**Yuri Gagarin becomes the first human in space** (`1961-04-12-gagarin-vostok-1`)
- → President Kennedy asks Congress to commit to landing a man on the Moon within the decade (1961): Gagarin's orbit embarrassed the United States, and six weeks later President Kennedy asked Congress for a goal America had a real chance of reaching first. *Source: [NASA, The Decision to Go to the Moon](https://www.nasa.gov/history/the-decision-to-go-to-the-moon/)*

**President Kennedy asks Congress to commit to landing a man on the Moon within the decade** (`1961-05-25-kennedy-moon-goal`)
- → Apollo 11: Neil Armstrong and Buzz Aldrin walk on the Moon (1969): Mercury's later flights, Gemini and Apollo were all shaped to meet Kennedy's deadline, and Neil Armstrong and Buzz Aldrin met it with five months to spare. *Source: [NASA, The Decision to Go to the Moon](https://www.nasa.gov/history/the-decision-to-go-to-the-moon/)*

**Star Trek premieres** (`1966-09-08-star-trek-premieres`)
- → NASA picks its first women, African American and Asian American astronauts (1978): NASA enlisted Nichelle Nichols, Lt. Uhura herself, to recruit women and minorities for the shuttle's astronaut corps, and thousands of them applied. *Source: [NASA Goddard, Science-Fiction's Most Famous Comm. Officer Visits Goddard (2012)](https://www.nasa.gov/news-release/science-fictions-most-famous-comm-officer-visits-goddard/)*
- → Mae Jemison becomes the first African American woman in space (1992): Mae Jemison often said that Nichelle Nichols, playing Uhura, was part of what drew her to space. *Source: [NASA Goddard, Science-Fiction's Most Famous Comm. Officer Visits Goddard (2012)](https://www.nasa.gov/news-release/science-fictions-most-famous-comm-officer-visits-goddard/)*

**Apollo 1: Gus Grissom, Ed White and Roger Chaffee die in a launch pad fire** (`1967-01-27-apollo-1-fire`)
- → Apollo 7, the first crewed Apollo flight (1968): The fire led to a redesigned command module and stricter safety rules, and Apollo 7's crew was the first to fly the new spacecraft, quick-opening hatch and all. *Source: [NASA, 55 Years Ago, The Apollo 1 Fire and its Aftermath](https://www.nasa.gov/history/55-years-ago-the-apollo-1-fire-and-its-aftermath/)*

**Vladimir Komarov becomes the first person to die during a spaceflight** (`1967-04-24-soyuz-1-komarov`)
- → Two crewed Soyuz spacecraft dock, and two cosmonauts climb outside from one to the other (1969): Soyuz 4 and 5 finally flew the plan Soyuz 1 had been launched to begin: two ships docking, and cosmonauts crossing from one to the other by spacewalk. *Source: [RussianSpaceWeb, Soyuz-4 and -5 crews perform docking, spacewalk between ships](https://russianspaceweb.com/soyuz4-soyuz5.html)*

**Apollo and Soyuz dock in orbit, and rivals shake hands** (`1975-07-17-apollo-soyuz-handshake`)
- → Atlantis docks with Mir, and an American and a Russian shake hands in a hatchway again (1995): The docking system Soviet and American engineers worked out for Apollo–Soyuz was the ancestor of the one Russia's Energia built for the shuttle's dockings with Mir. *Source: [NASA History, Space Station 20th, STS-71, First Shuttle-Mir Docking](https://www.nasa.gov/history/space-station-20th-sts-71-first-shuttle-mir-docking/)*

**Challenger breaks apart 73 seconds after launch, killing all seven aboard** (`1986-01-28-challenger`)
- → Richard Feynman drops a piece of O-ring into ice water and shows the world what went wrong (1986): President Reagan appointed a commission to find out why Challenger was lost, and the physicist Richard Feynman was one of its members. *Source: [Rogers Commission Report, Appendix F, Feynman, Personal Observations on the Reliability of the Shuttle](https://www.nasa.gov/history/rogersrep/v2appf.htm)*
- → Discovery returns Americans to space, 32 months after Challenger (1988): The commission's findings led to more than 200 changes, among them redesigned booster joints, a bailout pole and pressure suits for the crew, before a shuttle flew again. *Source: [NASA, 35 Years Ago, STS-26 Returns the Space Shuttle to Flight](https://www.nasa.gov/history/35-years-ago-sts-26-returns-the-space-shuttle-to-flight/)*
- → Barbara Morgan, Christa McAuliffe's backup, flies 21 years after Challenger (2007): After the accident, Barbara Morgan, Christa McAuliffe's backup, took on the Teacher in Space duties herself, and kept working with NASA until it chose her as an astronaut in 1998. *Source: [NASA, Barbara Morgan biographical data](https://www.nasa.gov/wp-content/uploads/2016/01/morgan_barbara.pdf)*

**Voyager 1 looks back from 6 billion kilometers and photographs Earth as a pale blue dot** (`1990-02-14-pale-blue-dot`)
- → Cassini photographs Earth from Saturn while people around the world wave back (2013): Carolyn Porco, who worked out the exposure times for Sagan's picture, set out as Cassini's imaging leader to take it again from Saturn, and this time to tell the world beforehand. *Source: [Carolyn Porco, How the Celebrated "Pale Blue Dot" Image Came to Be, Scientific American (2020)](https://www.scientificamerican.com/blog/observations/how-the-celebrated-pale-blue-dot-image-came-to-be/)*

**Astronauts fix Hubble's eyesight in five spacewalks** (`1993-12-02-hubble-repaired`)
- → Hubble stares at an empty-looking speck of sky for ten days and finds thousands of galaxies (1996): The first deep pictures from the repaired telescope showed galaxies unlike any nearby, and gave astronomers the idea of staring at one patch of sky for days. *Source: [ESA/Hubble, The Hubble Deep Fields](https://esahubble.org/science/deep_fields/)*
- → The James Webb Space Telescope launches on Christmas morning and unfolds itself on the way out (2021): Once it could see clearly, Hubble found galaxies forming earlier than theory said, but the very first ones were too dim, their light stretched too far toward the infrared. In January 1996 NASA agreed to build a big infrared telescope to find them: the one that became Webb. *Source: [John Mather, Giving Birth to the James Webb Space Telescope, Part 1 (NASA)](https://ntrs.nasa.gov/api/citations/20150023310/downloads/20150023310.pdf)*

**Astronomers announce the first planet found orbiting a star like the Sun** (`1995-10-06-51-pegasi-b`)
- → NASA launches Kepler to count Earth-sized planets, and learns there are more planets than stars (2009): Bill Borucki's team, twice turned down for a space telescope to count Earth-sized planets, could now point to a real planet around a Sun-like star. It took two more tries, but Kepler was approved. *Source: [NASA, Kepler's Borucki Retires after Five Decades at NASA (2015)](https://www.nasa.gov/missions/kepler/keplers-borucki-retires-after-five-decades-at-nasa/)*

**Mars Pathfinder bounces onto Mars on airbags and sends out the first rover** (`1997-07-04-mars-pathfinder`)
- → The Spirit rover lands on Mars for a 90-day mission and works for six years (2004): Pathfinder's cheap airbag landing worked, so NASA used almost the same method to set down its twin rovers, Spirit first. *Source: [NASA Science, How We Land on Mars (2012)](https://science.nasa.gov/planetary-science/programs/mars-exploration/mission-timeline/how-we-land-on-mars/)*
- → Opportunity lands on the other side of Mars for 90 days, and keeps going for nearly 15 years (2004): Like Spirit three weeks earlier, Opportunity landed on Pathfinder's airbag system, redesigned with double-walled bags for a heavier lander. *Source: [Steltzner et al., The Mars Exploration Rovers Entry Descent and Landing and the Use of Aerodynamic Decelerators (NASA, 2003)](https://ntrs.nasa.gov/api/citations/20040085793/downloads/20040085793.pdf)*

**Space shuttle Columbia breaks apart returning to Earth, killing its crew of seven** (`2003-02-01-columbia`)
- → The shuttle flies again after Columbia, already scheduled for retirement (2005): The shuttles stayed grounded for two and a half years while NASA reworked the fuel tank's foam and found ways to inspect the wings' leading edges. *Source: [NASA, STS-114](https://www.nasa.gov/mission/sts-114/)*
- → Atlantis lands for the last time, ending 30 years of space shuttle flights (2011): Columbia's loss pushed the White House to a new plan: fly the shuttle only until the space station was finished, then retire it. *Source: [Asner and Garber, Origins of 21st-Century Space Travel (NASA SP-2019-4415)](https://www.nasa.gov/wp-content/uploads/2019/05/origins_of_21st_century-tagged.pdf)*

**On its fourth try, SpaceX's Falcon 1 reaches orbit, the first privately developed liquid-fueled rocket to do it** (`2008-09-28-falcon-1-orbit`)
- → NASA awards SpaceX $1.6 billion to fly cargo to the space station, days before the company would have run out of money (2008): Reaching orbit kept SpaceX alive and, by Ars Technica's account, helped it win NASA's cargo contract three months later. *Source: [Ars Technica, Inside the eight desperate weeks that saved SpaceX from ruin (Eric Berger, 2018)](https://arstechnica.com/science/2018/09/inside-the-eight-desperate-weeks-that-saved-spacex-from-ruin/)*

**Japan's battered Hayabusa brings home the first sample from an asteroid** (`2010-06-13-hayabusa-returns`)
- → Hayabusa2 drops off a capsule of asteroid Ryugu, including rock from beneath its surface (2020): JAXA built Hayabusa2 on Hayabusa's way of collecting a sample, with a series of fixes for reliability and a new tool to blast a crater and reach the rock beneath. *Source: [JAXA ISAS, Asteroid explorer Hayabusa2](https://www.isas.jaxa.jp/en/missions/spacecraft/current/hayabusa2.html)*

**NASA crashes a spacecraft into an asteroid and changes its orbit, the first test of planetary defense** (`2022-09-26-dart`)
- → Europe's Hera arrives to inspect the asteroid humanity pushed (2026): DART showed an asteroid could be moved but not how efficiently, so ESA sent Hera to measure what was missing: Dimorphos's mass and the shape of the crater. *Source: [ESA, Hera mission overview](https://www.esa.int/cs/articles/about-us/directorates/operations/space-safety/hera/hera-mission-overview)*

## For Kalin *(also in open-questions, "Needs Kalin")*

1. **The look and the words.** The reverse heading is **"What led to it"** rather than the planned "What made it possible", because many links aren't enabling: Challenger didn't make Barbara Morgan's flight possible, and Columbia didn't make the last shuttle flight possible. Both sections sit after "Voices". Try Sputnik, Explorer 1, Kennedy's Moon goal and Challenger.
2. **How strict?** The batch keeps to links a source states outright. A looser pass (links a historian would accept but no single source spells out) would give more links but more argument. *Suggestion: stay strict.*
3. **A mission's own milestones:** leave them out, as above? *Suggestion: yes.*
4. **Text-only events in the middle of a chain.** Links show on the web only when both events have pages. The natural link from Columbia to Dragon runs through NASA's 2006 commercial cargo program (`2006-08-18-cots`), which is tier 2, so the batch links Columbia to the shuttle's return and retirement instead. *Suggestion: leave it; consider COTS for the web if more chains need it.*
5. **Then the pass:** a decade at a time, the way the teaser pass ran, looking hardest at events with nothing pointing at them yet.

## Found along the way

- **Kepler's approval date:** NASA's Borucki retirement story (2015) says the mission was accepted in 2000; NASA's history of Kepler (2024) says selected in 2001, and Borucki told Discover that NASA funded it in January 2000 against two rivals and approved it officially in 2001. The link avoids a year. Logged in open-questions.
- **The Webb link is about the repair, not the Deep Field.** John Mather (Webb's senior project scientist) traces the 1996 decision to what the repaired Hubble was showing, and the "HST and Beyond" report; the Deep Field came out the same month as NASA's announcement, so linking it to Webb would overclaim. A concept for a successor to Hubble goes back to 1989, so the how-line says NASA *agreed to build* it in 1996, not that the idea started then.
- **Ham's extra test:** the Smithsonian's Michael Neufeld says Shepard's flight could have gone in March 1961 but for the extra booster test (MR-BD, 24 March). The how-line says the March date was "weeks before Gagarin flew", not that Shepard would have been first: other delays could still have come.
