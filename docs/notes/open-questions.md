# Open questions

One list of everything still unsettled in the timeline's text, so nothing hides in the batch notes. *(Started 2026-12-17, at Kalin's request, from the running notes, PLAN and every event's `notes`.)*

- **Needs Kalin** is short: calls only Kalin can make. Each has Claude's suggestion, so a one-word answer is enough.
- **Fact checks**, **Gaps** and **Leads** are Claude's to work through; nothing there needs Kalin unless it turns into a decision.
- Event ids are the events' web pages (`/spaceflight/<id>/`) and their entries in `data/events/<decade>.yaml`.
- **When an item is settled:** tick it, add the date and what changed, and fix the event's `notes` line too. New questions from any batch go here, as well as in that batch's running note.

Images and permissions aren't here; they live in PLAN, Phase 2, and the `docs/notes/people-to-find-*.md` lists.

## Needs Kalin

- [x] **Unconfirmed reports.** *Decided 2026-12-17 (Kalin): keep them, even in the book, as long as they're clearly labeled. Rule added to VISION, "Truth over legend"; the three cases are in the data, each credited and with any denial: Baikonur's `cause`, a Falcon Heavy moment, and Xichang's moment now credits Chen Lan.* Was: So far, a claim with one unnamed source or a public denial stays out until a second source turns up. Three cases now: the Baikonur pad crew reportedly trying several times to lock the service cabin and launching anyway (`2025-11-27-baikonur-pad-damage`, RussianSpaceWeb); Lori Garver's claim that SpaceX offered Falcon Heavy's first payload slot free to NASA and the Air Force, which the Air Force denies (`2018-02-06-falcon-heavy`); the names of two engineers killed at Xichang (`1996-02-15-xichang-long-march-crash`). *Suggestion: keep leaving them out of the book; on the web, a clearly labeled "reportedly" is fine if you want the color.*
- [x] **Xichang can't name its dead.** *Decided 2026-12-17 (Kalin): the exception is fine; added to VISION, "Teasers".* Was: VISION says losses keep the names in the teaser, but China never released them. *Suggestion: allow the exception (the teaser already says the toll was never confirmed); if the two engineers' names are confirmed, add them.*
- [x] **A moments pass.** *Decided 2026-12-17: Kalin will run it in a separate chat; the prompt is in PLAN, Phase 3.* Was: 73 events at tier 4 and up have no moment, partly because the teaser pass moved some events' only moment into the teaser. VISION aims for one on every PDF event. *Suggestion: do it together with the voices hunt, a decade at a time, before the `summary` paragraphs.* The events are listed under "Gaps" below.
- [x] **The 31 tier 2 events.** *Decided 2026-12-17 (Kalin): they were text-only on purpose, as firsts that didn't seem significant enough, but the cutoff should depend on how interesting an event is and how likely it is to catch a reader. Rule added to VISION, "Not every first makes the web". Claude audited all tier 2 and tier 4 events, and Kalin's choices were applied the same day: 17 up to the web, 21 off it (see `docs/notes/tier-audit-2026-12-17.md`).* Was: Tier 2 means the text timeline and tweets only, not the web pages or the PDF (nothing is at tier 1). Kalin asked (2026-12-17) whether any events are text-only; these 31 are, as applied from the review sheet on 2026-12-13. Most are "who gets to go" firsts: Sigmund Jähn, Phạm Tuân, Tamayo Méndez, Rakesh Sharma, Marc Garneau, Kathryn Sullivan, Sultan bin Salman, Neri Vela, Chang-Díaz, Helen Sharman, Ellen Ochoa, Kalpana Chawla, Mark Shuttleworth, John Herrington, Anousheh Ansari, Barbara Morgan, Muszaphar Shukor, Liu Yang, Hazzaa Al Mansouri, the all-woman spacewalk, Rayyanah Barnawi, Ed Dwight and Axiom-4; plus the Vega balloons, Vasyutin's illness, Feynman's O-ring, the stranded Soyuz TM-5, ALH84001, Shannon Lucid, the Celestis flight and SOHO lost and found. Ed Dwight is part of VISION's "Who gets to go" arc, yet isn't on the web. *Question: were these meant to be text-only, or should some move to the web (tier 4)? Goals come after that.*
- [x] **Merges and cuts the data suggests** *Done 2026-12-19 (Kalin): the five missing Interkosmos firsts of 1978–81 are in at tier 2 (text and tweets): Hermaszewski (Poland), Ivanov (Bulgaria), Farkas (Hungary), Gürragchaa (Mongolia) and Prunariu (Romania), each sourced, with moments. Ivanov's flight may deserve the web (below).* Was: *(2026-12-17: the 2004 Amendments are merged into SpaceShipOne and Kibo into Columbus, in the tier audit. Still open: the other Interkosmos firsts. Under the new firsts rule they'd go in at tier 2, text and tweets only, if Kalin wants them.)*: fold the 2004 Commercial Space Launch Amendments into SpaceShipOne, or cut it (`2004-12-23-commercial-space-launch-amendments`); merge Columbus and Kibo into one "the station becomes truly international" entry (`2008-02-11-columbus-lab`, `2008-03-14-kibo`); add the other 1980–81 Interkosmos firsts (Farkas, Gürragchaa, Prunariu) if you want every nation's first person in space (`1980-09-18-tamayo-mendez`). *Suggestion: settle these in the review sheet.*
- [x] **The tier audit** *(applied 2026-12-17: Kalin set the tiers himself, 17 up and 21 off the web, all to tier 2 rather than 1, and agreed to every merge; details in `docs/notes/tier-audit-2026-12-17.md`)*.
- [x] **Pop-out or inline video player** *Decided 2026-12-19 (Kalin): keep the pop-out, already the default (`video_player: popout` in `web/site.yaml`); `?player=inline` still works for trying the other.* Was: *(2026-12-17; PLAN, Phase 3, "Watch row"; Kalin will try it on his site once it's uploaded)*: on the three sample pages (Apollo 1, Gagarin, the booster catch), clicking a video opens it in a pop-out over the page; add `?player=inline` to the address to see it open above the row instead. Pick one for `video_player` in `web/site.yaml`. *Suggestion: pop-out, because the page doesn't move and the player can be much bigger; inline if the pop-out feels like a modal getting in the way.*
- [ ] **The sample videos** *(2026-12-17)*: watch the seven in `data/videos.yaml` and keep, recaption or drop them. *(Later the same day: the PBS* Chasing the Moon *clip's description matches its caption, and the oxygen video's length, 9:14, is recorded.)*
- [ ] **Videos for the prologue through the 1960s** *(2026-12-17; PLAN, Phase 3, "Watch row")*: 160 videos on 82 events, none watched yet. Worth a look first:
  - *Thin fields, small or unknown channels:* astris (Tsiolkovsky, Oberth), Popular Russia (Dezik and Tsygan), HistoryPod (Luna 1, Félicette), Geography Realm (ATS-3), The Raven's Eye and Dark Space (Nedelin, Voskhod 1, See and Bassett), the Katherine Johnson clip on Glenn's page (posted by an individual), African American History Is AMERICAN History (Robert Lawrence).
  - *Picked by title or description only:* The Vintage Space on the "lost" cosmonauts (does it cover Bondarenko?), the Army's *Big Picture* film on Explorer 1, the French archive film on Félicette (narration may be French).
  - *Start times read from transcripts, not chapters:* Curious Droid's animal astronauts (fruit flies, Albert II, Dezik and Tsygan, Able and Baker), Scott Manley's two comsat histories (SCORE, Echo 1, Syncom 3, Early Bird), Curious Droid on nukes in space (Ariel 1) and on Armstrong (Gemini 8), The Vintage Space's von Braun film (the V-2, Disney), the Rice speech.
  - *Fan uploads that could disappear:* Disney's 1955 broadcast, CBS's Apollo 4 coverage, the *Frau im Mond* countdown scene.
  - *Kept unselected because they aren't in English:* the Gulag Museum's interview with Korolev's daughter, the French rocket documentary's chapters for Hector and Astérix, Korolev's funeral newsreel. Show any of them?
  
  Nothing decent turned up for 14 events (list in `docs/notes/video-catalog.md`). *Suggestion: skim the first group, then show the rest as they are and drop what disappoints.*
- [ ] **Videos for the 1970s through the 2020s** *(2026-12-17; PLAN, Phase 3, "Watch row")*: 349 videos on 203 events (besides the booster-catch sample), none watched yet. Worth a look first:
  - *Thin fields, small or unknown channels:* Wisioner (Plesetsk, 1980), Space Resources (Soyuz T-10-1), HistoryPod (Blue Marble), Pressure-Fed Astronaut (Hiten), Dark Space (Krikalev), Beyond the Fame with Jason Fraley (Eileen Collins), South Asia Times (Chandrayaan-3, a clip of ISRO's broadcast), CCTV+ China Space Station (the Shenzhou-20 crew on finding the crack; few views, and maybe not in English), WION (Baikonur pad).
  - *Picked by title or description only:* the Smithsonian's "Our Message to the Cosmos" (does it cover the Pioneer plaque, not just Voyager's record?), The Vintage Space on Spacelab (does it cover Spacelab 1?), PeriscopeFilm on Mariner 9, NASA's Expedition 1 cosmonaut (which one? name him in the caption), Scott Manley's Telstar video (does it cover the radiation that killed it?), and from 2010 on: Ellie in Space on the first Dragon (cheese), Demo-2 (Hurley), Webb (the engineer isn't named), Polaris Dawn and Fram2; JPL's "Curiosity Has Landed"; National Geographic's *Mars* segment on the first Falcon 9 landing; the two NASA TV uploads on the last shuttle landing and Dragon's capture (do they include Ferguson's and Pettit's words?); the Guardian's Zhurong clip (the family photo?); Firefly's Blue Ghost film; What About It!? on the first Starship flight.
  - *Start times:* Scott Manley's escape-systems video for Soyuz T-10-1 starts at 8:05, read from the transcript; the others are chapter marks.
  - *Fan uploads that could disappear:* CBS Evening News on Voyager at Saturn and Neptune (posted by Shatner Method), the Spaceflight101 uploads of NASA TV.
  - *Kept unselected:* a 1982 Soviet documentary on Savitskaya (probably in Russian), the Falcon 1 webcast recording (close to a live stream), Ellie in Space on the ship catch (a spare). Show any of them?
  - *Thin on purpose:* Bangabandhu-1 has only the launch (SciNews), since the celebrations in Bangladesh are in small uploads; Michaela Benthaus's Blue Origin film was posted two days before her flight.

  Nothing decent turned up for 24 events from the 1970s to the 2000s (list in `docs/notes/video-catalog.md`); every event from 2010 on has at least one. *Suggestion: skim the first two groups, then show the rest as they are.*
- [x] **More counters** *Decided 2026-12-19 (Kalin): add two, robots at Mars (Mars Pathfinder) and Landsat; done, the Right now page now has six, three by two. The other candidates stay in the note for later.* Was: *(2026-12-18; candidates with sources in `docs/notes/counter-candidates-2026-12-18.md`)*: which to add to the Right now page (four now; two more makes three by two, five more three by three), which to put only in their pages' sidebars, which ended stories get a frozen "final count", and whether to add the Arecibo message as a new event. *Suggestion: robots at Mars without a break (Pathfinder, 29 years) and the Space Age (Sputnik, 69 years, with "its first beeps are now more than 69 light-years away"); for five, add Landsat's unbroken record, China's station and the Arecibo message. Also: "most people alive today were born after" as a note on Apollo 17's counter.*
- [ ] **Calendar feeds: two small calls Claude made** *(2026-12-19; PLAN, Phase 8)*: the titles put the year first ("1969: Apollo 11: Neil Armstrong and Buzz Aldrin walk on the Moon"), and the subscribe links and build-your-own form live on a page of their own, `/calendar/`, linked from every page's footer, the This week page and the teacher page rather than the header (five links already fill it on phones). *Suggestion: keep both; after uploading, subscribe to one feed and see how the titles read in your calendar.*
- [ ] **Text document format** *(moved from PLAN; Kalin, 2026-12-17: later)*: Markdown in the repo is the source either way. Do you also want a Claude Doc to read and comment on?
- [ ] **Web pages** *(moved from PLAN; later)*: after seeing the pages, do you want the one-or-two-paragraph `summary` on every page, or are the teaser, "What they wanted" and the moments enough?
- [ ] **PDF vs print book** *(moved from PLAN; later)*: is the PDF the complete printable version and the book the curated one, or are they the same selection?
- [ ] **Tweets** *(moved from PLAN; later)*: post on anniversaries, in chronological order, or a mix?
- [x] **Non-commercial images in the print book** *Decided 2026-12-19 (Kalin): allow NC images in the book too, since it's sold at cost at most. "License unknown" images still can't go in, and `restricted` ones need permission, so the book build should flag those two for swapping. Noted in PLAN, Phase 2, "Open license, any image license".* Was: *(2026-12-17)*: the project takes NC-licensed images, which is fine for the free site and PDF, but a book that's sold, even at cost, is a gray area under NC licenses, and "License unknown" images can't go in it at all. *Suggestion: the book uses only public-domain, CC0, CC BY and CC BY-SA images (plus anything with written permission), and the book build flags the rest so they can be swapped. Decide before the book layout starts.*
- [x] **Content notes on event pages** *Decided 2026-12-19 (Kalin): keep them off the event pages; they stay on the teacher pages, lessons and lesson builder.* Was: *(2026-12-17; PLAN, Phase 3, "For teachers")*: 39 web events now carry `content_notes` (people die, animals die, forced labor, war and weapons, prison and persecution). Teachers see them on the teacher page, the lessons and in the lesson builder; the event pages themselves don't show them. *Suggestion: keep them off the event pages, which tell the hard parts plainly by design; if you'd like a hint there, a quiet line in the facts box ("Content note: people die") rather than a warning.*
- [ ] **Teacher feedback without a GitHub account** *(2026-12-19, Kalin: GitHub for now; we'll look for a better route later, before promoting to teachers.)* *(Kalin, 2026-12-20: he wants feedback to come by email, automated, to be worked out together with the monthly check of the Coming up events.)* *(2026-12-17)*: the teacher page's "Send feedback" link opens a GitHub issue form (`teacher-feedback.yml`), which needs an account. *Suggestion: add an email address or a free form for teachers once the site is public; GitHub until then. Creating a `teachers` label in the repo (Issues → Labels) would tag these.*
- [ ] **Students' letters to the editor** *(2026-12-17)*: the *You're the editor* lesson (grades 9–12) tells teachers their students' letters arguing to add or cut an event can go to the real editor through that feedback link. *Suggestion: keep it; a real editor reading their arguments is the best part of the lesson. Say if you'd rather not get them.* *(2026-12-19, teacher review: GitHub issues are public and GitHub doesn't allow accounts for children under 13, so the lesson should ask teachers to send the letters as one class batch, without student names, through the no-account route above. The lesson says so now; the route is still yours to choose.)*
- [x] **How the book picks were made** *Decided 2026-12-19 (Kalin): use Claude's draft for now; he'll audit the book's tiers later and change the picks (and the paragraph) then. The draft is on* You're the editor*'s picks sheet, in the editor's voice, and in VISION, "What makes the book". The audit is its own item below.* Was: *(2026-12-19, teacher review)*: *You're the editor* reveals the editor's 10 book picks from the 1990s' 33 events, then shows "the editor's rule for firsts". That rule decides which events get a web page, and every event on the students' list already has one, so it explains none of the book picks. The sheet needs a short paragraph on how you choose events for the book, in your words. *Suggestion: Claude drafts one from what the current book picks have in common, you rewrite it, and it goes into VISION too, since the book layout will need the rule anyway.*
  - *Claude's draft (2026-12-19), in the editor's voice, for you to rewrite:* "The printed book has room for about half of the web's events, and the music video uses the same set. I picked the moments that changed how people see Earth, the universe or themselves, like the Pale Blue Dot and the Hubble Deep Field; the turning points that started something new, like the first piece of the space station; and the stories with pictures strong enough to fill a page. Most records, failures, and firsts for one more country or group stay on the web, where every event still has its own page."
  - *Worth knowing before you write it, since students will spot it:* the 1990s picks include Hubble three times (launch, repair, Deep Field) and the Europe–America 500 gift capsule, but not Mae Jemison, the Mir fire or collision, or the Mars Climate Orbiter. Across the whole book, 110 of the 153 picks involve the United States, and few are failures or losses. That's good material for the lesson's debate, but the paragraph should say plainly what the book is for, so the reveal holds up.
- [ ] **Soyuz 33 on the web?** *(2026-12-19)*: of the five new Interkosmos events, Georgi Ivanov's (`1979-04-10-georgi-ivanov`) has a story that would catch a reader under your rule for firsts: the main engine failed in orbit beside Salyut 6 (the first such failure on a crewed flight, by a Bulgarian Academy of Sciences account), the backup was damaged too, and Rukavishnikov cut it by hand and flew a steep return at 8–10 g. *Suggestion: move it to tier 4 (it would need a goal, a cause and pictures); the other four stay at tier 2.*
- [ ] **Audit the book's tiers** *(Kalin, 2026-12-19: later)*: go over which events are at tier 6 (the book and the video), then rewrite "What makes the book" in VISION and on *You're the editor*'s picks sheet to match. Worth starting from the imbalances noted under "How the book picks were made" above (Hubble three times in the 1990s; 110 of 153 picks involve the United States; few failures or losses). The review sheet can do the tier changes.
- [x] **Future events: four calls before drafting** *Decided 2026-12-20 (Kalin, on cards): one timeline past a "today" line; split by output (web, text and tweets get everything, the book and video only Someday and the far future); far future = saving life from the Sun and settling the galaxy; add all four history candidates (Starcloud-1, Suncatcher's haiku, Kessler's 1978 warning, Russia's 2021 ASAT test).* Was: *(2026-12-20; `docs/notes/future-events-2026-12-20.md`, "Questions for Kalin")*: one timeline with a "today" line or a separate page; which outputs get future events; which far-future events, and how many; whether to add Starcloud-1, Suncatcher's haiku and Kessler's 1978 warning to the history. *Suggestions: one timeline; web, text and tweets get everything, the book and video only Someday and the far future; the Sun and the galaxy; yes to all three.*
- [ ] **Try the prompts** *(2026-12-17)*: paste the lesson builder's prompt (teacher page, "Build a lesson with AI") into ChatGPT, Gemini or Claude once, as a teacher would, and answer its questions. *Suggestion: one try each with a decade pasted in and with the whole-timeline file attached; tell Claude anything that went wrong and the prompt can be tuned.*

- [ ] **The same text twice on one page** *(polish pass, 2026-12-19; list in `docs/notes/polish-pass-2026-12-19.md`, "Worth a look")*: on about a dozen pages a moment repeats the goal or cause (Pale Blue Dot, Hubble Deep Field, Alcântara, Amos-6, Inspiration4, Chang'e 6, Starliner, Parker), and a few "Why it mattered" sections retell a neighboring event (Skylab 2, whose cause is also word for word Skylab's launch; Pioneer 10 at Jupiter; the second N1; Voyager 1 interstellar). *Suggestion: drop the repeat wherever the fact stays on the same page; nothing would leave the page.*
- [ ] **Goals and causes past four sentences** *(polish pass, 2026-12-19)*: about 45 run 110–145 words (Helen Sharman, Phạm Tuân, Tamayo Méndez, Soyuz TM-5, Ofeq 1, the SOHO and Gagarin causes...). Shortening them means cutting facts or moving the overflow into `summary`. *Suggestion: decide together with the `summary` question below.*
- [x] **"Why it would matter" on the future events** *Done 2026-12-20 (Kalin: "yes, please, lets improve these future pages"): all 42 now have one, the 39 new ones credited where they're someone's hope, with 22 new sources; `docs/notes/polish-pass-future-2026-12-20.md`, "Follow-up".* Was *(polish pass on the future events, 2026-12-20)*: only 3 of the 42 have a `meaning` (Haven-1, the debris cascade, the Sun). Some teasers carry it, but most are hooks, and for a future event what it would mean to people is most of the point. *Suggestion: write one or two credited sentences for each, Someday and far-future first, since those make the book.*
- [x] **The same thing twice on a future-events page** *Done 2026-12-20: Kessler's moment now keeps only what the teaser leaves out (Gabbard, his breakup records, the reporter); Haven-1's teaser drops the August 2025 target (still in its cause); Starcloud-1's teaser leads with the H100 and "Greetings, Earthlings!", and the Shakespeare training is a moment.* Was *(same pass)*: Kessler's teaser and a moment both tell the NORAD naming; Haven-1's teaser and cause both give the August 2025 target; Starcloud-1's title and teaser both mention Shakespeare. *Suggestion: as for the list above, drop the repeat where the fact stays on the page.*

- [ ] **Future events: calls Claude made while drafting** *(2026-12-20; `docs/notes/future-events-2026-12-20.md`)*: (1) the planned label is "Coming up", not "In the works", because Apophis, the Voyagers going quiet and the station's deorbit aren't projects anyone is working on; (2) the PDF (tier 4) takes the Coming up events too, since it's rebuilt with the site, while the book and video take only Someday and the far future as you asked; (3) ten of the 14 Someday events are at tier 6 (book and video), and space solar power, the Sun-lens telescope, terraforming Mars and star lifting at 4; (4) the planetary arrivals became separate events (Psyche; Europa Clipper and Juice together; MMX; Tianwen-3; Dragonfly), and Gaganyaan, SR-1 Freedom, the Moon reactor and Tianwen-3 were added from the "worth a look" list; Rosalind Franklin, Comet Interceptor and Tianwen-2 at 311P were left out. *Suggestion: keep all four.*

## Fact checks before the book

### Conflicts between sources

- [ ] `1958-03-17-vanguard-1` *(polish pass, 2026-12-19, from memory)*: the goal says "6.4 inches and 4 pounds"; NSSDCA gives 1.47 kg (about 3.2 lb). Check the event's source and fix if it's a rounding slip.
- [ ] `1982-09-09-conestoga-1` and `1984-10-30-commercial-space-launch-act` *(polish pass, 2026-12-19)*: Space Services is "run by" David Hannah on one page and "run by" Deke Slayton on the other. As far as Claude knows, Hannah founded and chaired it and Slayton was its president; word both pages that way once checked.
- [ ] `1959-04-09-mercury-seven` *(polish pass, 2026-12-19, from memory)*: the moment calls the LIFE magazine contract "NASA's exclusive deal"; it was the astronauts' own deal for their personal stories, which NASA approved. Check and reword.
- [ ] `2009-03-06-kepler`: NASA's 2015 story on Bill Borucki's retirement says the mission was accepted in 2000; NASA's 2024 history of Kepler says selected in 2001 (Borucki to Discover, 2012: funded in January 2000 against two rivals, approved officially in 2001). The event gives no year yet; settle it before adding one *(found 2026-12-18 while researching cause-and-effect links)*.
- [ ] `1933-08-17-gird-09`: GIRD-09 burned liquid oxygen with jellied gasoline, a hybrid; its title calls it liquid-fueled, which some historians give to GIRD-X instead. Retitle if needed.
- [ ] `1933-08-17-gird-09`: the teaser has the team racing the rocket to the woods "before its liquid oxygen boiled away"; RussianSpaceWeb's detailed account has the oxygen loaded at the launch stand, after the trip. Check the teaser's source *(moments pass, 2026-12-17)*.
- [ ] `1950-07-24-first-launch-cape-canaveral`: the teaser's tarpaper blockhouse and painters' scaffolding come from NASA's caption; Cliff Lethbridge (Spaceline) argues Pad 3 was neither primitive nor makeshift (underground rooms, a water deluge system). Fine for the web; the book could note both *(moments pass, 2026-12-17)*.
- [ ] `1958-03-17-vanguard-1`: the goal calls "grapefruit" the designers' own nickname; the new moment gives it as Khrushchev's jab (NRL). Check the goal's source; both may be true *(moments pass, 2026-12-17)*.
- [ ] `1961-04-12-gagarin-vostok-1`: the moment quotes him three minutes after liftoff, "I can see Earth… Beautiful, so beautiful!" The declassified transcript has him seeing Earth as the fairing came off (09:10 Moscow time), then the clouds and their shadows, "Beautiful. What beauty!" (about 09:11). None of the event's sources has it; cite the 2011 stenogram and match the wording *(moments pass, 2026-12-17)*.
- [ ] `1982-03-01-venera-13`: the new moment tells Siddiqi's version (NASA, *Beyond Earth*): Venera 14's soil probe tested an ejected camera cover instead of the ground. Don Mitchell's account has the probe landing inside the cap and perhaps still reaching rock. Check before the book; say "reportedly" if it stays unsettled *(moments pass, 2026-12-17)*.
- [ ] `1968-09-18-zond-5`: Pavel Popovich says the voice Jodrell Bank heard was his, spoken live from Yevpatoria through a jumper wire; Jodrell Bank and Bochum's director took it for a tape. Popovich also names the wrong president (Nixon; it was Johnson) and puts Borman's visit a month later (it was July 1969). The moment credits the story to him; check Siddiqi's *Challenge to Apollo* before the book *(moments pass, facts session, 2026-12-17)*.
- [ ] `1967-11-15-michael-adams-x15`: the moment's pre-drop radio lines ("I am just a tourist", the father ship) come from Check-Six's transcription of the 1968 accident board report, not the report itself. Check against the report before the book *(moments pass, facts session, 2026-12-17)*.
- [ ] `1990-01-24-hiten`: Belbruno's two accounts differ on where the engineer's knock came: New Scientist (2007) has him clearing out his JPL office after being let go; The Planetary Report (1992) has him already at Pomona College when James Miller walked into his office. The moment says "he later recalled" *(moments pass, facts session, 2026-12-17)*.
- [ ] `1980-03-26-arianespace`: ESA's own history (SP-1235, vol. II) dates the founding to 16 March 1980; the event uses 26 March, from ESA's archive page.
- [ ] `1990-01-24-hiten`: ISAS says Hagoromo was put into lunar orbit; NASA Science says contact was lost at release and nobody knows whether it hit the Moon or escaped. The moment follows NASA *(moments audit, 2026-12-17)*.
- [ ] `1990-12-02-akiyama`: the teaser has TBS paying a reported $12 million; the New York Times obituary (2026) calls the whole venture a $35 million stunt. Probably the fare against the total cost; say which in the book *(moments audit, 2026-12-17)*.
- [ ] `1995-02-03-sts63-collins-pilot`: NASA's photo shows seven of the Mercury 13 at the pad; Weitekamp's NASA history says eight of the eleven then living came to the launch. The moment gives both *(moments audit, 2026-12-17)*.
- [ ] `1996-02-15-xichang-long-march-crash`: Air & Space says the village beside the launch center vanished; Chen Lan (The Space Review) found the nearest village, Mayelin, still there and growing. The moment gives both, attributed; check which village Air & Space meant *(moments audit, 2026-12-17)*.
- [ ] `1997-07-04-mars-pathfinder`: the teaser says the lander bounced about 15 times; NASA/JPL's 2022 podcast says at least 16 *(moments audit, 2026-12-17)*.
- [ ] `2020-12-16-change-5`: choosing the flag's fiber took more than a year (Xinhua / People's Daily Overseas); Wuhan Textile University says its team's work on the flag ran eight years. The moment uses only the year for choosing the fiber *(moments audit, 2026-12-17)*.
- [ ] `2024-02-22-odysseus-im-1`: CTO Tim Crain put the software rework at an hour and a half (SpaceNews, The Space Review); CEO Steve Altemus said about 45 minutes in a later podcast (Masters of Scale). The moment follows Crain *(moments audit, 2026-12-17)*.
- [ ] `1992-11-16-europe-america-500`: dated at the launch (16 November) but titled for the splashdown (22 November, Museum of Flight); the sponsor is the Foundation for Social Inventions in the actor line, Social Innovations in UPI.
- [ ] `1995-02-03-sts63-collins-pilot`: closest approach to Mir was 37 feet by NASA's mission page (as the event says), 33 feet in a 2025 NASA history piece (the planned distance).
- [x] `2021-09-15-inspiration4`: the goal says the flight helped raise more than $240 million for St. Jude; a moment says more than $250 million. Pick one, from St. Jude. *Settled 2026-12-17: St. Jude's own page says more than $250 million against a $200 million goal; the goal now says so. The moment now repeats the goal, so it's on the polish list.*
- [ ] `2025-11-27-baikonur-pad-damage`: the service cabin weighs 17 tonnes in the teaser and in NASASpaceFlight (March 2026), about 20 in Ars Technica, 144 tons in NASASpaceFlight (November 2025).
- [x] `2026-11-25-shenzhou-24-pakistan`: SUPARCO calls Shenzhou-24 Tang Hongbo's second flight; the moment counts his third visit to Tiangong (Shenzhou-12, -17 and -24). Check against China Manned Space. *Settled 2026-12-17: Xinhua (24 and 25 November 2026) calls it his third flight and makes him the first to visit Tiangong three times; SUPARCO's timeline is wrong. No change.*
- [ ] `1979-04-10-georgi-ivanov`: Soyuz 33's landing site was 320 km southeast of Dzhezkazgan (Radio Bulgaria) or 120 km (Miteva's paper, which may be a typo). The event doesn't state it yet *(added 2026-12-19)*.
- [ ] `1981-05-14-dumitru-prunariu`: often called the last Interkosmos flight to Salyut 6 and the last flight of the original Soyuz spacecraft; find a source before using it *(added 2026-12-19)*.
- [ ] `1988-09-06-soyuz-tm-5-stranded`: who stopped the countdown to cast off the engine module. The Atlantic (2010) says Mohmand did; the Observer (2026) and James Oberg's retelling say Mohmand spotted it and Lyakhov shut the system down. The teaser follows the second; Oberg's "Secrets of Soyuz" (Launchspace, 1999) or a Russian account would settle it.

### Data to update

- [x] `2012-12-12-north-korea-satellite`: the Arms Control Association (2013) says the satellite never stabilized or transmitted; the `notes` said that was never established. *(Notes updated 2026-12-17.)*
- [ ] `2012-12-12-north-korea-satellite`: add the failed satellite to the teaser? (A small editorial call; Claude will propose wording in the polish pass.)
- [x] `2017-05-25-electron-first-launch`: the `notes` said the 2018 list's "$6 million" price wasn't checked; Spaceflight Now (2017) gives $4.9 million. *(Notes updated 2026-12-17.)*
- [ ] `2000-09-08-blue-origin-founded`: the Van Horn Advocate moment has no date and may be later than the 2003 land purchases. Date it, and keep the two apart until then.
- [ ] `2025-11-13-new-glenn-landing`: the first launch losing its booster (January 2025) is in the `notes` but unsourced; the ship's name, Jacklyn, for Bezos's mother, is from memory.
- [ ] `1980-09-18-tamayo-mendez`: the goal's sugar-crystal experiment (Azúcar) is sourced to MEK, a Czech spaceflight encyclopedia; cite Altshuler et al., "Cuban Techno-physical Experiments in Space" (Springer, 2014) for the book.
- [x] `1986-02-11-feynman-o-ring`: the clamp moment said he bought "the clamp" at a hardware store. *(Corrected 2026-12-17 from his own account in Physics Today: those clamps were too big for the glass, and the small one came from NASA's medical department.)*
- [x] `2019-10-18-all-woman-spacewalk`: the spacesuit story was a paraphrase of Reuters. *(Checked 2026-12-17 against NASA's 25 March 2019 release and its Tumblr explainer; the story is now the teaser, and NASA's side, a spare that needed 12 hours of crew time, is a moment.)*

### Unsourced claims in events' notes, by decade

Each needs a source before it's used, or comes out.

**Prologue to 1950s**
- [ ] `1949-06-14-albert-ii`: Albert I's altitude, if he's ever featured.
- [ ] `1955-03-09-disney-man-in-space`: the audience of 42 million.
- [ ] `1959-10-07-luna-3-far-side`: image rights for the far-side picture (Roscosmos; may not be public domain).

**1960s**
- [ ] `1960-08-19-belka-and-strelka`: "the first animals to orbit and return safely" needs an explicit source before the web page says it.
- [ ] `1961-04-12-gagarin-vostok-1`: the girl with Anna Takhtarova, often said to be her granddaughter.
- [ ] `1961-07-21-grissom-liberty-bell-7`: the hatch blowing early, his suit filling with water, the capsule raised in 1999.
- [ ] `1965-06-03-ed-white-first-american-spacewalk`: White's reluctance to come back in.
- [ ] `1969-07-03-n1-explodes-on-pad`: "largest non-nuclear explosion ever."

**1970s**
- [ ] `1971-06-30-soyuz-11`: "the only people to have died in space (above 100 km)."
- [ ] `1971-11-14-mariner-9`: Valles Marineris.
- [ ] `1973-05-25-skylab-2-rescue`: Joseph Kerwin as the first American physician in space.
- [ ] `1979-07-11-skylab-falls`: Esperance fining NASA for littering.

**1980s**
- [ ] `1981-04-12-sts-1`: "never flown with a crew before" (recheck against Starship); STS-2 as the first reuse of a crewed orbital spacecraft (date and wording).
- [ ] `1983-11-28-spacelab-1`: whether King Hussein and Barry Goldwater actually reached Owen Garriott by ham radio.

**1990s**
- [ ] `1995-03-22-polyakov-437-days`: that the single-flight record still stands.
- [ ] `1995-12-07-galileo-jupiter`: Germany's propulsion module (for a German actor line).
- [x] `1996-02-15-xichang-long-march-crash`: a second source for the two engineers' names. *(2026-12-17: the moment now credits Chen Lan, per Kalin's decision on unconfirmed reports; a second source would still let the label go.)*
- [ ] `1996-08-07-alh84001`: "most scientists came to doubt it," against a recent review.
- [ ] `1996-09-26-shannon-lucid`: a Russian official telling her the record was being offered to her.
- [ ] `1999-07-23-chandra-collins`: Chandra's budget status in the 2020s.

**2000s**
- [ ] `2003-08-22-alcantara-vls`: the planned launch date of 25 August, and the later cancellation of the VLS program.
- [ ] `2005-01-14-huygens-titan`: an ESA results source for channels carved by liquid methane.
- [ ] `2006-01-19-new-horizons-pluto`: the IAU vote date (24 August 2006, Prague).
- [ ] `2006-06-rocket-lab-founded`: the founding date (30 June 2006 in the 2018 list).
- [ ] `2006-07-12-genesis-i`: the idea's descent from NASA's TransHab.
- [ ] `2007-10-24-change-1`: Chang'e as the moon goddess of Chinese legend.
- [x] `2008-02-11-columbus-lab`: the Columbus Control Centre in Oberpfaffenhofen, now in the goal from ESA. *(Notes updated 2026-12-17, along with the stale "needs a human moment".)*

**2010s**
- [ ] `2012-06-16-liu-yang`: launched 49 years to the day after Tereshkova.
- [ ] `2012-08-05-curiosity-lands`: a NASA source for the ancient lake (candidate: JPL, 12 March 2013).
- [ ] `2013-05-12-hadfield-space-oddity`: a neutral view count (75 million comes from a speaker biography).
- [ ] `2013-07-19-day-the-earth-smiled`: MESSENGER photographing Earth from Mercury the same day.
- [ ] `2014-09-24-mangalyaan`: contact lost in 2022.
- [ ] `2014-10-31-spaceshiptwo-crash`: VSS Unity reaching space on 13 December 2018.
- [ ] `2014-11-12-philae-comet-landing`: "washing-machine-sized."
- [ ] `2016-04-16-beam`: the stalled first expansion attempt on 26 May.
- [ ] `2016-09-01-amos-6-explosion`: the June 2015 CRS-7 failure.
- [ ] `2017-05-25-electron-first-launch`: the Humanity Star on the second flight.
- [ ] `2018-02-22-starlink`: a current satellite count.
- [ ] `2018-05-11-bangabandhu-1`: Bangladesh as the 57th country with its own satellite (Banglapedia and BTRC say so; find a primary source), and its 2024 renaming.
- [ ] `2018-10-11-soyuz-ms-10-abort`: the first crewed launch abort since Soyuz T-10-1; MS-12's launch date.
- [ ] `2019-01-03-change-4-far-side`: Yutu-2 as the longest-working lunar rover.
- [ ] `2019-04-11-beresheet`: "thousands" of tardigrades (trim to "tardigrades" if unsourced).

**2020s**
- [ ] `2020-05-30-crew-dragon-demo-2`: the sons' toy dinosaur as the zero-g indicator.
- [ ] `2020-12-06-hayabusa2-returns`: amino acids and water-bearing minerals in the Ryugu samples.
- [ ] `2021-04-29-tiangong-tianhe`: the Long March 5B core stage's uncontrolled fall.
- [ ] `2021-05-14-zhurong-mars`: worked about a year, then never woke from winter hibernation.
- [ ] `2021-07-20-wally-funk`: Branson's flight nine days earlier; Funk's death in 2025.
- [ ] `2021-09-15-inspiration4`: "metal rods in her leg" (reword to match St. Jude or FAI); Isaacman as NASA administrator.
- [ ] `2023-04-20-starship-first-flight`: the pad's concrete and debris, and the scrutiny that followed.
- [ ] `2023-05-21-rayyanah-barnawi`: Sara Sabry's 2022 suborbital flight.
- [ ] `2024-02-22-odysseus-im-1`: IM-2 tipping over in March 2025.
- [ ] `2024-10-14-europa-clipper`: whether the December 2026 Earth flyby happened.
- [ ] `2026-07-10-long-march-10b-net-catch`: Zhuque-3's booster recovery on 18 August 2026.
- [ ] `2026-08-30-roman-telescope`: the mirror donated by a U.S. intelligence agency.
- [ ] `2026-11-18-voyager-1-light-day`: whether the data problem was fixed.
- [ ] `2026-11-21-bepicolombo-mercury`: the name, for Giuseppe "Bepi" Colombo.
- [ ] `2026-11-25-shenzhou-24-pakistan`: Namira Salim's 2023 suborbital flight, which makes Ali the first Pakistani in orbit.
- [ ] `2026-12-05-tianwen-2-kamooalewa`: the capsule's landing date.

### Image checks from the starter picks *(2026-12-17)*

Each is also in the item's `note`. None blocks the web pages; settle them before the book.

- [ ] `1984-07-25-savitskaya-spacewalk`: the lead picture ("Savitskaya welding") is public domain on Commons only through its Flickr uploader, "Espace Lollini", with no original source, and may be a painting rather than a photo.
- [ ] `1969-07-03-n1-explodes-on-pad`: Commons credits the 1967 photo of the N1 test model on its pad to the National Reconnaissance Office, but it looks like a Soviet ground photo.
- [ ] `1944-06-20-mw-18014-first-object-in-space`: the Mittelwerk engine-hall photo (1944) is tagged public domain on Commons with no named source.
- [ ] `1947-02-20-fruit-flies`: "V2 in White Sands" has no source or date on Commons.
- [ ] `1929-10-15-frau-im-mond-countdown`: the film still is credited to Horst von Harbou (died 1953), so it should be public domain in Germany too; confirm.
- [ ] `1982-03-01-venera-13`: the small color strip is "recolorized"; find out how, or replace it with a full-color panorama whose terms allow use (Don P. Mitchell's reprocessing is the best known).
- [ ] `1983-09-26-soyuz-t-10-1-pad-abort`: the 1974 Baikonur pad photo on NASA's site is credited to the USSR Academy of Sciences, so it's `unknown`.
- [ ] Picks chosen from their descriptions because Commons wouldn't send thumbnails (each `note` says "Chosen unseen"): the Salyut 7 model, Mir from STS-76, the KH-8 photo of the N1, the 1866 Columbiad plate. Look at them once they're fetched.

**From the Commons-dependent starter picks *(2026-12-18)*:**

- [ ] `2002-11-23-john-herrington`: the Chickasaw flute, eagle feather and seed pot on display at the National Museum of the American Indian are filed on Commons as STS-113 (his flight), but their descriptions say STS-133. Captions say only that the museum shows them among the items flown on his mission; confirm with NMAI.
- [ ] `2026-12-05-tianwen-2-kamooalewa`: the picture of Kamoʻoalewa from 300 meters is tagged public domain on Commons ("PD-because", credited to the China National Space Administration), so it's recorded as `unknown` until CNSA's terms are checked.
- [ ] `2010-12-08-dragon-first-orbit`: the lead picture is a flown Dragon hanging in SpaceX's headquarters (2012). It may be the second Dragon (the first to reach the station), not the one from December 2010; the caption doesn't claim which.
- [ ] `1962-04-26-ariel-1`: "Starfish prime 35mm frame" is credited to the US Department of Defense but licensed CC BY-SA 4.0 by its uploader; DoD photos are usually public domain. Recorded as Commons gives it.
- [ ] New Shepard boosters on four people events (`2021-07-20-wally-funk`, `2021-10-13-shatner`, `2024-05-19-ed-dwight`, `2025-12-20-michaela-benthaus`): the only free pictures are of a flown booster shown at Oshkosh in 2017, so each page has one, captioned as the type of rocket they flew. Swap in a photo of their own flight if a free one turns up.
- [x] Licenses SCHEMA has no value for: Korea's KOGL Type 1 (attribution only; KARI's photos of Nuri on Commons) and the GPL (the classic 1999 SETI@home screensaver screenshot). Both are usable under Kalin's rules. *Suggestion: add `KOGL-1` and `GPL-2.0` to SCHEMA's list, then add those pictures.* *Done 2026-12-19 (Kalin): both are in SCHEMA and the scripts (both count as free for the book), Nuri has two KARI photos (its launch on the first flight, the hero, and the rocket raised on the pad) plus KARI's CC BY film of the June 2022 launch, and SETI@home has the classic version 3.08 program.*

### Future events *(2026-12-20)*

- [x] **Chang'e-7** *Done 2026-12-20, cleanup pass: Xinhua (2025) confirms the four parts and the hopper; Xinhua and SpaceNews confirm the August 2026 delay ("does not meet launch conditions"); the cause now credits SpaceNews for a likely 2027 slip instead of azmth's "partners' date"; verified.* Was (`future-change-7`, `verified: false`): its four parts, the hopper and the August 2026 delay come from azmth, a secondary source; check against CNSA.
- [x] **Star lifting** *Done 2026-12-20, cleanup pass: three peer-reviewed accounts (Badescu and Cathcart 2006, Scoggins and Kipping 2023, Cirkovic 2018) confirm Criswell's 1983/1985 idea; the goal adds the 1983 Los Alamos conference and the 2023 result (up to 3 billion more years for a Sun-like star); verified. Criswell's chapter itself is still unread.* Was (`future-star-lifting`, `verified: false`): Criswell's 1985 chapter wasn't read; find a better source before the book.
- [x] **Goddard's "The Ultimate Migration"** *Settled for the page 2026-12-20, cleanup pass: the earliest specific publication is The Goddard Biblio Log (Friends of the Goddard Library), 11 November 1972, cited by O'Neill's The High Frontier (1977) and a 1984 law review; the Smithsonian's 1963 names no publication. The page says only "after his death", true either way; verified.* Was: (`future-generation-ship`, `verified: disputed`): first published 1963 (Smithsonian) or November 1972 (Gizmodo, Centauri Dreams)?
- [x] **Apophis** *Done 2026-12-20, cleanup pass: NASA gives a mean diameter of 340 m (long axis at least 450 m), so "more than 300 meters" stands; NASA confirms naked-eye visibility from the Eastern Hemisphere, now a moment.* Was (`future-apophis-flyby`): its size (JPL ">300 m", Bern ~375 m, often 340 m) and whether it will be visible without a telescope, before adding that.
- [x] **The Gateway's pause** *Done 2026-12-20, cleanup pass: NASA release 26-025, 24 March 2026, now a source.* Was (`future-sr-1-freedom`): March 2026 per the brainstorm (from Wikipedia); confirm from NASA.
- [x] **Mars launch windows** *Done 2026-12-20, cleanup pass: sourced to NASA (about once every 26 months) on both pages.* Was (`future-mars-city`, `future-first-starship-to-mars`): "about every two years" is stated without its own source; add Space.com's or NASA's.
- [x] **Spin gravity** *Done 2026-12-20, cleanup pass: Vast's own announcements (2022, 2023) now sourced; the goal adds that Vast was founded to build spinning stations, with a 100-meter one as its long-term goal.* Was (`future-spin-gravity`): Vast lists artificial gravity among its goals (brainstorm); find Vast's own words before adding it.
- [ ] **Videos for the future events** (`data/videos.yaml`): ten Isaac Arthur videos, picked from titles, descriptions and transcripts, none watched; several lengths and one publish date weren't read. His full "Starlifting" episode would beat the one-minute Compendium clip on star lifting.
- [ ] **Upkeep** *(Kalin, 2026-12-20: a monthly automated check of the Coming up events comes later, set up together with automated feedback by email; PLAN, Phase 3, "Automation, later")*: every Coming up event carries `as_of: 2026-12-20`; `build_text.py` warns when one is six months old or its target has passed.
- [x] **Four facts fixed in the polish pass** *(2026-12-20; recorded in each event's `notes`)*: the debris cascade's 2009 example (the Iridium satellite was working, not dead); Odin was AstroForge's second spacecraft, after Brokkr-1 (2023); von Braun's novel came out in 2006, so only the appendix came out "in his lifetime"; Proxima b was found four months after Starshot's announcement.
- [x] **Moments on the future events** *(polish pass, 2026-12-20)*: 38 of 42 had none. *2026-12-20: the 11 at tier 6 (the book) now each have a sourced moment (LCROSS's "we found water", AstroForge's "Odin't", Skylab's laps around the lockers, Mass Driver 1's scrounged parts, the medaka fish, von Braun's "Elon", Artsutanov's newspaper article, Starshot on Gagarin's anniversary, Goddard's sleeping travelers, the lost Moon, Fermi's lunch). 27 Coming up events still have none.* Fold into the moments pass. *Done 2026-12-20 (Kalin: "sure, go ahead with the moments"): the other 27 now have one each, sourced; every future event has a moment. List in `docs/notes/polish-pass-future-2026-12-20.md`, "Moments on the Coming up events".*

## Gaps

- [ ] **Two events marked `verified: disputed`:** Xichang (the death toll) and ALH84001 (whether the features are biological). Both are disputed on purpose and say so; recheck before the book.
- [x] **59 events at tier 4 and up with no moment** (see "A moments pass" above). *Done 2026-12-17 in the moments pass: every web event now has at least one moment; see `docs/notes/moments-pass-2026-12-17.md`.*
- [x] **38 web events whose only moments were plain facts** (Laika, Luna 2 and 3, Apollo 13, Viking 1, Mir, Webb's launch, DART, Roman and the rest). *Done 2026-12-17, the moments pass's facts session: each now has a human moment; list in `docs/notes/moments-pass-2026-12-17.md`.*

<details>
<summary>The list</summary>

~~Prologue to 1950s~~ *(all nine done in the moments pass, 2026-12-17; see `docs/notes/moments-pass-2026-12-17.md`)*: `1944-06-20-mw-18014-first-object-in-space`, `1947-02-20-fruit-flies`, `1949-06-14-albert-ii`, `1950-07-24-first-launch-cape-canaveral`, `1955-03-09-disney-man-in-space`, `1958-03-17-vanguard-1`, `1959-01-02-luna-1`, `1959-05-28-able-and-baker`, `1959-08-14-explorer-6-first-photo-from-orbit`

~~1960s~~ *(all 25 done in the moments pass, 2026-12-17)*: `1960-04-01-tiros-1`, `1960-08-12-echo-1`, `1960-08-19-belka-and-strelka`, `1961-02-22-hector-the-rat`, `1961-07-21-grissom-liberty-bell-7`, `1962-08-31-communications-satellite-act`, `1962-09-29-alouette-1`, `1964-10-10-syncom-3-tokyo-olympics`, `1965-04-06-early-bird`, `1965-06-03-ed-white-first-american-spacewalk`, `1965-11-26-asterix`, `1965-12-15-gemini-6a-7-rendezvous`, `1966-01-14-korolev-dies`, `1966-02-22-kosmos-110`, `1966-03-01-venera-3`, `1966-03-16-gemini-8-first-docking`, `1966-04-03-luna-10`, `1966-08-23-lunar-orbiter-1-earth-from-moon`, `1966-09-08-star-trek-premieres`, `1967-01-27-outer-space-treaty`, `1967-01-27-apollo-1-fire`, `1967-04-24-soyuz-1-komarov`, `1967-11-09-apollo-4`, `1968-03-27-gagarin-dies`, `1969-07-03-n1-explodes-on-pad`

~~1970s~~ *(all 16 done in the moments pass, 2026-12-17)*: `1970-02-11-ohsumi`, `1970-12-15-venera-7`, `1971-04-19-salyut-1`, `1971-11-14-mariner-9`, `1971-12-02-mars-3`, `1972-07-23-landsat-1`, `1973-12-04-pioneer-10-jupiter`, `1974-03-29-mariner-10-mercury`, `1975-04-19-aryabhata`, `1975-05-30-esa-founded`, `1975-10-22-venera-9`, `1977-08-20-voyager-golden-record`, `1978-01-astronaut-class-of-1978`, `1978-02-22-first-gps-satellite`, `1979-09-01-pioneer-11-saturn`, `1979-12-24-ariane-1`

~~1980s to 2010s~~ *(all nine done, 2026-12-17)*: 1980s: `1982-03-01-venera-13`, `1983-01-25-iras`, `1984-01-25-reagan-space-station`, `1984-10-30-commercial-space-launch-act`

1990s to 2020s: `1990-12-08-galileo-finds-life-on-earth`, `2007-01-11-china-asat-test`, `2009-02-03-iran-omid`, `2009-02-10-iridium-cosmos-collision`, `2012-12-12-north-korea-satellite`

</details>

## Leads (optional additions)

Possible moments, quotes and events noticed along the way. Nothing is wrong if these stay unused.

- [ ] `2013-05-12-hadfield-space-oddity`: the video came down after a year to honor the license from Bowie's publisher, then went back up under a new agreement; Hadfield wondered whose copyright law applies on a station built by 15 countries.
- [ ] `2007-11-07-kaguya-earthrise`: Kaguya's project scientist watched Apollo 11 as a student (JAXA interview; his name doesn't load in the page's text).
- [ ] `1998-11-20-zarya`: the launch-day mood at Baikonur, or who chose the name.
- [ ] `1990-04-24-hubble-launch`: Bob Odom's line about observing from the ground being like birdwatching from the bottom of a lake (a quote; needs its source).
- [ ] `2023-09-24-osiris-rex-sample`: Dante Lauretta's "time capsule" line (a quote; needs its source).
- [ ] `1933-08-17-gird-09`: a Russian popular-science book (S. Venetsky, *V mire metallov*) has Korolev's mother recalling him asking for anything silver to solder the engine, and her bringing the family's only two silver spoons. A lovely moment beside the spoons-and-samovars one, if a better source turns up.
- [ ] Possible new events: GPS opening up fully to civilian use (`1978-02-22-first-gps-satellite`'s notes; *its 1983 start, Reagan's promise after KAL 007, is now a moment there, 2026-12-17*); the 2014 citizen-science team that took control of ISEE-3/ICE again (`1985-09-11-ice-comet`; *now a moment there, 2026-12-17, so it probably doesn't need an event of its own*); Zhuque-3, China's second booster recovery (August 2026).
