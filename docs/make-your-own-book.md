# Make your own book

Any list of events from the timeline can become a picture book. The site does it at `/book/make/`; this
page is for changing how it works, and for coding AIs. *(Kalin, 2026-12-26.)*

## Make one from the command line

```
pip install -r requirements.txt playwright       # and Chrome or Chromium
python3 scripts/build_web.py --out build/site    # again after any change to the data or the design
python3 book/make.py recipe.json my-book.pdf --look build/look
```

`--look` saves a picture of every page. Look at them before calling it done.

## The recipe

```json
{
  "title": "The Moon and Maya",
  "subtitle": "Optional",
  "dedication": "Optional, on the first page",
  "paper": "letter",
  "words": "full",
  "sell": false,
  "cover": "1968-12-24-apollo-8-earthrise",
  "events": [
    "1968-12-24-apollo-8-earthrise",
    {"chapter": "Landing", "text": "An optional line"},
    {"id": "1969-07-20-apollo-11-moon-landing", "title": "Our title", "text": "Our words", "note": "A family note", "pages": 2}
  ]
}
```

- Event ids are in `data/events/*.yaml` and on the site in `data/events.json`. Only `title` and `events` are needed.
- `paper`: `letter` or `a4`. `words`: `full` adds as much of the event's story as fits; `short` keeps to the lead and a quote.
- `text` replaces all of the event's words; a blank line starts a paragraph. The credits page then says some words were rewritten.
- `cover`: the event whose picture goes on the cover. Without it, one is picked.
- `pages`: 2 asks for a page of pictures facing the words, 1 rules it out. Without it, the biggest stories get one now and then.
- `contents`: false leaves out the table of contents. `codes`: false leaves out the QR codes.
- `sell`: true leaves out pictures whose license doesn't allow selling.

## How a page gets made

`web/static/book-layout.js` does it, in the browser:

1. Each layout in `LAYOUTS` says whether it can use the event's pictures, and what it costs: how much it cuts off them, whether the
   last pages looked the same, and whether a color page is due.
2. The cheapest one where the title, lead and captions fit wins.
3. More of the story goes in while it fits: a quote, what they wanted, moments, why it mattered.
4. Leftover room goes to a taller picture, another picture under a short column, then larger words.

Text is measured on the page itself, so nothing spills. A lead that's far too long for one page is reported under the buttons.

| To change | Look in |
|---|---|
| Layouts, or which one wins | `LAYOUTS` and `fillPage` in `web/static/book-layout.js` |
| Type, colors, spacing | `web/static/book-maker.css` (`tone-*` are the page colors) |
| Paper sizes | `PAPERS` in `book-layout.js`, and the form in `web/templates/book_make.html` |
| The ready-made starts, favorite covers, the AI prompt | `data/book-maker.yaml` |
| What each event sends to the page | `record` in `scripts/book_maker.py` |

## Rules worth keeping

- The words are public domain (CC0). Each picture keeps its own license, so keep the credits page. Pictures with an unknown license, or
  one that forbids changes, never reach the maker.
- Losses get quiet gray pages and keep the names of the people who died.
- Never make up a quote or a fact. Rewording for a young reader is fine; the codes on the pages lead to the originals and their sources.

This isn't how the printed book is made: its pages are placed by hand, in `book/pages_*.py` (see `book/README.md`).
