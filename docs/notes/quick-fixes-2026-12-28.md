# Quick fixes from the site review, 2026-12-28

Block 1 of `site-review-2026-12-28.md`.

**Page not found, and old addresses** (`scripts/addresses.py`, run last by `build_web.py`)
- `404.html` is shown at whatever address was asked for, so its links start with the site's folder (`/spaceflight/...`) instead of being relative. GitHub Pages uses the same file by itself; a step in `pages.yml` changes the folder in the preview's copy to the repo's name. There's a marked place in `web/templates/not_found.html` for the search box.
- `web/redirects.yaml` lists old addresses and where they go. **Taking an event off the web means adding a line there.** The build stops if a line leads nowhere, or if an old address is a page again.
- Each line is made twice: a 301 in `.htaccess` for the real site, and a tiny page at the old address for GitHub Pages, which ignores `.htaccess`. On the real site the rule answers first, even when the old folder is still there. The tiny pages aren't in the sitemap or the page count.
- `.htaccess` comes from `web/templates/htaccess.txt`. `RewriteEngine On` in it keeps WordPress's rules in the folder above from answering for this folder. `upload_site.py` sends it last. If the section ever shows a server error, delete it on the server (`docs/automation/upload.md`).
- Tested on Apache 2.4.58 with WordPress's own `.htaccess` in the folder above: missing pages at any depth, a missing picture, event pages with and without the last slash, the calendars' type, and every redirect, with the old Starship page still in its folder. Also with only `FileInfo` allowed, and without `mod_rewrite` (the site still works; WordPress is out of the picture then too).
- **What the live site taught us, the same day:** GoDaddy ignores `ErrorDocument` in `.htaccess` and shows its own bare "File not found". It leaves alone a "not found" sent by PHP, as WordPress's was, so `.htaccess` now sends every missing address to `not-found.php`, two lines that send `404.html` with status 404. The `ErrorDocument` line stays for other hosts.
- `RewriteEngine On` turns off *all* rewrite rules from the folder above. Checked on the live site: http still goes to https, and the blog is unchanged.

**Printing an event page:** no Videos (nor "Videos: 3 below" in the facts), no Earlier and Later, and every heading stays with what follows it. "License unknown" prints as a black outline. Letter paper: Sally Ride 7 sheets to 6, Challenger 10 to 8, Apollo 11 9 to 7. Of 42 pages printed, 12 headings were stranded at the foot of a sheet before and none are now. Three columns of pictures would save another sheet or two (5, 6 and 6); not done, since it makes them small.

**Smaller ones**
- The fallen's description no longer says everyone is named. That claim was nowhere else.
- Skip to content on the home page goes to the first section's heading, and the next Tab is the first event. The heading takes the focus (`tabindex="-1"` in `_macros.html`, `timeline`).
- "License unknown" is white on `#c4350f`: contrast 5.4 in both modes. White on `--flame` is still too faint elsewhere: "5 years ago today", "Today" on This week, and the draft banner.
- Handout tables fit phones down to 320px: thin margins on the paper and dates that wrap. You're the editor was 414px wide on a 390px screen; What did they want? was 368 on 360.
- "Play full screen" is a button under the slideshow's preview. The corner icon stays, as the way out of full screen.
- Sources have no numbers. Edit mode and Suggest an edit find them by their address, not their place in the list.
- README says what exists, with links, and how to get a copy of about 90 MB instead of 1.4 GB (measured with a clone of this repo from disk, not from GitHub).

**Not tested:** LiteSpeed, Safari, Firefox, real paper, a real phone or a screen reader.
