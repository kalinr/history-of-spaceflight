# Pictures that open on the page (site review, block 4), 2026-12-28

A click on a picture on an event page used to leave for a bare image file. Now it opens over the page, as the videos do: as big as fits, with its
caption, credit, license, Source link and "License unknown" tag, a small "Image file" link for saving, and "3 of 8" with arrows. The main picture
comes first, then the gallery in order. Kalin sees it in a private preview before it goes live.

**Closing:** Escape, the X, a click outside the picture, or the browser's Back button. **Moving:** arrows, arrow keys, swipe; it goes round, like the videos.

**How it works**
- `web/static/picture-viewer.js` and `.css` hold the viewer. `site.js` ("Pictures") fetches them when a pointer or the keyboard first reaches a
  picture; their versioned addresses are on the page (`viewer-files` in `event.html`). Together 12 KB, 5 KB compressed. `site.js` grew by 2 KB.
- Any `.pic a.frame` on an event page belongs to it. The words are copied from the page's own caption, so a change to the macros shows in both.
- It loads the file the link points to, the largest copy we have (up to 1600 pixels). The copy already on the page shows underneath until then.
  Only the next picture is fetched ahead.
- Three layouts: arrows at the sides on wide screens, at the bottom on phones and tablets, and everything beside the picture on a phone on its side.
- Without JavaScript, on Ctrl/Cmd-click or middle-click, or if the viewer can't load, the link opens the file as before.
- A picture that can't load shows the page's own note with a link to the original. If only the large copy fails, the page's copy stays.
- It stays shut while edit mode or "Suggest an edit" is on, and E does nothing inside it.

**Choices**
- **Closing goes back to the picture that was clicked,** not the last one shown. The main picture is at the top and the gallery far below, so
  anything else would lose the reader's place in the story. (The videos go to the last one played; they share one row.)
- **The Back button** works through a history entry at the same address, which holds the picture's number. Closing any other way removes the entry.
  Reloading, or coming back from a Source link, opens the same picture again.
- **Small pictures** grow to 1.5 times their real size at most. Eighteen are under about 250 pixels wide, so they open smaller than the gallery
  shows them, which stretches them to its column. The number is in `picture-viewer.css` (`1.5px`).
- **"Image file", not "Full size":** our copies are at most 1600 pixels, and the original is behind Source.
- One X and no second Close button, to leave the room to the picture.

**Tested** in Chromium at 1280x800, 1920x1080, 768x1024, 390x844 and 844x390: the longest caption and credit (Stephan's Quintet), a panorama, a tall
and a 153-pixel picture, one without a gallery, blocked and slow files; keyboard, touch, turning the phone while it's open, Back to the same spot
on the timeline, edit mode, Suggest an edit, the video pop-out, printing, less motion, from disk and in a sandboxed frame.

**Not tested:** a real phone (pinch zoom, Android's Back gesture), Safari, Firefox, a screen reader.
