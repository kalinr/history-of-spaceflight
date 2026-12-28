# The slideshow (Kalin, 2026-12-26)

Claude suggested it when the full screen button came off This week; Kalin: "I love that slideshow idea [...] customizable similar to how the book builder works".

`/slideshow/` (header, Events) plays the timeline's pictures full screen, for a TV or a classroom. The screen on the page is the show
itself, playing small as a preview; "Full screen" makes the same element fill the display, from the picture it's on.

**Choices:** the events (the book builder's sets, how many, add or remove any), pictures of each, an opening title, how long each stays
(3 seconds to a minute, or reading time, by the length of its words), words (titles and stories, titles only, none), shuffle, movement, loop,
QR codes, leaving out hard topics. They're kept in the address after the #, so "Copy a link to this show" opens the same show anywhere.

**How it works** (`web/static/slideshow.js`)
- Its data is `book/events.json`, which `book_maker.py` writes, so a change to that file's fields has to suit both pages. Up to eight
  pictures an event; none that are restricted, unlicensed or "no derivatives".
- The first picture of an event has its teaser; the others have their captions. The credit always shows, because many licenses need it.
- Layout goes by shape (`lay()`): a picture near the screen's shape fills it, a tall one stands beside its words, a wide one sits above
  them (nearly all do on an upright phone). Pictures under 800 pixels wide aren't stretched to fill. Words shrink if they'd run too tall.
- A picture that fills the screen drifts across the part that was cropped, ending at the top, where faces usually are. The lost crews'
  pictures hold still. Movement is off for people whose device asks for less motion.
- Space, arrows, Home and Esc, a presenter's clicker (PageUp, PageDown), swipes. The controls and pointer hide after 2.5 seconds, and the
  display is kept awake where the browser allows it.
- iPhones can't make a page full screen, so there it fills the browser's window.

**Tested:** all 1,822 slides of the whole timeline at six screen sizes: no words cut off or over a neighboring picture. Playing, pausing,
the end, reopened links and closing, in Chromium only; not Safari, Firefox or a real TV, iPhone or clicker.

**Same day, from Kalin's notes:** "How many" starts on "All of them" (it was "Up to 24"). Most sets have more than 24 events, so the line with the
number of events, pictures and minutes hardly changed from set to set and looked stuck; he had it taken out, then put back with this. That night: "Start" became "Full screen" (carries on from the same picture) and "Restart", since the
preview is already playing; 3 seconds is a choice, and 5 is the default (it was reading time). Quick pictures drift less far.
Then "Titles only" became the default, since nobody can read a story in 5 seconds. The show was black on Kalin's phone after that update: a saved copy
of the old script ran with the new page. Scripts and styles now carry a version in their address (`version()` in `build_web.py`).

**2026-12-27, from Kalin:** one full screen button in the player's lower right corner, on and off, as video players do; no X, no button for it below,
and no Restart in full screen, where it could be hit by accident. A tap that wakes the hidden controls doesn't press them.

**2026-12-28** (site review, which Kalin approved): "Play full screen" is also a button with words under the preview, because the corner's icon was easy to
miss. The icon stays, as the way out of full screen.

**Later, if Kalin wants them**
- [ ] An AI's recipe, as the book builder has: chapters and words rewritten for an audience.
- [ ] Music (the reader's own file), and "this week's anniversaries" as a set.
- [ ] Links to it from For teachers and the thread pages.
