# History of Spaceflight

A timeline of every significant spaceflight event, about what each one meant to humanity. On the surface it's about spaceships and engineering. Underneath, it's about the human spirit.

**See it at [www.kalinflash.com/spaceflight](https://www.kalinflash.com/spaceflight/).**

- **[The timeline](https://www.kalinflash.com/spaceflight/):** more than 350 events, from 1865 to the missions still to come and the far future. Each has its own page, with pictures, human moments and sources. [Threads](https://www.kalinflash.com/spaceflight/threads/) follow one story across the decades.
- **[Right now](https://www.kalinflash.com/spaceflight/right-now/)** and **[this week](https://www.kalinflash.com/spaceflight/this-week/):** live counts, and the week's anniversaries.
- **[For teachers](https://www.kalinflash.com/spaceflight/teachers/):** lessons, a lesson builder, worksheets and cards to print.
- **[Card games](https://www.kalinflash.com/spaceflight/card-game/), [trivia](https://www.kalinflash.com/spaceflight/trivia/)** and **[a slideshow](https://www.kalinflash.com/spaceflight/slideshow/)** for a TV or a classroom.
- **[The picture book](https://www.kalinflash.com/spaceflight/book/):** a free PDF, or make your own from any events.
- **[Calendars](https://www.kalinflash.com/spaceflight/calendar/)** that put the anniversaries in yours.
- **[Downloads](https://www.kalinflash.com/spaceflight/downloads/):** the whole timeline as text, a spreadsheet and JSON.

Still to come: the book in print, a PDF with one event per page, a music video set to *Icarus* by Monkey3, and a series of tweets, about one event a day.

All of it comes from the same data. Each output can include a different set of events (see "Choosing what each output includes" in [`docs/SCHEMA.md`](docs/SCHEMA.md)).

Started in 2018 by Kalin Ringkvist; restarted with Claude in December 2026. Found a mistake, or know a story we missed? See [how to contribute](https://www.kalinflash.com/spaceflight/contribute/).

## Get a copy

For the events alone, use the [downloads](https://www.kalinflash.com/spaceflight/downloads/).

A full clone is over a gigabyte, because the built site and its pictures are in here too. This leaves them out and takes about 90 MB:

```
git clone --filter=blob:none --sparse https://github.com/kalinr/history-of-spaceflight
cd history-of-spaceflight
git sparse-checkout set .github book data docs scripts web
```

To get the rest later: `git sparse-checkout disable`.

## Where things are

| Path | What |
|---|---|
| [`docs/PLAN.md`](docs/PLAN.md) | The plan and where it stands |
| [`docs/VISION.md`](docs/VISION.md) | Editorial guide: voice, principles, story threads |
| [`docs/SCHEMA.md`](docs/SCHEMA.md) | Data format for events and media |
| [`docs/notes/`](docs/notes/) | How each part was built and checked, and the open questions |
| [`docs/automation/`](docs/automation/) | What runs by itself: the upload, the monthly mission check, the weekly feedback check |
| [`docs/make-your-own-book.md`](docs/make-your-own-book.md) | Making a picture book from any list of events, from the command line |
| [`data/original-2018.txt`](data/original-2018.txt) | The original 2018 list, unchanged. [Its errors and gaps](docs/notes/2018-list-review.md), and [what was dropped and why](docs/notes/cuts.md) |
| `data/events/` | The structured timeline: `prologue.yaml`, one YAML file per decade, and `future.yaml` |
| `data/actors.yaml`, `data/threads.yaml` | Flags and names; story threads |
| `data/outputs.yaml` | The outputs, and the tier each one starts at (6 book … 1 tweets) |
| `data/videos.yaml` | The YouTube videos on each event's page |
| `data/content-notes.yaml` | The hard-topic labels events can carry in `content_notes` (people die, war and weapons...), for teachers |
| `data/teachers/`, `data/card-game/`, `data/trivia/` and the other files in `data/` | The words and settings of each page that isn't an event |
| `scripts/build_text.py` | Validates the data and generates the text timeline |
| `scripts/build_web.py`, `web/` | Builds the site into `outputs/web/`. Templates and styles are in `web/`, settings in `web/site.yaml`, old addresses in `web/redirects.yaml`. Each page that isn't an event has its own script (`teachers.py`, `trivia.py`, `card_game.py`...), run by this one |
| `scripts/selection.py` | Decides which events go into which output (tiers 0–6, plus rare exceptions) |
| `scripts/fetch_media.py` | Downloads the selected images into the gitignored `media/` folder and makes web-sized copies |
| `scripts/media_*.py`, `image_map.py`, `find_pictures.py`, `finds_to_spec.py`, `starter_sheets.py` | Finding pictures, with their real sizes and licenses, and writing them into the data |
| `scripts/apply_edits.py` | Applies the edits Kalin makes on the pages themselves (`?edit`) |
| [`book/`](book/) | The print book: its pages, cover and files for the printer |
| [`outputs/web/`](outputs/web/) | The built site, with web-sized copies of the images in `img/`; each image's credit and license is on its page |
| [`outputs/timeline.md`](outputs/timeline.md) | Generated text timeline (also `timeline-no-prologue.md`) |
| [`PROMPTS.md`](PROMPTS.md) | Running log of the prompts that drive the project |

## Building it

You rarely need to here: after every push, GitHub builds the site, commits the pages, publishes [a preview](https://kalinr.github.io/history-of-spaceflight/) (kept out of search engines) and uploads what changed to kalinflash.com. In a fork, turn on GitHub Pages with "GitHub Actions" as the source and it does the same for you, except for the upload, which needs [your own server's login](docs/automation/upload.md).

By hand, after `pip install -r requirements.txt`:

- `python3 scripts/build_text.py` writes the text timeline. Add `--emoji` for flag emoji (they show as letters on Windows), `--check` to validate only, or `--output book` (or any output name) to see exactly what one output will include.
- `python3 scripts/build_web.py` writes the site into `outputs/web/`, ready for any web host; `--out DIR` puts it somewhere else. Without the pictures in `outputs/web/img/`, pages link to the originals on their own sites. For newly picked pictures, run `python3 scripts/fetch_media.py` first.
- `--draft` writes a private preview to the gitignored `build/web-draft/` that also shows images whose license isn't cleared yet; drafts never go in the repo.

## License

Everything written for this project (the timeline text, the data, the scripts and the docs) is dedicated to the public domain under [CC0 1.0](LICENSE). Fork it, change it, sell it, build on it: no permission or credit needed, though credit is always appreciated.

To the extent possible under law, Kalin Ringkvist has waived all copyright and related or neighboring rights to History of Spaceflight. This work is published from: United States.

Some things here aren't ours to give away, and keep their own terms:

- **Images and video** listed in each event's `media` field belong to their creators. Each entry records its credit and license; most are public domain (NASA) or Creative Commons, and a few are marked `unknown` because we haven't traced them. Check the entry before reusing one.
- **Short quotes** in `quotes` and `moments` belong to the people and publications quoted, credited there or in `sources`.
- **Fonts** in `web/static/fonts/` (Jost, Source Serif 4) are under the SIL Open Font License; **flags** in `web/static/flags/` are from flag-icons (MIT) and Wikimedia Commons (public domain). Their license files sit beside them.
- **The music** for the video, *Icarus* by Monkey3, is copyrighted and not covered by CC0. Its use here is arranged separately; a fork would need its own permission.
