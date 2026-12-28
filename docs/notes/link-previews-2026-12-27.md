# Link previews, 2026-12-27

Kalin pasted the site's address into Discord and got no preview card.

**What was there already:** the preview tags (`og:title`, `og:image` and so on) were on the home page and most event pages. The home page's picture was Earthrise, square. 41 pages had no picture: threads, teachers, trivia, card games and the like.

**What changed**
- `web/static/share.jpg`: the logo over Earthrise, 1200 x 630. Used by the home page and every page without a picture of its own. Event pages still show their lead picture. Made by `scripts/share_card.py` from `web/share-card.html`; run it again after a change to the logo or the site's title.
- Every page gives its picture's size (`share_picture()` in `scripts/build_web.py`), so Discord needn't download it to measure it.
- After each upload, `check_previews()` in `scripts/upload_site.py` asks the live site for the home page and its picture under the names Discord, Facebook, X and Slack use, and warns if one is turned away. It can't catch a block on a bot's own addresses.

**If a preview is missing or old:** Discord keeps what it saw for a while, a failure included. Paste the address with `?v=2` on the end to make it look again. Discord's own tester (needs a login): https://discord.com/developers/embeds
