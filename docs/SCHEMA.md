# Data schema (proposed)

One structured data source feeds all four outputs: the text timeline, the web pages, the PDF, and the video storyboard. Nothing is written twice.

- Events live in `data/events/<decade>.yaml` (`1940s.yaml` … `2020s.yaml`), so a session only has to load the era it's working on.
- YAML because it's easy for a human to read and edit in a GitHub diff.
- Fields marked *(Phase 2+)* stay empty until that phase.

```yaml
- id: 1961-04-12-gagarin-vostok-1      # date + short slug; doubles as the web page URL
  date: 1961-04-12                     # ISO 8601, UTC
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
  tier: 1                              # 1 headline (web + PDF + video) | 2 full entry (web + PDF) | 3 brief (web only)
  why_it_matters: >-
    One sentence: what this meant for humanity.
  summary: ""                          # (Phase 3) one or two paragraphs for the page and PDF
  quote: null                          # optional short quote, with speaker and source
  sources:
    - title: NASA — Yuri Gagarin, First Man in Space
      url: https://...
  verified: true                       # false until checked against a source
  notes: "Corrected from 2018 list: ..."  # corrections, open questions
  media: []                            # (Phase 2)
```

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

All dates are UTC. Where that changes the local date (Apollo 13, Luna 2), `date_note` gives the local date. Each mission uses the date of the moment that matters (the landing, the photo, the docking), and the note gives the launch date if it's different.
