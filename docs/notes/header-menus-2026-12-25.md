# One-row header with two menus, 2026-12-25

Kalin still didn't like the menu after the two-row header of 2026-12-22, and proposed grouping it: ten links become five items on one row. He approved a clickable mockup.

**Changed 2026-12-27 (Kalin):** "Games & downloads" is now **Stuff**, and Calendar and Slideshow moved into it from Events. Events: Timeline, Threads, Right now, This week. Stuff: Card games, Slideshow, Picture book, Calendar, Data downloads (that order is Claude's; those two labels lowercased the same day, Kalin). The first version was:

- **Events:** Timeline, Threads, Right now, This week, Calendar
- **Games & downloads:** Card games ("Card game" until later the same day; Kalin: "there's technically more than one"), Downloads (Trivia when that page exists)
- **For teachers**, **Contribute**, and **KalinFlash.com** after a divider

**Names.** "Games & downloads" was Claude's suggestion for Kalin's "Free stuff" (the whole site is free, so that name didn't say what's inside). "Events" is Kalin's choice over Claude's "Explore". Calendar moved from Kalin's second group to the first, as in the mockup he approved.

**How it works** (`web/templates/base.html`, `style.css` "masthead", `site.js` "The header's menus")
- Menus open on a click or tap, never on hover, one at a time. Escape, a click elsewhere, or tabbing past the last link closes them. The site's name still goes straight to the timeline.
- The current page's link is underlined, and so is the name of the menu it's in.
- At 900px and narrower (was 760) everything is behind the Menu button, with the two names as headings and all the links showing. The width is in both `style.css` and `site.js`.
- Without JavaScript the links sit out in the row after their group's name.
- 68px tall (was 107).

**To add a page:** put it in `nav_events` or `nav_stuff` in `base.html`.

**Checked:** 13 widths from 320 to 1440px, always one row; mouse, keyboard and edit mode; no script errors.
