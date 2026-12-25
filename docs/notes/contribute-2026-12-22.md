# Two-row header, Downloads, Contribute and "Suggest an edit", 2026-12-22

Kalin asked whether the downloads deserve a page of their own, wanted the feedback link to invite more than problem reports, and worried about the number of links in the header. He picked the two-row header from three mockups (two rows, one row, labeled groups), with the link to KalinFlash.com kept.

**Header** (`web/templates/base.html`, `style.css`)
- Big row: Timeline, Threads, Right now, This week, Calendar, Card game. Small, top right: For teachers, Downloads, Contribute, then KalinFlash.com after a divider.
- The rows differ in size and brightness on purpose, so the second doesn't look like links that ran out of room.
- 107px tall (was about 60). At 760px and narrower (was 720) everything folds behind the Menu button as one list. The width is in both `style.css` and `site.js`.

**Downloads** (`/downloads/`): the text, CSV and JSON for anyone, with questions to ask an AI app, the text by decade, and what may be reused. The files stay at their old addresses (`/teachers/text/`, `/data/`), and the teacher page keeps its own list *(until 2026-12-25, Kalin: now one sentence with a link here)*. *(Shortened the same evening: no questions, no section on more to take; see `get-to-the-point-2026-12-22.md`.)* The page describes the data for dataset search engines (schema.org); that only counts once `noindex` is off.

**Contribute** (`/contribute/`): six things to send, how to suggest an edit, what helps, the pictures of people the book's events still need (from the `wanted` items, by era), and what happens next. "What happens next" promises what `docs/automation/feedback.md` does; keep them in step.

*Shortened the same evening (Kalin, from edit mode: "over-explaining a lot. we don't need all these links"):* the six tiles are two short paragraphs and one "Send a note" button, which opens the form with nothing filled in; the "Suggest an edit" steps stay, with fewer words; the intro, "What happens next" and the GitHub paragraph are Kalin's wording; the paragraph about leaving an email is gone (the form's own help text still says it). The footer on every page is Kalin's wording too, with its links kept ("open data" goes to Downloads).

**Suggest an edit** (`web/static/suggest.js`, `suggest.css`; loaded only when pressed, or with `?suggest`, `?suggest=fact`, `?suggest=picture`)
- Edit mode wasn't opened to readers: it has tiers and notes for Claude, and its edits end up on the clipboard, never sent.
- A reader edits one piece, and the Google Form opens in a new tab with the page, the old and new words, the reason and the source filled in. Nothing is sent until they press Submit there. Nothing is stored.
- An address over 7,000 characters (long text, or non-Latin letters, which take six or more characters each) is too long to fill in, so the text is copied to paste instead. A 7,130-character one was tried on the real form and arrived whole.
- Without JavaScript the button is a plain link to the form.

**Contributions are CC0**: said on the Contribute page and in the panel. Kalin added it to the form's description the same day, with three new choices: "Better wording", "A new fact or story" and "A picture to add".

**Checked:** 390, 770, 1000 and 1440px wide with no sideways scrolling; the whole suggest flow at each; edit mode still works; no script errors. No form answers were submitted.
