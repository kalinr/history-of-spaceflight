# Review of the 2018 list

First pass over `data/original-2018.txt`, done from Claude's own knowledge on 2026-12-12. **Nothing here has been checked against sources yet.** Treat each item as "suspected, verify in Phase 1." Line numbers refer to `data/original-2018.txt`.

## 1. Suspected factual errors

| Line | 2018 text (short) | Suspected issue |
|---|---|---|
| L2 | "Amercans" | Typo: Americans. Facts look right (von Braun's group surrendered near Reutte, Austria, 2 May 1945). |
| L9 | Laika "dies in orbit as planned" | She was never meant to come back, but she died of overheating within hours. Soviet accounts said she lived for days, and the truth only came out in 2002. Reword. |
| L10 | NASA forms 5 March 1958 | Wrong date. The Space Act was signed 29 July 1958 and NASA opened on 1 Oct 1958. (5 March 1958 was the failed Explorer 2 launch.) |
| L11 | Gordo "first monkey in space" | Albert II, a rhesus monkey, reached space on a V-2 on 14 June 1949 and died on impact. Gordo (1958) was a squirrel monkey, not the first. |
| L13 | 7 Aug 1959 first photo of Earth from orbit | 7 Aug is when Explorer 6 launched. The photo was taken 14 Aug 1959. Also, the first photo of Earth *from space* came earlier: a V-2 camera, 24 Oct 1946 (suborbital). |
| L14 | Luna 2 "lands on the moon" | It hit the Moon, it didn't land. First human-made object to reach another world. 13 Sept 1959 UTC (14 Sept Moscow time). |
| L15 | Pioneer 5 "first solar probe" | Luna 1 (Jan 1959) reached solar orbit first. Pioneer 5 was the first probe built to study the space between the planets. Reword. |
| L22 | Telstar 1 "first radio, TV and telegraph signals from space" | Too strong. SCORE (1958) broadcast Eisenhower's voice from orbit. Telstar's first was relaying **live TV across the Atlantic**. |
| L35 | 16 Mar 1966 Cosmos 110 dogs | Launched 22 Feb 1966, landed 16 Mar 1966 (22 days). Use the launch date, or say it's the landing date. |
| L37 | 31 Mar 1966 Luna 10 | Launched 31 Mar. Reached lunar orbit 3 Apr 1966. |
| L42 | 14 Sept 1968 Zond 5 | Launched 14 Sept, looped the Moon 18 Sept, came home 21 Sept. "Wine flies" = fruit flies. First living things to circle the Moon and return. |
| L54 | Apollo 13, 14 April 1970 | The explosion was 13 Apr in US time (14 Apr UTC). Crew splashed down 17 Apr. Pick one convention and stick to it (see SCHEMA). |
| L64 | 6 Nov 1973 Pioneer 10 photographs Jupiter | Closest approach was 3–4 Dec 1973. 6 Nov may be when imaging began. Last signal Jan 2003. |
| L76 | 16 Nov 1992 "first private rocket launch" | Couldn't place this one from memory. Conflicts with Conestoga I (9 Sept 1982), usually called the first privately funded rocket to reach space. Verify or replace. **Resolved 2026-12-12:** it was "Europe–America 500," a privately sponsored Russian goodwill flight whose Resurs-500 capsule of gifts splashed down off Washington State. Kept as a tier 3 entry with corrected wording. |
| L90 | SpaceX founded 6 May 2002 | Sources disagree (March vs May 2002). Verify. **Resolved 2026-12-12:** incorporated in Delaware 14 Mar 2002 (SpaceX's own S-1); 6 May 2002 was its California registration. |
| L93 | Spirit "continues working 5 years" | Last contact March 2010, so about 6 years. **Fixed 2026-12-12.** |
| L94 | Opportunity "still in operation after 14 years" | Last contact June 2018, mission declared over Feb 2019. Nearly 15 years, and it drove farther than a marathon. **Fixed 2026-12-12.** |
| L95 | SpaceShipOne "first manned reusable **orbital** vehicle" | It was **suborbital**. Won the Ansari X Prize 4 Oct 2004. **Fixed 2026-12-12.** |
| L96 | Commercial Space Launch Amendments Act 30 Dec 2004 | Probably signed 23 Dec 2004. Verify. **Resolved 2026-12-12:** signed 23 Dec 2004 (Public Law 108-492). |
| L99 | Rocket Lab founded 30 June 2006 | Founded mid-2006 in New Zealand. Verify the exact day. **Partly resolved 2026-12-12:** Rocket Lab says June 2006; entry uses month precision until the Companies Office record is checked. |
| L109 | Atlantis "134th and final" Shuttle mission | STS-135 was the 135th mission. Launched 8 Jul 2011, landed 21 Jul 2011. **Resolved 2026-12-12.** |
| L110 | Mars One announced 31 Mar 2012 | Probably announced late May 2012. It went bankrupt in 2019 (see §4). **Resolved 2026-12-12: cut** (see cuts.md). |
| L119 | 8 Apr 2016 BEAM attached to ISS | Launched 8 Apr, attached 16 Apr, inflated 28 May 2016. **Resolved 2026-12-12.** |

## 2. Ordering problems

- L27 John Glenn (20 Feb 1962) sits after Dec 1962 entries.
- L42 Zond 5 (Sept 1968) sits before Apollo 5 (Jan 1968).
- L125 first booster reuse (30 Mar 2017) sits after June 2017. *(Resolved: sorted by date in 2010s.yaml.)*
- Two entries share 16 Mar 1966 (L35/L36). That goes away once L35 uses its launch date.

Once the data is structured and sorted by date, all of these fix themselves.

## 3. Wording and tone

- L7 Atlas "not bad for first flight", L48 N1 "almost successful", L79 "always test everything first": wry asides like these can stay as a light touch in the voice, but the entry still has to earn its place (see §4).
- L24 the JFK quote needs who and where: Rice University, Houston. It's a US government work, so quoting it in full is fine.
- L57 "our first space station": nice phrasing, keep the spirit of it. Salyut 1 was humanity's first.
- L66 Skylab debris: there's a good human detail to verify and add. Esperance, Western Australia, reportedly fined NASA for littering.
- L72, L91: every person lost is already named. Keep doing that everywhere (see VISION).

## 4. Entries to reconsider

- **L7 Atlas A failure (1957).** A routine test failure. Two possible swaps: the R-7's first successful flight (21 Aug 1957), whose descendants still fly people on Soyuz today, or keep Atlas and point ahead to it carrying John Glenn.
- **L110 Mars One (2012), L127 ULA/Bigelow lunar habitat (2017), L128 Gateway Spaceport Foundation (2018).** All announcements that never happened. Suggest cutting them, unless we want a small "dreams that didn't fly" thread. *(Resolved 2026-12-12: cut per Decision 4; logged in cuts.md.)*
- **L126 "SpaceX scales back plans for BFR."** Better framed as the design that became Starship. *(Resolved 2026-12-12: merged into the 2016 Mars-plan entry.)*
- **L2 von Braun.** It's a real turning point, but honesty matters here. The V-2 was built with forced labor at Mittelwerk, and more people are commonly estimated to have died building it than were killed by it as a weapon (verify). See the open question in PLAN.

## 5. Big gaps before 2018

Candidates, not decisions. Dates are from memory, so verify. **Bold** = strongest candidates.

**Prologue (if we include one):** Tsiolkovsky's rocket equation work (1903) · **Goddard's first liquid-fuel rocket (16 Mar 1926)** · **V-2 MW 18014, first human-made object in space (20 Jun 1944)**

**1940s–50s:** **first photo of Earth from space, V-2 (24 Oct 1946)** · Albert II (14 Jun 1949) · Mercury Seven introduced (9 Apr 1959) · Luna 1 (2 Jan 1959) · **Luna 3, first view of the Moon's far side (Oct 1959)**

**1960s:** **TIROS-1, first weather satellite (1 Apr 1960)** · Ham the chimp (31 Jan 1961) · Titov's full day in orbit (6 Aug 1961) · Voskhod 1, first multi-person crew (12 Oct 1964) · Ed White, first US spacewalk (3 Jun 1965) · Gemini 6A/7, first rendezvous (15 Dec 1965) · France's Astérix, third nation to orbit a satellite (26 Nov 1965) · **Outer Space Treaty (27 Jan 1967), signed the same day as the Apollo 1 fire** · **Soyuz 1, Vladimir Komarov killed (24 Apr 1967)** · **Earthrise photo (24 Dec 1968)** · Korolev's death in 1966, when the USSR's "Chief Designer" was finally named publicly

**1970s:** Japan's Ohsumi and China's Dong Fang Hong 1 (1970) · **Venera 7, first landing on another planet (15 Dec 1970)** · **Soyuz 11, Dobrovolsky, Volkov and Patsayev, the only people to die in space (30 Jun 1971)** · Mariner 9, first to orbit another planet (Nov 1971) · Mars 3, first Mars landing (2 Dec 1971) · Apollo 15's "Fallen Astronaut" memorial · **Landsat 1 (23 Jul 1972)** · **Blue Marble photo (7 Dec 1972)** · Pioneer 10 plaque · Mariner 10 at Mercury (1974) · Venera 9, first photos from another planet's surface (Oct 1975) · **Viking 1 lands on Mars (20 Jul 1976)** · **Voyager 1 & 2 and the Golden Record (Aug/Sept 1977)** · **Vladimír Remek, first person in space not from the US or USSR (2 Mar 1978)** · first GPS satellite (22 Feb 1978) · Voyager 1 finds volcanoes on Io (Mar 1979) · **Pioneer 11, first close-up of Saturn (1 Sept 1979)**

**1980s:** Phạm Tuân and Arnaldo Tamayo Méndez, first Asian and first person of African descent in space (1980) · Voyager 1 at Saturn (Nov 1980) · **COSPAS-SARSAT first satellite-aided rescue (Sept 1982)** · Venera 13 color photos and sound from Venus (1982) · **Sally Ride (18 Jun 1983)** · **Guion Bluford (30 Aug 1983)** · Bruce McCandless's untethered spacewalk (7 Feb 1984) · Rakesh Sharma, India (3 Apr 1984) · Svetlana Savitskaya, first woman to spacewalk (25 Jul 1984) · Sultan bin Salman, first Arab in space (1985) · Voyager 2 at Uranus (24 Jan 1986, four days before Challenger) · **Mir launched (20 Feb 1986)** · Giotto and the international Halley's Comet fleet (Mar 1986) · Buran's uncrewed flight (15 Nov 1988) · **Voyager 2 at Neptune (25 Aug 1989)**

**1990s:** **Pale Blue Dot (14 Feb 1990)** · Helen Sharman, UK (1991) · **Sergei Krikalev, the "last Soviet citizen," in orbit as the USSR dissolved (1991–92)** · **Mae Jemison (12 Sept 1992)** · Hubble's vision repaired (Dec 1993) · Shoemaker–Levy 9 hits Jupiter (Jul 1994) · Polyakov's 437 days (ended 22 Mar 1995) · first Shuttle–Mir docking (29 Jun 1995) · Galileo orbits Jupiter (Dec 1995) · Mir fire and collision (1997) · **Mars Pathfinder and Sojourner (4 Jul 1997)** · Cassini–Huygens launch (Oct 1997) · **John Glenn flies again at 77 (29 Oct 1998)** · Eileen Collins, first woman to command a Shuttle, on the flight that launched Chandra (combine with L83) · Gene Shoemaker's ashes carried to the Moon (1999)

**2000s:** **continuous human presence in space since 2 Nov 2000** (already L86, make it the headline) · Mir deorbited (Mar 2001) · Cassini reaches Saturn (Jul 2004) · **Huygens lands on Titan (14 Jan 2005)** · Anousheh Ansari (2006) · New Horizons launch (Jan 2006) · Shenzhou 7, China's first spacewalk (Sept 2008) · Phoenix touches Mars water ice (2008) · Chandrayaan-1 finds water on the Moon (2009) · Kepler launched (Mar 2009)

**2010s:** **Hayabusa brings home the first asteroid sample (13 Jun 2010)** · Liu Yang, first Chinese woman in space (Jun 2012) · **Curiosity lands (6 Aug 2012)** · **Voyager 1 enters interstellar space (Aug 2012)** · **"The Day the Earth Smiled," Cassini photographs Earth from Saturn while people wave (19 Jul 2013)** · Chang'e 3/Yutu (Dec 2013) · Mangalyaan, India reaches Mars on its first try (24 Sept 2014) · **Rosetta/Philae lands on a comet (12 Nov 2014)** · **New Horizons at Pluto (14 Jul 2015)** · first space-grown lettuce eaten (10 Aug 2015) · Scott Kelly's year in space and the twin study (Mar 2016) · Juno reaches Jupiter (4 Jul 2016) · **Cassini's Grand Finale, steered into Saturn to protect moons that might hold life (15 Sept 2017)** · TESS launched (Apr 2018)

## 6. The "why it matters on Earth" thread

You asked for things like first pictures of Saturn and the first medicine developed in space. Leads to verify:

- **Medicine:** protein crystals grown on the ISS used in drug research (Merck's Keytruda formulation work; JAXA's work toward a Duchenne muscular dystrophy drug) · bone-loss studies in mice that fed into osteoporosis drug development · the neuroArm surgical robot, built on Canadarm technology · remote ultrasound developed on the ISS for telemedicine
- **Everyday life:** the CMOS image sensor developed at JPL, now in almost every phone camera · weather satellites (TIROS → today), credited with saving lives in hurricanes · GPS opened to civilians · COSPAS-SARSAT search and rescue (tens of thousands rescued) · Landsat and climate monitoring · Nimbus-7 ozone mapping feeding into the Montreal Protocol · ISS water-recycling tech used in places with no clean water
- **Myths to avoid:** NASA didn't invent Tang, Velcro or Teflon · the "space pen vs pencil" story · Opportunity's "my battery is low and it's getting dark" was a journalist's paraphrase, not a real transmission

## 7. 2018–2026 starter list

From memory, which runs out mid-2026. **Everything after that has to be researched.**

- **2018:** Parker Solar Probe launch · InSight lands on Mars · Voyager 2 reaches interstellar space · Soyuz MS-10 abort, crew survives · VSS Unity reaches space
- **2019:** New Horizons flies past Arrokoth · **Chang'e 4, first landing on the Moon's far side** · Beresheet, the first privately funded Moon landing attempt (crashed) · first all-woman spacewalk (Koch & Meir) · first Starlink batch · Hazzaa Al Mansouri, UAE
- **2020:** **Crew Dragon Demo-2, first commercial crewed orbital flight and first US crewed launch since 2011** · Hayabusa2 and Chang'e 5 sample returns · launches of Hope, Tianwen-1 and Perseverance
- **2021:** **Perseverance lands; Ingenuity makes the first powered flight on another planet** · Zhurong (China on Mars) · Tiangong construction begins · Branson and Bezos flights (Wally Funk at 82) · **Inspiration4, first all-civilian orbital crew (Hayley Arceneaux, cancer survivor)** · **William Shatner flies, closing the Star Trek thread from L38** · first feature film shot in orbit · **JWST launch**
- **2022:** **JWST's first images** · **DART, first planetary-defense test** · Artemis I · Axiom-1, first all-private crew to the ISS · Tiangong complete
- **2023:** first integrated Starship flight · **Chandrayaan-3, India lands near the lunar south pole** · OSIRIS-REx sample return · Artemis II crew named · Rayyanah Barnawi and Sultan Al Neyadi
- **2024:** SLIM (Japan lands on the Moon) · **IM-1 Odysseus, first commercial Moon landing** · **Chang'e 6, first sample from the far side** · Starliner crew test, and the crew's long stay · **Polaris Dawn, first commercial spacewalk** · **Starship booster caught by the tower** · Europa Clipper launch · **Ed Dwight flies at 90, six decades after he was passed over as the first Black astronaut candidate**
- **2025:** New Glenn's first launch · **Blue Ghost, first fully successful commercial Moon landing** · Fram2, first crewed polar orbit · all-woman New Shepard flight · Axiom-4 (first astronauts from India, Poland and Hungary in decades) · Tianwen-2 launch · 25 years of continuous ISS habitation
- **2026:** **Artemis II, humans return to the Moon's vicinity for the first time since 1972 (believed flown spring 2026, verify)** · everything else in 2026 needs research. Candidates to check: Starship V3 / orbital refueling, Chang'e 7, Gaganyaan, Blue Moon MK1, Vast Haven-1, Roman Space Telescope, Neutron

## 8. Sources in the 2018 list

These are mostly Wikipedia plus a few secondary sites. Plan: use Wikipedia's timelines as the backbone for finding events, but cite a primary or authoritative source for every entry (NASA, ESA, JAXA, ISRO, Roscosmos/RSC Energia histories, NSSDCA, the Smithsonian).
