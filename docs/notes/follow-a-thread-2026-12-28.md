# Following a thread, 2026-12-28

Block 3 of the site review. The Threads page says "Follow one from its first step to the latest", but Earlier and Later always went by date.

**What a visitor sees**
- Coming to an event from a thread's page, the end of the page offers "Previous in Who gets to go" and "Next in Who gets to go", with the date, title and picture as before. Following them stays in the thread.
- Under them, **Go by date** swaps back to Earlier and Later on the spot.
- A line above the date says where they are: "Who gets to go, 6 of 49", which goes to the thread's page at that event. **Leave thread** beside it.
- At the thread's first event, "Start of the thread: See all 49 events". At its last, "End of the thread: Pick another thread".
- The sidebar's Threads links, and that line, land on this event in the thread's list, with its dot in orange.
- Any other visit to an event page is as it was, apart from those sidebar links.

**How it works**
- The thread is in the address: `?thread=who-gets-to-go`. Thread pages add it to their event links (`thread` in `_macros.html`, `timeline` and `row`). The canonical link leaves it out. A thread that doesn't exist, or that the event isn't in, is ignored.
- `build_web.py` (`follow`) works out an event's place in each of its threads, and `event.html` writes a line and a `nav.neighbours` for each, all hidden (the nav by the div around it, so a browser still holding the last `style.css` doesn't show them all). A small script right after the lines shows the right one before the page draws, so nothing jumps. `site.js`, "Following a thread", then swaps the navs. No page parts are built in JavaScript, and hidden pictures aren't downloaded.
- Size: about 1.5 KB more per thread an event is in (0.4 KB compressed). An event page averages 24 KB, 1.8 KB of it this.
- Without JavaScript, Earlier and Later show, as before.
- Rows on thread pages have the event's id (`/threads/who-gets-to-go/#1963-06-16-tereshkova-vostok-6`) instead of the timeline's year (`#y1963`), which nothing linked to there. Those pages arrive at the event at once instead of scrolling down to it.
- `site.js` part 2 (pages opened from disk) now copes with a `?` in a link.

**Choices that are easy to change**
- The sidebar's Threads links skip the thread's title and description, since they land partway down. To go to the top instead, drop `#{{ ev.id }}` in the Threads row of `event.html`.

**Checked** in Chrome: every thread walked from first event to last and back by clicking only those links, visiting exactly the thread's events in order (12 threads); unknown and wrong threads; events in three threads; future events and an anniversary; Back to the same spot from a thread page and from the timeline; keyboard; edit mode and Suggest an edit inside a thread; no JavaScript; opened from disk; 1280 and 390 pixels, light and dark.

"Go by date" makes the page about 50 pixels shorter, so at the very bottom of a page the view shifts by that much.

**Not tested:** Safari, Firefox, a real phone, a real screen reader.
