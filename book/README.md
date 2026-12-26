# The print book

`python3 book/build.py` makes `build/book/book.pdf` and a preview of every spread. `data/book.yaml` says which events go on which page (`python3 scripts/book_plan.py` prints it). Each `pages_*.py` places a batch of pages by hand, in inches; `build.py` finds the files by name. All words come from the event data.

## Laying out a batch

Every event page (9 to 143) is drafted since 2026-12-25; these are the steps for redoing some. The numbers are from the last batch.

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
- Starman (page 121) is only 1920 x 1080 at its source, about 98 dpi at full page, and Vikram on the Moon (page 131) is 1125 px, about 136 dpi. Look at both on the printed proof.
- Page 131 paints ISRO's logo out of the sky (`no_logo`), because India's open license doesn't cover logos.
- The opening pages (1 to 8, `pages_001_008.py`) take their quotes and notes from `data/book.yaml`, `opening`, because they aren't about one event. Their quotes shouldn't repeat any that an event page uses.
- The end (144 to 150, `pages_144_150.py`): the credits and index are made on each build from what's on the pages. Words are in `data/book.yaml`, `closing`; index entries in `data/book-index.yaml`. The build stops if an index entry is on no page, if a picture's license doesn't allow selling, or if a Creative Commons picture has no line in `closing`, `pictures`.
- The cover: `python3 book/cover.py`, a KDP hardcover sheet (sizes and NASA's rules for covers are in the file). It needs the two full-size pictures in `media/originals` (NASA's library: as08-14-2383 and NHQ202604010110). Amazon prints the barcode in the box at the lower right of the back.
- Cost, checked 2026-12-25 on KDP's help pages: $5.65 + 150 x $0.08 = $17.65 to print one in the US. The lowest list price allowed is that divided by the 60% royalty rate, about $29.42, where nothing is earned.
- The print file: `python3 book/tools.py originals`, then `python3 book/print.py` (three minutes) makes `build/print/interior.pdf`, 150 single pages with bleed, and lists soft pictures and words too near the edge. Always look at the pages it makes, not just its report. Where a picture has nothing past its edge, the last bit is its mirror image.
- Full-size pictures from Commons came through Kalin's browser on 2026-12-25 (`spaceflight-book-pictures.tar`, 288 MB, in his Downloads folder). A new workspace needs them again: copy that file in with the device bridge, `commons_relay.py ingest` it, and put each file in `media/originals/<event>/<name>` (`tools.py originals` lists the names it's missing). Three Flickr pictures stay on that list; their web copies are already full size.
- Still under 200 dpi with full-size files, because the originals are small: 23 pictures, listed by `print.py`. The softest at a large size are Starman (121, 98 dpi), Opportunity (100, 101), the Sputnik (15) and Vikram (131). Look at them on the proof.
- The site's web copies ignore color profiles, so a few look duller than the print (the space city painting's river is purple on the site and blue in the book). Not fixed on the site.
- On KDP since 2026-12-26: a hardcover draft in Kalin's account, not published. ISBN 9798156778270 (KDP's free one), premium color on white, 8.25 x 11 with bleed, matte. KDP's previewer found no problems with either file, and Kalin ordered a proof. New files go in on the draft's Content page (Kalin uploads the pages: Claude's Chrome tool takes 3.8 MB at most); processing took about 12 minutes.
- Before publishing: Kalin chose "This is a public domain work" for the rights question, since the words are CC0. KDP then may want "(Illustrated)" or "(Annotated)" in the title and a bulleted description, and may refuse public domain books that are free elsewhere (https://kdp.amazon.com/en_US/help/topic/G200743940). Ask KDP support first.
- The free version for screens (Kalin, 2026-12-26): `python3 book/screen.py` makes `build/screen/history-of-spaceflight.pdf`: facing pages as one wide page, the covers and page 1 laid out again to match, codes and index numbers as links, bookmarks, pictures at 150 dpi (about 40 MB). `--publish` copies it to `web/book/`; commit that and the site build puts it at `/book/`, linked from the book page (`scripts/book_maker.py`). It doesn't update when the data does: publish again after changes to the book, but not for every small one, since each version stays in the repo's history. It needs the full-size pictures, like the print file.
