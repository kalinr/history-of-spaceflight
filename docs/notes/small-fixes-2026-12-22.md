# Four small fixes, 2026-12-22

*(Kalin: "Sure, make those four fixes", from a list of what was left to do.)*

## 1. Calendar feeds: edited events carry a new date

Every event used to carry one fixed `DTSTAMP` (19 December), so a strict calendar app could have ignored an edit. Now `scripts/calendar_feed.py` gives each event the date its own text last changed (`DTSTAMP` and `LAST-MODIFIED`), by comparing it with the last committed `.ics`. Unchanged events keep their date, so the files still change in Git only when an event does. The first build restamps every event once, which also covers edits made since the 19th. The build-your-own download (`calendar.js`) uses the moment it's made.

Checked: both feeds parse and hold the same number of events as before (152 and 323); a repeat build restamps nothing; an edited title and a new event get the new date. Not checked: a real calendar app.

## 2. Text said twice on one page

Batch `2026-12-23-045654-claude`, so "What changed" shows the old text. Kalin's rule held: no fact leaves a page.

- **Moment dropped, already in the goal or cause:** Pale Blue Dot (the 1981 request), Hubble Deep Field (Williams's own telescope time), Inspiration4 ($250 million), Amos-6 (the helium bottles; tier 2, so text timeline only).
- **Dropped after its one new detail moved over:** Alcântara ("each team judged its own task as low-risk", now in the cause), Chang'e 6 (the Pakistani satellite was released near the Moon, now in the goal).
- **Trimmed:** Starliner's cause (the five thrusters are in the moment), Parker's moment (the 1958 prediction is in the goal), Skylab 2's "Why it mattered" (the launch damage is in the cause), Voyager 1's "Why it mattered" (2018 and 1980 are said elsewhere on the page).
- **Left alone:** the second N1 and Pioneer 10 at Jupiter. They retell a neighboring event, but that event is text-only, so on the web this is the only page that tells it.

## 3. Edit mode stays off paper

Print rules at the end of `web/static/edit.css` hide the tray, panels, tags, outlines and highlights on every page. Checked by printing an event page and the teacher page with edit mode on.

## 4. Bangabandhu-1

"Bangladesh launches its first **communications** satellite". The country's first satellite of any kind was BRAC University's 1 kg BRAC Onnesha, in orbit from 7 July 2017.
