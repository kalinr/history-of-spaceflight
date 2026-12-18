# Edit rounds

Kalin's edits from the pages' edit mode (`?edit` on any page; PLAN, Phase 3, "Edit mode"), and what was done with them.

- `batches/`: each batch as it was sent, for the record.
- `round.json`: the current round (the commit it started from, so the pages' "What changed" view can show everything changed since).
- `rounds/`: one report per round: what was applied, conflicts, and Claude's checklist of Kalin's notes.

Written by `scripts/apply_edits.py`; the file format is in docs/SCHEMA.md, "Edit rounds".
