# Vision and editorial guide

> On the surface it's about spaceships and engineering. Underneath, it's about the human spirit.

Everything in this project (the text timeline, the web pages, the PDF, the music video) follows this guide. When in doubt, ask: **what did this mean to people?**

## What every entry has to answer

1. **What happened**, in plain words.
2. **Who did it:** the nation or organization (shown as a flag or badge), and the named people where we know them.
3. **Why it matters to humanity.** Not "the first X-class booster to achieve Y." Instead: what changed for us, how we saw ourselves, who got to dream afterwards. It lives in the teaser when that's the most interesting thing about the event, and in `meaning` when the teaser is a different hook (see "Teasers"). The `goal` carries it too: what people hoped this would do for people. One or two paragraphs on the web and in the PDF, later, in `summary`.

## Principles

**People as much as machines.** For every photo of hardware, find one of people: crews, engineers, mission controllers, the seamstresses who sewed Apollo suits, families at the launch, crowds watching on TV, kids. Bring the hidden figures forward too. Katherine Johnson, Margaret Hamilton, and Sergei Korolev, whose name was a state secret until he died.

**Honor the cost.** Name every person who died. Acknowledge the animals who went first, plainly, without glossing over it and without milking it. The space age grew out of weapons and rivalry, and the V-2 was built with forced labor. Say so briefly and honestly. Part of the story is how people turned those beginnings into a way of seeing our whole planet.

**The whole world, not just two superpowers.** Every nation's first belongs in the data, along with international partnerships and private and nonprofit efforts. The ISS was built by former rivals.

**Not every first makes the web.** A first for every country, group and kind of task would swamp the timeline, so a first earns a web page (tier 4) when it opens space to a very large part of humanity (the first woman, the first person from a continent, the first of African descent) or when its story would catch a reader's attention. A first that only adds one more country or group stays at tier 2, in the text timeline (*Kalin, 2026-12-17*; the tweets had them too until 2026-12-30, when he had the tweets match the web). Don't cut such firsts to 0.

**What makes the book** *(Kalin, 2026-12-25: he approved the picks; the wording is Claude's)*. The printed book has room for about a third of the web's events, and the music video and the highlights calendar use the same set (tier 6). Three questions decide. Did it change what came next, or how people see themselves? Would you retell it to a friend? Does it have a picture worth a full page? Two strong answers get an event in, and so does one extraordinary one. Being first isn't enough by itself. When two events tell the same story, the better one goes in and the other can be a line on its page. The page plan is `data/book.yaml`, and the reasons are in `docs/notes/book-picks-2026-12-25.md`. The same rule, in the editor's voice, is on *You're the editor*'s picks sheet (`data/teachers/lessons/youre-the-editor.yaml`): change both together.

**Wonder.** The images that changed how we see ourselves get prominence: Earthrise, Blue Marble, the Pale Blue Dot, the Deep Field, "The Day the Earth Smiled," JWST's first light.

**Why it matters back home.** Weather forecasting, GPS, search and rescue, medicine developed in orbit, climate monitoring. These connect a reader's everyday life to all of this.

**Truth over legend.** Every fact needs a source. No myths (NASA didn't invent Tang or Velcro; Opportunity's "last words" were a journalist's paraphrase; Armstrong never said "Good luck, Mr. Gorsky"). If something is disputed, say it's disputed. **Unconfirmed reports can stay, even in the book,** as long as they're labeled: say who reported it ("according to…", "reportedly"), give any denial, and never state it as fact (*Kalin, 2026-12-17*).

**A light touch is welcome.** The 2018 list had wry humor ("always test everything first"). Humor is human. Use it sparingly, and never about losses.

## Human moments

*(Kalin, 2026-12-12: "be on the lookout for more human moments like this.")*

These details are the heart of the project. Some examples:
- Glenn asking for Katherine Johnson to check the computer's math by hand.
- Leonov secretly letting air out of his suit to get back inside.
- JPL engineers coloring the first Mars picture by hand.
- A newspaper's fax machine scooping Moscow on the first photos from the Moon.
- Soviets and Americans named side by side on the Apollo 15 memorial.

**While researching, actively hunt for them.** Things to look for:
- what someone said
- a mistake, or a joke
- a small kindness
- the person on the ground who noticed
- a child who watched and grew up to fly
- what happened to the animal afterward

They go in the event's `moments` field: short, in our own words, with any quote under 15 words, and backed by one of the event's `sources`. The best one can be promoted into the teaser. The rest appear as bullets in the text, captions on the web and in the PDF, and on-screen text in the video.

Aim for at least one moment on every event that makes the PDF (tier 4 and up). `notes` stays internal: corrections, open questions and things to verify.

## Teasers

*(Kalin, 2026-12-16: "whatever is most interesting, whatever will capture the reader's attention about that event. so it could be the why, it could be a failure, it could be a quote, or the ingenuity that saved them, even some side-note.")*

The `teaser` is the line under the title on the timeline and the lead on each page, so it's the most-read text in the project.
- **The single most interesting thing about the event**: the motive, a failure, a quote, the ingenuity that saved them, a side note. Often it's still what the event meant; then it stays as it is.
- **One or two sentences.** Never repeats the title (see "Voice").
- **Losses keep the names.** When people died, the teaser names them, whatever else it says. The exception is a loss whose victims were never named, such as Xichang in 1996 (*Kalin, 2026-12-17*).
- **Nothing is dropped.** When a teaser is replaced, its old text moves, in its own words where possible: to `meaning` if it says what the event meant, to `moments` if it's a human detail, or into the `goal` if it's the motive. Never just delete it. The same goes for every later change to a teaser.
- **A moment promoted to the teaser moves there** instead of being copied, so the page doesn't say it twice. Any detail the teaser leaves out stays behind as a shorter moment (Luna 2's replica, now in Abilene). *(Kalin, 2026-12-16: "that all sounds good to me" to the test batch and its rules.)*

**`meaning`** holds what the event meant for people (one or two sentences) when the teaser is a different hook. It's shown under "Why it matters" (in the present tense: Kalin, 2026-12-29, because the value of these events lives on after the mission is over), after "What they wanted" and "What went wrong". Leave it out when the teaser already says it.

## What they wanted, and what went wrong

*(Kalin, 2026-12-16: "one to four sentences explaining what the people wanted to accomplish with the mission... and with accidents, maybe what caused it?")*

Two fields, `goal` and `cause`, 1-4 sentences each. Intent is one of the most human parts of the story, so it fits the theme.

**`goal`: what they set out to do, at the time.** Not what it meant afterwards (that's the teaser or `meaning`). *(Kalin, 2026-12-16: nearly required for every web event, "with the exception of maybe a few of the accidents.")*
- **Give the public reason and the real one when they differ.** Corona was announced as a biology program; Sputnik was IGY science and a race to beat Vanguard; Kennedy told Webb he was "not that interested in space." Where the two match, don't invent tension.
- **Credit motives to the people who stated them** ("Kennedy told...", "ISRO said plainly..."), backed by a source. No mind-reading.
- **Culture, ideas, policy and companies have one too:** Roddenberry's vision for Star Trek, a company's stated mission, what a law was meant to do, what a publisher wanted from a novel, what scientists were looking for when they found something else. For a photograph, the mission's goal and how the picture came about.
- **Bake in the human aspiration** where the people behind it stated one: what they hoped it would do for people (Sagan wanted us to see how fragile Earth is; Roddenberry wanted a crew of equals). Still credited, still sourced.
- **Accidents may go without** when the only "goal" would be routine training or a test (a training fire, a crash on a ferry flight). Give them a `cause` instead.
- **A goal may repeat a little of the teaser,** but must stand on its own, since the teaser can change.

**Both sections stand on their own.** They may appear without the title or the other sections (a PDF page, a tweet, a video caption), so name each person on first mention, even if the title already does.

**`cause`: what went wrong (losses and failures only).**
- **Go past the immediate trigger to what investigators found behind it:** the decisions, the pressure, the warning that went nowhere. Challenger's cause is the O-ring; the Rogers Commission's finding is a joint known to be flawed since 1977 and a habit of treating damage as normal.
- **Stick to official investigations** (Rogers, CAIB, NTSB, mishap boards) and say plainly when accounts differ or the cause is unknown (Laika's overheating, some Soviet-era accidents).
- **Don't repeat the teaser.** Many loss entries already name the trigger there; the cause section adds what's behind it. Check the two side by side.
- **No blame without a finding.** Name a person's mistake only as investigators described it, with the system that let it happen.

## The future

*(Kalin, 2026-12-20: missions in the works, a possible debris cascade, Someday ideas and a couple of far-future events, on the same timeline past a "today" line.)*

- **The same questions apply,** in the future tense: what would happen, who is doing it, and what it would mean for people. Credit every plan, date and hope to whoever stated it ("NASA aims...", "Musk said in December 2026..."); a target date is someone's promise, not a fact.
- **"What stands in the way" keeps the no-sugarcoating rule.** Every future event says what could stop it: slipped dates (Haven-1's first target was August 2025), unsolved problems (Starship's refueling, cooling chips in a vacuum), money and politics. Say it plainly, without cheerleading or scoffing.
- **The bar** *(bends Decision 4, "announcements that never happened")*: a Coming up event needs hardware built or flying, or a target an agency stands behind; a Someday event needs real physics and a real history, and names its first dreamer (`since`), since most of these ideas are older than people think. No deep-time trivia: far-future events are vague but meaningful (*Kalin, 2026-12-20*: precise far-off dates "don't mean much to a human").
- **Hope is part of the story.** The goal of a Someday or far-future event ("The dream") is what its dreamers hoped it would do for people, credited to them.

## Voices

*(Kalin, 2026-12-16: "if we went looking for quotes for these events, even if they're from random commentators on the ground, we might find some interesting stuff")*

The `quotes` list holds what people said: the crew, mission controllers, engineers, families, reporters, someone in the crowd. They all appear under "Voices" on the web page; the featured one, the strongest, goes first. *(Kalin, 2026-12-17: no separate pull quote; the one that used to sit above "Moments" now leads Voices.)*
- **Look beyond the famous line.** NASA's oral histories and mission transcripts are full of controllers, engineers and families, and they're public domain.
- **Trace every quote to a real source**, and give the speaker and the moment (`context`). Famous lines are where myths live: if a quote is usually misremembered, use the real wording and say so in `note`.
- **Keep them short.** Under 15 words when the source is a book, a news story or any other copyrighted text; take no more than one quote from each such source per event. Longer is fine from public-domain records (NASA and other U.S. government transcripts, reports and speeches) and from anything published before 1929.
- **A quote goes in one place.** If a line is already part of a moment, don't repeat it in `quotes`.
- No quote is better than a weak one. Not every event needs one.

## Videos to watch

*(Kalin, 2026-12-17: "add a youtube videos section to any event where we can find a decent youtube video")*

Each event page can have a **Videos** section, at most six videos *(Kalin, 2026-12-23; was three)*: newsreels and other films we can show, and YouTube videos: people explaining the event (The Vintage Space, Scott Manley, What About It!?, Ellie in Space, Everyday Astronaut, Curious Droid...), footage, and interviews with people who were there.
- **Six at most, films included** *(Kalin, 2026-12-23; it was three)*. One or two is fine, and none is better than a weak one. Prefer creators who know the subject and cite their sources (Amy Shira Teitel publishes hers). Extra candidates can stay in the file as `selected: false`.
- **No live streams** *(Kalin, 2026-12-17)*: the summaries and highlight videos made afterwards tell it better than hours of stream. Clips of old TV coverage (Cronkite on 20 July 1969, say) are footage, not live streams, and are fine.
- **Point at the moment.** For a long video, start (and if it helps, end) at the part about this event. A two-hour documentary can serve several events, each with its own start.
- **The caption is ours**: one line in this project's voice saying why it's worth watching, not the video's title. The title and the channel are on the card too, so the creator gets the credit.
- **Other languages are fine, labeled** *(Kalin, 2026-12-28)*: where there's little in English, one good video in another language per event. Its caption starts with the language ("In Czech: ...", "In Russian, with English subtitles: ...").
- **Watch it before it's final.** Claude can find videos and read their descriptions, chapters and transcripts, but can't watch them; a video picked by Claude is `picked_by: claude` until Kalin has seen it.
- Videos aren't a source. A fact on the page still needs a source in `sources`.

## Threads

Threads are stories that run across decades and tie entries together. They give the web version a second way to navigate besides chronology, and they give the music video its emotional arcs. A starting set:

| Thread | Example arc |
|---|---|
| **Who gets to go** | Gagarin → Tereshkova → Remek → Ride → Bluford → Jemison → Tito → Ed Dwight at 90 → Artemis II |
| **Looking back at Earth** | V-2 photo 1946 → Explorer 6 → Earthrise → Blue Marble → Pale Blue Dot → The Day the Earth Smiled |
| **The fallen** | Komarov → Apollo 1 → Soyuz 11 → Challenger → Columbia → Alsbury |
| **The animals who went first** | fruit flies → Albert II → Dezik & Tsygan → Laika → Belka & Strelka → Ham → Félicette |
| **Machines that outlived their missions** | Pioneer 10 → Voyager → Spirit & Opportunity → Ingenuity |
| **Star Trek and the dream** | 1966 premiere → Nichelle Nichols recruits astronauts → Mae Jemison → Shatner flies in 2021 |
| **Rivals to partners** | Sputnik → Apollo–Soyuz → Shuttle–Mir → ISS |
| **New worlds** | Luna 2 → Venera → Viking → Voyager → Huygens → New Horizons → Perseverance |
| **Gifts to Earth** | TIROS → Landsat → GPS → COSPAS-SARSAT → space medicine |
| **Opening space to everyone** | Commercial Space Act → SpaceShipOne → Falcon 1 → Dragon → Inspiration4 → Polaris Dawn |

## Voice

Warm, clear, specific. Short sentences. Concrete details beat adjectives: "Laika's capsule had no way home" lands harder than "a tragic sacrifice." Write for a curious 14-year-old and a retired engineer at the same time.

**Kalin's feedback on the first draft (2026-12-12):** cleaner, more dramatic, less redundant. In practice:
- **The teaser never repeats the title.** The title says what happened. The teaser gives the detail that makes a reader want more: what it meant, or the human moment that makes it land.
- **Lead with the strongest image or fact.** Cut warm-up clauses ("For the first time, …", "In a first, …").
- **One idea per sentence; two sentences max.** If it needs more, it goes in `summary` later.
- **Drama comes from specifics and stakes,** not adjectives: who was at risk, what was unknown, what it cost.

**Get to the point** *(Kalin, 2026-12-22: "We always want to get to the point as efficiently as possible")*. It started with the Contribute page, which over-explained, and holds for everything on the site:
- Say it once, in the fewest words that are still clear. If a heading already says it, leave the sentence out.
- Don't list every case or explain what a button will show anyway. One link or button for a job, not one per variation.
- Cutting words never cuts facts from an event *(Kalin, 2026-12-22: "We don't need to start cutting actual info")*: see "Nothing is dropped" under "Teasers".

**House style** *(polish pass, 2026-12-19; `docs/notes/polish-pass-2026-12-19.md`)*:
- Quotations in double quotes (the pages curl them); single quotes only for a quote inside a quote. "Percent", not %; "U.S." with periods.
- **Metric first, with American units in parentheses** *(Kalin, 2026-12-28)*: "406,771 km (252,756 miles)", "14.4 km (47,400 feet)", "43 °C (109 °F)", "a 60-meter (200-foot) mast". After a figure write km, kg, km/h and mph; spell out the rest, and give big weights in metric tons (pounds). Convert to no more digits than the original has, and once per paragraph.
- One unit only, metric: titles, and loose amounts ("thousands of kilometers", "a few meters"). Quotes, a round "ton", film sizes, g-forces, and stories where the unit is the point (Mars Climate Orbiter) stay as they are.
- One idea per sentence holds in goals and causes too: split a chain of semicolons or "and ... and" into sentences rather than adding clauses.
- A moment can appear on its own (a caption, a tweet), so give a person's full name there when a surname alone would leave a reader guessing.
- Watch "then the oldest" and "the oldest person yet to fly": they can read as "hasn't flown yet". Say "at the time".
