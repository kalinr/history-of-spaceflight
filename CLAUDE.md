# Instructions for Claude sessions in this repo

## Start every session by reading
1. `docs/PLAN.md`: status checkboxes and open questions tell you where things stand.
2. `docs/VISION.md`: the editorial guide. Everything is about what spaceflight means to humanity, not just engineering.
3. `docs/SCHEMA.md`: before touching `data/`.

Load only the `data/events/<decade>.yaml` files you need for the current task.

## Several chats at once *(Kalin, 2026-12-22; replaces "work in one chat at a time")*
Kalin runs several chats on this repo at the same time. Assume another one is pushing while you work.

**Stay in your own area.** The job Kalin gave you decides which files are yours. The split as of 2026-12-22:

| Chat | Works in | Leaves alone |
|---|---|---|
| Pictures and edits | `data/events/`, `data/videos.yaml`, edit-mode batches (`data/edits/`) | `web/`, page-building scripts |
| Card game | its own new folders; only reads the events | `data/events/` |
| Feedback and updates | `.github/`, its own scripts, `data/events/future.yaml`, the feedback links in `web/` and `data/teachers/` | the other event files |

**The automatic checks** *(Kalin, 2026-12-22)* are scheduled runs that push on their own, by the rules in `docs/automation/`: the monthly mission check (`future.yaml` only) and the weekly feedback check, which may fix typos and dead links in any event file.

If your job needs a change in another chat's area, tell Kalin before making it. **Edit-mode batches all go to one chat**, because they feed one shared round (`data/edits/round.json`); if one is pasted into another chat, say so before applying it.

**Don't commit built files.** Commit sources only. GitHub builds `outputs/` after each push (below), so two chats never conflict over hundreds of generated pages.
- Check data with `python3 scripts/build_text.py --check`, which writes nothing.
- To look at pages, build to the gitignored scratch folder: `python3 scripts/build_web.py --out build/web-check`.
- **New pictures are the one exception:** their web copies in `outputs/web/img/` come from downloads that no other chat has, so commit those files, and only those, in the same commit as the data that uses them (the build removes pictures no event uses). After `fetch_media.py`: `python3 scripts/build_web.py`, then `git add --ignore-removal outputs/web/img && git restore outputs && git clean -fdq outputs`. (Don't copy from `media/web/` by hand: it can hold `restricted` pictures, which the build leaves out.)

**GitHub builds the site** *(Kalin, 2026-12-22)*. `.github/workflows/pages.yml` ("Build and publish the site") runs after every push that touches `data/`, `web/`, `scripts/` or `outputs/`. It builds the newest `main`, commits what changed in `outputs/` as github-actions[bot], and publishes the preview. Nobody has to build or say when the last chat is done.
- **After you push, see that your run passed:** `gh run list -R kalinr/history-of-spaceflight -L 3`. If the data doesn't pass its checks, the run fails, nothing is committed, and the preview stays as it was for every chat, so fix it right away. A run shown as cancelled was replaced by a newer push; look at that one.
- **Then it goes live** *(Kalin, 2026-12-22)*: a second workflow, `upload.yml`, sends what changed to www.kalinflash.com/spaceflight/ after each successful build, so a push to `main` is a push to the real site. It skips itself until Kalin has added the FTP secrets; check the run's summary before telling him something is live. If it says "Not set up yet", he still uploads `outputs/web/` himself. See `docs/automation/upload.md`.
- The bot's commits land on `main` between yours, so always pull before pushing. They only touch `outputs/`.
- New Python packages for the build go in `requirements.txt`, pinned.

**Shared logs.** `PROMPTS.md` merges by itself (`.gitattributes`). `docs/PLAN.md` and `docs/notes/open-questions.md` don't: keep a batch's details in its own file in `docs/notes/`, touch those two only in your last commit before pushing, and add short new lines rather than rewriting long ones. If they conflict, keep both sides.

**Pushing.** `git pull --rebase origin main`, `build_text.py --check` again, then push. Never force-push.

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
- **Run `python3 scripts/build_text.py --check`** after any data change. It validates the data and must pass before committing. (Without `--check` it also rewrites the text timelines in `outputs/`; GitHub does that.)
- **Web pages:** `python3 scripts/build_web.py` builds `outputs/web/`. GitHub runs it after each push, so don't commit its pages (see "Several chats at once"). It builds every web event, with pictures or not (*Kalin, 2026-12-15*). No zips (*Kalin, 2026-12-14*). Run `python3 scripts/fetch_media.py` first only for newly picked images. Drafts (`--draft`) stay in gitignored `build/`, never in the repo, because they show `restricted` images that need permission. Public pages show `unknown` images with a "License unknown" tag (*Kalin, 2026-12-14*; `show_unknown_licenses` in `web/site.yaml`). Videos aren't downloaded: they play from their own host, in Commons' or the Internet Archive's player or straight from NASA's file (*Kalin, 2026-12-15*).
- **Videos** *(Kalin, 2026-12-17; one section since 2026-12-23)*: each event page's Videos section shows YouTube videos from `data/videos.yaml`, then the event's own films (newsreels, NASA's and Commons' films: `type: video` in `media`), as the same cards in the same player. At most six per event, both kinds together (`MAX_SHOWN` in `scripts/videos.py`). See SCHEMA, "Videos to watch"; rules in VISION. For YouTube: find them with Exa; use a video's chapters for start times; mark anything you couldn't check in `note`, since Claude can't watch videos. YouTube isn't reachable from Claude's workspace. See PLAN, Phase 3, "Watch row".
- **For teachers** *(Kalin, 2026-12-17)*: the teacher pages, lesson builder, sample lessons and downloads are built from `data/teachers/` by `scripts/teachers.py` (run by `build_web.py`). Lessons name events by id and take their facts from the data. **When you add or change a web event, check whether it needs `content_notes`** (SCHEMA, "Content notes"). See PLAN, Phase 3, "For teachers".
- **Calendar feeds** *(Kalin, 2026-12-18; built 2026-12-19)*: `scripts/calendar_feed.py` (run by `build_web.py`) writes two subscribable `.ics` files, highlights (the book) and everything (the web), and the `/calendar/` page with its build-your-own form (`web/static/calendar.js`), from `data/calendar.yaml`. They update with every site build; nothing to do by hand. Keep the Python and JavaScript formats in step. See PLAN, Phase 8.
- **Downloads, Contribute and "Suggest an edit"** *(Kalin, 2026-12-22)*: `scripts/take_part.py` (run by `build_web.py`) writes `/downloads/` and `/contribute/`; `web/static/suggest.js` lets a reader reword a piece of an event page and opens the Google Form filled in. It isn't edit mode. A new kind of page piece (`data-f`) readers should be able to edit goes in its `PIECES` list. Details in `docs/notes/contribute-2026-12-22.md`; what happens to suggestions is in `docs/automation/feedback.md`.
- **The book page, with the "Make your own" builder** *(Kalin, 2026-12-26)*: the book is on `/book/`, not on Downloads. It is built by `scripts/book_maker.py` (run by `build_web.py`) from `data/book-maker.yaml`; `web/static/book-layout.js` lays out any list of events in the reader's browser, and `book/make.py` does the same from the command line. The book's PDF is committed in `web/book/`, made by `book/screen.py --publish`; the site build only copies it. See `docs/make-your-own-book.md`. The printed book's pages are still placed by hand in `book/`.
- **The slideshow** *(Kalin, 2026-12-26)*: `/slideshow/` plays the events' pictures full screen, from a form like the book builder's. `scripts/slideshow.py` only writes the page (run by `build_web.py`, after `book_maker.py`, whose `book/events.json` it plays); the rest is `web/static/slideshow.js` and `.css`. See `docs/notes/slideshow-2026-12-26.md`.
- **Trivia** *(Kalin, 2026-12-27)*: `/trivia/` is built by `scripts/trivia.py` (run by `build_web.py`) from `data/trivia/questions.yaml`. Only questions without a `review:` line show. The page's HTML holds every question; `web/static/trivia.js` reads them from there. To see it with the waiting ones too: `TRIVIA_ALL=1 python3 scripts/build_web.py --out build/web-check`. See `docs/notes/trivia-2026-12-25.md`.
- **The header is one row with two menus** *(Kalin, 2026-12-25; replaces the two rows)*: Events (Timeline, Threads, Right now, This week), Stuff (Card games, Trivia, Slideshow, Picture book, Calendar, Data downloads; called Games & downloads until 2026-12-27), then For teachers, Contribute and KalinFlash.com. New pages go in one of the two menus (`nav_events` and `nav_stuff` in `web/templates/base.html`), not in the row. Details in `docs/notes/header-menus-2026-12-25.md`.
- **The logo** *(Kalin, 2026-12-25)* is live text and inline SVG in `web/templates/_logo.html`; on the home page it's the cover's big title instead of being in the header; `web/static/icon.svg` repeats its rocket for browser tabs, so change the two together. See `docs/notes/logo-2026-12-25.md`.
- **The card game** *(Kalin, 2026-12-22)*: `/card-game/` is built by `scripts/card_game.py` (run by `build_web.py`) from `data/card-game/deck.yaml` (100 events as cards, five suits of 20) and `games.yaml` (the four games' rules and every word on those pages). It only reads the events. The deck must stay at 100 cards and 20 per suit; bump its `version` when cards change. Examples in the rules name cards by key and are checked against the deck, so the build fails with a readable line if a swap breaks one. After changing a rule, rerun `scripts/card_game_playtest/` and update that game's "How this game was checked" table. See PLAN, Phase 9.
- **Edit mode batches** *(Kalin, 2026-12-18)*: Kalin edits from the pages (`?edit`) and pastes a batch of JSON into the chat. Save it to a file and run `python3 scripts/apply_edits.py <file>`; it applies his wording and the rest it can, starts an edit round, and writes a checklist of his notes for you to `data/edits/rounds/`. Work through it, check, commit. See PLAN, Phase 3, "Edit mode".
- **Pictures Kalin finds** *(2026-12-21)*: edit mode shows every event's missing shots and searches ("Find pictures" on the page, or all of them on `/find-pictures/`), and his links arrive in the same batch. After `apply_edits.py`, run `finds_to_spec.py` on the saved batch. See PLAN, Phase 3, "Finding pictures in edit mode".
- **Starter picks:** Claude can pick 3–5 starter images per event from contact sheets (`scripts/starter_sheets.py`), marked `picked_by: claude`, with people shots left as `wanted` items for Kalin. See PLAN, Phase 2, "Starter picks".
- **Commons from the browser** *(2026-12-18)*: Commons refuses Claude's workspace, so when Kalin has the Claude desktop app open, run Commons through its built-in browser with `scripts/commons_relay.js`, save the bundle to his Downloads, and read it with `COMMONS_RELAY=build/commons-relay` (`scripts/commons_relay.py`). See PLAN, Phase 2, "The Commons relay".
- **New links in the image map:** follow PLAN, Phase 2, "Syncing from the image map".
- **Open questions go in `docs/notes/open-questions.md`**: anything unsettled (a fact to check, a conflict between sources, a call only Kalin can make) gets a checkbox there, as well as in the batch's own notes and the event's `notes`. Tick items when they're settled, with the date and what changed (*Kalin, 2026-12-17*).
- **Commit after each batch** (for example, one era) with a clear message, and update the status in `docs/PLAN.md`.
- **Log Kalin's prompts** that set direction in `PROMPTS.md` (date + text).
- Kalin is a senior front-end engineer (Angular/TypeScript). Technical explanations can assume that.
