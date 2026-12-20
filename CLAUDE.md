# Instructions for Claude sessions in this repo

## Start every session by reading
1. `docs/PLAN.md`: status checkboxes and open questions tell you where things stand.
2. `docs/VISION.md`: the editorial guide. Everything is about what spaceflight means to humanity, not just engineering.
3. `docs/SCHEMA.md`: before touching `data/`.

Load only the `data/events/<decade>.yaml` files you need for the current task.

## Rules
- **Data is the source of truth.** The text doc, web pages, PDF, print book, video storyboard and tweets are generated from `data/events/*.yaml`, each picking its events through `scripts/selection.py`. Don't hand-write content in the outputs that isn't in the data.
- **Never edit `data/original-2018.txt`.** It's the historical record of where the project started.
- **Never delete an event from the data.** To cut one, lower its `tier` (0 = not used anywhere, with a one-line reason in `notes`), or, rarely, use the event's `outputs` field to leave it out of just one output. See SCHEMA.md, "Choosing what each output includes".
- **Every fact needs a source** in the event's `sources`. Prefer primary or authoritative sources (NASA, ESA, JAXA, ISRO, NSSDCA, Smithsonian) over Wikipedia; use Wikipedia to find events, not as the only citation. Mark anything unchecked `verified: false`.
- **Write in your own words.** No copying text from sources. Quotes stay short and attributed.
- **Hunt for human moments** while researching (what someone said, a mistake, a joke, the person who noticed). Put them in each event's `moments` field, sourced. This is what Kalin values most; see VISION.md.
- **Every media item needs credit and license** recorded before it's used. Any license that fits Kalin's non-commercial use is fine (NC included); record it exactly. All-rights-reserved images need permission (see PLAN, Phase 2). Full-size image files never go in Git; the web-sized copies in `outputs/web/img/` are committed with the pages (see PLAN, Phase 3, "Size").
- **SpaceSnaps (spacesnaps.com) is a finder only** *(Kalin, 2026-12-17)*: use it to spot pictures, then record the original from NASA's library or Commons. Never take its files (its own restorations, with no photo ID) or its wording, and don't count it as a source for facts. See PLAN, Phase 2, "The image map".
- **Research tools:** Kalin prefers the Exa connector for discovery searches; use web search and fetch to verify.
- **Run `python3 scripts/build_text.py`** after any data change. It validates the data, regenerates `outputs/`, and must pass before committing.
- **Web pages:** when the web set or its media changes, run `python3 scripts/build_web.py` and commit `outputs/web/`. It builds every web event, with pictures or not (*Kalin, 2026-12-15*). Kalin pulls the repo and uploads that folder himself, so no zips (*Kalin, 2026-12-14*). Run `python3 scripts/fetch_media.py` first only for newly picked images. Drafts (`--draft`) stay in gitignored `build/`, never in the repo, because they show `restricted` images that need permission. Public pages show `unknown` images with a "License unknown" tag (*Kalin, 2026-12-14*; `show_unknown_licenses` in `web/site.yaml`). Videos aren't downloaded: they play from their own host, in Commons' or the Internet Archive's player or straight from NASA's file (*Kalin, 2026-12-15*).
- **YouTube videos** *(Kalin, 2026-12-17)*: the Watch row on event pages comes from `data/videos.yaml` (SCHEMA, "Videos to watch"; rules in VISION). Find them with Exa; use a video's chapters for start times; mark anything you couldn't check in `note`, since Claude can't watch videos. YouTube isn't reachable from Claude's workspace. See PLAN, Phase 3, "Watch row".
- **For teachers** *(Kalin, 2026-12-17)*: the teacher pages, lesson builder, sample lessons and downloads are built from `data/teachers/` by `scripts/teachers.py` (run by `build_web.py`). Lessons name events by id and take their facts from the data. **When you add or change a web event, check whether it needs `content_notes`** (SCHEMA, "Content notes"). See PLAN, Phase 3, "For teachers".
- **Calendar feeds** *(Kalin, 2026-12-18; built 2026-12-19)*: `scripts/calendar_feed.py` (run by `build_web.py`) writes two subscribable `.ics` files, highlights (the book) and everything (the web), and the `/calendar/` page with its build-your-own form (`web/static/calendar.js`), from `data/calendar.yaml`. They update with every normal rebuild; nothing to do by hand. Keep the Python and JavaScript formats in step. See PLAN, Phase 8.
- **Edit mode batches** *(Kalin, 2026-12-18)*: Kalin edits from the pages (`?edit`) and pastes a batch of JSON into the chat. Save it to a file and run `python3 scripts/apply_edits.py <file>`; it applies his wording and the rest it can, starts an edit round, and writes a checklist of his notes for you to `data/edits/rounds/`. Work through it, rebuild, commit. See PLAN, Phase 3, "Edit mode".
- **Starter picks:** Claude can pick 3–5 starter images per event from contact sheets (`scripts/starter_sheets.py`), marked `picked_by: claude`, with people shots left as `wanted` items for Kalin. See PLAN, Phase 2, "Starter picks".
- **Commons from the browser** *(2026-12-18)*: Commons refuses Claude's workspace, so when Kalin has the Claude desktop app open, run Commons through its built-in browser with `scripts/commons_relay.js`, save the bundle to his Downloads, and read it with `COMMONS_RELAY=build/commons-relay` (`scripts/commons_relay.py`). See PLAN, Phase 2, "The Commons relay".
- **New links in the image map:** follow PLAN, Phase 2, "Syncing from the image map". Work in one chat at a time, and `git pull` before starting, since more than one chat pushes to this repo.
- **Open questions go in `docs/notes/open-questions.md`**: anything unsettled (a fact to check, a conflict between sources, a call only Kalin can make) gets a checkbox there, as well as in the batch's own notes and the event's `notes`. Tick items when they're settled, with the date and what changed (*Kalin, 2026-12-17*).
- **Commit after each batch** (for example, one era) with a clear message, and update the status in `docs/PLAN.md`.
- **Log Kalin's prompts** that set direction in `PROMPTS.md` (date + text).
- Kalin is a senior front-end engineer (Angular/TypeScript). Technical explanations can assume that.
