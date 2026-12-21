# Pictures and videos for the future events *(2026-12-20)*

Kalin: *"Let's do pictures and videos for the future events: starter picks for the 16 future events with no pictures (NASA first, then ESA, JAXA, ISRO and Commons through the Commons relay in the desktop app's browser), people shots from docs/notes/people-to-find-future.md, then a Watch row for the Coming up events."*

## Result

- **Every one of the 42 future events now has pictures.** 61 new starter pictures in all, none of them `unknown` or `restricted`: 56 on the 16 events that had none, plus Dragonfly (2), the docked Soyuz MS-19 and Crew Dragon for Russia's 2021 ASAT test (2, from the people list), and Super Heavy Booster 24 reaching Kennedy's pad 39A in December 2026 for the refueling test (1). 17 from NASA's library, 44 from Commons; 36 are book-size (3,000 px or more).
- **People shots**: Claude doesn't pick or link photos of identifiable people, so the people on the list stay `wanted` items, now with sharper search links (NASA searches that return the Artemis III crew, Elkins-Tanton and the Expedition 66 portrait; where NASA's library has nothing, as for Kessler and O'Neill, the archives that might). Each of the 16 newly pictured events got a people item of its own. The list's other items were done: Dragonfly's art and hardware are on its page, and so are the docked Soyuz and Dragon. ADRAS-J's close-up stays wanted: Astroscale's pictures aren't free, and Commons has none. Regenerated: `docs/notes/people-to-find-future.md` (25 events).
- **Watch row**: 54 videos on all 25 Coming up events and the debris cascade (at most three each, no live streams, every one embeddable, length and date read from its page), plus a French PLATO film kept unselected. None watched. The seven Isaac Arthur videos whose lengths hadn't been read now have them.

## Where the pictures came from

| Event | Pictures |
| --- | --- |
| Haven-1 | Vast's full-size mockup interior (CC0); a Commons contributor's 3D render (CC BY 4.0, noted as not Vast's) |
| Gaganyaan | ISRO's second air-drop test (2026, hero), the TV-D1 launch, crew module and recovery (2023), Vyommitra (all GODL-India) |
| Xuntian | the Chinese Academy of Sciences' concept art (CC BY 4.0); two photos of the model in the National Museum of China (CC0) |
| Chang'e-7 | China News Service video frames (CC BY): the spacecraft arriving in Hainan (April 2026), two artist's views, the foreign-payload announcement |
| PLATO | ESA's art (CC BY-SA 3.0 IGO): the 26 cameras, the mission visual, PLATO after separation; Mike Peel's photo of the model at ESTEC |
| Orbital data centers | the station's roll-out solar arrays from a March 2026 spacewalk; NASA's Black Marble; Starlink's first stack (SpaceX, CC0) |
| First Starship to Mars | Don Pettit's photo of Flight 6's plume from the station (hero); Starship at Starbase; Hubble's Mars (2016); Earth and Moon from Mars orbit |
| China's moonwalk | the Long March 10 and Mengzhou abort test (February 2026, CNS frame); models of Mengzhou and Lanyue (CC0) |
| MMX | JAXA/ISAS art (Government of Japan terms, CC BY 4.0 on Commons); Phobos from MRO; the Idefix rover's flight model |
| Tianwen-3 | CNS's art of the orbiter and return craft; MRO's view of the Tianwen-1 landing site; the candidate landing sites (CC BY 4.0 paper); Perseverance's 33 sample tubes |
| NewAthena | Chandra's wave of hot gas in the Perseus cluster; XMM-Newton's hot gas in Abell 2390 and an XMM-Newton artist's view (ESA, CC BY-SA 3.0 IGO) |
| Habitable Worlds Observatory | two NASA SVS stills of the 2024 design; Roman's coronagraph "dark hole"; Kepler-62f art |
| Space solar power | NASA's 1976 and 1977 paintings, SunTower and Solar Disc |
| Mass driver | a 1978 NASA lunar-base painting with a mass driver (Commons files it under mass drivers); Rick Guidice's 1978 lunar base, whose streaking track looks like one |
| First child born off Earth | mouse embryos being thawed for the 2021 Space Embryo study (hands only); Don Davis's torus interior; NASA's Rodent Habitat |
| Generation ship | ESO's sky around Alpha Centauri (hero); Hubble's Alpha Centauri A and B; Alpha Centauri over the VLT; NASA's log-scale solar system |

## Findings

- **NASA's library** covered only about half the events, mostly with stand-ins (Mars, Phobos, the Ames paintings). Some NASA-hosted photos name SpaceX or JAXA in their metadata only as maker or agency; the ones used were taken by NASA's own photographers or astronauts, explained in `license_note`.
- **ESA, JAXA and ISRO** were reached through Commons, which holds their freely licensed pictures: ESA's CC BY-SA 3.0 IGO uploads, JAXA/ISAS art under the Government of Japan Standard Terms (CC BY 4.0-compatible), and ISRO's under GODL-India. The workspace can't reach esa.int, jaxa.jp or isro.gov.in. In the browser: ESA's site has moved (old `ESA_Multimedia` links now land on `/media/...` pages), and its 2012 Athena art is under the ESA Standard Licence, which SCHEMA has no value for; JAXA's Digital Archives ask for an application before use, so their MMX launch photos are a `wanted` item.
- **A new license value, `GODL-India`** (Government Open Data License – India: any use, with attribution), added to SCHEMA and the scripts like KOGL-1, so ISRO's pictures could go in. Claude's call; in open questions for Kalin.
- **China News Service frames** on Commons (CC BY 3.0 and 4.0, from its YouTube videos) are the best free source for China's recent hardware: Chang'e-7's arrival, Mengzhou's abort test, Tianwen-3's art.
- **A file-name bug, fixed**: `fetch_media.py` cuts names at 60 characters, so the two SVS stills of the Habitable Worlds Observatory got the same name and one overwrote the other. Now, within an event, any later item with the same name gets a short hash of its ref; names that were already unique don't change (this was the only collision in the data).
- **Videos**: Exa wasn't needed; YouTube's own search in the built-in browser found everything (snippets 2 and 3 in `scripts/youtube_browser.js`). As in the earlier batches, searches for the Voyagers' last years, Artemis IV, Apophis and Xuntian are crowded with new channels using AI narration, so those events have fewer picks. Agencies (NASA, JPL, ESA, DLR, CCTV), Scott Manley (9 picks), news outlets and a few explainers make up the rest.
- **The relay** needed Kalin to click Save twice, after the first two bundles saved on their own.

## For Kalin to check

In open questions: the GODL-India call; ESA's Standard Licence for NewAthena's own art; the pictures to look at (the mass driver reading of Guidice's painting, SunTower and Solar Disc with no source on Commons, Haven-1's fan render, Dragonfly's vibration-test photo picked unseen); the videos, none watched.
