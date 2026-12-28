# Event pages that open like the book (2026-12-28)

Kalin: "in the generated PDF books you've arranged the images around in ways that make them look pretty decent. Could we experiment with doing something like that on the web pages themselves? we still want all the information and all the images though". After a preview (https://claude.ai/artifact/PVgUKaKmY5hHMQubYD7XDp): "I think this is a big improvement. Let's implement this for all the pages. do what you think is right for the horizon".

The first screen of every event page (the "opening") is now one composed page, like a spread in the book. Before, every page was words left, one picture right, on black.

## How it works
- `scripts/openings.py` (run by `build_web.py`) looks at each event's pictures: shape, size, faces, how dark they are, where they're quiet. It lists the layouts they allow and picks the one that cuts least, shows most and differs from the last few pages. It also picks the page's color.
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
| said | a quotation set large on a colored page |
| framed | the whole picture on a colored page, for small ones; on gray for the lost crews |

## Changing a page
`data/openings.yaml` sets any page by hand: layout, pictures, color, side, crop, a big word, the crew's names. The options are explained at the top of the file. When Kalin asks for a change to a page's first screen (in a chat, or as a note in edit mode, which has two new quick notes for it), it goes there. 19 pages are set by hand so far, some with the book's own big words.

After adding pictures, run `scripts/picture_faces.py` so crops keep off the new faces, and commit `data/picture-faces.json` with them. If it's skipped, the crop is a good guess.

## The horizon (Kalin left it to Claude)
The curved blue edge stays wherever a page ends in black: the black pages and the edge-to-edge pictures. Colored and off-white pages end in a straight edge of their own color, because a blue glow under gold or red looks like a mistake.

## Checked
- All 367 pages at seven or so sizes, 360 to 1920 px wide, by measuring: no words over a neighboring picture, nothing wider than the screen, everything inside the margins.
- The same pictures, words and main picture on every page as before.
- Chrome, Firefox, and WebKit (Safari's engine) place everything the same. Phones were only simulated.
- Edit mode, Suggest an edit, the picture viewer, dark mode and printing (rewritten: words, then the pictures small and whole).

## Not done
- Picking a layout from edit mode itself; notes to Claude work.
- The timeline and thread pages are unchanged.
