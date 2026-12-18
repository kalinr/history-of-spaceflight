# Moments pass, with the voices hunt *(started 2026-12-17)*

Kalin's prompt (2026-12-17): *"We were talking earlier about doing another moments pass to find new moments and audit the ones we currently have."* PLAN, Phase 3, "Moments pass, with the voices hunt".

## How each batch runs

1. Snapshot the data to JSON (gitignored `build/`).
2. Read the decade's web events: teaser, goal, cause, quotes, moments, sources.
3. **New moments**, events with none first, then thin ones. Look for what VISION asks for: what someone said, a mistake or a joke, a small kindness, the person who noticed, what happened to the animal, and voices from outside the program (a painter, a reporter, a boy whose friends teased him). Check each against the goal, cause and teaser so the page doesn't say it twice.
4. **Audit the existing moments.** For each one: is it true, as written, against its source? Is it in our own words, with any quote under 15 words? Does it repeat the teaser, goal, cause or a quote? Is it a human moment at all, or a plain fact? Fix what's wrong in place, never drop content: a wrong moment is corrected, a fact that isn't a human moment stays (listed below for a later polish pass), and a human detail is added beside it.
5. Apply new moments, quotes and sources with `scripts/set_text.py`; corrections by hand. Check against the snapshot (no field removed, no source or quote lost, only the moments named below changed).
6. `build_text.py`, `build_web.py`, this note, open questions, PLAN; commit and push.

Research: Exa was briefly unavailable during the first batch, so web search and fetch did most of it.

## Prologue through the 1950s *(2026-12-17)*

34 web events, 9 of them with no moment. All 9 now have at least one: 15 new moments on 12 events, one new public-domain quote, 14 new sources. Two moments corrected.

**New moments** (events that had none are marked \*):
- \*MW 18014: von Braun's Gestapo arrest three months earlier (reportedly for saying he'd rather build a spaceship), and the Dora prisoners' resistance that tried to sabotage the rockets they built (Neufeld for PBS; USHMM).
- \*Fruit flies: the canister's 50-minute descent under radar-tracked parachutes, picked up at once with the flies alive (WSMR Museum); plus a voice, Ernst Krause's 1947 report that Harvard found no detectable changes (NRL, public domain, via APS News).
- \*Albert II: David Simons, who sent the Alberts up, rode a balloon above 100,000 feet himself in 1957 and radioed of his "ring-side view of the heavens" (USAF Museum; PBS). The goal already says he hoped to fly one day.
- \*Cape Canaveral's first launch: in 1998 the Cape's old fire chief, Norris "Chief" Gray, found the stain of the V-2's launch table on the overgrown pad in under 30 seconds (Cliff Lethbridge, Spaceline).
- \*Disney's "Man in Space": Walt wanted jokes so it wouldn't turn dry, von Braun pitched weightlessness gags, and an animated everyman floated, slept and played pool (D23).
- \*Vanguard 1: Khrushchev's "grapefruit satellite"; Hans Ziegler talking the Navy into solar cells; John Hagen's 13-year-old son teased by his friends, and his father telling him Explorer going first was a good thing (NRL; IEEE Spectrum; Smithsonian Air & Space).
- \*Luna 1: tracking officers celebrating the signal until Yevgeni Gubenko's call showed nobody had recorded the velocity data (RussianSpaceWeb).
- \*Able and Baker: Miss Baker's celebrity years in Huntsville, and the bananas visitors still leave on her grave (Smithsonian NASM).
- \*Explorer 6: the picture pieced together by hand from strips of paper over six weeks, and reporters who called it a fake (Andrew LePage, Drew Ex Machina).
- Tsiolkovsky: scarlet fever took his hearing at 10; he taught himself, tutored in Moscow by Nikolai Fedorov (ESA).
- GIRD-09: nearly 30 people in GIRD's one truck for the first attempt, the rocket on their laps (RussianSpaceWeb).
- Vanguard TV3: weeks later, the Martin engineer Donald Markarian couldn't get a painter to work at his house (NASA SP-4202, ch. 11).

**Corrected:**
- Verne: said he "correctly guessed" his travelers would float weightless the whole way. In the sequel they float only at the point where Earth's and the Moon's pulls cancel, a known error. Now says he got it half right (the novel; Space.com).
- Vanguard TV3: the satellite thrown clear of the fireball now also "lay on the beach by the pad, still beeping, until someone thought to collect it" (Michael Neufeld in Air & Space). Same fact, now with the human detail.

**Checked and kept:** GIRD's silver spoons, forks and samovars (Biérent, from L. K. Korneev's memoir); Tikhonravov's fishing trip and telegram, and the obelisk (Siddiqi); the "Sputnik cocktails" (NASA SP-4202, ch. 11, word for word); Tsander's death from typhoid fever (Siddiqi and Biérent agree; some other accounts say typhus).

**Facts rather than human moments** (kept; for the polish pass, perhaps into `summary`): Tsiolkovsky's 1903 work and the Wrights' flight the same year; Laika's real name; Luna 2's replica now in Abilene; Luna 3's crater named for Tsiolkovsky; Sputnik watchers seeing the rocket stage.

**Found along the way** (also in open questions):
- GIRD-09's teaser says the team raced the rocket to the woods "before its liquid oxygen boiled away". RussianSpaceWeb's detailed account has the oxygen loaded at the launch stand, after the trip. Check the teaser's source before the book.
- Cape Canaveral: Cliff Lethbridge argues Pad 3 was neither primitive nor makeshift (underground equipment rooms, a water deluge system). The teaser's tarpaper blockhouse and painters' scaffolding come from NASA's own caption, so they stay, but the book could note both sides.
- Vanguard 1's goal calls "grapefruit" the designers' own nickname; the new moment gives Khrushchev's jab. Both may be true; check the goal's source.
- A lead: a Russian popular-science book (S. Venetsky, *V mire metallov*) has Korolev's mother recalling him asking for anything silver to solder the engine, and her bringing the family's only two silver spoons. Needs a better source.

## The 1960s *(2026-12-17)*

67 web events, 25 of them with no moment. All 25 now have at least one: 33 new moments, one new public-domain quote (Johnson at the Outer Space Treaty signing), 29 new sources. No existing moment needed correcting, though Gagarin's wording is worth a check (below).

**New moments** (all on events that had none):
- TIROS-1: David Johnson's claim that the very first picture came down in Hawaii, to a handful of people in a borrowed Air Force tent (UPI, 1985).
- Echo 1: John Pierce and Rudolf Kompfner, banished to a hut with a loudspeaker, mistaking Eisenhower's message for a local test until a glitch showed it had come off the balloon (Pierce's own account).
- Belka and Strelka: three motionless orbits, then Belka sick on the fourth, one reason Gagarin got a single orbit; and their first names, Albina and Marquise, rejected by Marshal Nedelin as "too French and bourgeois" (Air & Space; Gagarin Museum).
- Hector: the first rat chewed through his wires and was replaced, so the stand-in flew; six months later he was put down to study his electrodes (Burgess and Dubbs).
- Liberty Bell 7: raised in 1999 with Grissom's notebook, 52 Mercury dimes, five dollar bills and a bar of motel soap inside (Air & Space; NASA).
- Communications Satellite Act: Wayne Morse's "I do not believe the majority leader!" and the first cloture since 1927 (Senate Historical Office).
- Alouette 1: NASA so sure it would fail that it planned no use for its data; Colin Franklin at 95: never told it was impossible (IEEE; CSA).
- Syncom 3: Europe got the Games the same day by satellite, microwave link and jet; a typhoon stowed the Japanese dish during tests (NASA TR R-252).
- Early Bird: DeBakey's open-heart surgery live to surgeons in Geneva, and the CBS producer's "They're having heart attacks in Europe!" (NLM; The New Yorker).
- Ed White: the broken radio link that left McDivitt relaying the order to come in, and the glove that floated away (Smithsonian NASM).
- Astérix: the comic-book nickname, with Zébulon once in the running; and Christian Lardier, 13, keeping every newspaper, who grew up to lead the French Institute of Space History (Cité de l'espace; CNES).
- Gemini 6A/7: the "satellite" in polar orbit, and "Jingle Bells" on a smuggled harmonica and sleigh bells (NASM).
- Korolev's death: his mother's neighbors thought he was a pilot; his daughter's colleagues didn't connect her loss with the Chief Designer in the news (Natalia Koroleva, *Otets*).
- Kosmos 110: Little Coal and Little Breeze, picked from a hundred strays and fed by tube for 22 days (RussianSpaceWeb).
- Venera 3: the Soviet press assuring worried Western scientists the lander was sterilized (Siddiqi, *Beyond Earth*).
- Gemini 8: three pararescuers in the sea with the crew for three hours (NASA).
- Luna 10: the anthem ruled out as a territorial claim, a patriotic song as too nationalistic; and the 30-year secret of the swapped tape (RussianSpaceWeb).
- Lunar Orbiter 1: Boeing's Robert Helberg refusing the Earth picture until NASA's managers flew to JPL to talk him round (Byers, NASA).
- Star Trek: NBC rejected the first pilot as too cerebral and paid for a second (Air & Space).
- Outer Space Treaty: NASA's leaders invited to the signing that day, and the news from Launch Complex 34 that evening (NASA SP-4205); Johnson's "as brothers and not as warriors" as a voice.
- Apollo 1: the crew's joke prayer portrait for Joe Shea ("decided to go over your head") and Grissom's lemon on the simulator (NASA SP-4205; HISTORY).
- Soyuz 1: Gagarin, his backup, telling him "We're waiting on Earth!"; and his wife's one question at the door, "Are you sure?" (Siddiqi, from the transcripts and his daughter's 2013 interview). The legend of him cursing the Kremlin is already answered in the `cause`.
- Apollo 4: Cronkite holding his booth's window: "Our building's shaking!" (NASA; Air & Space).
- Gagarin's death: his daughter Galina asking if he wanted to fly again ("Very much"); and a girl at the crash site 30 years later: "He belongs to world" (Air & Space).
- N1: families on the rooftops 35 km away shouting the countdown, then hours without news when the phone lines were cut (RussianSpaceWeb, via NASA).

**Audit:** the 1960s' existing moments held up against their sources where checked (Leonov's liters of sweat, ESA; the Corona colonel, NRO). One to check:
- Gagarin's moment quotes him three minutes after liftoff: "I can see Earth… Beautiful, so beautiful!" The declassified transcript (09:10–09:11 Moscow time) has him seeing Earth as the fairing came off, then about a minute later the clouds and their shadows, "Beautiful. What beauty!" None of the event's sources quotes it; find one (the 2011 stenogram) and match the wording.

**Facts rather than human moments** (kept, for the polish pass): Transit guiding ships for 40 years; Walker's two flights above 100 km; Michael Adams's MOL selection, the X-15's only death and his memorial; Robert Lawrence's schooling and the memorial; Zond 5's mannequin; See and Bassett as the first backup crew to take over.

## The 1970s *(2026-12-17)*

36 web events, 16 of them with no moment. All 16 now have at least one: 25 new moments (one on Soyuz 11, which had a single moment), one new public-domain quote (Thomas Young's "Come on through, the rings are clear"), 24 new sources. No existing moment needed correcting.

**New moments:**
- Ohsumi: the signal coming back two and a half minutes late "out of the western mountains", and Kozaburo Inoue shaking hands with the pacing Tamiya Nomura; and the fishermen whose objections halted launches for more than a year (JAXA; ISAS).
- Venera 7: the stuck switch that luckily stuck on temperature, which gave pressure too (Vladimir Perminov, RussianSpaceWeb).
- Salyut 1: Patsayev's birthday onion and lemon, smuggled by Volkov; and the "curtain" fire call that controllers had forgotten the meaning of (NASA; RussianSpaceWeb).
- Soyuz 11: the spot on Kubasov's lung that sent Leonov's crew home and the backups up (NASA).
- Mariner 9: Carl Sagan running in with a Polaroid of a TV screen showing a caldera (William Hartmann, via Astronomy).
- Mars 3: the engineer turning down a signal that was too strong, the gray picture kept back until the late 1980s, and the rover on skis that never walked (Perminov and Brian Harvey, via RFE/RL).
- Landsat 1: Virginia Norwood's doubted scanner, driven around California on a truck to prove itself, then outshining the main camera; "the Mother of Landsat" (NASA).
- Pioneer 10 at Jupiter: Charles Hall's "twelve generations from Galileo"; and the radiation's false commands, answered with corrections sent in advance (NASA SP-446).
- Mariner 10: solar panels tilted to sail on sunlight when the gas ran low (LPI; JPL final report).
- Aryabhata: the toilet turned data room in the Bangalore sheds, and Indira Gandhi choosing the name from three (U. R. Rao, in Mint and IANS).
- ESA's founding: Harry Atkinson, outvoted alone, rallying scientists to keep the science program in scientists' hands; Roy Gibson on sacrifice being "something someone else makes" (ESA).
- Venera 9: Boris Nepoklonov's "Even the moon does not have such rocks", and the camera cover that stuck (New Atlas; RussianSpaceWeb).
- The Golden Record: Ann Druyan and Carl Sagan engaged in one phone call over a piece of Chinese music, and her brain waves recorded two days later (NPR; Smithsonian).
- The class of 1978: reporters crowding only the six women, and Rhea Seddon seated near her future husband, Robert Gibson (Seddon's own account).
- First GPS satellite: KAL 007 shot down in 1983 and Reagan's promise two weeks later to open GPS to civilian aircraft (Reagan Library; Smithsonian). This also covers the "GPS opens to civilians" lead in open questions.
- Pioneer 11: the 86-minute wait and "We made it" at Ames (NASA SP-446; Patty Winter, EarthSky).
- Ariane 1: fooling the computer on the last chance, "Vas-y Gaston!", 90 minutes of hydrogen to spare; and the firemen's hoses and "Auprès de ma blonde" at the party (ESA).

**Audit:** the 1970s' existing moments held up where checked.

**Facts rather than human moments** (kept, for the polish pass): Apollo 14's Shepard as the oldest moonwalker; Prospero's expected reentry; Pioneer 10 heading for Aldebaran; Viking's bicentennial landing plan (half human).

## The last nine, 1980s to 2010s *(2026-12-17)*

The nine web events after 1979 that had no moment now each have one (9 moments, 14 new sources). With that, **every one of the 324 web events has at least one moment**, as VISION asks for every PDF event.

- Venera 13: its twin Venera 14 measuring its own ejected camera cover instead of Venus, by NASA's chronicle (Siddiqi). Don Mitchell's account differs (the probe landed inside the cap and may have reached rock); noted in open questions.
- IRAS: George Alcock, 70, finding IRAS's comet through his stair window; the closest comet since 1770 (JPL, 1983; BAA obituary; ESO).
- Reagan's space station: Weinberger's opposition, the 1 December 1983 cabinet meeting, and the NASA model that showed no foreign parts (Logsdon, NASA SP-4511).
- The 1984 launch law: Conestoga's company run by Deke Slayton, and the "I Survived the 1st Matagorda Space Shot" T-shirts (Museum of Flight; Rice archives).
- Galileo finds life on Earth: life as the "hypothesis of last resort", the straight-faced case for intelligent life from radio, and Nature's editors divided over a paper with no new finding (Nature, 2023).
- China's ASAT test: Terra dodging a fragment within 19 meters, and the station's 64-second burn in 2012 (NASA; ESA). A popular claim that FY-1C debris hit the BLITS satellite in 2013 is wrong by NASA's own newsletter (ODQN 17-2), so it stays out.
- Iran's Omid: Ahmadinejad's "your children" address (ITN).
- Iridium–Cosmos: the station's crew sheltering in their Soyuz in March 2012 from a Cosmos fragment (NASA ODQN; ESA). The BBC's report that night called it a piece of Russian rocket; NASA's newsletter names the Cosmos 2251 debris.
- North Korea's satellite: after admitting April's failure in front of foreign reporters, the regime waiting until it was sure this time (AP).

## Audit: the 1980s *(2026-12-17, second session)*

85 moments on 45 web events, each read against its source (the nine added earlier today, and Soyuz TM-5's and Ofeq 1's from the promoted-events and teaser batches, were already checked and skipped). Most held up word for word. 17 corrected in place, 3 new moments beside them, 5 new sources. Method as above; the fixes went in with a small helper (`build/fix_moments.py`, exact text in, exact text out) and were checked against a snapshot: 21 events changed, nothing else touched.

**Corrected** (wrong or not in the source):
- Cosmos: "never said it on the show" became what Smithsonian reports: Sagan insisted he had never said "billions and billions" at all, and Johnny Carson wrote back that he should have.
- Voyager 1 at Saturn: Ed Stone's notebook sketch was of a "scalloped, multi-stranded" F ring (JPL), not "braided".
- Columbia technicians: "coworkers who rushed in to drag them out collapsed too" became the two NASA names, William Wolford and Jimmy Harper, who tried to help and were overcome.
- Spacelab 1: the radio was built by the ham radio club at Motorola's Fort Lauderdale plant (the Monitor doesn't call them volunteers), and the first was Garriott as a ham transmitting from space.
- Savitskaya's spacewalk: NASA says the Soviets put her on a second flight less than a month after Sullivan's crew was announced, not on "the spacewalk"; and what Sullivan and Ride predicted is now spelled out.
- Satellite salvage: Gardner and Joe Allen posed with the "For Sale" sign together.
- Voyager 2 at Uranus: the moons are named for characters from Shakespeare and Alexander Pope (Belinda is Pope's); source added (NASA Science).
- Challenger: "the first music to be recorded in space" was Jean-Michel Jarre's billing, and McNair had already played his saxophone in orbit on STS-41B (NASA's own caption). Now attributed, with both.
- Sally Ride: "It'll be a wonderful day when this isn't news" is from her 2002 oral history, looking back; the moment now says so and no longer paraphrases the quote before giving it.
- Plesetsk: the moment repeated the `cause` (filters, cleared after 16 years); it now keeps only what the cause doesn't say, the commission's verdict of "unauthorized actions" by one crew member (KPI).

**Sharpened** with the human detail the source had: STS-1 (capcom Joe Allen: they'd dust it off first), Soyuz T-10-1 (a shot of vodka with the cigarette), Feynman (Kutyna's carburetor from his Opel GT, the dinner-table hint that led to the ice water), Buran (some in mission control suggested blowing it up, TASS), Phobos 1 (the proverb was Mikhail Marov's, in the New Yorker), Ofeq 1 (the name Oz was Haim Eshed's, IAF), Rakesh Sharma (the New York Times's 1984 guess that his might be the last Indian flight for a long time, next to the 41 years).

**New moments:** Rakesh Sharma (the Himalayas looking purple, BBC), Solar Max (Crippen's "It's STS-13 now" with 13 percent of the nose-thruster fuel left, his NASA oral history), Sultan bin Salman (his backup, Abdulmohsen Al-Bassam, at the Cape: "This is one of the greatest moments", NASA KSC chronology).

**Sources added for moments whose source wasn't listed:** ICE (Arecibo's receiver built for the encounter: TDA Progress Report 42-84), STS-26 (Covey as Challenger's last capcom: his NASA oral history), the Uranus moon names, Solar Max, Sultan.

**Checked and kept:** Rohini (Dhawan taking the blame, Kalam's own speeches), Phạm Tuân (training in parallel, the S-shaped coast, VOV), Tamayo (Cathleen Lewis), Pioneer 10 (the red line at Ames and Fred Wirth's Oregon line, UPI), the E ticket and the tampons (UPI; Ride's oral history), Bluford (all three, NASA), Petrov (BBC), Conestoga (18 agencies, the export license the weekend before: Celestis and the Museum of Flight), COSPAS-SARSAT (Ziegelheim's axe, in his own words), McCandless (both, NASA), Landsat 5, Solar Max (the button, the shirts, the six months in Washington), STS-41D, Salyut 7 (all three, Astronomy, NASA TM-77712, Spacefacts), Neri Vela, Mir's guitar, Giotto (the blank screens), the ozone hole (McPeters, Shanklin's unanswered letter, Strahan in Punta Arenas), STS-26, Buran (Krikalev), Titov and Manarov, Voyager at Neptune (Chuck Berry, Tom Spilker's Captain Cook, Stone's bookend), Challenger's other three, Feynman's microphone.

**Facts rather than human moments** (kept, for the polish pass): Voyager 2 freed for Uranus by Voyager 1's Titan pass; the Uranus moon names; Titov's earlier pad abort (a cross-reference); Tamayo's "first Black person in space" label taking hold only in 1983 (half human); Conestoga's 18 agencies; Arecibo fitted for ICE.

## Audit: the 1990s *(2026-12-17, second session)*

92 moments on 33 web events (Galileo's search for life, Zarya's Cabana moment and SOHO's two were checked when they were added today and skipped). 15 corrected or sharpened in place, no new moments, 15 sources added. Snapshot check: 14 events changed in the decade, nothing else touched.

**Corrected:**
- Helen Sharman: the hatch let in fresh air, and the flowers were a bunch of roses handed to her outside (her 1993 interview in the Independent), not a smell in the air.
- COBE: Smoot's line was conditional, "If you're religious, it's like seeing God" (LBL, from Current Biography); "the face of God" is how it's often retold. He said later he meant it as an image people would understand.
- Hubble repaired: in January 1994 Mikulski held up a before-and-after picture of a star; nothing in the sources has NASA's chief holding her chart, so that part is gone.
- Shoemaker–Levy 9: Galileo had "a front-row seat" on the night side, which Earth couldn't see; it wasn't the only spacecraft watching (JPL also lists Voyager 2 and Ulysses).
- STS-63: NASA's photo shows seven of the Mercury 13 at the pad, but Margaret Weitekamp's NASA history says eight of the eleven then living came. The moment now says both. And Polyakov watched Discovery from Mir's window (NASA's caption); nothing says he photographed it.
- 51 Pegasi b: Queloz thought something was wrong with the spectrograph or his analysis, in his words a moment of panic (his Nobel lecture), not "the instrument was broken".
- Xichang: the moment had joined two sources that disagree. Air & Space says the village beside the launch center vanished (unnamed); Chen Lan in The Space Review names the nearest village, Mayelin, and found it still there, and growing, in 2007 and 2010. Now both, attributed. Also in open questions.
- Mars Pathfinder: the 80 million hits weren't called a record by NASA; now compared with the Deep Blue match as NASA does. The lander was "named" for Sagan (NASA Science).
- John Glenn: Carpenter said it at liftoff as an NBC commentator, not on NASA TV, and Glenn heard it nine and a half hours later (Los Angeles Times; Carpenter's oral history). Pedro Duque was the first Spanish national in space (ESA); Michael López-Alegría, born in Madrid, had flown for NASA in 1995.

**Sharpened** with a voice from outside: Krikalev (Karl Kurz, a shop teacher in Machias, Maine, and his students on the radio with him, Education Week, 1992), Chandra (Betty Skelton Frankman among the women pilots Collins invited: "it's like my dream come true", NASA), Zarya (Zvezda's frame labeled "Mir-2" in the factory, NASM).

**Sources added for moments whose source wasn't listed:** Thagard as the first American to launch on a Russian rocket (NASA), Shannon Lucid's books lost in Spektr (NASA SP-4225 and her oral history), Sojourner Truth's freedom 170 years to the day (NASA/JPL podcast), the Glenn crowd (Los Angeles Times).

**Checked and kept:** Hiten (NASA Science; see below), the Pale Blue Dot (all four: the 1981 idea, the camera's own sunbeams, 34 minutes, Candy Hansen), Hubble's launch (2 microns and the 1.3 mm lens from NASA's timeline, the airlock, Naked Gun, "techno-turkey"), Magellan, Akiyama (the smoking, "a mass of desire", the Soviet reporters, the mushrooms; his space sickness only in secondary accounts), Sharman's other three, Krikalev's other four, COBE's ovation and the months of checking, Hubble's servicing (the giant bird, the nickel-sized mirrors, 1 a.m.), Hammel, Polyakov, Shuttle–Mir, the rest of 51 Pegasi b, Galileo (the truck trips, 13,000 hammerings, 230 g), the Deep Field, the X Prize, ALH84001, the Mir fire, Mir's collision (the shark, the thumb), Unity (all three, Rocket Ranch), SETI@home (twice the best supercomputer, Wired; FAST), Chandra's other three, Shoemaker (all three), Mars Climate Orbiter (226 km and 57 km, the board's report).

**Found along the way** (in the event notes or open questions):
- Hiten: ISAS says Hagoromo was put into lunar orbit; NASA says contact was lost at release and its fate is unknown. The moment follows NASA.
- Pathfinder: NASA's podcast says the airbags bounced at least 16 times; the teaser says about 15.
- Akiyama: the obituaries put TBS's total at $35 million (New York Times) against the $12 million fare in the teaser; both may be right (fare against total cost).

**Facts rather than human moments** (kept): Magellan's data total, Galileo's probe speed, the Chandra naming contest, Shuttle–Mir as the 100th U.S. human launch, the Glenn crowd, Mars Polar Lander lost ten weeks later, Krikalev on an American shuttle.

## Audit: the 2000s *(2026-12-17, second session)*

91 moments on 40 web events (Columbus's Schlegel moment, Kibo's name, Omid, the China ASAT test and Iridium–Cosmos were added earlier today and skipped). 7 corrected or sharpened in place, 2 new moments, 4 sources added. Snapshot check: 8 events changed in the decade.

**Corrected:**
- Mir's reentry: four former residents went to Fiji (Avdeyev, Kondakova, Manarov, Titov), with Mir's designer, Leonid Gorshkov, as the fifth (NASA); the moment now names them.
- Columbia: the moment repeated the `cause` (the three requests for imagery); it now keeps only Rodney Rocha's unsent email.
- Rocket Lab: the NBR piece calls Mark Rocket an early director, not an investor, and doesn't say Christchurch or "legally".
- Muszaphar Shukor: JAKIM's guideline has four steps, not three: the Kaaba, its projection (the point above it), the Earth, then any direction.
- Falcon 1: no source says the stand-in payload flew "because no customer would fly"; SpaceX's summary says only that it built the 364-pound simulator for this flight, bolted to the second stage. The reason is gone.
- Hubble's last servicing: Massimino's tweet was sent from orbit (not "on the way up"), by email to Johnson Space Center, which posted it; the first live tweet was T. J. Creamer's from the station in January 2010 (NASA; Guinness).

**Sharpened:** Ansari's goodbye was a speech in Russian, and she choked up at the end (her blog).

**New moments, voices from outside:** Mir's reentry: Neli Vuatalevu, flying his light plane home to Nadi, "The best fireworks I've ever seen" (AP via NBC), and Gennady Strekalov, who had fought to keep Mir up, leaving the control room teary-eyed (Newsweek).

**Sources added for moments whose source wasn't listed:** the Moscow court throwing out the astrologer's suit against Deep Impact (RIA Novosti, November 2005; the appeal failed in March 2006), and the tweet.

**Checked and kept:** SRTM (Yunjin Kim), Blue Origin (the Van Horn Advocate, NYT 2007; 2003, Engadget), Expedition 1 (Alpha, Goldin's surprise, the Russians' "Beta or Mir 2", the STS-106 sign, the hot water), NEAR (Farquhar's words, the three-point landing, the extension), Pronin's "I am feel proud" (NYT; the visible part matches), Taco Bell, Tito (all three), SpaceX (Cantrell, Esquire), Shuttleworth, Herrington, Columbia's other four (Clark's email, Ramon and Petr Ginz, the diary, Mier and Krenek in the CAIB report), Alcântara (the names, 1:26 p.m. and the 21 fireworks, IAE; the crowded tower, in the report's section 3.4), Yang Liwei (all three), Beagle 2 (Blur, Hirst, Judith's face), Spirit (Sofi Collis), Opportunity (1,000 commands, Squyres's song, the "battery is low" myth), Cassini (700 hits a second like hail, Porco's "mind-boggling", Elachi), SpaceShipOne (the M&M's, the roll, the libertarians' sign, "covert for two years"), Huygens (Boris Smeds, Channel A, crème brûlée), Deep Impact's CD, Return to Flight (all three), Stardust's Dusters, New Horizons (Tombaugh's inscription, Patsy), Rocket Lab's toolmaker, Genesis ($295, the cockroaches, Blair), Ansari's other two, Scaled Composites, Barbara Morgan (both), Kibo (Doi), Phoenix, Shenzhou 7 (the hatch, the false alarm), Falcon 1's worst year, the CRS contract (Shotwell), Kepler (both), Massimino's screw, the water recycler (the labels, yesterday's coffee), water on the Moon (both).

**Facts rather than human moments** (kept): Nicole Mann on Herrington's page (a cross-reference), Deep Impact's names CD (half human), Phoenix's "It must be ice" (largely repeats the teaser), Alcântara's crowded tower (overlaps the `cause`).

## Audit: the 2010s *(2026-12-17, second session)*

59 moments on 31 web events (North Korea's, Bangabandhu-1's and the all-woman spacewalk's, added or checked earlier today, skipped). 5 corrected or sharpened in place, 2 sources added. Snapshot check: 5 events changed in the decade.

**Corrected:**
- Soyuz MS-10: the moment was the `cause` again (the sensor bent by under seven degrees). It's now a human one: at the top of their arc Nick Hague looked out at the curve of the Earth, "a bittersweet, fleeting moment" (CBS News, 2018).
- Electron: the flight was lost because a contractor's ground telemetry equipment was set up wrong (Rocket Lab's own analysis: forward error correction left off); "one box unticked on ground equipment" was Beck's shorthand, and the moment now says so.
- Scott Kelly: John Charles was chief scientist of NASA's Human Research Program, not "NASA's chief scientist"; the stage story is Steve Platts's telling, on NASA's podcast.

**Sharpened:** Hayabusa's last picture of Earth now has the person who took it: Tatsuaki Hashimoto, the only one left who could run a camera switched off for four and a half years, got it with about 40 minutes to spare and missed the applause and the tearful handshakes to do it (his own account on ISAS's site, in Japanese). Starlink's train of lights was filmed by Marco Langbroek (MIT Technology Review).

**Checked and kept:** Kawaguchi alone in his office and the cross-wired engines (JAXA), the cheese (collectSPACE, Spaceflight Now), the last shuttle flight (Ferguson; Hurley's "bonus", SpaceNews; the flag's travels), Pettit's "dragon by the tail" and his joke (CBS), Curiosity (Elachi's whisper, Steltzner, JPL Universe), Voyager 1 (the violin string, Gurnett's team out of their seats, Richardson), Hadfield (the dinner-table plan, CBC 2013), the Day the Earth Smiled (Porco's invitation), Yutu (Xinhua in the rover's voice, CNN; the fans' account, Planetary Society), Mangalyaan (BBC: the women and young scientists, the golf ball), SpaceShipTwo (Siebold, the NTSB via SpacePolicyOnline), Philae (all three), Pluto (Bowman), the lettuce (ABC), New Shepard, the Falcon 9 landing ("close, but no cigar"), Kelly's telomeres and genes, BEAM's 25 bursts, Musk's Kickstarter and underpants, SES going first (Martin Halliwell) and Musk's 15 years, "Still Testing", Cassini's finale (Maize, Bill Heventhal's "lethal injection", Julie Webster), Falcon Heavy (the dashboard, "so ridiculous and impossible"), the IAU, Parker, Chang'e 4's cotton (Xinhua), Beresheet (Netanyahu; the tardigrades).

**Facts rather than human moments** (kept): BEAM's 25 bursts of air, Voyager 2 following in 2018, VSS Unity reaching space in 2018, Hague and Ovchinin flying again on MS-12, the Kelly twins' gene numbers.

## Audit: the 2020s *(2026-12-17, second session)*

70 moments on 43 web events. 8 corrected or sharpened in place, 4 new moments, 12 sources added. Snapshot check: 11 events changed in the decade (moments and sources only; Inspiration4's goal changed by hand afterwards, below).

**Corrected:**
- Chang'e 5's flag: the cited CGTN piece doesn't name a textile university. It's right, though: the flag was made by a CASIC Sanjiang team with Wuhan Textile University, and choosing the fiber alone took more than a year of testing twenty or thirty candidates (Xinhua / People's Daily Overseas, in Chinese; WTU's own page, which says the university's work ran eight years). The moment now says so, with both sources.
- Odysseus (IM-1): the first moment repeated the `cause` (the switch never flipped) and read as if the NASA-laser patch had worked, which the `cause` says it didn't. It's now the human part: they found the dead lasers a day early only because the orbit looked wrong, about five minutes before landing otherwise, and did a month's software work in an hour and a half (CTO Tim Crain, SpaceNews; The Space Review). The CEO's "punch in the stomach" now has its scene: Tim Crain's face going white when Steve Altemus told him (The Space Review, 2024).
- Webb's launch: the Ariane 5 didn't spare it course corrections; the two burns just took less fuel than planned (NASA's Webb blog, 2021).
- Inspiration4's goal (not a moment): it said more than $240 million for St. Jude; St. Jude's own page says more than $250 million against a $200 million goal, and the goal now says so (open question ticked). The third moment now repeats it, so it's on the facts list.

**Sharpened:** Hope's 80 percent: Sarah Al Amiri's science team started out all women, and a diversity push brought it down to 80 (CSIS transcript, 2021). Ingenuity's Wright Flyer swatch, now sourced (JPL, PIA24438) and with the engineers practicing their heat sterilization first on store-bought fabric (Bob Balaram, JPL's *On a Mission* podcast). Shenzhou-22's cracked window: Chen Dong wondered if something was stuck to the glass, Chen Zhongrui thought it looked like a leaf, and they studied it with tablets, phones, a magnifier and a 40x microscope (People's Daily, April 2026, in Chinese). Varda's capsule passed over its Utah landing site twice a day through the eight-month wait, which, co-founder Delian Asparouhov said, ground the team down (Ars Technica, 2024).

**New moments:** Nuri: Han Young-min's wife, seeing the video of his hand-heart, complained he had never made one for her; and the night before, he prayed to "God, Mother, Buddha" while walking around the assembly building, and for once didn't dream of the engine blowing up (Korea JoongAng Daily, 2022). Michaela Benthaus laughed the whole way up; a patient transfer board got her aboard, and Koenigsmann and the crew's trainer Jake Mills lifted her down after landing (Sky News, 2025). Shenzhou-24: Tang Hongbo's mother's "You are amazing, son!" after his second flight, and the village in Hunan he never imagined flying three times from (Xinhua profile, 2026).

**Sources added:** Time on the Abelas cracking the parachute code about two hours after Allen Chen's hint (Steltzner's "something like 6 hours" was for the whole internet, CNN).

**Checked against their sources and kept:** Hayabusa2 (Tsuda's treasure chest), Hope's "bunch of kids" (Nature), Perseverance's code (Ian Clark, AP), Ingenuity (Aung's Wright brothers moment; Wright Brothers Field), Zhurong, Shatner (all three), Nuri's sensor (JoongAng), Webb's first images (Pontoppidan's two hours in his basement; the quiet room, both Scientific American), Starship's first flight (Kate Tice's "icing on the cake", Space.com), Chandrayaan-3 (Sivan's tears and Modi's long hug; Somanath's "India is on the Moon", ThePrint/PTI), Ed Dwight's fan mail (CBS), Starliner (Williams's 62 hours, NASA), the booster catch (Huot's "magic", Tice's "absolutely insane", Space.com), Europa Clipper (Ada Limón's tear, Library of Congress blog), New Glenn (Dave Limp's odds, Blue Origin), Shenzhou-22 (Chen Dong and Zhang Lu; 210 days, Xinhua), Shenzhou-24 (Tang's third visit; Ali's cyanobacteria, Xinhua), Baikonur (the 1970s spare cabins, 150 workers, NASASpaceflight), Benthaus's training (Blue Origin), Artemis II's crater (Wiseman wept, AP; the minute of silence, NPR), Long March 10B (Navigator's lidar, Chen Muye's net that forgives a near miss, Xinhua; Chen Mingbo's "dead center", CGTN), Starship's ship catch ("Baby Come Back", Space.com; the booster exploding before it hit the water, CNBC), Voyager 1 (the carrier signal; the three swapped devices, "not without risk", NASA), BepiColombo (Frank Budnik's call around 1 a.m., ESA), Hera (the dinosaur hall, ESA), Tianwen-2 (the spin that made sampling risky, CGTN).

**Read and kept, not re-fetched this session** (well-documented facts that match what their cited NASA, agency and news pages cover; worth a source check in the polish pass): Demo-2 (Endeavour; Hurley's flag; the first American splashdown since 1975), Tianhe (Liu Yang), Wally Funk (Oliver Daemen), Inspiration4 (all three), DART (LICIACube), Artemis I (Moonikin Campos; the heat shield), OSIRIS-REx's two fasteners, SLIM (both), Starliner's thrusters, Chang'e 6 (both), Polaris Dawn (Gillis's violin), Blue Ghost's 9,000 pictures, Fram2 (both), Artemis II's Rise and eclipse glasses, Roman, Tianwen-2's name.

**Facts rather than human moments** (kept): Chang'e 5's 2-billion-year-old rocks, Webb's fuel, Ingenuity's last flight, Wally Funk's flightmate Oliver Daemen, Inspiration4's three (the $250 million now repeats the goal), Tianhe's Liu Yang, DART's cubesat, Artemis I's heat shield, OSIRIS-REx's fasteners, Starliner's two, Chang'e 6's partners, Blue Ghost's 9,000 pictures, Fram2's crew list, Roman's namesake, Long March 10B's ship, the booster's end on Flight 15, Voyager 1's two, Shenzhou-22's 210 days, Tianwen-2's name. Several of these events (Tianhe, DART, Artemis I, OSIRIS-REx, Blue Ghost, Roman) have no human moment at all yet.

## Human moments for the events that only had facts *(2026-12-17, third session)*

The scope was every web event whose moments were all on the facts lists above, plus the ones the audit hadn't listed but whose only moment was plainly a fact with no person in it (Apollo 13, Luna 16, Telstar, Mir, Chang'e 4, Europe-America 500, Hiten, SLIM, SETI@home, Zhurong, Uhuru). 38 events, 43 new moments, 74 new sources; nothing else changed (snapshot check: only `moments` and `sources` grew, on those 38 events, plus three `notes` lines). Exa did the finding; every moment was written from the page it cites. Quotes stay under 15 words, one per copyrighted source.

**New moments, by decade:**
- Laika: Adilya Kotovskaya asking her forgiveness the night before (AFP, 2017).
- Luna 2: Bernard Lovell off to captain his village cricket team, then the telex from Moscow on the floor at Jodrell Bank, and the signal stopping just after 10 p.m. (Jodrell Bank; Lovell's Web of Stories interview).
- Luna 3: Chertok's "the Moon is round", Boguslavsky tearing up the first picture, and Korolev signing a print for the astronomer who'd said the film would fog (NASA SP-2006-4110; the Memorial Museum of Cosmonautics).
- Telstar: Joe Meek waking with the tune after the first live pictures; the Tornados' record at number one on both sides of the Atlantic (BBC; Vintage Rock).
- Michael Adams: "I am just a tourist" and the "father ship" joke before the drop; the control room's disbelief at "I'm in a spin, Pete" (accident-board transcript via Check-Six; NASA).
- Zond 5: the voice Jodrell Bank heard, Lovell sure cosmonauts would follow, and Popovich's "space hooligan" story (Jodrell Bank; TIME; Moskovsky Komsomolets).
- Apollo 13: Mattingly phoning his mother about measles and hearing on his car radio that he'd been replaced; his correction of the movie, that nobody solved problems in the simulator (his JSC oral history; NASA).
- Luna 16: three grains given to Korolev's widow, the first pieces of another world ever sold (Sotheby's; collectSPACE).
- Uhuru: Marjorie Townsend taking the project no one else at Goddard wanted (AAAS; her own profile).
- Pioneer 10's plaque: newspapers erasing the figures, the "filth" letter, Frank Drake's Rorschach test (TIME; Cosmic Search).
- Viking 1: the blue sky that turned pink, and Gilbert Levin's positive result and Jim Martin's elbow (NASA SP-425; NBC; Levin).
- Tamayo Méndez: Cuba from orbit like a crocodile, four hours' sleep, and his heart at the Havana welcome (Prensa Latina; BBC Mundo; Granma).
- Conestoga I: Toddie Lee Wynne, whose ranch was the launch site, dying hours before; "God bless Toddie Lee Wynne" on the rocket (Texas Monthly; UPI).
- ICE: the 2014 volunteers in an old McDonald's who talked to it through Arecibo (NASA; Planetary Society). This also uses the ISEE-3 lead in open questions.
- Mir: Shannon Lucid and the two Yuris finding over tea that they'd all grown up afraid of atomic war (her Scientific American article, reprinted by NASA). The Lucid event itself is text-only.
- Hiten: Belbruno, let go by JPL, clearing his office when the knock came (New Scientist; The Planetary Report).
- Europe-America 500: Digswell the toy dog, a present for Clinton, and a Russian couple's wedding rings (Seattle Times).
- SETI@home: David Anderson wanting the volunteers to know they'd done real science (Berkeley News, already a source).
- Mars Climate Orbiter: the hours from confidence to "We fear the worst" (CNN; Wired).
- Herrington: "Amazing Grace" on the flute with Don Pettit on a vacuum-hose didgeridoo, and the Mohawk ironworkers on his mind on the girders (ICT).
- Phoenix: @MarsPhoenix's "We have ICE!!!!!" and why the feed was in the first person (IEEE Spectrum; Wired).
- BEAM: the stalled first inflation and Jeff Williams finding it "pristine", and cold (NASA).
- Chang'e 4: Yu Tianyi spotting the "gel-like" glass in a crater (Space.com; Newsweek).
- Tiangong: Wang Yaping promising to pick stars for her daughter (CGTN; China Manned Space).
- Zhurong: Zhang Rongqiao's tears (CGTN; Nature, via CNSA).
- Wally Funk: "burning daylight" on the pad, "Oh my word, look at the world!" (Space.com; NPR).
- Inspiration4: Kyle Hippchen, the real sweepstakes winner, giving the seat to his roommate (AP; the Guardian).
- Webb's launch: Jane Rigby's lucky photos, her family and Frank Kameny (NASA's Webb blog).
- DART: Elena Adams jumping up and down (AP; TIME).
- Artemis I: the red crew at the fueled rocket, both nervous (NASA; Spaceflight Now).
- OSIRIS-REx: Dante Lauretta in tears in the helicopter, wanting to hug the capsule (University of Arizona; Space.com).
- SLIM: Kuninaka's harsh 60 out of 100 (BBC).
- Starliner: "a couple of weeks", the bell and Suni Williams's dance (Space.com; NDTV).
- Chang'e 6: "Sixth Girl" and Hu Hao's door onto darkness (Xinhua, in Chinese).
- Blue Ghost: "Y'all stuck the landing" and champagne down the street (NPR; Ars Technica).
- Fram2: Mikkelsen not recognizing Svalbard upside down; Antarctica pure white (NASASpaceFlight; Space.com).
- Roman: Dominic Benford, his twins and his tears (NASA's *Curious Universe*).
- Voyager 1 at a light-day: the Empire State Building in gold, and Merav Opher wishing she could hug Ed Stone (Boston Globe; Space.com).

**Found along the way** (in the events' `notes` and open questions): Popovich's Zond 5 story conflicts with Jodrell Bank's reading of the voice as a tape, and gets the president and Borman's visit wrong; Adams's pre-drop lines come from a hobby site's transcription of the accident-board report; Belbruno's two accounts of the knock on his door differ. Ken Mattingly's "never got measles" is widely told but not in the sources used, so the moment leaves it out. Kuninaka's score (60 out of 100) is from the BBC's live report of the first night's press conference, before the precision landing was confirmed.

**Still facts-only, and left for the thin-events step:** a few events whose single moment has a person in it but no real scene, so they weren't counted here: Glenn (Kennedy watching on TV), the Mercury Seven (the wives and LIFE), Leonov (the sweat), Neri Vela (Thanksgiving dinner).

## Totals so far

First session: 82 new moments, 3 new public-domain quotes and 81 new sources, on 62 events; 2 moments corrected (Verne, Vanguard TV3); every web event now has a moment.

Second session (the audit, 1980s to 2020s: 397 moments read, nearly all against their sources): 52 moments corrected or sharpened in place, 9 new moments, 38 new sources. No moment, field or source removed (checked against a snapshot taken before the audit).

Third session (the facts-only events): 43 new moments and 74 new sources on 38 events. Nothing removed or reworded (snapshot check).

## Still to do

- ~~**Audit the 1980s through the 2020s.**~~ Done *(2026-12-17, second session)*.
- ~~**Events with no human moment yet.**~~ Done *(2026-12-17, third session)*: all 38 have one.
- **Thin events (next):** the 48 tier 6 events with a single moment (as of the third session) could each take a second, especially a bystander voice: Albert II, Disney's *Man in Space*, Explorer 1, NASA's founding, SCORE, Luna 1, the Mercury Seven, TIROS-1, Nedelin, Gagarin, Shepard, Kennedy's Moon goal, Glenn, the Rice speech, Alouette 1, Mariner 2, Tereshkova, Syncom 3, Leonov, Early Bird, Mariner 4, Luna 9, Star Trek, Apollo 4, Apollo 7, Apollo 8, Landsat 1, the Blue Marble, Apollo 17, Mariner 10, Apollo–Soyuz, the Golden Record, the class of 1978, the first GPS satellite, Remek, Pioneer 11, Rohini, *Cosmos*, COSPAS-SARSAT, Reagan's station, the CRS contract, New Shepard's landing, Musk's Mars plan, Parker, Perseverance, Starship's first flight, Polaris Dawn and New Glenn's landing. Glenn, the Mercury Seven and Leonov first: their one moment is thin.
- **Facts that aren't human moments,** listed under each decade above, for the polish pass.
