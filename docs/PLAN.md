# Plan

## Status

- [x] **Phase 0: Setup.** Repo structure, 2018 list kept as-is, review notes, vision, schema, plan *(2026-12-12)*
- [ ] **Phase 1: Text timeline.** Verified, complete through 2026
- [ ] **Phase 2: Media research.** Images and video per event, with licenses
- [ ] **Phase 3: Web experience.** One page per event plus timeline navigation, embeddable in WordPress
- [ ] **Phase 4: Printable PDF.** One event per page
- [ ] **Phase 5: Music video.** Set to *Icarus* by Monkey3 (~12 min)

---

## Phase 1: Text timeline

**Goal:** a verified, sourced list from the beginning through Dec 2026. Each entry has a date, a flag (actor), a title, and one sentence on why it matters.

1. **Decisions first.** Kalin answers the open questions below. This is about 10 minutes of his time and saves rework.
2. **Convert the 2018 list** into `data/events/*.yaml` (see SCHEMA). Apply the clear corrections from `notes/2018-list-review.md` and mark everything `verified: false`.
3. **Research and verify by era**, about 20–30 events per batch:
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
4. **Generate the text document** from the data with a small script: a Markdown file in `outputs/`, plus a Claude Doc if Kalin wants an easy version to read and comment on. Kalin reviews era by era.

**Inclusion test.** An event goes in if it is at least one of these:
- a first for humanity
- a change in who gets to go (new nations, women, people of color, civilians)
- a loss (every one, named)
- a discovery or image that changed how we see ourselves
- a direct benefit to life on Earth
- a cultural moment that sent people toward space (only a few)

Routine flights and announcements that never happened stay out.

**Size target:** about 200–250 events. All of them go on the web. Tiers 1–2 go in the PDF. Tier 1 (about 80–120) goes in the video.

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
- Generate a storyboard (timestamps → events → shots) from the tier-1 data, then assemble it from stills (slow pans and zooms) and archival clips.
- **⚠ Licensing:** the song is copyrighted. Posting the video publicly (YouTube or the website) needs permission from the band or label; otherwise YouTube's Content ID may block or claim it. **Recommend contacting Monkey3 early**, since a "yes" may take months. Archival footage also needs license checks, though NASA footage is mostly public domain.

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

1. **Start point:** begin at 1945 as in 2018, or add a short prologue (Tsiolkovsky 1903, Goddard 1926, the first V-2 to reach space in 1944)?
2. **The hard parts:** how directly to cover the costs (V-2 forced labor, animal deaths, Cold War weapons roots)? *Recommendation:* honestly and briefly, in the "why it matters" voice.
3. **Culture entries:** keep a few (Star Trek and its thread) or keep the list strictly to spaceflight?
4. **Announcements that never happened** (Mars One, Bigelow lunar habitat, Gateway Foundation): cut them? *Recommendation:* cut.
5. **Size:** does about 200–250 events feel right?
6. **Text document format:** Markdown in the repo is the source either way. Do you also want a Claude Doc to read and comment on?
7. *(Later)* Where on your WordPress site will this live?
