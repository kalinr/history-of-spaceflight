# Plan

## Status

- [x] **Phase 0: Setup.** Repo structure, 2018 list kept as-is, review notes, vision, schema, plan *(2026-12-12)*
- [x] **Phase 1: Text timeline.** Verified, complete through 2026 *(first full pass done 2026-12-12: 326 events through 12 Dec 2026. Gap-filling pass the same day added 41 more, mostly pre-1980, for 367; see `docs/notes/gap-pass-2026-12-12.md`. Open items: a few earlier tier 4 entries still need a moment, 2 disputed entries in the 1990s, and anything that happens in the rest of December 2026)*
  - [x] Decisions made *(2026-12-12, see below)*
  - [x] Text generator (`scripts/build_text.py`)
  - [x] Era 1: prologue to 1957
  - [x] Era 2: Sputnik to Gagarin (Oct 1957 – Apr 1961)
  - [x] Era 3: race to the Moon (1961–1969)
  - [x] Era 4: 1969–1975 *(done as part of the 1970s batch)*
  - [x] Era 5: 1976–1989 *(1980s added 2026-12-12: 52 events, over-collected; 3 tier 4 entries still need a moment)*
  - [x] Era 6: 1990–1999 *(added 2026-12-12: 40 events, over-collected; Zarya still needs a true human moment; 2 entries marked disputed)*
  - [x] Era 7: 2000–2009 *(added 2026-12-12: 42 events; eras now match decade files)*
  - [x] Era 8: 2010–2019 *(added 2026-12-12: 33 events)*
  - [x] Era 9: 2020–2026 *(added 2026-12-12: 43 events through 12 Dec 2026; everything after mid-2026 researched fresh)*
  - [x] Output selection: tiers 0–6 that nest by output, rare per-output exceptions, `data/outputs.yaml`, `scripts/selection.py` *(2026-12-12; simplified to 0–6 tiers 2026-12-13)*
  - [x] Editorial review, first pass: Kalin set tiers in the review sheet, applied 2026-12-13 (154 at 6, 174 at 4, 31 at 2, 8 at 0). He'll keep adjusting; re-apply the sheet after each round.
- [ ] **Phase 2: Media research.** Images and video per event, with licenses
  - [x] Tools: `media_lookup.py` (NASA + Commons lookups with real sizes and licenses), `media_add.py` (spec → media entries), `media_review.py` (review page export, apply picks); media checks in `build_text.py` *(2026-12-13)*
  - [x] Test batch candidates: 8 events, 44 found + 33 wanted *(2026-12-13; findings in `docs/notes/media-test-batch-2026-12-13.md`)*
  - [x] Kalin picked on the review page (https://claude.ai/artifact/WXenGXnG3MKqVw14MzcVYD, private to Kalin; slug ef209e06-8571-45f3-91c7-c2cb526c744a); 21 picks applied, 8 heroes *(2026-12-14)*
  - [ ] Kalin finds the 5 picked wanted shots (Mercury 13 at STS-63, the hearing record page, McAuliffe in training, Yang in orbit, Musk)
  - [x] **Workflow changed to browse-first** *(Kalin, 2026-12-14)*: instead of Claude proposing candidates, Claude builds an **image map** (links into the collections for each event, checked where possible, with licenses) and Kalin browses and pastes back links he likes. Claude records credit, license and size, flags anything that needs permission, and still finds hardware and place shots itself. Collections and per-event queries live in `data/media-sources.yaml`; `scripts/image_map.py` builds the page data.
  - [x] Image map for the 1950s and 60s: 43 tier 6 events, 129 links (https://claude.ai/artifact/JyotLsT7aPbhxkGbLmh1pF, private to Kalin; slug 9199e702-774c-471b-a2a4-c4e57c249d94; links save in its `finds` collection) *(2026-12-14)*
  - [x] Record Kalin's pasted links from the map as media items *(2026-12-14: 21 events, 66 picks; `media_add.py --append`. Links to repost sites are kept with `license: unknown` and a note on how to trace the original)*
  - [x] Image map for the 1970s and 80s: 39 tier 6 events, 174 links, as a second tab on the same page, which still holds the 1950s and 60s. New collections: Flickr filtered to free licenses (hit counts checked, empty searches dropped), ESA's image library, NASA's Scientific Visualization Studio *(2026-12-16)*
  - [ ] Record Kalin's pasted links from the 1970s and 80s tab
  - [ ] Image maps for the 1990s onward
  - [x] **Starter picks** *(Kalin, 2026-12-16)*: Claude fills events with 3–5 starter images from contact sheets, so every page has pictures early; Kalin then adds more, and the people photos, through the image map. See "Starter picks" below.
  - [x] Starter picks, 1970s pilot: 99 starter images on 33 of the 38 web events that had none (69 of them book-size, 3,000 px or more), and 53 wanted shots listed with search links in `docs/notes/people-to-find-1970s.md`. Five events have wanted shots only: Ohsumi, the astronaut class of 1978 (all people), Soyuz 18a, ESA's founding and the first GPS satellite. 22 Commons picks aren't local copies yet (see Findings), and 9 picks carry a `note` saying they were chosen from their title, unseen *(2026-12-16)*
  - [x] Starter picks, 1960s (NASA-covered events): 48 starter images on 17 of the 41 web events that had none (40 of them book-size), Mercury through Apollo 10, plus the astronauts who died in training (the jets, the Space Mirror Memorial, Apollo 12's fourth star for C. C. Williams). People shots and the rest are in `docs/notes/people-to-find-1960s.md` *(2026-12-16)*
  - [ ] Starter picks, 1960s, the 24 events that need Commons (Soviet, French, British, Australian and Argentine events, the X-15 flights, OSO-1, Pioneer 5, ATS-3, Félicette, the Outer Space Treaty). Each has a `wanted: ...` item (ref `wanted:starter`) with the Commons category or search to look in. Commons answered every request with a 60-second "429" for half an hour, so the pass was stopped; rerun `starter_sheets.py --decade 1960s --no-search` when Commons is responsive (it skips events that already have pictures)
  - [x] Starter picks, 1980s (NASA-covered events): 55 starter images on 20 of the 38 web events that had none (34 of them book-size), from STS-1 to Voyager at Neptune, plus Plesetsk from Commons. People shots and the rest are in `docs/notes/people-to-find-1980s.md` *(2026-12-16)*
  - [ ] Starter picks, 1980s, the 16 events that need Commons (Arianespace, Rohini, Venera 13, Savitskaya twice, Conestoga, Petrov, Soyuz T-10-1, Salyut 7, Phobos 1, Ofeq 1, Buran, Titov and Manarov, Pioneer 10 beyond Neptune, Cosmos, COSPAS-SARSAT). Each has a `wanted:starter` item. Commons throttled again (60-second waits, then the robot-policy refusal), so rerun `starter_sheets.py --decade 1980s --no-search` in a later session
  - [x] Starter picks, 1990s (NASA-covered events): 82 starter images on 24 of the 32 web events, from the Pale Blue Dot to Mars Climate Orbiter (46 of them book-size, 3,000 px or more), each event with a people shot or two left as `wanted` items; list in `docs/notes/people-to-find-1990s.md`. The decade had no searches in `data/media-sources.yaml` yet, so this pass added an entry for every 1990s web event (NASA searches checked; Commons categories are first guesses, not checked). Thin spots: COBE (NASA's library has only a 2013 COBE/WMAP/Planck graphic; the DMR map is a `wanted` item pointing at LAMBDA), the Hubble Deep Field (the one picture), 51 Pegasi b (a generic hot-Jupiter illustration, flagged in its `note` for a swap to ESO's on Commons). Ten picks whose NASA metadata names ESA, Lockheed or Boeing were checked by hand: builders only, or Hubble/ESA co-credits, each explained in `license_note` *(2026-12-16)*
  - [ ] Starter picks, 1990s, the 8 events that need Commons (Hiten, Akiyama, Krikalev, Europe-America 500, the Xichang crash, the X Prize, SETI@home, Shenzhou 1). Each has a `wanted:starter` item; rerun `starter_sheets.py --decade 1990s --no-search` when Commons is responsive
  - [x] Starter picks, 2000s (NASA-covered events): 79 starter images on 21 of the 40 web events that had none (41 of them book-size), from SRTM to water on the Moon, each with its people shots left as `wanted` items; list in `docs/notes/people-to-find-2000s.md`. Search entries added to `data/media-sources.yaml` for every 2000s web event (Commons categories unchecked). Some picks are small because NASA's library only has the electronic-still-camera or mission-release size (700 px shuttle frames around 2000, NEAR's last picture, Huygens's surface view); each tiny one kept has a `note` saying why. Pictures already used by later events were left to them (Pluto in 2015, the first Dragon cargo flights in 2012). Thirteen NASA-metadata flags (Boeing, Lockheed, ESA, JAXA) were checked by hand and explained in `license_note`. Opportunity's selfie (PIA22222) has no size yet, because NASA's original is a TIFF *(2026-12-16)*
  - [ ] Starter picks, 2000s, the 19 events with no NASA pictures (company foundings and laws, Tito, Alcântara, Beagle 2, SpaceShipOne, Genesis I, COTS, the Chinese ASAT test, the Scaled Composites explosion, Chang'e 1, Kaguya, Shenzhou 7, Falcon 1, the cargo contract, Omid, the Iridium–Cosmos collision). Each has a `wanted:starter` item; rerun `starter_sheets.py --decade 2000s --no-search` when Commons is responsive
  - [x] Starter picks, 2010s (NASA-covered events): 62 starter images on 18 of the 30 web events that had none (45 of them book-size, 3,000 px or more), from the last shuttle landing to Chang'e 4, each with its people shots left as `wanted` items; list in `docs/notes/people-to-find-2010s.md`. Search entries added to `data/media-sources.yaml` for every 2010s web event (NASA searches checked; Commons categories unchecked). Findings: the sheet's people filter drops every Curiosity selfie ("portrait") and every "Earth observations taken by the Expedition N crew" frame ("crew"), so those came from extra searches; NASA's library hosts ESA's Rosetta pictures, and the Philae picks are OSIRIS frames, which ESA released under CC BY-SA 4.0 in 2018 (Philae's own CIVA and ROLIS pictures are left as `wanted`, license unclear); sixteen NASA-metadata flags (SpaceX, Roscosmos) were NASA photographers' pictures that name those only as builder or agency, explained in `license_note`; Chang'e 3 and 4 each have one small LRO picture as a starter. Five NASA HQ originals are TIFFs, measured after download. The first Dragon flight (2010) had only a 2011 mock-up in NASA's library, so it waits for Commons *(2026-12-16)*
  - [ ] Starter picks, 2010s, the 12 events that need Commons (the first Dragon flight, North Korea's satellite, Mangalyaan, the SpaceShipTwo crash, New Shepard, Amos-6, Musk's Mars plan, the Falcon 9 reflight, Electron, Starlink, Bangabandhu-1, Beresheet, plus surface pictures for Chang'e 3 and 4). Each has a `wanted:starter` item; rerun `starter_sheets.py --decade 2010s --no-search` when Commons is responsive (the two Chang'e events need `--ids`, since they now have a picture)
  - [x] Starter picks, 2020s: 88 starter images shown on 31 of the 42 web events (62 book-size), 68 from NASA's library and 20 from Commons, each event's people shots left as `wanted` items; list in `docs/notes/people-to-find-2020s.md`. Search entries added to `data/media-sources.yaml` for every 2020s web event (NASA searches checked; Commons categories checked except Perseverance and Ingenuity). Findings: NASA's library now runs to Artemis II, the Roman launch and the Voyager 1 light-day night in New York; some NASA-hosted launch photos are the companies' own (credited NASA/SpaceX, NASA/Blue Origin, NASA/Intuitive Machines), so the five used (New Glenn's landing, Blue Ghost in its fairing, the Nova-C lander) carry `license: unknown` and show with the tag, and NASA's own photographers were used wherever they covered the same moment; Webb's first images are credited NASA, ESA, CSA, STScI and recorded as public domain (STScI asserts no copyright); Commons answered only intermittently (thumbnails 429, then "robot policy" refusals), so its candidates were picked from text listings and checked by eye after download, and the 22 it wouldn't let us download are kept as `selected: false` candidates with a note *(2026-12-16)*
  - [ ] Starter picks, 2020s, what's left: look at the 22 unselected Commons candidates (`fetch_media.py --ids` for the events, then view `media/web/<event>/`) and select the good ones; 11 events still have no picture (Chang'e 5, Wally Funk, Shatner, Nuri, Varda, Polaris Dawn, Fram2, Shenzhou-22, Michaela Benthaus, the November 2026 Starship ship catch, Tianwen-2), each with a `wanted` item. Free pictures are scarce for the Chinese, Blue Origin and private-crew flights; most Commons files there are museum models
  - [ ] Download the Commons picks that are still linked, not local (22 from the 1970s, 2 from the 1980s): `fetch_media.py` in a session where Commons isn't refusing the workspace

### Syncing from the image map

Kalin keeps adding links in the image map (its `finds` collection). To bring them in:

1. `git pull`. Read the map's database with the artifact tools (`db_list`, slug `9199e702-774c-471b-a2a4-c4e57c249d94`, collection `finds`) and keep only the events whose `updatedAt` is after the last sync below. Save them as JSON: `{"<event id>": "<links>"}`.
2. `python3 scripts/finds_to_spec.py finds.json > spec.yaml`. It looks everything up, skips search pages and links already recorded, and drafts captions from the sources' titles. Rewrite the captions in our own words, check subjects and what each picture really shows, and where a link fills an existing `wanted:` item, fill that item instead of adding a new one.
3. `python3 scripts/media_add.py spec.yaml --append`, then `build_text.py`, `fetch_media.py` and `build_web.py`. Commit the data and `outputs/web/`, push, and update the last sync time here.

**Last sync:** finds updated up to 2026-12-16 05:35 UTC: every link in the 1950s–60s map is recorded (47 events with picked media). Checked again at 07:00 UTC, before the 1970s and 80s tab went up: nothing new. A copy of everything Kalin pasted is in `data/image-map-finds.json`.
**Flickr is reachable now** *(2026-12-16, later)*: www.flickr.com and live.staticflickr.com both answer, so the ten Project Apollo Archive photos have their file URLs and sizes (from Flickr's oEmbed) and are on the Apollo 11 and 12 pages. Signed-out visitors only get Flickr's 1024 px copy, which is enough for the web; the book will need the full scans (Flickr sign-in) or NASA's own copies. Apollo 11's lead picture is now marked `hero` (Aldrin on the Moon, as before), since the Flickr training photo listed earlier would otherwise have taken its place. Still off the pages: the two Library of Congress photos of Jerrie Cobb (outside the Library, LOC only offers 150 px previews of them). www.loc.gov's JSON answers with a bot check, so the map can't count LOC hits.

### The image map: where it lives, and the next era

- **The page** is a claude.ai artifact in Kalin's account: https://claude.ai/artifact/JyotLsT7aPbhxkGbLmh1pF (slug `9199e702-774c-471b-a2a4-c4e57c249d94`). It and the links saved in it stay there whatever happens to a chat; any chat can open it, read its `finds` collection and republish it with the artifact tools.
- **Everything needed to rebuild it is in the repo:** the collections and each event's searches in `data/media-sources.yaml`, the page in `web/image-map/template.html`, the builder `scripts/image_map.py`, the last built page in `outputs/image-map/index.html`, and the pasted links in `data/image-map-finds.json`.
- **Eras are tabs** *(2026-12-16)*: each `--era` becomes a tab and the newest opens first, so adding an era keeps the earlier ones (and their saved links) on the page. Each event can also carry a `look_for` line (the shots that matter, and which sources need permission), and any query can be a list.
- **To start the next era** (Kalin, in a new chat): *"Pull kalinr/history-of-spaceflight and read CLAUDE.md and PLAN. Build the image map for the 1990s and 2000s (PLAN, Phase 2, 'The image map')."* Claude then:
  1. Adds an `events:` entry to `data/media-sources.yaml` for each tier 6 event in those years, with the searches that fit (and any new collections, such as JAXA's, under `sources:`). Check Commons category names in one batch first (`commons_categories()` in `image_map.py`); missing ones fall back to a search.
  2. Runs `python3 scripts/image_map.py build/image-map/data.json --era "1950s and 60s" 1950 1969 --era "1970s and 80s" 1970 1989 --era "1990s and 2000s" 1990 2009 --html outputs/image-map/index.html --title "Image map"`, which checks the NASA searches, Commons categories and Flickr searches. NASA's year filter goes by when a file was made (often a later scan), so use `nasa_years` only to narrow a search that's far too broad (STS-1 matches every STS-1xx).
  3. Republishes the same artifact with `publish_files` (`as: index.html`, `mode: patch`, `base_version` from `get_artifact`). Its database and `db` capability carry over, so links already saved stay saved. If the artifact is ever gone, publish the page as a new artifact and declare `{"db": {"rules": [{"path": "", "read": "admin", "write": "owner"}]}}` with `declare_capabilities`, then record the new link here.
  4. Commits the YAML and `outputs/image-map/`, and tells Kalin the map is ready. Links he pastes come in through "Syncing from the image map" above. Before republishing, check that the live page still matches the last committed one (`list_files` gives its sha256).
- **Pages to read** (mission journals, transcripts, reports) pasted into the map become `type: document` items, which the web pages list under "Read more" as links. Linking needs no license, so they're never left out (*Kalin, 2026-12-16*).

### Starter picks *(2026-12-16)*

Kalin found that the candidates Claude chose in the test batch overlapped with what he picked by hand, so Claude picks starter images itself, and Kalin adds to them and swaps them out later.

- **Run:** `python3 scripts/starter_sheets.py --decade 1970s` builds, for each web event (tier 3+) with no picture yet, a numbered contact sheet in gitignored `build/starter/` from the event's searches in `data/media-sources.yaml` (an event with no entry there is skipped, so add one first). `--nasa-only` skips Commons, `--no-search` uses Commons categories but not Commons search, `--ids` redoes chosen events, and `--show <event> N3 C2` prints the details of chosen tiles.
- **Pick** 3–5 per event by looking at the sheet: a hero (book-size when there's a choice) and a few more that tell the story (the craft, the place, what it saw, a crowd or a team). No identifiable people: the script drops titles that name a person or a portrait, and Claude doesn't pick the ones it misses. Each people shot becomes a `wanted` item whose `where` ends with a search link.
- **Write** a spec with `ref`, `subject`, `caption` (our own words, with the date), `hero`, `selected: true` and `picked_by: claude`, then `python3 scripts/media_add.py spec.yaml --append`, `build_text.py`, `fetch_media.py --ids ...` and `build_web.py`. Look at the downloaded web copies once (a contact sheet of `media/web/<event>/*-800.jpg`) before committing, especially Commons picks made from their titles when a thumbnail didn't load.
- **People list:** `python3 scripts/wanted_list.py --decade 1970s > docs/notes/people-to-find-1970s.md` lists the wanted shots with search links, for Kalin.
- **Cost:** a sheet of about 18 thumbnails costs Claude about as many tokens as a few paragraphs, less than the text descriptions of the same files. NASA is quick (the 1970s' NASA-covered events took about a minute for all their sheets). **Commons throttles the workspace**: HTTP 429 on its API and thumbnails (waits of 40–60 s) and "too busy" from its search, so a Commons-dependent event takes several minutes. The script keeps Commons to a few requests per event (category listings, which still work when search is busy, then one request for licenses); run it in the background and pick NASA-covered events first.
- **Findings (1970s):** NASA-covered events went fast: their 26 sheets took about 70 seconds, and the picking about a minute or two per event. The Soviet, Chinese, Japanese, Indian, British and European events depend on Commons and took 3–5 minutes each to build. After a few hundred requests Commons began refusing the workspace's downloads with "does not comply with our robot policy", so 22 picks are linked from Commons (as 1280 px thumbnails) until `fetch_media.py` runs again in a later session or on Kalin's machine. Don't retry Commons in the same session once it says that. Other lessons: broad NASA searches return modern events (Days of Remembrance, a 2013 Landsat launch), so search by the mission's own name at the time (ERTS-1 for Landsat 1). The title filter misses people in group and anniversary photos, so Claude skips those by eye. For Soviet, Chinese and Indian craft, Commons mostly has museum copies and models; period photos are rare.

- [ ] **Phase 3: Web experience.** One page per event plus timeline navigation, served as plain static pages at www.kalinflash.com/spaceflight/
  - [x] Hosting decided: a static folder uploaded by FTP, next to WordPress *(Kalin, 2026-12-14; see "Test run" below)*
  - [x] Test run built: `fetch_media.py` + `build_web.py`, 26 events, private preview (https://claude.ai/artifact/Tm9o9aFkXj8bsyFqr4rJky, private to Kalin; slug d8b7c065-c495-47ec-bef1-522ad781a0d2) *(2026-12-14)*
  - [ ] Kalin uploads the test build to /spaceflight/ and reacts to the design
  - [x] Full build: every web event gets a page, pictures or not (328 events, 341 pages; 41 with pictures so far) *(Kalin, 2026-12-15)*. Prologue events (1865 to 1944) share one "Prologue" section instead of stretching the year strip back to 1865.
  - [x] **"What they wanted" and "What went wrong"** *(Kalin, 2026-12-16)*: optional `goal` and `cause` fields, 1-4 sentences each (SCHEMA; writing rules in VISION). Test pass on 12 mixed events, 6 with a cause: Sputnik 1, Laika, Corona, Apollo 11, Soyuz 11, the Voyager record, Challenger, Hubble, Mars Climate Orbiter, Falcon 1, Mangalyaan and SpaceShipTwo. Written with `scripts/set_text.py`. Shown on the web pages after the lead sentence, and as labeled lines in the text timeline. Waiting on Kalin's reaction before the full pass.
  - [x] **Full pass: `goal`, `cause` and quotes for every web event** *(Kalin, 2026-12-16: go ahead; add quotes too; finished 2026-12-16)*. One decade at a time, committed after each. `quote` became a `quotes` list (SCHEMA; "Voices" in VISION): the featured quote is the page's pull quote, the rest show under "Voices". Summaries are left out of this pass (Claude's suggestion, to revisit once Kalin has seen pages with the new sections).
    - Done: test pass (12 events); prologue through the 2020s. Of the 328 web events, 176 now have a `goal`, 42 a `cause`, and 78 have quotes (103 in all). Left without a `goal` on purpose (nothing to add beyond `why_it_matters`, or not a mission): culture and idea entries, training deaths, Korolev's arrest and death, Voskhod 1, fruit flies, the first mouse; in the 1970s, the Blue Marble, Io's volcanoes, and Pioneer 10's asteroid-belt crossing (its goal is on the launch entry); in the 1980s, Cosmos, Sally Ride, Guion Bluford, Landsat 5, Savitskaya's spacewalk, Pioneer 10 passing Neptune, the 1984 launch law, the ozone treaty, the year on Mir and Voyager at Neptune (each `why_it_matters` already says why); in the 1990s, most culture, first-person and milestone entries for the same reason (the Pale Blue Dot, Akiyama, Krikalev, Jemison, Collins, Polyakov, 51 Pegasi b, the Deep Field, the X Prize, Glenn, Zarya, Unity, SETI@home, Chandra, Shoemaker's ashes); in the 2000s, company foundings, laws and contracts, station modules, and first-person milestones whose `why_it_matters` already gives the motive, plus missions covered by a related entry (Opportunity by Spirit, Cassini at Saturn and Huygens by the Cassini launch); in the 2010s, the same kinds of entries, plus most SpaceX, Blue Origin and Rocket Lab milestones, where `why_it_matters` already carries the motive; in the 2020s, likewise, plus recent events whose reasons are still mostly in press releases. Still to fill, for want of a good source in this pass: Arianespace, Venera 13, Ofeq 1; SRTM, Deep Impact, Kepler, the China ASAT test; Chang'e 3 and 4. *(Bondarenko's and Philae's causes were filled in the teaser test batch; the 1960s gaps, Venera 3 and 4, Apollo 5 and 10, Kosmos 110, Juan and a cause for Gagarin's death, in the 1960s teaser batch, both 2026-12-16.)*
    - **Next, if wanted:** a gap-filling pass for the "Still to fill" list above, and a dedicated hunt for voices. This pass mostly found quotes in official histories and transcripts; newspapers of the day, oral histories (NASA JSC Oral History Project, Smithsonian) and witness accounts should turn up more of the bystander voices Kalin asked for. Prompt: *"Pull kalinr/history-of-spaceflight, read CLAUDE.md and PLAN, and do the voices hunt (PLAN, Phase 3), one decade at a time."*
    - Found along the way: many loss entries' `why_it_matters` already names the trigger, so `cause` goes deeper. GIRD-09 burned liquid oxygen with jellied gasoline (a hybrid); its title calls it liquid-fueled, which some historians give to GIRD-X instead. Check before the book.
  - [ ] **Teaser and goal pass** *(Kalin, 2026-12-16; test batch approved, rules confirmed; prologue through the 1970s done)*. Two changes, done together, one decade at a time:
    - `why_it_matters` becomes the **teaser**: the single most interesting thing about the event, whatever will catch a reader. It can be the motive, a failure, a quote, the ingenuity that saved them, or a side note. It's the line under the title on the timeline and the lead on each page. Many won't change. Keep it to one or two sentences.
    - `goal` becomes **nearly required** for every web event; only some accidents may go without. Culture, ideas, policy and companies have one too: Roddenberry's vision for Star Trek, a company's stated mission, what a law was meant to do, what scientists were looking for when they found something else. A goal may repeat a little of the teaser, but must stand on its own, since the teaser can change.
    - Claude's suggestions, to settle with Kalin first: (1) start with a test batch of about 15 events from different eras, showing old and new teasers side by side, because the teaser is the most visible text and a matter of taste; (2) rename the field to `teaser` (a mechanical change across the data, SCHEMA, VISION and the scripts: build_text, build_web, set_text, review_sheet, media_review), so future chats don't keep writing significance into it; (3) once the teaser can be any hook, decide where an event's meaning lives (VISION's core idea), probably the `summary` paragraph; (4) web events (tier 3+) first, then the text-only tier 2 events if wanted.
    - [x] **Rename** *(Kalin: go ahead, 2026-12-16)*: `why_it_matters` is now `teaser` everywhere (data, SCHEMA, VISION, scripts, templates, CSS). Checked against a snapshot: all 367 events identical apart from the key.
    - [x] **Where the meaning goes** *(Claude's call, for Kalin to confirm)*: a new optional `meaning` field, shown as "Why it mattered" after "What they wanted" and "What went wrong", and as a labeled line in the text timeline. When a teaser is replaced, its old text moves there word for word, so nothing is lost; goals also carry the human aspiration where the people behind it stated one (VISION, "Teasers" and "What they wanted"). Alternative if Kalin prefers fewer sections: fold `meaning` into the `summary` paragraph later, mechanically.
    - [x] **Test batch** *(2026-12-16)*: 15 web events, 1865–2021: Verne, the Mercury Seven, Belka and Strelka, Bondarenko, Star Trek, Apollo 8, the Blue Marble, Sally Ride, the 1984 launch law, the Pale Blue Dot, the Hubble Deep Field, SpaceX's founding, Yang Liwei, Philae and Ingenuity. 7 new teasers, 8 kept; 10 new goals; new causes for Bondarenko and Philae; 7 `meaning` lines. Side by side, with where each old sentence went: `docs/notes/teaser-test-batch-2026-12-16.md`.
    - Rules in VISION, confirmed by Kalin *(2026-12-16: "that all sounds good to me")*: `meaning` for a replaced teaser's old text; losses keep the names of the dead in the teaser; accidents whose only "goal" would be routine training go without one (Bondarenko); a photograph's goal is its mission's, plus how the picture came about (Blue Marble). Added while doing the prologue batch: a moment promoted to the teaser moves there rather than being copied.
    - [x] **Prologue through the 1950s** *(2026-12-16)*: 32 web events, 6 new teasers (Cape Canaveral's tarpaper blockhouse, the mouse at ease upside down, von Braun's "following our script" call, Explorer 1's spare satellite, Khrushchev's replica for Eisenhower, Luna 3's spy-balloon film) and 4 new goals (Woman in the Moon, Korolev's arrest, the fruit flies, the mouse). Every web event in these decades now has a goal. Old and new side by side: `docs/notes/teaser-pass-2026-12-16.md`.
    - [x] **The 1960s** *(2026-12-16)*: 72 web events, 8 new teasers (Ham's "No. 65", Titov oversleeping, Ranger 7's lucky peanuts, Astérix's silent antennas, Schirra not ejecting on Gemini 6A's pad, Luna 10's taped Internationale, Surveyor 1's long odds on live TV, Apollo 5 riding Apollo 1's rocket) and 9 new goals (Voskhod 1, Korolev's death, Kosmos 110, Venera 3 and 4, Michael Adams's X-15 flight, Apollo 5 and 10, Juan). Also a cause for Gagarin's death, four new moments, and Voskhod 1 verified against Chertok and RussianSpaceWeb. Only six training deaths go without a goal. Same note as above.
    - [x] **The 1970s** *(2026-12-16)*: 38 web events, 6 new teasers (Lunokhod's "not Lunostop", Venera 7's signal found in the recording, Mariner 9's dust storm and volcanoes, Pioneer 10's "sunrise on Jupiter", Remek and the Prague Spring, Pioneer 11's near miss with a moon it discovered), 2 corrected (Soyuz 11 now names its crew; Io's "Friday afternoon" became "a quiet Friday", to match Morabito's own account) and 3 new goals (Pioneer 10's asteroid-belt crossing, Io, Skylab's fall). Every web event in the decade now has a goal. Also six new moments, two quotes and ten new sources. Same note as above.
    - **How each batch runs:** snapshot the data to JSON; read the decade's web events (teaser, goal, moments, sources); change a teaser only where a clearly better hook exists (often a moment, which then moves); write goals for events without one, sourced; apply with `set_text.py`; remove promoted moments by hand; audit against the snapshot (no field removed, no existing goal, cause, quote or source changed, every old teaser sentence accounted for, every moved moment found in its teaser); `build_text.py`, `build_web.py`; append the batch to the running note; commit and push.
    - **Next:** the 1980s (39 web events; 13 have no goal yet: the Plesetsk disaster, Arianespace, Cosmos, the Columbia technicians, Venera 13, Pioneer 10 beyond Neptune, Guion Bluford, Landsat 5, Savitskaya's spacewalk, the ozone treaty, Ofeq 1, Titov and Manarov's year, Voyager 2 at Neptune; the two accidents may go without), then the 1990s onward. Check each loss teaser names the dead when the title doesn't (Soyuz 11 didn't). Prompt: *"Pull kalinr/history-of-spaceflight, read CLAUDE.md and PLAN, and continue the teaser and goal pass (PLAN, Phase 3) with the 1980s."*
  - [ ] `summary` paragraphs for the web and PDF
- [ ] **Phase 4: Printable PDF.** One event per page
- [ ] **Phase 5: Music video.** Set to *Icarus* by Monkey3 (14:40)
- [ ] **Phase 6: Print book.** The most selective version *(added 2026-12-12; order relative to other phases not decided)*
- [ ] **Phase 7: Tweet series.** About one event a day *(added 2026-12-12; order not decided)*

## Decisions *(2026-12-12)*

1. **Prologue:** try it both ways. Pre-1945 events carry `prologue: true`, and the generator builds the timeline with and without them so we can compare.
2. **The hard parts:** cover them honestly. No sugarcoating of the V-2's forced labor, animal deaths, or Cold War roots.
3. **Culture entries:** yes, a few (Star Trek, the Disney space specials, and so on), tagged `culture`.
4. **Announcements that never happened:** cut. They're listed in `docs/notes/cuts.md`.
5. **Size:** about 200 events, flexible. At 14:40, that's about 4.4 seconds per event in the video on average.
6. **Music licensing:** Kalin is handling it.
7. **Soft deletes, per output:** no event is ever deleted from the data. Each event's `tier` (0–6) says which outputs it appears in, and the outputs nest: 6 book, 5 video, 4 PDF, 3 web, 2 text, 1 tweets, 0 nowhere. Rare per-output exceptions go in the event's `outputs` field. See SCHEMA.md, "Choosing what each output includes". *(2026-12-12; simplified from a keep/maybe/drop status plus 1–3 tiers on 2026-12-13.)*
8. **Two more outputs:** a print book (expected to have the fewest events) and a tweet series (about one a day, expected to have the most).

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
3. **Editorial polish pass** once all eras are in. Rewrite every `why_it_matters` and title to the voice rules in VISION.md (cleaner, more dramatic, no repeating the title), then make the cuts down toward the target size. *(Kalin, 2026-12-12: over-collect now, cut later.)* Cuts are soft: lower the tier (0 = not used anywhere), never delete. Also give every event that makes the PDF at least one `moments` entry, and trim `notes` lines that now duplicate a moment.
4. **Generate the text document** from the data with a small script: a Markdown file in `outputs/`, plus a Claude Doc if Kalin wants an easy version to read and comment on. Kalin reviews era by era.

**Inclusion test.** An event goes in if it is at least one of these:
- a first for humanity
- a change in who gets to go (new nations, women, people of color, civilians)
- a loss (every one, named)
- a discovery or image that changed how we see ourselves
- a direct benefit to life on Earth
- a cultural moment that sent people toward space (only a few)

Routine flights and announcements that never happened stay out.

**Size target:** about 200 events in the end, but **over-collect during research** and cut in the polish pass. Each output can be a different size: the print book smallest, the tweets largest. Tiers nest by output (6 book, 5 video, 4 PDF, 3 web, 2 text, 1 tweets, 0 nowhere), and Kalin sets each event's tier in the review. In the video, tier 6 events get longer holds than tier 5 (about 4.4 seconds per event on average at 200 events).

## Phase 2: Media research

Starts with the **tier 6 events** (Kalin, 2026-12-13), before the list is fully locked: an event that later drops to 4 still needs images for the web and PDF. Skip tier 0 events. Tweet- and text-only events (tiers 1–2) need at most one image.

**Decisions (2026-12-13):**
- **Not monetized.** The print book may be sold at cost; nothing else earns money.
- **Open license, any image license.** The repo is CC0 (see README), but that only covers what we write: each image keeps its own license, whatever the repo says. So use the best image under any license that fits Kalin's non-commercial use, NC included (Kalin, 2026-12-13: "we don't need to avoid anything"). Record every image's license accurately; the build can then leave out NC images wherever that matters (the at-cost book, where NC is probably but not certainly fine, or a fork that wants to sell something). All-rights-reserved images still need permission from the rights holder: record them with `license: restricted` and note who to ask.
- **Tier 6 means book and video,** so look for print-quality stills (about 3,000 px on the long side for a full page) and landscape images or footage for the video (at least 1920 px wide, 3840 for 4K). Record every candidate's pixel size.
- **People photos:** Claude doesn't download or link photos of identifiable people into files. For each people shot, Claude adds a `wanted` media entry saying what to look for and where; Kalin picks the photo and fills in the link, credit and license. Claude handles hardware, places, Earth and space images, documents, crowds and unnamed teams end to end.
- **Full-size image files stay out of Git** *(web-sized copies are committed with the pages since 2026-12-14; see Phase 3, "Size")*. The YAML holds the link, credit and license; NASA and Wikimedia Commons already host the files permanently. A fetch script will download the selected files into a gitignored `media/` folder when outputs are built, so forks can rebuild the same way. (Git keeps every version of every file forever, so full-resolution images would make every clone and fork download gigabytes.)
- **Network:** Kalin allowed images-api.nasa.gov, images-assets.nasa.gov, commons.wikimedia.org and upload.wikimedia.org for Claude's workspace. Use the NASA Images API and the Commons API to get real sizes, credits and licenses rather than guessing from search snippets.
- **Workflow:** a test batch first, in a fresh chat; then batches by decade, one chat per batch, with a review sheet like the tier review for Kalin to pick from.

**Test batch** (mixed eras, agencies and kinds of story): `1957-10-04-sputnik-1`, `1961-04-12-gagarin-vostok-1`, `1962-07-17-mercury-13-hearing`, `1968-12-24-apollo-8-earthrise`, `1986-01-28-challenger`, `2003-10-15-yang-liwei`, `2010-06-13-hayabusa-returns`, `2015-12-21-falcon-9-lands`. Goal: settle the media fields, the review sheet, and how many candidates per event Kalin actually wants (the plan below says 4–8).

**Review page** *(test batch, 2026-12-13)*: a claude.ai artifact with a card per candidate (thumbnail, size, fit for book/video, license, credit) and Hero / Use / No buttons; wanted cards have fields for the link, credit and license. Picks save in the page's own database. To apply them, Claude reads the `picks` collection with the artifact tools, saves it as a decisions JSON, and runs `python3 scripts/media_review.py apply <file>`. To rebuild it for a new batch: `media_review.py export <dir> --ids ...` (thumbnails stay out of Git), then republish the page with the new `data.json` and thumbnails.

- For each event: **more candidates than the test batch** *(Kalin, 2026-12-14; the test batch had up to 10 found per event)*: aim for 10 or more found images and clips where the sources have them, plus wanted shots, with at least as many images of people as of hardware. Look harder for book-size heroes: four of the eight test heroes are under 3,000 px (Sputnik, Gagarin, Hayabusa, and Yang's wanted video frame).
- **Wanted shots go to Kalin as a list of search links** *(2026-12-14)*, not as cards: each `where` ends with a search URL (NASA Images, Commons MediaSearch, an archive page), and Claude gives Kalin the list for the picked ones. He pastes back the link, credit and license.
- Record URL, credit, size and **license** in the data (see SCHEMA). Download only the selected files.
- Sources by license friendliness:
  - NASA Image and Video Library (mostly public domain)
  - Wikimedia Commons (license varies per file)
  - ESA (often CC BY-SA 3.0 IGO)
  - JAXA and ISRO (check terms)
  - Smithsonian Open Access
  - Roscosmos and Soviet-era archives (often restricted, so harder)
  - SpaceX and other companies (check per image)
  - **Pinterest and other repost sites are not sources** *(2026-12-14)*: they hold copies with no license of their own. Trace a find there to its original (the pin's source link, or a reverse image search such as Google Lens or TinEye) and record the original's license.
- Flag the events where good people photos are scarce, so Kalin can decide how to handle them.

## Phase 3: Web experience

- **One page per event:** several images, one or two paragraphs on why it mattered, the flag, people, sources. Each page gets its own shareable URL.
- **Navigation:** a timeline you can scrub through by decade, plus browsing by thread ("Who gets to go," "The fallen," and so on).
- **Build:** a static site generated from the YAML by `scripts/build_web.py` (Python, Jinja2 templates in `web/templates/`, one stylesheet and a small script in `web/static/`). No framework and no server code, so a fork can host it anywhere. *(2026-12-14)*
- **WordPress options:** (a) a static folder on the site, (b) an iframe in a page, (c) a shortcode plugin. **Decided: (a)** *(2026-12-14, see the test run below)*.

### Test run: start here *(set up 2026-12-14)*

Kalin wants a test run in a fresh chat: build test web pages for the events that have picked images, and work out the best way to put them on his WordPress site.

- **Which events:** the 26 with at least one selected image (`media` items with `selected: true` and a `url`), mostly 1951–1962 plus the eight test-batch events. Use `scripts/selection.py` for the web set as usual; the test run is a subset.
- **Licenses on the pages** *(Kalin, 2026-12-14)*: images marked `unknown` (source not found yet) or `restricted` (Getty, AFP, iStock and the like) can appear in **private drafts and previews** with a visible "license not cleared" mark, so Kalin can sort out permissions later. Anything published publicly, web pages and tweets alike, leaves them out until Kalin clears them. Every image shows its credit and license on its page. **Changed the same day for the web pages:** `unknown` images now appear on the public pages too, each with a visible "License unknown" tag (Kalin: "tag them as having a licensing issue, even if that tag is displayed in the page"); switch: `show_unknown_licenses` in `web/site.yaml`. `restricted` images still stay out of public pages. Tweets aren't decided yet.
- **Image files** stay out of Git. The test needs somewhere to serve web-sized copies (the WordPress media library, the site's own folder, or another host): part of what the test decides.
- **Answers** *(Kalin, 2026-12-14)*: GoDaddy hosting with WordPress installed (self-hosted); uploads by FTP or GoDaddy's file manager; theme SuperMag (Acme Themes), not sure about full-width pages; site www.kalinflash.com, timeline at **www.kalinflash.com/spaceflight/**; no application password. He wants "straight up web pages that can run anywhere," search-engine friendly, uploaded by FTP as their own section.
- **Decision: option (a), a static folder.** Apache serves a real folder before WordPress's rewrite rules look at the address, so `/spaceflight/` and WordPress don't collide. Why not inside the theme: every event keeps its own real URL (search engines, shared links, the tweet series), nothing depends on WordPress or SuperMag (anyone can host a fork), and the timeline gets the full width instead of the theme's content column. The two sites are tied together by a Custom Link in the WordPress menu and a KalinFlash.com link in the pages' header.

**What the test run built** *(2026-12-14)*:
- `scripts/fetch_media.py` downloads each selected media item into gitignored `media/` and makes web copies (800 and 1600 px JPEGs; videos re-encoded to H.264 MP4 with a poster frame, since Chrome no longer plays Ogg Theora; superseded 2026-12-15: videos now play from their hosts, see below). Web builds fetch web-sized versions (NASA's `~large`, Commons' standard 1280 px thumbnail and 480p transcode); `--originals` fetches full files for the PDF and book.
- `scripts/build_web.py` writes the public site to **`outputs/web/`, which is committed** (Kalin pulls the repo and uploads that folder's contents to /spaceflight/ by FTP; no zips, *Kalin, 2026-12-14*), or a private draft to gitignored `build/web-draft/` (`--draft`). It makes the timeline (cover picture, a year strip with one bar per year, a sticky decade bar), one page per event (`/spaceflight/<event-id>/`), thread pages (`/spaceflight/threads/<id>/`) and `sitemap.xml`. `--with-images` limits it to the events with picked images; `--explicit-index` makes links end in `index.html` so a draft opens straight from disk. A rebuild reuses the image copies already in `outputs/web/img/` when the `media/` cache is empty (a fresh clone), so it doesn't have to download them again, and its output is identical from run to run (no build dates), so a commit only shows what really changed.
- Site settings in `web/site.yaml`: address, title, intro, cover event, and `noindex: true` while testing (flip at launch, rebuild, re-upload, then submit `sitemap.xml` in Google Search Console).
- All links between pages are relative, so the folder works at any address; only the canonical URL, social-preview tags and sitemap use `base_url`. Each page has a title, description, Open Graph tags and a small JSON-LD block.
- Design: the atmosphere's blue for bands, photographs on the night side, a flame accent for "you are here"; Jost for titles (in the spirit of the Futura on the Apollo 11 plaque), Source Serif 4 for reading. Fonts are self-hosted (SIL OFL), flags are SVG files (flag-icons, MIT; the Soviet flag from Commons). Light and dark modes.
- Licenses: the public build shows `unknown` images with a "License unknown" tag (7 in the test set) and leaves out `restricted` ones (3: Getty, iStock and AFP). The draft shows both, with a dashed outline, a "Needs permission" tag on restricted ones, a banner and noindex.
- **Hosts for `unknown` finds:** Kalin allowed www.esdaw.eu, cdn.mos.cms.futurecdn.net, encrypted-tbn0.gstatic.com, i1.sndcdn.com, cdn.gw2ru.com and www.nasa.gov in claude.ai's Settings → Capabilities *(2026-12-15)*, so all 7 `unknown` images and both TIROS images are now local copies. `fetch_media.py` now unpacks gzip-compressed responses (gw2ru sends them unasked). Getty, iStock and AFP stay unreachable, which is fine: `restricted` images stay off public pages anyway.
- **Seen once the `unknown` images came down** *(2026-12-15)*: four picks didn't show what their page implied. Fixed with Kalin's OK the same day: the two "Dezik and Tsygan" photos were Belka and Strelka (one is Oleg Gazenko holding them up at the 1960 press conference) and moved to that event; Hector's picture, a modern edit with a flight-simulator yoke, is unselected (his page now has no public picture until the Getty or AFP one is cleared); the NASA-created photo, a modern shot of the logo, has a caption saying it isn't from 1958. Lesson: look at every `unknown` find once it's downloaded, since reposting sites strip the context.
- Size: about 1 MB of images per event (each image as an 800 px and a 1600 px copy, about 150 KB each on average). **Decided 2026-12-16: keep committing the web copies** (Kalin asked whether this would hit GitHub's limits; it won't). Full-size originals still stay out (Phase 2). Measured on 2026-12-16, after the 1970s starter picks: the whole repo is about 90 MB, 66 MB of it web copies (79 events with pictures). That puts all 328 web events at roughly 300 MB. GitHub refuses single files over 100 MiB (the largest web copy is about 0.6 MB) and recommends keeping a repo under 1 GB, and well under 5 GB; going over earns an email from GitHub Support, not a refused push. Every swapped-out image stays in Git history, so swaps add a little on top. If the repo ever nears 1 GB: move the built site to its own repo or branch that keeps only its latest version, so Kalin's pull-and-upload routine stays the same.

**Video plays from its host** *(Kalin, 2026-12-15)*: videos aren't downloaded or committed. Commons videos play in Commons' own player and Internet Archive items in the Archive's player (both in an iframe), and NASA's MP4s play straight from NASA's server in a `<video>` tag (`video_embed()` in `scripts/media.py`; `fetch_media.py` skips them). Both hosts allow this: Commons permits hotlinking though it recommends copies, because a hotlinked file can be renamed, changed or deleted, and the Archive offers embed codes and permalinks for exactly this. Credit and license still show beside each player. **The risk** is a file disappearing (a Commons deletion after a copyright review, an Archive item taken down) or a host going offline for a while. A link check before each upload would catch the first; keeping a backup copy of the irreplaceable ones outside Git (Kalin's own drive, say) would cover both. Not built yet.

**Found in the test run:**
- **Commons throttles the workspace** (HTTP 429, even for thumbnails after a burst). Retries brought most of them in; as of 2026-12-15 three Commons items are still linked from Commons (the Sputnik newsreel, the Vostok panel, the Shenzhou-5 capsule). Earlier, 9 Commons files and the 2 TIROS images on www.nasa.gov weren't local copies yet: the public pages load them from Commons and nasa.gov instead, which works in a normal browser. Re-run `fetch_media.py` in a later session, or on Kalin's machine, to make them local.
- The private preview can't show images from other sites (the artifact viewer blocks them), so the uncleared ones appear there as "can't be shown here" boxes. A draft built with `--draft --explicit-index` and opened from disk shows everything.
- Pages show `why_it_matters`, the quote, moments, pictures, film and sources. `summary` (one or two paragraphs) is still empty for every event; that's the next writing job if Kalin wants the longer pages.

## Phase 4: Printable PDF

- The same HTML with print styles, rendered by headless Chromium. One event per page.
- An automated check fails the build if any entry spills onto a second page. When that happens, the text gets trimmed rather than the font shrunk.
- Cover, era dividers, an index by thread, and image credits at the back.

## Phase 5: Music video

- Map the structure of *Icarus* (quiet builds, peaks, release) onto the eras and threads. For example, the fallen during a quiet passage and the Moon landing at a peak.
- The song runs 14:40. Generate a storyboard (timestamps → events → shots) from the data, then assemble it from stills (slow pans and zooms) and archival clips.
- **Licensing:** Kalin is handling the music. Archival footage still needs license checks, though NASA footage is mostly public domain.

## Phase 6: Print book

- The most selective version: its size is set by the `book` rule in `data/outputs.yaml` plus per-event exceptions.
- Likely shares layout and print styles with the PDF (Phase 4). Trim size, page count and printing service are to be decided.

## Phase 7: Tweet series

- About one event a day, with the most events of any output.
- Each event will need its own short text for this format (a `tweet` field in the data, written in Phase 3 or later), plus an image from Phase 2.
- **Scheduling:** 361 of the 367 events have an exact day, but they fall on only 220 calendar days (up to 5 on one day). Posting on anniversaries ("on this day") would leave about 145 days a year empty; posting in order at one a day takes about a year for 365 events.
- Kalin has the Typefully connector, so the series could be queued there directly.

---

## Working efficiently

**Kalin's time**
- Make the editorial calls once, up front (questions below).
- Review in era-sized chunks: skim the generated doc and send cuts, additions, and tone notes in one message per era.
- For tiers, use the review sheet (one row per event): https://claude.ai/artifact/CvX2aj7h6pnNTpDGArptY1 (a Claude Sheet, private to Kalin). Claude reads its Tier, exception and comment columns with the Claude Docs connector, saves the values as a decisions JSON, and runs `python3 scripts/review_sheet.py apply <file>`, which edits only the `tier` and `outputs` lines. Comments get handled by hand. The YAML stays the only source of truth; `review_sheet.py export` regenerates the sheet's contents.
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
- **Web pages:** after seeing the test build, do you want the one-or-two-paragraph `summary` on every page, or are `why_it_matters` plus moments enough?
- **PDF vs print book:** is the PDF the complete printable version and the book the curated one, or are they the same selection?
- **Tweets:** post on anniversaries, in chronological order, or a mix?
