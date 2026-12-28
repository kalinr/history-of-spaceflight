# Data schema (proposed)

One structured data source feeds every output: the text timeline, the web pages, the printable PDF, the print book, the music video, and the tweet series. Nothing is written twice.

- Events live in `data/events/<decade>.yaml` (`1940s.yaml` … `2020s.yaml`), so a session only has to load the era it's working on. Pre-1945 events go in `prologue.yaml` with `prologue: true`.
- Lookup tables: `data/actors.yaml` (flags and names) and `data/threads.yaml` (story threads).
- The outputs and the tier each starts at: `data/outputs.yaml` (see "Choosing what each output includes" below).
- `scripts/build_text.py --check` validates everything: required fields, known actor codes and threads, unique ids, tiers and output names. It also prints how many events are at each tier and in each output.
- YAML because it's easy for a human to read and edit in a GitHub diff.
- Fields marked *(Phase 2+)* stay empty until that phase.

```yaml
- id: 1961-04-12-gagarin-vostok-1      # date + short slug; doubles as the web page URL
  date: 1961-04-12                     # ISO 8601; see "Dates" below
  date_precision: day                  # day | month | year (quarter | decade for future targets)
  date_note: ""                        # e.g. "landing date; launched 22 Feb"
  title: Yuri Gagarin becomes the first human in space
  actors:                              # drives the flag/badge display
    - country: USSR
      org: OKB-1 (Korolev design bureau)
  craft: Vostok 1
  people: [Yuri Gagarin, Sergei Korolev]
  categories: [human-spaceflight, first]
  threads: [who-gets-to-go]            # see VISION.md
  content_notes: [deaths]              # optional: hard topics, for teachers; see "Content notes" below
  tier: 6                              # 0-6: where it appears (6 book ... 1 tweets, 0 nowhere); see below
  outputs: {}                          # optional, rare per-output exceptions, e.g. {video: drop}; see below
  teaser: >-                           # required: the line under the title on the timeline, and the lead on the page
    One or two sentences: the most interesting thing about the event. See VISION.md, "Teasers".
  goal: >-                             # nearly required on web events: what the people behind it set out to do, 1-4 sentences
    The stated aim, and the real motive where they differ. See VISION.md, "What they wanted".
  cause: >-                            # optional, losses and failures only: what went wrong, 1-4 sentences
    What investigators found, beyond the immediate trigger. See VISION.md, "What went wrong".
  meaning: >-                          # optional: what it meant for people, 1-2 sentences, when the teaser is a different hook
    Often the old teaser's text. See VISION.md, "Teasers".
  summary: ""                          # (Phase 3) one or two paragraphs for the page and PDF
  quotes:                              # optional: what people said, at the time or about it (see VISION.md, "Voices")
    - text: "Poyekhali! (Let's go!)"
      speaker: Yuri Gagarin             # who said it
      context: at liftoff               # optional: who they were, and when or where they said it
      source: Vostok 1 communications   # citation shown on the page
      url: https://...                  # optional link; must also be listed in the event's sources
      note: ""                          # optional: e.g. "Often misquoted as ..."
      featured: true                    # optional: listed first under "Voices" (default: the first one)
  moments:                             # human moments: short, vivid, sourced details (see VISION.md)
    - "Three minutes after liftoff he radioed: \"I can see Earth… Beautiful, so beautiful!\""
  sources:
    - title: NASA — Yuri Gagarin, First Man in Space
      url: https://...
  verified: true                       # true | false (not yet checked) | disputed (sources conflict on the core claim)
  from_2018: L18                       # line in data/original-2018.txt this came from, if any
  prologue: false                      # true only for pre-1945 events in prologue.yaml
  notes: "Corrected from 2018 list: ..."  # internal only: corrections, open questions, things to verify (never shown)
  media: []                            # (Phase 2)
```

**Quotes** *(changed 2026-12-16: the single `quote` became the `quotes` list)*: all of them are listed under "Voices" on the web page, the featured one (or the first) leading. *(Kalin, 2026-12-17: the big pull quote above "Moments" is gone; it now leads the Voices list.)* The text timeline lists them all. `build_text.py` checks each has `text`, `speaker` and a `source` or `url`, and that any `url` is also in `sources`.

`goal`, `cause` and `meaning` are left out (not left empty) where they don't fit. They appear on the web pages, after the teaser, under "What they wanted", "What went wrong" and "Why it mattered", and in the text timeline as labeled lines. `scripts/set_text.py spec.yaml` writes them (and `teaser` and `summary`) into the event files from a short spec, without reformatting anything else, and appends any new quotes, moments and sources (*added 2026-12-16*).

*(Changed 2026-12-16: `why_it_matters` was renamed `teaser`, because it's now whatever hooks a reader, not necessarily the event's significance (Kalin). Where the significance is no longer in the teaser, it goes in the new `meaning` field.)*

## Future events *(Kalin, 2026-12-20)*

The timeline runs on past a "today" line into what hasn't happened yet. Future events live in `data/events/future.yaml` and carry a `future` block; everything else about them (title, teaser, goal, cause, meaning, moments, sources, media, tier) works as for any event.

```yaml
- id: future-artemis-iv          # no date in the id, so the page keeps its address when the date slips
  date: 2028-01-01               # Coming up: the target, at the start of its period
  date_precision: year           # day | month | quarter | year | decade (quarter and decade: future only)
  future:
    kind: planned                # planned | possible | someday | far
    as_of: 2026-12-20            # planned, possible: the day the status was last checked
    when: By the end of 2028     # shown instead of the date; required for `far`
    order: 10                    # undated events (someday, far, a possible with no date): their order
    since: 1895                  # optional: the year the idea was first put forward ("An idea since 1895")
```

| Kind | Label | Goal / cause / meaning headings | Date |
|---|---|---|---|
| `planned` | Coming up | What they want / What stands in the way / Why it would matter | required (the target) |
| `possible` | Could happen | How we're trying to stop it / What could set it off / If it happens | optional |
| `someday` | Someday | The dream / What stands in the way / Why it would matter | none; `order` |
| `far` | The far future | The dream / What stands in the way / Why it would matter | none; `when` and `order` |

- **Order** (`sort_key()` in `build_text.py`, used by every output): dated events by date (history, then Coming up; for the same start date the narrower target first), then undated Could happen, Someday and the far future, each in its `order`. Someday events go from the nearest-seeming to the farthest (Moon ice before space elevators, generation ships near the end).
- **No countries or flags on Someday events** *(Kalin, 2026-12-27)*: they keep `actors` in the data, but `shown_actors()` in `build_text.py` leaves them out of every output.
- **The checks** (`build_text.py`): only a future event may be dated after today; Coming up needs a date and `as_of`; Someday and far-future events have no date; undated ones need `order`; far-future ones need `when`; no counters on future events. Upkeep warnings, not errors, flag a Coming up event whose `as_of` is over six months old or whose target period has passed (it flew, slipped or was cancelled). Check them on every pass over the data.
- **When one happens:** move it to its decade file, drop `future`, give it its real date and precision, and keep its id. If it's cancelled, lower its tier to 0 with the reason, like any cut.
- **Outputs:** web, text and tweets take every future event (tier 4); the book and video only Someday and the far future (tier 6), since target dates go stale in print (*Kalin, 2026-12-20*). Future events stay out of the calendar feeds, This week and the counters, which are about anniversaries. The teacher downloads mark them (`future` in `events.json` and the CSV, "Not yet happened" in the AI text).
- **Actors:** who is working on it now, or, for an old idea, the dreamer's country. `WORLD` ("Everyone on Earth", no flag) is for the far future.

## Content notes *(2026-12-17)*

`content_notes` lists the hard topics in an event's story, so a teacher can decide before showing its page to a class. The ids and their labels are in `data/content-notes.yaml`:

| Id | Label | When |
|---|---|---|
| `deaths` | People die | People die in the story (an accident, a disaster, an attack, in prison) and the page says how |
| `animal-deaths` | Animals die | Animals sent on or around a flight die, or are put down afterwards |
| `forced-labor` | Forced labor | Prisoners forced to work: the Nazi camps, the Gulag |
| `war` | War and weapons | War, or weapons of war (bombing, missiles, nuclear weapons) at the center of the story |
| `imprisonment` | Prison and persecution | People arrested and held in prisons or camps, and mistreated there |

- **Flag what a teacher would want to know before showing the page to young students.** The test is the page's text (teaser, goal, cause, meaning, moments, quotes), not the event's category.
- **A death counts when the page tells it:** the event is a death, or the text describes one, even in a moment (Joe Walker's crash on the X-15 page, the airliner shot down on the GPS page). A passing mention of a death outside the story doesn't (Ed Stone's on Voyager's page, an unrelated car accident on the 51 Pegasi b page), nor does a tribute that names the dead without telling how they died (Apollo 15's plaque, STS-26's remembrance).
- **Weapons count when they're the story** (the V-2, a nuclear test, an anti-satellite test, a missile alarm), not when the text only says a rocket grew out of a missile program.
- Left out (not empty) when nothing applies. `build_text.py` checks the ids. Every web event has been checked; tier 2 events haven't yet.

They appear on the teacher page ("Before you teach: hard topics"), on each sample lesson, in the lesson builder (which can leave those events out) and in the downloads, and in the text timeline's footer line for each event. Event pages don't show them (open question in `docs/notes/open-questions.md`). The judgment calls made when they were first assigned are in `docs/notes/teachers-2026-12-17.md`.

## Choosing what each output includes

**Nothing is ever deleted from the data.** Cutting an event is a soft delete: it stays in the YAML, so it can come back, and so a bigger output (the tweets) can keep what a smaller one (the print book) leaves out.

**`tier` decides where an event appears.** It runs from 0 to 6, and each output in `data/outputs.yaml` has a `min_tier`. An output takes every event at or above its own tier, so the outputs nest:

| Tier | Appears in |
|---|---|
| 6 | Book, video, PDF, web, text, tweets |
| 5 | Video, PDF, web, text, tweets |
| 4 | PDF, web, text, tweets |
| 3 | Web, text, tweets |
| 2 | Text, tweets |
| 1 | Tweets only |
| 0 | Nowhere (soft-deleted; put a one-line reason in `notes`) |

Tweets, text, web and PDF will probably share one set, and the video and book another, so most events sit at 4, 6 or 0; tiers 1–3 and 5 are for the rare event that belongs in only some of those (Kalin, 2026-12-13). Higher numbers are the more important events, so the scale is open at the top: a smaller output added later (a poster of the top 20, say) takes tier 7 without renumbering anything. Inside an output, tier also sets prominence: in the video, for example, tier 6 events get longer holds than tier 5.

**Taking an event off the web, or changing its id?** Add its old address to `web/redirects.yaml`, so links to it still lead somewhere *(Kalin, 2026-12-28)*.

**`outputs` holds rare exceptions for one output,** `keep` or `drop`. They beat the tier for that output only:

```yaml
outputs: {video: drop}     # tier 6: in the book, but it doesn't work in the video
outputs: {book: keep}      # tier 5, but the book needs it
outputs: {tweets: keep}    # tier 0: tweets only
```

The logic lives in `scripts/selection.py`. Every output builder picks its events through `included()` there, so the rules live in one place. The two calendar feeds (PLAN, Phase 8) have no tier of their own: they follow the book and the web (`follows` in `data/calendar.yaml`), exceptions included, and leave out events without an exact day. `build_text.py --output book` writes the list exactly as one output will use it.

**The book has a page plan too** *(2026-12-25)*: `data/book.yaml` lists its events in page order with the room each gets (`spread`, `page` or `shared`). The tier still decides what's in the book. After changing a tier to or from 6, update the plan and run `python3 scripts/book_plan.py`, which reports any mismatch.

*(Changed 2026-12-13. Tier was a 1–3 prominence scale with a separate keep/maybe/drop status; Kalin simplified it to one 0–6 scale. Old tiers became 1→5, 2→4, 3→3, matching what they originally meant: headline = web + PDF + video, full entry = web + PDF, brief = web.)*

## Media items *(Phase 2)*

```yaml
media:
  - ref: nasa:as08-14-2383             # stable key: nasa:<NASA id> | commons:<File name> | svs:<id> | wanted:<slug>
    type: image                        # image | video | audio | document (a page to read, linked)
    subject: earth                     # people | craft | earth | space | place | other
    url: https://images-assets.nasa.gov/image/as08-14-2383/as08-14-2383~orig.jpg   # the file itself
    source_page: https://images.nasa.gov/details/as08-14-2383                      # where it's described
    credit: NASA/Bill Anders
    license: public-domain             # see "Licenses" below
    license_note: NASA media, not copyrighted in the US   # why, and anything to check
    width: 3000                        # pixels, as published (book needs ~3000 on the long side,
    height: 3000                       #   video at least 1920 wide, 3840 for 4K)
    duration: 62                       # seconds, video and audio only
    start: "1:05"                      # video only, optional: play from here; `end` stops it (as in videos.yaml)
    still: 17                          # video only, optional: the card's picture, as the second to show (Commons
                                       #   films) or a picture's address. Without it, the host picks a frame
    caption: Earthrise, photographed by Bill Anders on 24 December 1968.
    note: Small scan, so web and PDF only.   # for Kalin: size, sensitivity, what to check
    hero: true                         # optional: the lead image (book page, PDF, video, tweet)
    selected: true                     # chosen for the outputs
  - ref: wanted:crew-walkout           # a shot still to find: no url yet
    type: image
    subject: people
    wanted: The crew walking out on launch morning, 21 December 1968
    where: NASA Images, search "Apollo 8 crew leaves" (NASA, public domain)
    selected: false
```

`picked_by: claude` marks a starter pick Claude chose from a contact sheet (PLAN, Phase 2, "Starter picks"), so Kalin can tell them from his own picks and swap them freely; items without it were picked by Kalin.

Every item has a `url` or a `wanted`. A `document` needs only `url`, `credit` and `caption`: it's a link, so it has no size and needs no license. `ref` prefixes: `nasa:`, `commons:`, `svs:`, `archive:` (Internet Archive), `loc:` (Library of Congress), `flickr:` (a Flickr photo page), `doc:` (a page to read: a mission journal, a transcript), `nasa-web:` (a file on nasa.gov), `web:` (any other site), `wanted:`. `width` and `height` can be left out when the workspace can't reach the file's host; the PDF and book builds will need them. When Kalin picks a photo for a `wanted` item, it keeps its `ref` and gains `url`, `source_page`, `credit`, `license` and the size (`fill: wanted:<slug>` in a `media_add.py` spec does this, and puts the picture's own ref in the `note`). End `where` with a search URL after a short label (`"Commons: https://..."`, several split by ` ; `): edit mode turns each into a button. Then run `scripts/check_searches.py`, which counts what each search finds; empty ones get no button.

**Licenses** (checked by `build_text.py`): `public-domain`, `CC0`, `no-known-restrictions` (Flickr Commons), `CC-BY-<version>`, `CC-BY-SA-<version>`, with `-NC` or `-ND` and `-IGO` where they apply (`CC-BY-SA-3.0-IGO`, `CC-BY-NC-2.0`), `KOGL-1` (Korea Open Government License Type 1, attribution only; KARI's photos) and `GPL-2.0` (software screenshots under the GNU GPL) *(both added 2026-12-19, Kalin)*, `GODL-India` (Government Open Data License – India, attribution only; ISRO's and PIB's photos on Commons) *(added 2026-12-20 for the Gaganyaan pictures; Claude's call, for Kalin to confirm)*, `Attribution` (the owner allows any use with credit; Jodrell Bank's photo of Bernard Lovell) *(added 2026-12-23; Claude's call, for Kalin to confirm)*, `ESA-standard` ([ESA's own terms](https://www.esa.int/terms-and-conditions/terms-and-conditions-for-images-and-videos): free for educational, editorial and informational use with ESA's credit; anything sold needs ESA's written permission, so it counts as non-commercial, like `-NC`) *(added 2026-12-28, Kalin)*, `unknown` when the source or license hasn't been found yet (shown with a "License unknown" tag; public web pages include them only while `show_unknown_licenses` is on, see PLAN, Phase 3), and `restricted` for anything that needs permission (JAXA, news agencies, most company and Soviet-era footage). Any license that fits Kalin's non-commercial use is fine, NC included; pick the best image, not the freest. Record each license exactly, so a build (or a fork) can filter by it, and put the reason and any doubt in `license_note`. `restricted` items need permission before use; `where` or `license_note` says who to ask.

**People photos:** Claude doesn't download or link photos of identifiable people. It writes a `wanted` entry instead (what to look for, and where), and Kalin fills in the link, credit and license. Crowds and unnamed teams (Mission Control, a recovery crew, a queue of visitors) are fine for Claude to link; their `note` says "Crowd shot" or "Team shot", and they count as `subject: people`.

The VISION rule of "as many people as spacecraft" is checked by counting `subject: people` against `subject: craft` per event (the review page shows the counts).

**Tools** (Phase 2):
- `scripts/media_lookup.py` searches the NASA Image and Video Library and Wikimedia Commons and prints ready-made entries with real sizes, credits and licenses.
- `scripts/media_add.py spec.yaml` writes an event's candidates from a short spec (ref, subject, caption, note), filling in the rest from the APIs. It replaces the listed events' whole `media` lists.
- `scripts/media_review.py export` builds the review page's data and thumbnails; `apply` writes Kalin's picks (`hero`, `selected`, filled-in wanted items) back into the YAML.

## Counters *(2026-12-18)*

An event can carry a live count, shown at the top of its page's sidebar and, with `right_now`, on the Right now page. Built by `scripts/counters.py`; checked by `build_text.py`. Every count reads in calendar years, months and days ("49 years, 3 months and 28 days"; "54 years and 4 days"), the same everywhere *(Kalin, 2026-12-18)*.

```yaml
  counter:
    from: 1972-12-14              # the day it counts from
    label: since anyone walked on the Moon   # the words after the count
    note: "Anyone younger than {years} ..."  # optional; {years} and {days} are filled in
    right_now: 2                  # optional: its place on the Right now page
    until: 2027-06-01             # optional: the day it stopped; the count is then fixed
```

A counter states elapsed time only, which stays true as the years pass. Don't put claims that can go stale ("still working") in its label or note; those belong in the event's text, with a date. The `from` date must be backed by the event's sources, like any fact.

## Videos to watch *(Phase 3, 2026-12-17)*

Each event page's **Videos** section *(one section since 2026-12-23, Kalin; it was a Watch row and a separate Film section)* shows two kinds of video as the same cards, in the same player: YouTube videos first, then the event's own films (newsreels, NASA's and Commons' films), which are `type: video` items in its `media` with a license and credit, like pictures. **At most six per event, both kinds together** (the check enforces it).

The YouTube videos live in `data/videos.yaml`, keyed by event id, not in the event's `media`. They're links to someone else's video, not media we keep or license, so they need none of the media fields; and in their own file, a chat picking videos never touches the lines a chat picking images is editing.

```yaml
1967-01-27-apollo-1-fire:
  - url: https://www.youtube.com/watch?v=55Jas5HrzcQ&t=343s   # any YouTube link (watch, youtu.be, shorts, live, embed)
    title: "Apollo Program: Tragedy and Triumph (All Parts)"   # the video's own title
    channel: Epic History
    caption: Four minutes on the test that went wrong, and why the crew couldn't get out.   # ours (VISION)
    start: "5:43"        # optional; otherwise read from the link's t= (YouTube's Share > Start at)
    end: "9:31"          # optional: the player stops here
    duration: "54:08"    # optional: the whole video's length (shown on the card when there's no start)
    published: 2021-07-20
    kind: explainer      # explainer (default) | footage | interview (shown on the card unless explainer)
    picked_by: claude    # optional, as for images
    note: Start and end are the video's own chapter marks.   # for Kalin; not shown
    selected: false      # optional: keep a candidate without showing it
```

`url`, `title` and `channel` are required; every entry should have a `caption`. No live streams (VISION). Times are `"5:43"`, `"1:02:03"`, `343` or `"5m43s"` (quote the colon forms: unquoted, YAML reads `5:43` as the number 343, which works but reads oddly). The order in the file is the order on the page. `scripts/videos.py` checks the file (`build_text.py` and `build_web.py` run the same check): event ids must exist, links must be YouTube links with a video id, `end` must come after `start`, and neither may be past `duration`.

## Edit rounds *(2026-12-18)*

`data/edits/` records Kalin's edits from the pages' edit mode (PLAN, Phase 3, "Edit mode"). It isn't read by any output except the edit mode itself:

- `batches/<time>-pages.json`: each batch as Kalin sent it (`<time>-claude.json` for Claude's follow-ups). Format `hsf-edits/1`: `made`, `from` (`pages` or `claude`) and `edits`, one entry per piece: `ev` (event id), `f` (the piece: `title`, `teaser`, `goal`, `cause`, `meaning`, `moments`, `quote`, `quote-credit`, `image`, `film`, `doc`, `video`, `source`, `section`, `event`, `gallery`, `moments-order`, `add-moment`, `note`, `page`), `fp` (the fingerprint of its text when the page was built), `ref` or `yt` for media and videos, `was` (the text he saw), and what he wants: `text`, `ask`, `rule`, `remove`, `hero`, `order`, `start`/`end`, `tier`, `add` (+ `source`), or for notes `selector` and `snippet`.
- `round.json`: the current round, the commit it started from (`base`), its batches, and the change keys of what Kalin's own edits changed (`kalin`), so the pages can say "your edit" or "Claude". Optional `later_base`: a later commit for events added after the round began; the pages list such an event as added and also show its changes since that commit, with the old text (set by hand when a pass over new events comes mid-round, as with the future events' polish, 2026-12-20). A new round drops it.
- `rounds/<round>.md`: each round's reports, with Claude's checklist.

## Actor codes

- Countries: `USSR` (until Dec 1991), `RU`, `US`, `FR`, `UK`, `DE` (Nazi Germany for 1944 V-2 entries, labeled as such), `CN`, `JP`, `IN`, `IL`, `AE`, `AR`, `CA`, and so on.
- Multinational: `ESA`, `ISS` (partners listed in `notes`).
- Companies and nonprofits: `org` plus their home `country` (e.g. `org: SpaceX, country: US`).

**Display:** use SVG flag files, not emoji. Windows doesn't render flag emoji (it shows letters), and there's no emoji for the USSR. Organizations get a small text badge rather than a logo, to stay clear of trademark use; we can revisit that. The text-only version prints the country or organization name.

## Dates

Use the date the authoritative source gives, which is usually local time at the launch site or mission control (Explorer 1 is 31 January 1958, as NASA gives it). When UTC or another country's local date differs (Apollo 13, Luna 2), `date_note` says so. Each event uses the date of the moment that matters (the landing, the photo, the docking), and the note gives the launch date if it's different. **Readers see `date_note`** under the date, so working notes ("confirm", "the 2018 list") go in `notes` instead; six had slipped in and were fixed on 2026-12-28.

*(Changed 2026-12-12 from "always UTC": readers know the dates history books use, and UTC made famous dates look wrong.)*
