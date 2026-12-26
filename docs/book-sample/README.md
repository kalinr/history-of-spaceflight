# Print book: sample spreads and style

**The events are chosen (Kalin, 2026-12-25): see `data/book.yaml` for the page order and sizes.** The real pages are being laid out in `book/` (since the same night), in this style.

**Parked (Kalin, 2026-12-23).** He called the sample designs "fantastic". Come back to this
after he has finished finding pictures and has made another pass on which events belong in the book.

Six two-page spreads, seven events. Previews: `spread-1.jpg` to `spread-6.jpg`. The PDF isn't in
the repo; `fetch_images.py`, then `build_sample.py`, makes it again in `build/book-sample/`.

| Spread | Layout | Events |
|---|---|---|
| 1 | Full page and story, with a cut-out | Gagarin |
| 2 | Overlapping cluster | Apollo 8 |
| 3 | Film strip | Apollo 13 |
| 4 | Edge to edge | Blue Marble |
| 5 | Two events, facing | Mariner 10, Apollo-Soyuz |
| 6 | Quiet page, for the lost crews | Challenger |

## The style as drawn
Kalin approved the look as a whole. The rules below are Claude's, worked out while making it.
- The pictures decide the layout. Never the same layout twice in a row.
- What stays the same: Jost and Source Serif 4 (the site's fonts), the year at the top left,
  a QR code to the event's page at the top right, small captions.
- Black pages: keep them for pictures that are black already, and use color or paper elsewhere. Kindle
  Direct Publishing charges by the page, not the ink, but big blacks can scuff and thin white words can
  fill in, so white captions are set a little heavier. Order a printed proof before publishing.
- Overlap over black sky or empty ground, never over a face. Cut-outs and round shapes (the
  Vostok panel, Venus, the mission patch) overlap better than rectangles do.
- Little text: title, teaser, and one moment or quote, all from the data.
- Nothing important across the fold.

## Page shape
- One page is **8.25 x 11 in, upright**. The sample shows two facing pages side by side, 16.5 x 11 in,
  which is how the open book looks.
- Kalin first read the sample as a horizontal book, and likes it that way. The open book already
  looks like this. **To confirm with him when this resumes.**
- KDP (checked 2026-12-23): 8.25 x 11 is its largest hardcover; custom paperbacks go up to 8.5 in wide, so it
  can't print a large horizontal page. It takes single pages, not spreads, so the print file has to be
  split at the fold. Blurb does list horizontal photo books (10 x 8, 13 x 11 in).

## When this resumes
- [ ] Confirm the page shape and the printer.
- [ ] Settle "PDF vs print book" (`docs/notes/open-questions.md`). Claude's suggestion: one design, free as
      a PDF and sold at cost on paper. It would replace Phase 4's one-page-per-event rule.
- [ ] A short book text for events whose teaser is too long for their layout (Challenger's was).
- [ ] Have the build suggest a layout per event from its pictures, with a way for Kalin to override it.
- [ ] 0.125 in bleed at the outer edges, single pages, picture credits, the made-with-Claude note.
- [ ] Add the icicle photo in spread 6 (NASA 51L-10147) to Challenger's pictures; it isn't in the data.
- [ ] Pictures big enough to print. On 2026-12-22, of 165 book events, 86 had one sharp enough for two
      pages (200 dpi), 18 had only small ones, and 8 had none that can be printed. *Since 2026-12-25,
      `python3 scripts/book_plan.py --pictures` lists the ones too small for the size they're given.*
