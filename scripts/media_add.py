#!/usr/bin/env python3
"""
Write media candidates into the event YAML from a short spec, filling in the facts
(file URL, pixel size, credit, license) from the NASA and Commons APIs.

    python3 scripts/media_add.py spec.yaml              # replaces each listed event's media
    python3 scripts/media_add.py spec.yaml --dry-run    # print what would be written

The spec maps event ids to the candidates Claude picked, with only what needs judgment:

    1968-12-24-apollo-8-earthrise:
      - ref: nasa:as08-14-2383            # nasa:<id> or commons:<File name>
        subject: earth
        caption: Earthrise, photographed by Bill Anders on 24 December 1968.
        credit: NASA/Bill Anders          # optional: overrides what the API says
      - ref: svs:4593                     # anything else: give every field by hand
        type: video
        subject: earth
        url: https://svs.gsfc.nasa.gov/...mp4
        ...
      - ref: wanted:crew-portrait         # a people shot for Kalin to find (no url)
        type: image
        subject: people
        wanted: Borman, Lovell and Anders together
        where: NASA Images, search "Apollo 8 crew" (public domain)

Each listed event's whole `media` list is replaced, so a spec is the full candidate list
for its events, unless --append is given: then the spec's items are added to the event's
media (an item with the same ref is replaced), and an item given as `{ref: ..., drop: true}`
removes the event's item with that ref (for example a `wanted:starter` placeholder once
starter picks have filled it), and an item with `fill: wanted:<slug>` goes into that wanted
item, which keeps its ref and what was wanted and gains the picture (SCHEMA, "Media items").
`selected` starts false unless the spec says otherwise;
the review page sets it (media_review.py).
Spec files are scratch: the YAML in data/events is the record.
"""

import argparse
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from media import replace_media_block  # noqa: E402
from media_lookup import commons_items, nasa_item  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data" / "events"
CACHE = Path("/tmp/media_lookup_cache.json")


def resolve(spec):
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    commons = sorted({m["ref"][8:] for items in spec.values() for m in items
                      if m["ref"].startswith("commons:") and m["ref"] not in cache})
    for e in commons_items(commons) if commons else []:
        cache[e["ref"]] = e
    for items in spec.values():
        for m in items:
            if m["ref"].startswith("nasa:") and m["ref"] not in cache:
                cache[m["ref"]] = nasa_item(m["ref"][5:])
    CACHE.write_text(json.dumps(cache, ensure_ascii=False))

    out = {}
    for event_id, items in spec.items():
        rows = []
        for m in items:
            base = dict(cache.get(m["ref"], {}))
            if base.get("_error"):
                raise SystemExit(f"{event_id}: {m['ref']} {base['_error']}")
            row = {k: v for k, v in base.items() if not k.startswith("_")}
            row.update(m)
            if row.get("type") == "audio" or not row.get("width"):
                row.pop("width", None), row.pop("height", None)
            row.setdefault("selected", False)
            rows.append(row)
        out[event_id] = rows
    return out


def fill_shot(event_id, row, media):
    """A found picture as its wanted item: the item keeps `ref`, `wanted` and `where`, and
    gains the rest. The picture's own ref goes in the note, since the item's ref isn't it."""
    shot = next((m for m in media if m["ref"] == row["fill"]), None)
    if shot is None:
        raise SystemExit(f"{event_id}: no item {row['fill']} to fill")
    out = {**shot, **{k: v for k, v in row.items() if k not in ("ref", "fill")}}
    out["note"] = f"{str(row.get('note') or '').rstrip('. ')} ({row['ref']}).".strip()
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--append", action="store_true", help="add to each event's media instead of replacing it")
    a = ap.parse_args()
    spec = yaml.safe_load(open(a.spec, encoding="utf-8"))
    resolved = resolve(spec)
    files = {p: p.read_text(encoding="utf-8") for p in DATA.glob("*.yaml")}
    if a.append:
        current = {e["id"]: e.get("media") or [] for p in DATA.glob("*.yaml")
                   for e in (yaml.safe_load(p.read_text(encoding="utf-8")) or [])}
        for event_id, rows in resolved.items():
            drop = {r["ref"] for r in rows if r.get("drop")}
            new = {}
            for r in rows:
                if r.get("fill"):
                    r = fill_shot(event_id, r, current.get(event_id, []))
                if not r.get("drop"):
                    new[r["ref"]] = r
            kept = [new.pop(m["ref"]) if m["ref"] in new else m for m in current.get(event_id, [])
                    if m["ref"] not in drop]
            resolved[event_id] = kept + list(new.values())
    else:
        if any(r.get("fill") for rows in resolved.values() for r in rows):
            raise SystemExit("`fill` needs --append")
        resolved = {k: [r for r in rows if not r.get("drop")] for k, rows in resolved.items()}
    for event_id, rows in resolved.items():
        path = next((p for p, t in files.items() if f"\n- id: {event_id}\n" in "\n" + t), None)
        if path is None:
            raise SystemExit(f"unknown event {event_id}")
        files[path] = replace_media_block(files[path], event_id, rows)
        if a.dry_run:
            print(f"# {event_id}")
            print(yaml.safe_dump(rows, sort_keys=False, allow_unicode=True, width=110))
    if not a.dry_run:
        for p, t in files.items():
            if p.read_text(encoding="utf-8") != t:
                p.write_text(t, encoding="utf-8")
                print(f"wrote {p.relative_to(DATA.parent.parent)}")


if __name__ == "__main__":
    main()
