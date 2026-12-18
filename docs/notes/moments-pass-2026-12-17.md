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

34 web events, 9 of them with no moment. All 9 now have at least one: 18 new moments on 14 events, one new public-domain quote, 17 new sources. Two moments corrected.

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
