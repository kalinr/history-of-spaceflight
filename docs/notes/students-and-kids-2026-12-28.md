# Students and kids, 2026-12-28

Block 6, the last of the site review plan (Kalin: "sure, go ahead").

## "Cite this page"

One line under every event's sources, with a Copy button: "Star Trek premieres." History of Spaceflight, Kalin Ringkvist, updated 25 December 2026, www.kalinflash.com/... Accessed 28 December 2026.

- The order is MLA's, for a page with no named author: title, site, publisher, date, address. Kalin is there as the publisher, since the site says Claude wrote it. If he'd rather be the author, it's one line in `event.html`.
- "Accessed" is the reader's own day, added by `site.js`. Without JavaScript the line has no "Accessed" and no button.
- **"Updated"** is the day the page's words, sources or pictures last changed. Each build compares a fingerprint of those with the last committed `outputs/page-dates.json` and keeps the date if it's the same (`scripts/page_dates.py`). A changed video, neighbor or design doesn't count. The first dates came from Git's history: 219 of the 366 pages last changed before 28 December.

## Kids

- **A "For kids" set of 40 events** (`data/kids.yaml`), picked by Claude: ones a nine-year-old would enjoy from the title and first picture alone (Ham, the smuggled sandwich, golf on the Moon, space lettuce, Pluto's heart). Leaving out hard topics wasn't enough by itself: it still played the N1's explosion and Apollo 15's memorial.
- An event that gets a content note or leaves the web drops out of the set by itself.
- **The link:** `/slideshow/#set=kids&each=1&pace=10&hard=1`: one picture each, ten seconds, about 7 minutes, opening on "Let's Go!", what Gagarin said at liftoff. It's on the slideshow page and on For teachers, which now also says the slideshow and trivia can leave out hard topics.
- The set is also in the book builder, the printable cards and the lesson builder.
- The titles are still the site's own, so some words are hard for a young reader. Rewriting them for kids would be a job of its own.

**Checked** in Chrome, wide and phone, light and dark: both links, all 40 slides, copying, printing, no JavaScript. **Not checked:** Safari, Firefox, a real phone or TV, or with a child.
