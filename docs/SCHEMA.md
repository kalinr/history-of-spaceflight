# Data schema (proposed)

One structured data source feeds every output: the text timeline, the web pages, the printable PDF, the print book, the music video, and the tweet series. Nothing is written twice.

- Events live in `data/events/<decade>.yaml` (`1940s.yaml` … `2020s.yaml`), so a session only has to load the era it's working on. Pre-1945 events go in `prologue.yaml` with `prologue: true`.
- Lookup tables: `data/actors.yaml` (flags and names) and `data/threads.yaml` (story threads).
- The outputs and their default rules: `data/outputs.yaml` (see "Choosing what each output includes" below).
- `scripts/build_text.py --check` validates everything: required fields, known actor codes and threads, unique ids, status and output names. It also prints review progress and how many events each output gets.
- YAML because it's easy for a human to read and edit in a GitHub diff.
- Fields marked *(Phase 2+)* stay empty until that phase.

```yaml
- id: 1961-04-12-gagarin-vostok-1      # date + short slug; doubles as the web page URL
  date: 1961-04-12                     # ISO 8601; see "Dates" below
  date_precision: day                  # day | month | year
  date_note: ""                        # e.g. "landing date; launched 22 Feb"
  title: Yuri Gagarin becomes the first human in space
  actors:                              # drives the flag/badge display
    - country: USSR
      org: OKB-1 (Korolev design bureau)
  craft: Vostok 1
  people: [Yuri Gagarin, Sergei Korolev]
  categories: [human-spaceflight, first]
  threads: [who-gets-to-go]            # see VISION.md
  tier: 1                              # prominence: 1 headline | 2 full entry | 3 brief (see below)
  status: keep                         # keep | maybe | drop; leave out until reviewed (see below)
  outputs: {}                          # optional per-output exceptions, e.g. {book: drop} (see below)
  why_it_matters: >-
    One sentence: what this meant for humanity.
  summary: ""                          # (Phase 3) one or two paragraphs for the page and PDF
  quote: null                          # optional short quote, with speaker and source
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

## Choosing what each output includes

**Nothing is ever deleted from the data.** Cutting an event is a soft delete: it stays in the YAML, so it can come back, and so a bigger output (the web, the tweets) can keep what a smaller one (the print book) leaves out. Three settings decide what each output gets.

1. **`status`** is the editorial call, and it applies to every output.
   - `keep`: in.
   - `maybe`: undecided. Left out of final builds; draft builds show it, marked "(maybe)", so it can be judged in context.
   - `drop`: soft-deleted. Out of every output, and Phase 2 media research skips it. Put a one-line reason in `notes`.
   - *Left out:* not reviewed yet. It counts as `keep`, so drafts don't empty out while the review is underway.
2. **`data/outputs.yaml`** holds each output's default rule. For now that's a list of the tiers it takes, so one line resizes a whole output (for example, `book: tiers: [1]`).
3. **`outputs`** on an event holds exceptions for single outputs, using the same three values. Only add it when an event breaks its output's rule:

   ```yaml
   outputs: {book: drop}                 # tier 1, but not in the print book
   outputs: {video: keep}                # tier 3, but the video needs this shot
   outputs: {book: maybe, tweets: keep}  # several at once
   ```

**Precedence, first match wins:** the event's own exception for that output, then `status: drop`, then the output's tier rule, then the event's status. Because the exception comes first, it can also bring a dropped event back into one output: `status: drop` with `outputs: {tweets: keep}` means tweets only.

The logic lives in `scripts/selection.py`. Every output builder picks its events through `included()` there, so the rules live in one place. `build_text.py --output book` writes the list exactly as one output will use it, and `--draft` adds that output's maybes.

**Tier** is how prominent an event is, not where it appears: tier 1 gets a headline treatment (a bigger page, a longer hold in the video), tier 3 a brief one. It feeds the default rules in `outputs.yaml`, but the decision to include or leave out an event is made by the three settings above.

## Media items *(Phase 2)*

```yaml
media:
  - type: image                        # image | video
    subject: people                    # people | craft | earth | space | place | other
    url: https://...                   # direct file
    source_page: https://...           # where it was found
    credit: NASA
    license: public-domain             # public-domain | CC-BY-4.0 | CC-BY-SA-3.0-IGO | ... | restricted
    caption: ""
    selected: false                    # chosen for the final page
```

The VISION rule of "as many people as spacecraft" is checked by counting `subject: people` against `subject: craft` per event.

## Actor codes

- Countries: `USSR` (until Dec 1991), `RU`, `US`, `FR`, `UK`, `DE` (Nazi Germany for 1944 V-2 entries, labeled as such), `CN`, `JP`, `IN`, `IL`, `AE`, `AR`, `CA`, and so on.
- Multinational: `ESA`, `ISS` (partners listed in `notes`).
- Companies and nonprofits: `org` plus their home `country` (e.g. `org: SpaceX, country: US`).

**Display:** use SVG flag files, not emoji. Windows doesn't render flag emoji (it shows letters), and there's no emoji for the USSR. Organizations get a small text badge rather than a logo, to stay clear of trademark use; we can revisit that. The text-only version prints the country or organization name.

## Dates

Use the date the authoritative source gives, which is usually local time at the launch site or mission control (Explorer 1 is 31 January 1958, as NASA gives it). When UTC or another country's local date differs (Apollo 13, Luna 2), `date_note` says so. Each event uses the date of the moment that matters (the landing, the photo, the docking), and the note gives the launch date if it's different.

*(Changed 2026-12-12 from "always UTC": readers know the dates history books use, and UTC made famous dates look wrong.)*
