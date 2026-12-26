# The print book

`python3 book/build.py` makes `build/book/book.pdf` and a preview of every spread. `data/book.yaml` says which events go on which page (`python3 scripts/book_plan.py` prints it). Each `pages_*.py` places a batch of pages by hand, in inches; `build.py` finds the files by name. All words come from the event data.

## Laying out the next batch

1. `python3 book/tools.py info 114 143` and `sheets 114 143`: the words and pictures for those pages. Look at the sheets, then `big` for any picture you want to crop.
2. Write `book/pages_114_143.py` (copy the shape of the last one), ending with its `SPREADS` list.
3. Build, then `python3 book/tools.py overlap 114` and `look 114 143`. Look at every spread and fix what's wrong before Kalin sees it.
4. `python3 book/tools.py licenses`: the book will be sold, so no non-commercial or unknown licenses.
5. Send Kalin the PDF at `/mnt/user-data/outputs/History of Spaceflight book pages.pdf` (same name each time), then commit, push, and update the Layouts line in `docs/PLAN.md`.

## What Kalin has liked (pages 9 to 87, 2026-12-25)

- The rules in `docs/book-sample/README.md`: pictures decide the layout, never the same one twice in a row, year top left, QR code top right, little text, nothing important across the fold, no words or codes on faces.
- One idea per page that makes someone stop: a huge word ("Seagull", "Poyekhali!"), one line alone on a dark page, Earth upside down, a ring around the pale blue dot.
- Color. Black only where the picture is already black.
- Lost crews get plain gray pages (`QUIET`) with the names set large.
- The human moments, with the smaller true detail over the general one.

## Known limits

- Drafts use the web copies of pictures, so big ones look soft. For print, `python3 scripts/fetch_media.py --originals` first.
- Claude can't download photos of public figures from the web, even when asked. Pictures already in `outputs/web/img/` can be used.
- Still to do after the event pages: opening pages (1 to 8), back pages (credits, index), a print file of single pages with bleed.
