# History of Spaceflight

A timeline of every significant spaceflight event, about what each one meant to humanity. On the surface it's about spaceships and engineering. Underneath, it's about the human spirit.

It will become:

1. **A text timeline:** every major event with a flag for the nation or organization behind it, and a sentence on why it matters.
2. **A series of web pages:** one per event, with images (as many of people as of spacecraft), navigable by timeline, embeddable in WordPress.
3. **A printable PDF:** one event per page.
4. **A print book:** the most selective version.
5. **A music video:** the timeline set to *Icarus* by Monkey3.
6. **A tweet series:** about one event a day.

All of them come from the same data. Each output can include a different set of events (see "Choosing what each output includes" in [`docs/SCHEMA.md`](docs/SCHEMA.md)).

Started in 2018 by Kalin Ringkvist; restarted with Claude in December 2026.

## Where things are

| Path | What |
|---|---|
| [`docs/PLAN.md`](docs/PLAN.md) | Phased plan, current status, open questions |
| [`docs/VISION.md`](docs/VISION.md) | Editorial guide: voice, principles, story threads |
| [`docs/SCHEMA.md`](docs/SCHEMA.md) | Data format for events and media |
| [`docs/notes/2018-list-review.md`](docs/notes/2018-list-review.md) | Suspected errors and gaps in the 2018 list |
| [`data/original-2018.txt`](data/original-2018.txt) | The original 2018 list, unchanged |
| `data/events/` | The structured timeline: `prologue.yaml` plus one YAML file per decade |
| `data/actors.yaml`, `data/threads.yaml` | Flags and names; story threads |
| `data/outputs.yaml` | The outputs, and the tier each one starts at (6 book … 1 tweets) |
| `scripts/build_text.py` | Validates the data and generates the text timeline |
| `scripts/selection.py` | Decides which events go into which output (tiers 0–6, plus rare exceptions) |
| `scripts/review_sheet.py` | Exports the events to a review spreadsheet, and applies the tiers back to the YAML |
| `scripts/media_lookup.py`, `media_add.py`, `media_review.py` | Phase 2: find images and video with their real sizes and licenses, write them into the data, and round-trip Kalin's picks |
| `scripts/image_map.py`, `finds_to_spec.py` | Phase 2: build the image map (links into the photo and film collections for each event, from `data/media-sources.yaml`; page in `web/image-map/`), and turn the links Kalin pastes back into media entries |
| `scripts/find_pictures.py` | Phase 3: the pictures still to find, with searches, for the pages' edit mode, and the `/find-pictures/` page that lists them all |
| `scripts/fetch_media.py` | Downloads the selected images and video into the gitignored `media/` folder and makes web-sized copies |
| `scripts/build_web.py`, `web/` | Phase 3: builds the static web pages (timeline, one page per event, threads, sitemap) into `outputs/web/`. Templates and styles in `web/`, settings in `web/site.yaml` |
| `scripts/teachers.py`, `data/teachers/` | The teacher pages (`/teachers/`): lesson builder and AI prompts, sample lessons, worksheets, printable cards, and the downloads (the timeline as text, `data/events.json` and `.csv`). Run by `build_web.py` |
| `scripts/card_game.py`, `data/card-game/` | The card game (`/card-game/`): a printable deck of 100 events and four cooperative games, with their rules. `scripts/card_game_playtest/` holds the simulators that checked the rules. Run by `build_web.py` |
| `data/content-notes.yaml` | The hard-topic labels events can carry in `content_notes` (people die, war and weapons...), for teachers |
| [`outputs/web/`](outputs/web/) | Generated web pages, ready to upload (with web-sized copies of the images in `img/`; each image's credit and license is on its page) |
| [`outputs/timeline.md`](outputs/timeline.md) | Generated text timeline (also `timeline-no-prologue.md`) |
| [`docs/notes/cuts.md`](docs/notes/cuts.md) | 2018 entries dropped or replaced, and why |
| [`docs/notes/media-test-batch-2026-12-13.md`](docs/notes/media-test-batch-2026-12-13.md) | What the Phase 2 test batch found, source by source |
| [`PROMPTS.md`](PROMPTS.md) | Running log of the prompts that drive the project |

## Status

Phase 1 (the verified text timeline) has its first full pass plus a gap-filling pass: 367 events from 1865 through 12 December 2026. The first editorial review has set each event's tier (6 book … 1 tweets, 0 not used). Phase 2, images and video, has started with a test batch of eight events. See [`docs/PLAN.md`](docs/PLAN.md).

Phase 3, the web pages: all 328 web events are built in `outputs/web/`, 41 of them with pictures so far, headed for www.kalinflash.com/spaceflight/.

To regenerate the timeline after editing the data: `python3 scripts/build_text.py` (needs PyYAML). Add `--emoji` for flag emoji (they show as letters on Windows), `--check` to validate only, or `--output book` (or any output name) to see exactly what one output will include.

To rebuild the web pages: `python3 scripts/fetch_media.py` (only needed for newly picked images), then `python3 scripts/build_web.py` (needs `pip install -r requirements.txt`). The pages land in [`outputs/web/`](outputs/web/), which is committed: upload its contents to any web host (Kalin's site serves them at www.kalinflash.com/spaceflight/). You rarely need to run it in this repo: `.github/workflows/pages.yml` builds the site after every push, commits the pages, and publishes a preview at https://kalinr.github.io/history-of-spaceflight/ (kept out of search engines). In a fork, turn on GitHub Pages with "GitHub Actions" as the source and it does the same for you. It builds a page for every web event, whether or not it has pictures yet (`--with-images` limits it to the ones that do). `--draft` writes a private preview to the gitignored `build/web-draft/` that also shows images whose license isn't cleared yet; drafts never go in the repo.

## License

Everything written for this project (the timeline text, the data, the scripts and the docs) is dedicated to the public domain under [CC0 1.0](LICENSE). Fork it, change it, sell it, build on it: no permission or credit needed, though credit is always appreciated.

To the extent possible under law, Kalin Ringkvist has waived all copyright and related or neighboring rights to History of Spaceflight. This work is published from: United States.

Some things here aren't ours to give away, and keep their own terms:

- **Images and video** listed in each event's `media` field belong to their creators. Each entry records its credit and license; most are public domain (NASA) or Creative Commons. Check the entry before reusing one.
- **Short quotes** in `moments` belong to the people and publications quoted, credited in `sources`.
- **Fonts** in `web/static/fonts/` (Jost, Source Serif 4) are under the SIL Open Font License; **flags** in `web/static/flags/` are from flag-icons (MIT) and Wikimedia Commons (public domain). Their license files sit beside them.
- **The music** for the video, *Icarus* by Monkey3, is copyrighted and not covered by CC0. Its use here is arranged separately; a fork would need its own permission.

