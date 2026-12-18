# Starter picks for the 83 web events with no pictures *(2026-12-18)*

Kalin: *"next can you work on the 83 events with no pictures? You said commons is blocking you on most of them but you can do it if I'm on the desktop app and the app stays open."*

## Result

- **68 of the 83 events now have pictures**: 180 starter images (155 from Commons, 25 from NASA's library), 115 of them book-size (3,000 px or more). The web set is now 308 of 324 events with pictures.
- **The 69 Commons picks that pages only linked to** (from the prologue to the 1980s) are now local copies, so every Commons picture on the site is served from it. Only two Library of Congress items are still left out (pages, not image files).
- **15 of the 22 unselected 2020s Commons candidates were looked at and selected** (Hope, the Tianhe interior, the Zhurong model, Inspiration4, the Starship pad concrete, the Chandrayaan-3 crowd in Kolkata, SLIM, Chang'e 6, the Long March models, BepiColombo, Hera), plus all of Chang'e 5's and Tianwen-2's. Two stay unselected, with a note saying why (a posed team portrait; a faint streak).
- **Still without a picture (15):** mostly events about people, whose photos are Kalin's to pick: the Outer Space Treaty signing, Soyuz 18a, the class of 1978, *Cosmos*, the Soyuz TM-5 stranding, the X Prize announcement, Rocket Lab's founding. And events with no free picture on Commons or at NASA: Rohini, Conestoga I, the Commercial Space Launch Act, Ofeq 1, the Chinese ASAT test, Nuri (KARI's photos use a license SCHEMA doesn't list yet), Varda W-1 and the November 2026 ship catch. Each keeps its `wanted` items.
- People shots for 11 of the 13 events the tier audit promoted (Sultan bin Salman, Neri Vela, Feynman, Helen Sharman, Shuttleworth, Herrington, Ansari, Morgan, Shukor, Koch and Meir, Ed Dwight) are new `wanted` items, in the people lists (`people-to-find-1960s.md` to `-2020s.md`, regenerated).

## How: the Commons relay

Commons answered the workspace with HTTP 429 on the first request, as before. It answers a person's browser normally, so this session ran Commons through the Claude desktop app's built-in browser on Kalin's PC:

1. `scripts/commons_relay.js` runs on a commons.wikimedia.org page in the built-in browser. It fetches serially (category listings, searches, file pages, thumbnails, the 1280 px web sources), the same requests the scripts make, and `HOS.bundle(name)` packs everything new into one .tar that the browser offers to save. Kalin clicks Save (Downloads).
2. Claude copies the .tar into the workspace with the device bridge (read-only access to Downloads) and runs `scripts/commons_relay.py ingest <tar>`.
3. With `COMMONS_RELAY=build/commons-relay` set, `media_lookup.py` (and so `starter_sheets.py`, `media_add.py`, `fetch_media.py`) answers Commons requests from that cache. Anything missing is written to `needed.json`; `commons_relay.py needed --js` prints it in the short form the browser script takes.

Three bundles did the whole job (25 MB of candidates and thumbnails for 80 events, then 67 MB and 15 MB of pictures), about 30 minutes of browser fetching in all, with no throttling on Kalin's side.

## Findings

- **Search entries fixed**: many `commons_cat` guesses in `data/media-sources.yaml` didn't exist. Corrected or added for every event here (for example `SCORE`, `Ohsumi`, `Soyuz 7K-T No.39`, `Block I GPS satellites`, `MUSES-A`, `Shenzhou-7`, `Omid`, `COTS Demo Flight 1`, `Falcon 9 Flight 32`), and entries added for the 13 promoted events.
- **The people filter caught "New Shepard"** (it matches Alan Shepard's name), so New Shepard photos never reached a sheet. Fixed in `starter_sheets.py` and the browser script.
- **Big categories crowd out small ones**: the sheet takes the largest files first, so "Mir" or "European Space Agency" filled the sheets with modern photos. Narrower categories ("Exterior of Mir", "COS-B", "Blue Origin vehicles") worked better.
- **Images already used by other events were left to them** (Early Bird's Delta launch, the Salyut 7 model, Challenger's ice on the pad, the STS-63 Mir view used for Polyakov), and other pictures chosen.
- Doubts about a few picks are in `open-questions.md`, "Image checks from the starter picks": the Herrington items' flight number, Tianwen-2's picture license, which Dragon hangs at SpaceX, the Starfish Prime frame's license, the New Shepard booster stand-ins, and two licenses SCHEMA has no value for (KOGL, GPL).
