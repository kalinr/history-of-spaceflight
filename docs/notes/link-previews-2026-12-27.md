# Link previews, 2026-12-27

Kalin pasted the site's address into Discord and got no preview card.

**What was there already:** the preview tags (`og:title`, `og:image` and so on) were on the home page and most event pages. The home page's picture was Earthrise, square. 41 pages had no picture: threads, teachers, trivia, card games and the like.

**The likely cause: GoDaddy's robot check.** The server runs Imunify360, which shows visitors from some internet addresses a small "Please wait while your request is being verified" page before the site is asked at all. Browsers pass it by themselves. Preview bots can't, so they find no tags. It goes by the visitor's address, not its name: the upload job got a small page like it on this upload, and 5 of the last 22 uploads, this one included, warned that the site wasn't showing the new build, probably for the same reason. Not proven for Discord's own machines, since only Discord can see what they get. Nothing on the site or in `.htaccess` can turn it off. Only GoDaddy can, by exempting the domain (their command: `imunify360-agent whitelist domain add www.kalinflash.com`, and the same for `kalinflash.com`). Waiting on Kalin to ask them.

**What changed**
- `web/static/share.jpg`: the logo over Earthrise, 1200 x 630. Used by the home page and every page without a picture of its own. Event pages still show their lead picture. Made by `scripts/share_card.py` from `web/share-card.html`; run it again after a change to the logo or the site's title.
- Every page gives its picture's size (`share_picture()` in `scripts/build_web.py`), so Discord needn't download it to measure it.
- After each upload, `check_previews()` in `scripts/upload_site.py` asks the live site for the home page and its picture under the names Discord, Facebook, X and Slack use, and warns if one is turned away. It can't catch a block on a bot's own addresses. When the robot check answers, the run's summary says so.

**If a preview is missing or old:** Discord keeps what it saw for a while, a failure included. Paste the address with `?v=2` on the end to make it look again. Discord's own tester (needs a login): https://discord.com/developers/embeds

**Kalin's test, the same night:** in Discord, the GitHub Pages copy shows a preview and kalinflash.com doesn't. Same pages, same tags, so it's GoDaddy's server.

**What others report** (searched 2026-12-27, before Kalin contacts GoDaddy)
- The same page on GoDaddy shared hosting, about 7 KB with status 200; support looked in the cPanel logs and couldn't say what made it (Oct 2026): https://stackoverflow.com/questions/80012090/
- Another GoDaddy-hosted site: a data center was refused 6 times out of 6, home connections got in 326 times out of 334 (Dec 2026): https://github.com/AugusDogus/junkyard-index/pull/1247
- Imunify360's own list of approved services has Facebook, LinkedIn, Pinterest, Google and Bing, but not Discord, Slack, Telegram or X: https://files.imunify360.com/static/whitelist/v2/ (read from a search index's copy)
- Discord publishes its bot's addresses, so a host can approve them: https://cdn.discordapp.com/ipranges/discord.json
- Hosts differ. Hawk Host and HostPress exempt a domain when asked; mijn.host says it can't on shared hosting. No report found of GoDaddy agreeing or refusing.

**If GoDaddy refuses:** serve the timeline from GitHub Pages at an address like spaceflight.kalinflash.com. Decide before publishing the book: its QR codes point to kalinflash.com/spaceflight/.

**Settled, 2026-12-29:** GoDaddy put `kalinflash.com` on the robot check's allowlist. Links without www now preview in Discord; www ones still didn't, most likely because the entry doesn't cover that name, and Kalin has asked GoDaddy to add it. X and Facebook showed both. The site's own address lost its www the same day (`no-www-2026-12-29.md`).
