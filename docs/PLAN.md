# Plan

## Status

- [x] **Phase 0: Setup.** Repo structure, 2018 list kept as-is, review notes, vision, schema, plan *(2026-12-12)*
- [x] **Phase 1: Text timeline.** Verified, complete through 2026 *(first full pass done 2026-12-12: 326 events through 12 Dec 2026. Gap-filling pass the same day added 41 more, mostly pre-1980, for 367; see `docs/notes/gap-pass-2026-12-12.md`. Open items: a few earlier tier 2 entries still need a moment, 2 disputed entries in the 1990s, and anything that happens in the rest of December 2026)*
  - [x] Decisions made *(2026-12-12, see below)*
  - [x] Text generator (`scripts/build_text.py`)
  - [x] Era 1: prologue to 1957
  - [x] Era 2: Sputnik to Gagarin (Oct 1957 – Apr 1961)
  - [x] Era 3: race to the Moon (1961–1969)
  - [x] Era 4: 1969–1975 *(done as part of the 1970s batch)*
  - [x] Era 5: 1976–1989 *(1980s added 2026-12-12: 52 events, over-collected; 3 tier 2 entries still need a moment)*
  - [x] Era 6: 1990–1999 *(added 2026-12-12: 40 events, over-collected; Zarya still needs a true human moment; 2 entries marked disputed)*
  - [x] Era 7: 2000–2009 *(added 2026-12-12: 42 events; eras now match decade files)*
  - [x] Era 8: 2010–2019 *(added 2026-12-12: 33 events)*
  - [x] Era 9: 2020–2026 *(added 2026-12-12: 43 events through 12 Dec 2026; everything after mid-2026 researched fresh)*
- [ ] **Phase 2: Media research.** Images and video per event, with licenses
- [ ] **Phase 3: Web experience.** One page per event plus timeline navigation, embeddable in WordPress
- [ ] **Phase 4: Printable PDF.** One event per page
- [ ] **Phase 5: Music video.** Set to *Icarus* by Monkey3 (14:40)

## Decisions *(2026-12-12)*

1. **Prologue:** try it both ways. Pre-1945 events carry `prologue: true`, and the generator builds the timeline with and without them so we can compare.
2. **The hard parts:** cover them honestly. No sugarcoating of the V-2's forced labor, animal deaths, or Cold War roots.
3. **Culture entries:** yes, a few (Star Trek, the Disney space specials, and so on), tagged `culture`.
4. **Announcements that never happened:** cut. They're listed in `docs/notes/cuts.md`.
5. **Size:** about 200 events, flexible. At 14:40, that's about 4.4 seconds per event in the video on average.
6. **Music licensing:** Kalin is handling it.

---

## Phase 1: Text timeline

**Goal:** a verified, sourced list from the beginning through Dec 2026. Each entry has a date, a flag (actor), a title, and one sentence on why it matters.

1. **Decisions first.** Done; see Decisions above.
2. **Convert, research and verify by era**, about 20–30 events per batch. Each 2018 entry is converted into `data/events/*.yaml` as its era is researched, so every entry is written once and fully. Entries from the 2018 list carry `from_2018: L<line>`.
   - 1926–1957 prologue and early rockets
   - 1957–1961 Sputnik to Gagarin
   - 1961–1969 race to the Moon
   - 1969–1975 Apollo era, first stations, planetary landers
   - 1976–1989 Voyager, Shuttle, Mir
   - 1990–2000 Hubble, ISS, Mars returns
   - 2001–2011 continuous habitation, commercial beginnings, Shuttle ends
   - 2012–2019 reusability, comets, Pluto
   - 2020–2026 commercial crew, JWST, the return to the Moon

   For each era: check every date and claim against a source, add the missing events, write `why_it_matters`, and set the tier and threads. Commit after each era.
3. **Editorial polish pass** once all eras are in. Rewrite every `why_it_matters` and title to the voice rules in VISION.md (cleaner, more dramatic, no repeating the title), then make the cuts down toward the target size. *(Kalin, 2026-12-12: over-collect now, cut later.)* Also give every tier 1–2 event at least one `moments` entry, and trim `notes` lines that now duplicate a moment.
4. **Generate the text document** from the data with a small script: a Markdown file in `outputs/`, plus a Claude Doc if Kalin wants an easy version to read and comment on. Kalin reviews era by era.

**Inclusion test.** An event goes in if it is at least one of these:
- a first for humanity
- a change in who gets to go (new nations, women, people of color, civilians)
- a loss (every one, named)
- a discovery or image that changed how we see ourselves
- a direct benefit to life on Earth
- a cultural moment that sent people toward space (only a few)

Routine flights and announcements that never happened stay out.

**Size target:** about 200 events in the end, but **over-collect during research** and cut in the polish pass. All of them go on the web and in the PDF. The video may show all of them at about 4.4 seconds each on average: tier 1 gets longer holds, tier 3 gets quick cuts.

## Phase 2: Media research

Starts **only after the event list is locked**, so no image research is wasted on events that get cut.

- For each event: 4–8 candidate images and any archival video, with at least as many images of people as of hardware. Record URL, credit, and **license** in the data (see SCHEMA). Download only the selected files.
- Sources by license friendliness:
  - NASA Image and Video Library (mostly public domain)
  - Wikimedia Commons (license varies per file)
  - ESA (often CC BY-SA 3.0 IGO)
  - JAXA and ISRO (check terms)
  - Smithsonian Open Access
  - Roscosmos and Soviet-era archives (often restricted, so harder)
  - SpaceX and other companies (check per image)
- Flag the events where good people photos are scarce, so Kalin can decide how to handle them.

## Phase 3: Web experience

- **One page per event:** several images, one or two paragraphs on why it mattered, the flag, people, sources. Each page gets its own shareable URL.
- **Navigation:** a timeline you can scrub through by decade, plus browsing by thread ("Who gets to go," "The fallen," and so on).
- **Build:** a static site generated from the YAML. The framework is open; Kalin's Angular background is a real option, and Astro or plain HTML/JS are lighter.
- **WordPress options, to decide later:**
  - (a) Host the static build in a folder on the site (`/spaceflight/`). Best for search engines and deep links.
  - (b) Embed it in a page with an iframe. Easiest, but weaker for search engines.
  - (c) A small shortcode plugin.
- Before building, we can mock up the page and timeline design visually so Kalin can react to it.

## Phase 4: Printable PDF

- The same HTML with print styles, rendered by headless Chromium. One event per page.
- An automated check fails the build if any entry spills onto a second page. When that happens, the text gets trimmed rather than the font shrunk.
- Cover, era dividers, an index by thread, and image credits at the back.

## Phase 5: Music video

- Map the structure of *Icarus* (quiet builds, peaks, release) onto the eras and threads. For example, the fallen during a quiet passage and the Moon landing at a peak.
- The song runs 14:40. Generate a storyboard (timestamps → events → shots) from the data, then assemble it from stills (slow pans and zooms) and archival clips.
- **Licensing:** Kalin is handling the music. Archival footage still needs license checks, though NASA footage is mostly public domain.

---

## Working efficiently

**Kalin's time**
- Make the editorial calls once, up front (questions below).
- Review in era-sized chunks: skim the generated doc and send cuts, additions, and tone notes in one message per era.
- No need to fact-check. Every entry carries a source link, so spot-checking is fast.

**Claude's tokens**
- **The repo is the memory.** `CLAUDE.md`, this plan's status, and the per-decade data files let any new session pick up where the last one stopped without re-deriving anything.
- **Small batches, frequent commits.** One era per session or turn, so nothing is lost and context stays small.
- **Text before media.** Media is the expensive part (searching, viewing, license checks), so it waits until the list is final.
- **One data source.** The web, PDF and video are generated, not rewritten.
- **Research tools.** Exa for discovery searches, web search and fetch to verify against primary sources.

**Going faster (optional).** Eras could be researched in parallel by separate research agents, or as unattended scheduled runs overnight. Both are quicker in wall-clock time but use more tokens. **Recommendation:** run the first two or three eras together in conversation, because Kalin's feedback on those should shape the rest, then parallelize the remaining eras once the voice is settled.

---

## Open questions for Kalin

Questions 1–5 were answered on 2026-12-12 (see Decisions). Still open:

- **Text document format:** Markdown in the repo is the source either way. Do you also want a Claude Doc to read and comment on?
- *(Later)* Where on your WordPress site will this live?
