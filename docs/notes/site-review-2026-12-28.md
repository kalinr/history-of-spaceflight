# Site review: findings and plan (2026-12-28)

Claude went through the live site as ten kinds of visitors, on desktop and phone sizes, and checked all 401 pages automatically. Kalin liked every idea, with one change (the header link stays) and one question (Margaret Hamilton, below), and asked for a plan to start on the next day.

**What it found:** the writing, pictures and tools are strong; finding things is the weak spot. Someone looking for one event scored the site 4 out of 10, a trivia host 9, most others 6 to 8. The scores are Claude's judgment, not real visitors'.

Each block below is about one chat's work. Do them in order unless Kalin says otherwise. A push goes live, so where it says **show Kalin first**, send him a private preview before pushing.

## 1. Quick fixes

*Area: `web/`, `scripts/`, `README.md`, one line in `data/threads.yaml`.* **Done 2026-12-28;** how it works and how it was tested: `docs/notes/quick-fixes-2026-12-28.md`.

- [x] **"Every one of them is named" isn't true.** Plesetsk 1980 names none of its 48 dead, and the Baikonur 1960 page names one of more than 90. Make The fallen's `description` in `data/threads.yaml` "The people who died reaching for space."
- [x] **Our own "page not found".** A wrong address under `/spaceflight/` gets the WordPress blog's error page.
  - Build a `404.html` with links to the timeline, threads and (once it exists) search. It can be served at any depth, so its links and assets need full addresses. GitHub Pages picks up the same file by itself.
  - Add a `.htaccess` in the spaceflight folder with `ErrorDocument 404`, and `RewriteEngine On` so WordPress's rules in the folder above don't catch the address first. **A mistake in this file can take the whole section down:** wrap it in `<IfModule>`, and check the live site right after the upload.
- [x] **Old addresses.** Send these four, which now give the error page, to their decade on the timeline (Suncatcher's to `future-orbital-data-centers`): `1984-10-30-commercial-space-launch-act`, `1990-12-08-galileo-finds-life-on-earth`, `2024-02-21-varda-w1`, `2026-10-30-suncatcher-haiku`. Send `2026-11-14-starship-ship-catch`, still live from before the automatic upload, to `2026-12-22-starship-double-catch`. Keep the list in the repo, so taking an event off the web later adds a line.
- [x] **Printing an event page.** Sally Ride's takes seven sheets. Leave out Videos (its text prints in pale gray) and Earlier/Later, and keep each heading with what follows it.
- [x] **README.** It still says what the project "will become" and counts 328 web events, 41 with pictures. The footer sends every visitor there. Say what exists, with links, and that a full copy is over a gigabyte.
- [x] **"Play full screen" on the slideshow** as a button with words. Now it's a small icon in the preview's corner.
- [x] **Skip to content** on the home page should land on the first event. From where it lands now, that takes 102 presses of Tab.
- [x] **The "License unknown" tag** (33 event pages) is too faint: contrast 2.8 in dark mode and 3.9 in light, where 4.5 is the usual minimum.
- [x] **You're the editor** is slightly too wide for phones (414 pixels on a 390 screen).
- [x] **Source numbers** on event pages: drop them, since nothing in the text refers to them.

## 2. Finding things

**Done and live 2026-12-28** (Kalin's yes, from the preview); `docs/notes/search-2026-12-28.md`.

*Area: `web/`, `scripts/build_web.py`. **Show Kalin first:** it changes the header or the top of the timeline.*

- [x] **Search.** The home page is 366 events, about 240 phone screens. Many titles tell the story instead of naming the craft, so even the browser's own Find gets nothing for Rosetta, Mangalyaan, Apollo 14, Vostok 1, Freedom 7, Parker Solar Probe or STS-1.
  - Cover title, teaser, craft, people, country and year, from a small file written by the build and loaded on first use. `calendar.js` already ignores accents and case.
  - Give a search an address (`?q=krikalev`), so it can be linked.
  - Test with the seven names above, plus Krikalev, Gürragchaa and "1986".
- [x] **Names you can click.** 92 people are in more than one event. Link each name in the sidebar to a search for it, but only when it would find another event.
- [x] **One row on the home page** *(removed the same day, Kalin: it cluttered the page)* with three ways in, since everything below the cover links only to events. *Suggestion: This week, Threads, Trivia.* Keep it to a few words each.

## 3. Following a thread

**Removed the same day (Kalin):** he likes a thread as its own timeline, but not the previous and next on event pages, so Earlier and Later always go by date again. The code is in commit `10306581`, with its notes, if he ever wants it back.

*Area: `web/`, `scripts/build_web.py`. **Show Kalin first.***

- [x] Threads says "Follow one from its first step to the latest," but Earlier and Later go by date: in Who gets to go, Later leads to the thread's next event on 9 of 48 pages. When a reader comes from a thread, show that thread's previous and next, named ("Next in Who gets to go"), and keep the dates one click away.
  - Carry the thread in the address, and leave the canonical link as it is.
  - Done when you can go from a thread's first event to its last using only that link.

## 4. Pictures that open on the page

**Done and live 2026-12-28** (Kalin's yes, from the preview); `docs/notes/picture-viewer-2026-12-28.md`.

*Area: `web/`. **Show Kalin first.***

- [x] A click on a picture now leaves for a bare image file. Open it over the page instead, like the videos: big, with its caption, credit and source, arrows, swipe, Escape to close, and focus back where it was. Without JavaScript the link stays as it is.

## 5. Miles and kilometers, and small text jobs

*Area: `data/events/`, so this belongs to the chat that does pictures and edits.* **Done 2026-12-28;** `docs/notes/units-2026-12-28.md`.

- [x] **One rule for units** *(Kalin, 2026-12-28: kilometers first, miles in parentheses)*. In their main text 30 event pages use only miles, 40 use only kilometers, and none gives both. Artemis II is 252,756 miles on its page and 406,771 km on Right now.
  - *Suggestion: miles with kilometers in parentheses, since the site is written in American English and aimed partly at American teachers.* Leave quotes alone.
  - Cover feet, pounds and degrees too, and Right now, trivia, the cards and the lessons.
  - Run it as a Claude batch in the edit round, so "What changed" shows the old text. Add the rule to VISION, "House style".
  - The printed book takes its words from the same data and its pages are laid out by hand, so rebuild it and look for text that no longer fits before the next proof.
- [x] **Five pictures without a caption or description,** whose Source links go to a site's front page: TIROS-1, Transit 1B, Belka and Strelka, and two on Gagarin.
- [x] **Margaret Hamilton** *(Kalin, 2026-12-28: yes)*. She led the MIT team that wrote Apollo's onboard flight software. VISION names her as someone to bring forward, but she's on no event page. She isn't an event of her own; the natural place is one moment on Apollo 11, whose teaser opens "With alarms sounding" and never says why the landing could go on. Her software dropped the less important jobs and kept the landing going. She died on 30 September 2026, at 90 ([Boston Globe](https://www.bostonglobe.com/2026/10/08/metro/nasa-computer-programming-pioneer-margaret-hamilton-dies-at-90/)).
  - Check who designed which part before crediting it; it was a team's work.
  - The 1969 photo of her beside the printed code is well known; check its license.
  - A TED-Ed video about her is already in `data/videos.yaml`, unselected because the page is at its limit of six.

## 6. Students and kids

**Done and live 2026-12-28**; `docs/notes/students-and-kids-2026-12-28.md`.

*Area: `web/`, `data/teachers/`.*

- [x] **"Cite this page"** near the sources: a ready line to copy, with the date the page last changed.
- [x] **A kids' way in.** The slideshow and trivia can already leave out deaths and other hard topics. Make one ready link to a slideshow set that way. *Suggestion: on For teachers, and on the slideshow page itself.*

## Kalin's own

- [ ] **Link to the timeline from kalinflash.com's front page,** which doesn't mention it.
- [ ] **Tell search engines about it.** The domain's `robots.txt` lists only the WordPress sitemap. The simplest way is to submit `https://www.kalinflash.com/spaceflight/sitemap.xml` in Google Search Console.

## Decided

- **KalinFlash.com stays in the header** *(Kalin, 2026-12-28)*. The review had suggested the footer only, because the link is on the teacher pages too.

## Checked, and fine

- No broken links between pages, no missing pictures, no script errors on the pages tested.
- Going Back returns to the same spot on the timeline. (An early test seemed to show otherwise; it was only the smooth scroll finishing.)
- Menus, focus and headings work by keyboard.
- **Not tested:** a real phone, a real screen reader, paper, the outside source links, sending the feedback form, or the games with people.
