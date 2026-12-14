#!/usr/bin/env python3
"""
Round-trip the media review between the YAML data and the review page.

    python3 scripts/media_review.py export review/ --ids ID [ID ...]   # data.json + thumbnails
    python3 scripts/media_review.py apply decisions.json               # write picks into the YAML

`export` writes review/data.json (the listed events with their media candidates) and
review/thumbs/*.jpg (small previews of the linked candidates, for the page to show: an
artifact page can't load images from other sites). Thumbnails are for review only and
never go in Git. Use --ids-from-tier 6 --has-media to take every tier 6 event that has
candidates.

The review page (a claude.ai artifact) saves Kalin's picks in its own database. Claude
reads them, saves them as decisions.json, and runs `apply`, which edits only the
`selected`, `hero` and filled-in lines of each media item:

    {"1968-12-24-apollo-8-earthrise": {
        "nasa:as08-14-2383": {"pick": "hero"},            # hero | use | no
        "wanted:crew-portrait": {"pick": "use", "url": "...", "source_page": "...",
                                 "credit": "NASA", "license": "public-domain",
                                 "width": 3000, "height": 2400},
        "nasa:S69-15732": {"pick": "no", "note": "too dark"}}}

Notes are printed, not written: they're messages to Claude and get handled by hand.
"""

import argparse
import hashlib
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_text import DATA, as_date, load_events  # noqa: E402
from media import set_item_fields  # noqa: E402
from media_lookup import UA  # noqa: E402



def thumb_name(ref):
    return hashlib.sha1(ref.encode()).hexdigest()[:12] + ".jpg"


def thumb_sources(m):
    """Small preview URLs on the same hosts as the file, best first.

    Commons serves thumbnails it already has cached to scripts, but throttles scripts
    that ask it to make new ones, so the common gallery widths come first."""
    url = m["url"]
    if "images-assets.nasa.gov" in url:
        return [re.sub(r"~(orig|large)\.\w+$", "~medium.jpg", url),
                re.sub(r"~(orig|large)\.\w+$", "~small.jpg", url)]
    if "upload.wikimedia.org/wikipedia/commons/" in url:
        head, name = url.rsplit("/", 1)
        head = head.replace("/commons/", "/commons/thumb/")
        ext = name.rsplit(".", 1)[-1].lower()
        if ext in ("ogg", "oga", "mp3", "wav"):
            return []
        out = []
        for w in (330, 250, 500, 120):
            if ext in ("tif", "tiff"):
                out.append(f"{head}/{name}/lossy-page1-{w}px-{name}.jpg")
            elif ext in ("ogv", "webm"):
                out.append(f"{head}/{name}/{w}px-{name}.jpg")
            else:
                out.append(f"{head}/{name}/{w}px-{name}")
        return out
    return []


def fetch_thumb(sources, dest):
    from PIL import Image
    for attempt in range(2 * len(sources)):
        src = sources[attempt % len(sources)]
        try:
            req = urllib.request.Request(src, headers={"User-Agent": UA})
            data = urllib.request.urlopen(req, timeout=40).read()
            im = Image.open(io.BytesIO(data)).convert("RGB")
            im.thumbnail((480, 480))
            im.save(dest, "JPEG", quality=78)
            return True
        except Exception as e:  # Commons throttles shared addresses hard; back off
            print(f"  retry {attempt + 1}: {str(e)[:60]}", file=sys.stderr)
            time.sleep(6 + 6 * attempt)
    return False


def short_label(ev):
    """A few words for the page's jump links: the craft's last name, else the title."""
    craft = re.sub(r"\s*\(.*?\)", "", ev.get("craft") or "").split("/")[-1].strip()
    craft = craft.replace("Space Shuttle ", "")
    return craft or (ev["title"][:24].rsplit(" ", 1)[0] + "…")


def export(out, ids, from_tier, has_media, flags=None):
    out = Path(out)
    flags = json.loads(Path(flags).read_text(encoding="utf-8")) if flags else {}
    (out / "thumbs").mkdir(parents=True, exist_ok=True)
    events = [e for e in load_events()
              if (e["id"] in ids) or (from_tier is not None and e.get("tier", 0) >= from_tier)]
    if has_media:
        events = [e for e in events if e.get("media")]
    rows = []
    for ev in sorted(events, key=lambda e: as_date(e["date"])):
        media = []
        for m in ev.get("media", []):
            item = {k: v for k, v in m.items()}
            if m.get("url"):
                srcs = thumb_sources(m)
                dest = out / "thumbs" / thumb_name(m["ref"])
                if srcs and not dest.exists():
                    print(f"thumb {m['ref']}", file=sys.stderr)
                    if not fetch_thumb(srcs, dest):
                        print(f"  gave up on {m['ref']}", file=sys.stderr)
                    time.sleep(4)
                if dest.exists():
                    item["thumb"] = f"thumbs/{dest.name}"
            media.append(item)
        rows.append({
            "id": ev["id"], "date": str(ev["date"]), "title": ev["title"], "tier": ev.get("tier"),
            "short": short_label(ev),
            "why": ev.get("why_it_matters", ""), "people": ev.get("people", []),
            "flag": flags.get(ev["id"], ""), "media": media,
        })
    (out / "data.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {out / 'data.json'}: {len(rows)} events, "
          f"{sum(len(r['media']) for r in rows)} candidates")


FILL = ("url", "source_page", "credit", "license", "license_note", "width", "height", "caption")


def apply(path):
    decisions = json.loads(Path(path).read_text(encoding="utf-8"))
    files = {p: p.read_text(encoding="utf-8") for p in (DATA / "events").glob("*.yaml")}
    where = {e["id"]: DATA / "events" / e["_file"] for e in load_events()}
    changed = 0
    for event_id, items in decisions.items():
        if event_id.startswith("_"):
            continue
        p = where[event_id]
        for ref, d in items.items():
            fields = {}
            pick = d.get("pick")
            if pick in ("hero", "use", "no"):
                fields["selected"] = pick != "no"
                fields["hero"] = True if pick == "hero" else None
            for k in FILL:
                if d.get(k) not in (None, ""):
                    fields[k] = int(d[k]) if k in ("width", "height") else d[k]
            if fields:
                files[p] = set_item_fields(files[p], event_id, ref, fields)
                changed += 1
            if d.get("note"):
                print(f"NOTE {event_id} {ref}: {d['note']}")
    for p, t in files.items():
        if p.read_text(encoding="utf-8") != t:
            p.write_text(t, encoding="utf-8")
            print(f"wrote {p.relative_to(DATA.parent)}")
    print(f"{changed} media items updated")
    general = decisions.get("_general")
    if general:
        print("GENERAL:", json.dumps(general, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export")
    e.add_argument("out")
    e.add_argument("--ids", nargs="*", default=[])
    e.add_argument("--ids-from-tier", type=int)
    e.add_argument("--has-media", action="store_true")
    e.add_argument("--flags", help="JSON of event id -> a note for Kalin shown above its candidates")
    a = sub.add_parser("apply")
    a.add_argument("decisions")
    args = ap.parse_args()
    if args.cmd == "export":
        export(args.out, set(args.ids), args.ids_from_tier, args.has_media, args.flags)
    else:
        apply(args.decisions)


if __name__ == "__main__":
    main()
