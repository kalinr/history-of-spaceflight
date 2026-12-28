# Event pages that open like the book (2026-12-28)

Kalin: "in the generated PDF books you've arranged the images around in ways that make them look pretty decent. Could we experiment with doing something like that on the web pages themselves? we still want all the information and all the images though". After a preview (https://claude.ai/artifact/PVgUKaKmY5hHMQubYD7XDp): "I think this is a big improvement. Let's implement this for all the pages. do what you think is right for the horizon".

The first screen of every event page (the "opening") is now one composed page, like a spread in the book. Before, every page was words left, one picture right, on black.

## How it works
- `scripts/openings.py` (run by `build_web.py`) looks at each event's pictures: shape, size, faces, how dark they are, where they're quiet. It lists the layouts they allow and picks the one that cuts least, shows most and differs from the last few pages. It also picks the page's color (below).
- `web/templates/_opening.html` and `web/static/opening.css` draw it. A page is 70 units tall and 144 wide, and a unit is about 8 px, less on smaller screens, so what fits in the script's sums fits on the page. Under 1100px wide, everything stacks: main picture, words, the other pictures.
- **It keeps to the site's margins** *(Kalin, the same afternoon)*: pictures and words line up with the logo above and the text below, 1,160 px across at most, and only the page's color runs to the window's edges. For its first hour it filled the window: "I don't like how the main top part of the page is widescreen but the rest of the page and site is centered." Phones keep the main picture edge to edge.
- Pictures not on the first screen are under "More pictures", whole, as before. Every picture is on the page once, and first-screen ones open whole in the picture viewer.
- **A page keeps its layout** until its own pictures or its entry in `data/openings.yaml` change. The build remembers them in `outputs/openings.json` (GitHub's build keeps it; don't commit it by hand). Without that, dropping one event changed 318 other pages; with it, none. To lay every page out afresh, raise `EDITION` in the script.
- `openings: false` in `web/site.yaml` brings the old pages back.

| Layout | What it is |
|---|---|
| side, side2, print | one picture the full height of the page; a second under the words, or laid over the seam |
| sky, sky2 | a picture with black around it, melting into a black page |
| full, full2 | one picture filling the whole space, the words in the picture's quiet side |
| mosaic | a wall of three to five pictures, barely cropped |
| strip, film | a row of pictures across the page, or two rows |
| said | a quotation set large |
| framed | the whole picture with a margin around it, for small ones; and for the lost crews |

## Changing a page
`data/openings.yaml` sets any page by hand: layout, pictures, color, side, crop, a big word, the crew's names. The options are explained at the top of the file. When Kalin asks for a change to a page's first screen (in a chat, or as a note in edit mode, which has two new quick notes for it), it goes there. 21 pages are set by hand so far, some with the book's own big words.

After adding pictures, run `scripts/picture_faces.py` so crops keep off the new faces, and commit `data/picture-faces.json` with them. If it's skipped, the crop is a good guess.

## Color *(Kalin, the same day)*
**Every page has a color, a dark, quiet shade of its own pictures' main color,** fading in from the header's black and out into the page below. It took three tries:
1. 83 pages had a block of color, and most just took turns. Kalin liked the blocks but asked what they meant and whether they'd distract. Mostly nothing: 27 matched their picture.
2. Only colors that came from the page's main picture, deep, on 41 pages, with the fade (his idea; https://claude.ai/artifact/M3Eug5tywkvNZSNBUbFPSE). He liked it less: "most pages are the same dark color, then the colored one is surprising, feels like you've gone somewhere else. I feel like they should either all have a color or none of them should".
3. All of them, in a softer shade, after clicking through 25 neighboring pages each way (https://claude.ai/artifact/Dbah7MyiyhuqKjvtKr8DcQ). Softer because deep colors tire over many pages in a row, and the photos should stay the brightest thing on the page.

| Background | Pages | When |
|---|---|---|
| A color | 194 | the main picture has one that covers an eighth of it, or else another picture on the first screen does |
| Gray | 71 | the pictures are black and white, or have next to no color; mostly the 1940s to 60s |
| Black | 83 | the picture is black at its edges, or fills the whole space |
| Gray | 19 | people died: never a color |

- The same in light and dark mode. `deep()` in `scripts/openings.py` makes the shade; its `light` and `strength` set how dark and how strong all of them are.
- `tone` in `data/openings.yaml` sets one page by hand: `black`, or a color like `"#a8281d"`, which comes out as dark as the rest. Only Tereshkova's red (the book's) is set that way.

## The horizon: gone from event pages *(Kalin, the same day)*
The curved blue edge stayed at first under the 83 black pages (Kalin had left it to Claude). Once every other page faded out, it looked overlooked: he asked if it was. Now black pages fade into the page below like the rest. The home page, Threads and the other pages with a black heading keep their horizon.

## Below the first screen *(Kalin, the same day)*
- **One color from the opening to the footer.** "More pictures" had a lighter panel, the videos a darker one, and a strip of page color showed between them. He likes the divider lines, so each section opens with one, all alike and as wide as the words and pictures (Kalin, a little later; some ran the full width of the window), and nothing else sets it apart. One rule in `style.css` draws them all, under "Under the story". "Read more" and Sources share one. In light mode the videos are on the pale page too.
- **Half the gap** between the captions and "What they wanted": about 104 px, from about 207 (`--out` and `.has-opening .event-grid` in `opening.css`).
- **A short fade into the black footer,** 64 px, on every page of the site (`.colophon` in `style.css`).

## Checked
- All 367 pages at seven or so sizes, 360 to 1920 px wide, by measuring: no words over a neighboring picture, nothing wider than the screen, everything inside the margins.
- The same pictures, words and main picture on every page as before.
- Chrome, Firefox, and WebKit (Safari's engine) place everything the same. Phones were only simulated.
- Edit mode, Suggest an edit, the picture viewer, dark mode and printing (rewritten: words, then the pictures small and whole).

## Not done
- Picking a layout from edit mode itself; notes to Claude work.
- The timeline and thread pages are unchanged.
