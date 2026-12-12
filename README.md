# History of Spaceflight

A timeline of every significant spaceflight event, about what each one meant to humanity. On the surface it's about spaceships and engineering. Underneath, it's about the human spirit.

It will become:

1. **A text timeline:** every major event with a flag for the nation or organization behind it, and a sentence on why it matters.
2. **A series of web pages:** one per event, with images (as many of people as of spacecraft), navigable by timeline, embeddable in WordPress.
3. **A printable PDF:** one event per page.
4. **A music video:** the timeline set to *Icarus* by Monkey3.

Started in 2018 by Kalin Ringkvist; restarted with Claude in December 2026.

## Where things are

| Path | What |
|---|---|
| [`docs/PLAN.md`](docs/PLAN.md) | Phased plan, current status, open questions |
| [`docs/VISION.md`](docs/VISION.md) | Editorial guide: voice, principles, story threads |
| [`docs/SCHEMA.md`](docs/SCHEMA.md) | Data format for events and media |
| [`docs/notes/2018-list-review.md`](docs/notes/2018-list-review.md) | Suspected errors and gaps in the 2018 list |
| [`data/original-2018.txt`](data/original-2018.txt) | The original 2018 list, unchanged |
| `data/events/` | The structured timeline: `prologue.yaml` plus one YAML file per decade |
| `data/actors.yaml`, `data/threads.yaml` | Flags and names; story threads |
| `scripts/build_text.py` | Validates the data and generates the text timeline |
| [`outputs/timeline.md`](outputs/timeline.md) | Generated text timeline (also `timeline-no-prologue.md`) |
| [`docs/notes/cuts.md`](docs/notes/cuts.md) | 2018 entries dropped or replaced, and why |
| [`PROMPTS.md`](PROMPTS.md) | Running log of the prompts that drive the project |

## Status

Phase 1 (the verified text timeline) is under way: 36 events from 1903 through Gagarin's flight in April 1961. See [`docs/PLAN.md`](docs/PLAN.md).

To regenerate the timeline after editing the data: `python3 scripts/build_text.py` (needs PyYAML). Add `--emoji` for flag emoji (they show as letters on Windows), or `--check` to validate only.
