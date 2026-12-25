# Video catalog

*Second pass, 2026-12-25: about 300 more videos, for every decade; see `videos-second-pass-2026-12-25.md`. The "nothing worth showing" lists below are the first pass's.*

The channels Kalin likes, and which of their videos can serve which events, for the Watch row on event pages (PLAN, Phase 3, "Watch row"; rules in VISION, "Videos to watch"). Built 2026-12-17. The picks themselves live in `data/videos.yaml`; this file is where to look first when picking for a new decade.

## How it was built

YouTube is blocked from Claude's workspace, and Exa can't read YouTube's channel pages or transcripts (it returned only page chrome), so this catalog was read in Kalin's **built-in browser** (the Claude desktop app's browser pane), with the snippets now in `scripts/youtube_browser.js`:

1. Each channel's whole Videos tab, scrolled to the end (live streams and Shorts aren't on that tab).
2. Every channel's list matched against the events by keyword, then every list read by eye for the older decades.
3. YouTube's own search for each event the channels didn't cover, keeping agencies, museums, newsreel archives and established channels.
4. Each candidate's page for its exact length, publish date, live-stream flag, embed setting and chapters. All the picks allow embedding and none was a live stream.
5. For start times in long videos without chapters, the page's own transcript panel (YouTube refuses transcript requests made from a script).

Exa is still the better tool for finding articles or a creator's sources; for YouTube itself, the browser was faster and complete. The browser needs Kalin's computer on and the desktop app open (it went offline near the end of this batch).

## Channels

Counts are videos on each channel's Videos tab on 2026-12-17.

| Channel | Videos | Good for |
|---|---|---|
| [The Vintage Space](https://www.youtube.com/channel/UCw95T_TgbGHhTml4xZ9yIqg) (Amy Shira Teitel; handle @AmyShiraTeitel) | 335 | The core history channel: X-15, Mercury, Gemini, Apollo, Soviet firsts, Skylab. Short episodes 2012–2019, then long deep dives with chapters (von Braun, Apollo 8, Apollo 13, the return to the Moon). Cites her sources. **Beware: @TheVintageSpace is an empty look-alike channel.** |
| [Scott Manley](https://www.youtube.com/@scottmanley) | 2,932 | Engineering explanations of specific flights, old and new (Soyuz 1, Gemini 9, Surveyor, Corona, Apollo 12's lightning, comsats). Most of the channel is games and weekly news; about 200 videos are history. |
| [Curious Droid](https://www.youtube.com/@CuriousDroid) | 269 | Cold War space and engineering history: Sputnik, Telstar, Leonov, the N1, spy satellites, nuclear tests in space, Skylab, Salyut 7, Buran, Columbia. |
| [Everyday Astronaut](https://www.youtube.com/@EverydayAstronaut) | 237 | Rocket explainers, mostly modern; a few on history (Gemini ejection seats, Starship vs N1, the Soviet engine family tree). |
| [What About It!?](https://www.youtube.com/@WhatAboutIt) | 697 | Starship and SpaceX news from 2019 on, mostly weekly previews. Its after-the-flight videos serve Starship events (the first flight, the ship catch); newer ones have chapters. |
| [Ellie in Space](https://www.youtube.com/@ellieinspace) | 832 | SpaceX and Starlink news from about 2020, and long conversations with people who flew or built things (Doug Hurley, a Webb engineer); one history video (Ham). Used from 2010 on. |
| NASA (NASA, NASA Video, NASA JPL, NASA Goddard, NASA Marshall, NASA Solar System, NASA Kennedy) | thousands | Not listed whole: searched per event. Anniversary films ("NASA 60th", "Apollo 50th") and the Goddard Earthrise reconstruction. |
| ESA | thousands | Not needed before the 1970s; search per event. |

Other channels that served well in this batch:

- **Footage:** Retro Space HD (NASA and Soviet film, restored; Soviet documentaries with English versions or subtitles), Cosmosphere ("NASA Archives" clips), the International Astronautical Federation's series of space firsts ("1959: Luna 2 (USSR)", 2008), British Pathé and British Movietone newsreels, PeriscopeFilm (period government films), SciNews, Real Time 1960s (whole broadcasts on their anniversaries).
- **Explainers and interviews:** Smithsonian National Air and Space Museum, Smithsonian Channel, Johns Hopkins APL (its own history: the first photos from space, Transit), Primal Space, The History Guy, SciShow, Popular Science, PBS American Experience, CBS News and CBS Sunday Morning, Web of Stories (scientists' own recollections; Bernard Lovell on Luna 9).

## Things to watch for

- **AI-made channels.** Searches for older events are full of channels a few weeks old with a handful of views and titles like "What They FOUND Inside...": generated narration over stock footage. Skip them.
- **Non-English videos** (the French rocket documentary, the Gulag Museum interview with Korolev's daughter, Korolev's funeral newsreel) are kept as `selected: false` with a note, since YouTube shows translated titles that hide the language.
- **Fan uploads of network footage** (CBS's Apollo 4 coverage, Disney's 1955 broadcast) could be taken down; each says so in its `note`.
- **Long videos without chapters** need a transcript look-up for a start time; the note on each says where a start came from.

## Prologue to the 1960s *(2026-12-17)*

All 96 web events were searched. **82 have videos (160 in all, at most three each)**; the picks are in `data/videos.yaml`. Nothing worth showing turned up for 14: Verne, GIRD-09, Korolev's arrest*, Bumper 5, Hector*, OSCAR 1, the Communications Satellite Act, Theodore Freeman, Astérix*, Korolev's death*, Kosmos 110, Venera 3, C. C. Williams and Gagarin's death (* has a non-English candidate kept unselected).

Spares from the catalog channels, not shown, if a pick doesn't hold up:

| Event | Video | Length | Year |
|---|---|---|---|
| Sputnik 1 | Scott Manley, [The Most Launched Rocket - A History Of The R-7](https://youtu.be/KzGsWw47sMY) | 13:37 | c. 2017 |
| Luna 1–3 | Scott Manley, [The Story Of How The CIA Stole & Returned A Soviet Spacecraft](https://youtu.be/zoE4m8RqOWs); The Vintage Space, [Why Did The CIA Kidnap This Cold War Spacecraft?](https://youtu.be/1H1M92oJ2to) (the 1959 "Lunik" exhibition model) | 10:07; 3:41 | c. 2020; c. 2015 |
| NASA created | The Vintage Space, [Who Was Hugh Dryden?](https://youtu.be/5HzYbS2_a0s); [Happy Centennial, NASA!](https://youtu.be/XTWoXCm_hek) (NACA's centennial) | 5:52; 5:13 | c. 2014; c. 2015 |
| Glenn | The Vintage Space, [What if John Glenn had Died in Space?](https://youtu.be/ADSNX_aoswE) | 3:28 | 2018 |
| Gemini 8 | Scott Manley, [How To Eject From a Spacecraft at Mach 4](https://youtu.be/57f2Vl1Gmqg) (every ejection system) | 16:41 | c. 2022 |
| Apollo 1 | The Vintage Space, [Apollo 1 Was Doomed](https://youtu.be/1IAMpmCdO8Y); [NASA Built Two Versions of the Apollo Command Module](https://youtu.be/zwRMrlMn4zU) | 3:18; 39:05 | 2015; c. 2020 |
| Apollo 4 | Curious Droid, [What Happened to NASA's Gateway to Space - Launch Complex 39](https://youtu.be/kv1ydBgkthY) | 17:50 | c. 2019 |
| Apollo 8 | The Vintage Space, [Apollo 8's Christmas Miracle](https://youtu.be/mmx_4Y-9QS0) (deep dive) and [How Apollo 8 Saved 1968 at Christmas](https://youtu.be/3CnBQp0Ry9s); NASA Video, [Apollo 8's Christmas Eve 1968 Message](https://youtu.be/ToHhQUhdyBY) | 49:55; 3:37; 2:02 | c. 2025; c. 2017; c. 2013 |
| N1 | Everyday Astronaut, [Starship vs N1](https://youtu.be/AgqZMK22LEk) | 30:05 | c. 2023 |
| Apollo 11 | The Vintage Space, [Hal Laning: The Man You Didn't Know Saved Apollo 11](https://youtu.be/LELUXyVDOKk), [NASA's Plan for a Failed Apollo 11](https://youtu.be/JynthLlEIUU); Scott Manley, [Neil Armstrong's First Steps Back On Earth](https://youtu.be/kNxL502F4ig); Ellie in Space, [Let's tour the USS Hornet](https://youtu.be/muMyVhIhHzw) | 8:54; 3:09; 13:39; 10:41 | c. 2019; c. 2014; c. 2018; c. 2022 |
| Apollo 12 | The Vintage Space, [Why Tuna Really Mattered on Apollo 12](https://youtu.be/-WuRZ_6Lul4), [Apollo 12's Camera and Bean's Law](https://youtu.be/4DLEzUCaZ8k) | 6:09; 3:12 | c. 2016; c. 2014 |

## The 1970s and 1980s *(2026-12-17)*

All 81 web events were searched. **65 have videos (110, at most three each)**, plus a third Telstar video from Scott Manley for the 1960s. Nothing worth showing turned up for 16: Ohsumi, Uhuru, Vladimír Remek, Io's volcanoes, the Columbia technicians (1981), the first COSPAS-SARSAT rescue, IRAS, Pioneer 10 passing Neptune's orbit, the Solar Max repair, Savitskaya's spacewalk, Neri Vela, the ozone hole and the Montreal Protocol, Phobos 1, Soyuz TM-5 stranded, and Titov and Manarov's year; Savitskaya's 1982 flight has only a Soviet documentary, kept unselected.

## The 1990s and 2000s *(2026-12-17)*

All 73 web events were searched. **65 have videos (96)**; National Geographic's Cassini film moved from the 2004 arrival to the 2017 Grand Finale. Nothing worth showing for 8: Galileo finding life on Earth, COBE, the Europe–America 500 gift capsule, Polyakov's 437 days, the Mir fire, Blue Origin's founding, the Scaled Composites explosion and water on the Moon (2009). The Falcon 1 webcast recording is kept unselected.

## The 2010s and 2020s *(2026-12-17)*

Every one of the 31 events in the 2010s and the 43 in the 2020s has videos: 54 in the 2010s, 92 in the 2020s (the booster catch's three from the sample included). The field is different here: agencies and companies post their own short films the day of the event (NASA, JPL, ESA, SpaceX, Blue Origin, Rocket Lab, Firefly, Varda), SciNews and VideoFromSpace post the footage, and Scott Manley explains nearly every one within a day or two. So most events got one piece of footage and one explainer. Brand-new events (late 2026) have only news clips and agency footage so far; worth another look in a few months.

Searching tips for these decades: YouTube's search returns many live-stream recordings for recent launches (marked "Streamed"); skip them. For Chinese missions, SciNews, CGTN and New China TV have the footage; for India, the best clips of ISRO's broadcasts are small uploads.

## Later decades: what the catalog channels had

Matched by title only, before the batches above; most were used. Years are approximate (from YouTube's "N years ago"). Check each against the event before picking, and search YouTube for the rest.

**The Vintage Space**
- Apollo 13 (1970): [An Absurdly Deep Dive into Apollo 13](https://youtu.be/gQUHVYYHTb0) (2:20:56, 2025), [How Quickly Did the Crew of Apollo 13 Know They'd Lost the Moon?](https://youtu.be/BuN0SXJ0Tj8), [How Did NASA Know to Use the Lunar Module as a Lifeboat?](https://youtu.be/UHQjQmYiJCo), [Gimbal Lock and Apollo 13](https://youtu.be/OmCzZ-D8Wdk), [What did NASA Change After the Apollo 13 Disaster?](https://youtu.be/Ehw60sLgBzM)
- Apollo 14–17: [Ask Amy: What's the Deal with the Apollo 14 Live Tweet?](https://youtu.be/gykZ3C8VRyM), [How NASA Took Cars to the Moon](https://youtu.be/refX-SHBYac), [Missions we Lost When Apollo was Cancelled](https://youtu.be/QUHyDnMS5oo), [What Happened to the Missing Apollo Missions?](https://youtu.be/6aaI07pzqPg)
- Soyuz 11 (1971): [Only Three People Have Died in Space](https://youtu.be/CyjvGGFC3zg)
- Mars 3 (1971): [Prop M: The Soviet Mars Rovers](https://youtu.be/ZLxnC-u6HlA)
- Skylab (1973–79): [Meet Skylab, America's First Space Station](https://youtu.be/ZAjsxXED0SQ), [Why Did the Skylab 4 Crew Stage a Mutiny in Orbit?](https://youtu.be/I-6F_sxHo1k), [Here's How NASA Didn't Save Skylab](https://youtu.be/Dk8XcnZ9C0o)
- Venera landers (1975, 1982): [Yes, We've Seen the Surface of Venus](https://youtu.be/tBA966jHnh4)
- Voyager (1977): [Project Voyager: to the Giant Planets](https://youtu.be/NPEEQm7bzcI)
- Spacelab 1 (1983): [Three Women's Impact on Spacelab](https://youtu.be/dbTQvH9tDE8)
- Challenger (1986): [How the Challenger Disaster Changed NASA](https://youtu.be/KlpOYLJAGqA)
- Mir (1986): [What Was the Mir Space Station?](https://youtu.be/mNtCjoplM28)
- Buran (1988): [Why was the Soviet space shuttle left to rot?](https://youtu.be/N1WUk6zmRr8)
- Galileo (1989): [NASA's Galileo Mission to Jupiter](https://youtu.be/qDzY_aCz3Ak)
- Mars Pathfinder (1997): [Sojourner, the Little Rover that Could](https://youtu.be/zA3qZR_T-S8), [The Pathfinder that Saved Mark Watney](https://youtu.be/5CGvzAIoAaw)
- Beagle 2 (2003): [We've Found the Long Lost Beagle 2 Lander!](https://youtu.be/TFCurOcD0VA)
- New Horizons (2006, 2015): [Going to Pluto with New Horizons](https://youtu.be/M8dR0b0vyes)
- Juno (2016): [Why You Should Be Really Excited That Juno is at Jupiter](https://youtu.be/mQ2g38-veZU)
- Ed Dwight's flight (2024): [Ed Dwight, the African American Astronaut who Never Flew](https://youtu.be/aKliCDFmbtA)
- The return to the Moon (2020s): [The Moon: Why It Took 58 Years to Go Back](https://youtu.be/4FcuV4hvGDM) (1:47:36, 2025)

**Curious Droid**
- Lunokhod (1970): [Secret Soviet Lunar Rovers and Extra Terrestrial Cars](https://youtu.be/kNGS1LFzw-I)
- Apollo 13: [How Australia Helped Save Apollo 13](https://youtu.be/7ovmUiwlPWI)
- Prospero and Black Arrow (1971): [Black Arrow : The Lipstick Rocket](https://youtu.be/FHBGAyIU8Hw)
- Skylab: [SkyLab - Maybe the Most Important Space Programs So Far.](https://youtu.be/680S6UbCT_w)
- GPS (1978): [Could We Live Without GPS?](https://youtu.be/eiyAp1wr3Vs)
- STS-1 (1981): [Was the Space Shuttle Doomed From the Beginning ?](https://youtu.be/Ja4ZlswGvpE)
- Salyut 7 rescue (1985): [Salyut 7 - The forgotten rescue of a dead space station](https://youtu.be/8EPbJRsN1Zk)
- Buran (1988): [Buran-Energia : The Soviet Space Shuttle 2.0 on a Moon Rocket](https://youtu.be/XLOCQw5s9Uw)
- Hubble (1990): [Hubble Trouble - How did the Space Telescope Mirror End Up Flawed ?](https://youtu.be/OqZ68VYMRgE)
- Progress collision with Mir (1997): [Space Station Collision - Mir Crash with Progress Supply Vessel](https://youtu.be/feplKyucGkU)
- Mars Climate Orbiter (1999): [How Did NASA Lose a Mars Space Probe Because of Maths?](https://youtu.be/lcYkOh4nweE)
- Columbia (2003): [Could the Crew of Columbia Have Been Rescued?](https://youtu.be/lfgJATkRjgs)
- Philae (2014): [What does it take to land on a comet?](https://youtu.be/4GXh30HpGXc)
- Starlink (2019): [Will SpaceX Starlink Have Too Many Satellites in Orbit?](https://youtu.be/S4MblZpDums)
- Webb (2021): [What does the James Webb Use to See the Universe?](https://youtu.be/BVByTTYJF3M)
- DART (2022): [Will NASA's Asteroid mission save us in the future?](https://youtu.be/0rTv97frhDo)
- Voyager: [What Will Happen to Voyager and Others in the Far Future?](https://youtu.be/2Er8qPlrbWI), [If We launched Voyager 3, Would We Still Send the Golden Records?](https://youtu.be/iK8abB0efW4)

**Scott Manley** (history only; his news and explainer videos from 2015 on need a keyword pass per decade)
- Apollo 13: [What Caused The Explosion That Crippled Apollo 13?](https://youtu.be/eO19LTJZM6c), [Recreating The Air Filter Hack Used By Apollo 13](https://youtu.be/pPBKBOuyYPI)
- Apollo 14 (1971): [The Computer Hack That Saved Apollo 14](https://youtu.be/wSSmNUl9Snw), [The Moon Trees That Flew To The Moon On Apollo 14](https://youtu.be/fAAZYYsOxO8)
- Soyuz 18a (1975): [How a Soviet Suborbital Spaceflight Nearly Killed Its Crew - Soyuz 18a](https://youtu.be/lujvlukHAqU)
- AsiaSat 3 / HGS-1 (1998): [The First Commercial Lunar Spacecraft - 20 Years before Israel & Beresheet](https://youtu.be/UpFem4pZyiI)
- Columbia (2003): [Reconstructing The Columbia Space Shuttle Disaster](https://youtu.be/vmi_NeVRx1s)
- ISEE-3 reboot (2014): [ISEE-3 Reboot Project - Recovering a 30 year old space probe.](https://youtu.be/m4D6pRT04PY)
- Chang'e 4 (2019): [Chang'e 4 Lunar Landing In Detail](https://youtu.be/unEbg_dt3DM)
- Beresheet (2019): [First Privately Funded Lunar Landing Mission - 'Beresheet'](https://youtu.be/0PUjA6sekB4), [New Details On Israel's Failed Lunar Lander](https://youtu.be/1DKnnEp61l0)
- Chandrayaan-3 (2023): [India's Flagship Lunar Mission Chandrayaan 3: Will it Brake or Break?](https://youtu.be/hP0GbRNGMLk)
- SLIM (2024): [Japan Finally Reveals What Happened To Their Lunar Lander!](https://youtu.be/7bFiJvbKyPs)
- Artemis I (2022): [The BRIGHTEST Rocket Launch In History - SLS Launches Artemis 1](https://youtu.be/7GmR5mfD2wE)

**Everyday Astronaut**: Apollo 16's Charlie Duke, [keynote at the Astro Awards](https://youtu.be/xuwgOlc-1AU) (47:26); [The Entire Soviet Rocket Engine Family Tree](https://youtu.be/Y-xyXDiC92s) (1:34:01); everything else is modern rockets, to match in the 2010s and 2020s batches.

**What About It!? and Ellie in Space**: modern only. For the 2010s and 2020s, re-list their Videos tabs (snippet 1 in `scripts/youtube_browser.js`) and match by keyword. Ellie in Space also has [Take that, FAA! SpaceX 'catches' rocket booster for first time in history!](https://youtu.be/LSDMB1HppRo) for the booster catch.

## The future events *(2026-12-20)*

The Coming up events were picked with YouTube's own search (snippet 2 in `scripts/youtube_browser.js`), not from the channel lists, since most of their videos are less than a year old. Channels that served: Scott Manley (data centers, SR-1 Freedom, Blue Moon, China's Moon plan, Psyche, LISA, the debris count), the agencies (NASA, NASA Goddard, JPL, NASA Johnson, ESA, ESA Space Science Hub, DLR, ISRO), Vast, SciNews and VideoFromSpace for footage, CCTV and CNA for China, and Digital Astronaut, Eager Space, Real Engineering, Curious Droid, The B1M, StarTalk, Dr. Becky and What About It!? for explainers. Searches on the Voyagers' last years, Artemis IV, Apophis and Xuntian are crowded with new AI-narrated channels.
