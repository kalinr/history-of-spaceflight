#!/usr/bin/env python3
"""
Contact sheets for picking starter images (PLAN, Phase 2, "Starter picks").

    python3 scripts/starter_sheets.py --decade 1970s            # web events with no pictures yet
    python3 scripts/starter_sheets.py --ids 1970-12-15-venera-7 1975-10-22-venera-9
    python3 scripts/starter_sheets.py --show 1970-12-15-venera-7 N2 C4   # details of chosen tiles

For each event it runs the searches in data/media-sources.yaml (`nasa`, `commons_cat`,
`commons`, `rian`), keeps the usable hits, and writes to the gitignored build/starter/:

    <event-id>.jpg    one numbered sheet of thumbnails (N1.. NASA, C1.. Commons)
    <event-id>.txt    one line per tile: key, ref, size, license, date, title
    <event-id>.json   everything known about each tile, for --show and the spec

Claude looks at the sheet and the table, picks 3-5 starter images by key, and writes
them into a spec for media_add.py. Looking at a sheet of ~24 thumbnails costs fewer
tokens than reading the text for the same 24 files, and it shows what the picture
really is (reposts and mislabelled files are common).

What's left out before the sheet is made, so it isn't looked at or picked:
- photos whose title names a portrait, an astronaut, cosmonaut, crew or a politician
  (people shots are Kalin's to pick: PLAN, Phase 2, "People photos");
- anything but JPEGs (PNGs on Commons are mostly drawings and renders);
- titles that are usually not a picture of the event (stamps, maps, diagrams, patches);
- Commons files that are too small (long side under 700 px), not images (video, PDF,
  SVG drawings), or whose license isn't one SCHEMA accepts (fair use, unknown).
NASA search results don't carry a size; media_add.py reads it when a pick is written.
"""

import argparse
import io
import json
import re
import sys
import time
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from media_lookup import _commons, _get, commons_items, nasa_search  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "starter"

# Titles that point at a named person or a group portrait. Crowd and team shots
# (Mission Control, a recovery team) are fine for Claude, so "team" isn't here.
PEOPLE = re.compile(
    r"astronaut|cosmonaut|portrait|\bcrew\b|commander|\bpilot\b|president|premier|nixon|brezhnev|"
    r"kosygin|\bford\b|carter|gagarin|tereshkova|\bdr\.|\bmr\.|\bmrs\.|\bwife\b|family|"
    r"aldrin|armstrong|cernan|schmitt|(?<!new )shepard|mitchell|roosa|scott|irwin|worden|lovell|haise|swigert|"
    r"conrad|kerwin|weitz|stafford|slayton|brand|leonov|kubasov|dobrovolsky|volkov|patsayev|"
    r"lazarev|makarov|remek|gubarev|sagan|drake|van allen|kalam|rao\b", re.I)

# Licenses SCHEMA accepts (anything else, such as fair use, stays off the sheet).
OK_LICENSE = re.compile(r"^(public-domain|CC0|no-known-restrictions|KOGL-1|GODL-India|GPL-2\.0|CC-BY(-SA)?-[\d.]+(-IGO)?)$")

TILE, COLS, MAX_NASA = 230, 6, 12
NO_SEARCH = False  # --no-search
# Commons throttles this workspace hard (HTTP 429 on the API and on thumbnails), so it
# fills the sheet up to SHEET tiles after NASA, but never fewer than 6 nor more than 10.
SHEET = 18


def as_list(v):
    return v if isinstance(v, list) else ([v] if v else [])


def load_events():
    for f in sorted((ROOT / "data" / "events").glob("*.yaml")):
        yield from yaml.safe_load(f.read_text(encoding="utf-8")) or []


def has_picture(ev):
    return any(m.get("url") and m.get("type", "image") == "image" for m in ev.get("media") or [])


def nasa_hits(queries, limit=MAX_NASA):
    """Up to `limit` image hits across the event's NASA searches, taken in turn (the best
    of each search first, so a second search isn't crowded out), people shots left out."""
    lists = []
    for q in queries:
        try:
            lists.append(nasa_search(q, page_size=40)[1])
        except Exception as e:  # a failed search shouldn't stop the batch
            print(f"  NASA search failed for {q!r}: {e}", file=sys.stderr)
    seen, out = set(), []
    for rank in range(max(map(len, lists), default=0)):
        for hits in lists:
            if rank >= len(hits):
                continue
            h = hits[rank]
            if h["nasa_id"] in seen or PEOPLE.search(h["title"]):
                continue
            seen.add(h["nasa_id"])
            out.append({"ref": f"nasa:{h['nasa_id']}", "title": h["title"], "date": h["date"],
                        "size": "", "license": "public-domain", "description": h["description"],
                        "thumb": f"https://images-assets.nasa.gov/image/{h['nasa_id']}/{h['nasa_id']}~small.jpg"})
    return out[:limit]


# Files that are rarely a good picture of the event itself.
JUNK = re.compile(r"stamp|colnect|\bmap\b|diagram|\bchart\b|\bgraph\b|logo|patch|insignia|emblem|scaled|"
                  r"comparison|trajectory|signature|\bcoin|medal|badge|\bcard\b|poster", re.I)


def commons_search_titles(q, limit=40, tries=2):
    """File titles for a CirrusSearch query, best match first. Commons answers "too busy"
    (HTTP 200 with an error) when search is loaded; retry once, then give up on it."""
    for attempt in range(tries):
        try:
            d = _commons({"action": "query", "list": "search", "srsearch": q, "srnamespace": 6, "srlimit": limit})
        except Exception as e:
            print(f"  Commons search {q!r} failed: {e}", file=sys.stderr)
            return []
        if "error" not in d:
            return [x["title"] for x in d.get("query", {}).get("search", [])]
        print(f"  Commons search {q!r}: {d['error'].get('code')}", file=sys.stderr)
        time.sleep(20)
    return []


def category_files(cat, depth=1):
    """JPEG files (title, width, height) in a category and, when it has few files of its
    own, its first subcategories. Category listings are plain database queries, so they
    work when Commons search is "too busy"; each listing also brings the sizes."""
    out, subcats = [], []
    try:
        d = _commons({"action": "query", "generator": "categorymembers", "gcmtitle": f"Category:{cat}",
                      "gcmtype": "file|subcat", "gcmlimit": 200, "prop": "imageinfo", "iiprop": "size|mime"})
    except Exception as e:
        print(f"  Commons category {cat!r} failed: {e}", file=sys.stderr)
        return out
    for pg in d.get("query", {}).get("pages", {}).values():
        if pg["title"].startswith("Category:"):
            subcats.append(pg["title"][9:])
        elif pg.get("imageinfo") and pg["imageinfo"][0].get("mime") == "image/jpeg":
            ii = pg["imageinfo"][0]
            out.append((pg["title"], ii["width"], ii["height"]))
    if depth and len(out) < 8:
        for sub in sorted(subcats)[:2]:
            out += category_files(sub, depth - 1)
    return out


def commons_hits(cats, searches, limit):
    """Up to `limit` usable Commons files: category files (biggest first, since on Commons
    size tracks the quality of a scan), then search hits (best match first)."""
    from_cats = []
    for c in cats:
        from_cats += category_files(c)
    from_cats = [t for t, w, h in sorted(set(from_cats), key=lambda x: -x[1] * x[2]) if max(w, h) >= 700]
    from_search = []
    for q in searches:
        from_search += commons_search_titles(f"{q} filemime:image/jpeg")
    titles = [t for t in dict.fromkeys(from_cats[:30] + from_search)
              if not PEOPLE.search(t) and not JUNK.search(t)]
    if not titles:
        return []
    try:
        items = commons_items(titles[:50], thumb_width=330)  # one request; 330 px thumbnails are usually cached
    except Exception as e:  # throttled, or not in the browser relay yet (commons_relay.py)
        print(f"  Commons lookup failed: {e}", file=sys.stderr)
        return []
    order = {t[5:]: i for i, t in enumerate(titles)}
    keep = []
    for it in items:
        if it.get("_error") or it.get("type") != "image":
            continue
        if max(it.get("width") or 0, it.get("height") or 0) < 700:
            continue
        if not OK_LICENSE.match(it.get("license", "")) or PEOPLE.search(it.get("_title", "")):
            continue
        keep.append({"ref": it["ref"], "title": it["_title"][:120], "date": it["_date"],
                     "size": f"{it['width']}x{it['height']}", "license": it["license"],
                     "description": it["_description"][:300], "thumb": it["_thumb"], "entry": it,
                     "_order": order.get(it["ref"][8:], 999)})
    keep.sort(key=lambda k: k["_order"])
    return keep[:limit]


def short_license(lic):
    return (lic.replace("public-domain", "PD").replace("no-known-restrictions", "NKR")
            .replace("CC-BY-SA-", "BY-SA ").replace("CC-BY-", "BY "))


def sheet(ev, tiles, path):
    """A numbered grid of thumbnails, two caption lines under each."""
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    rows = (len(tiles) + COLS - 1) // COLS
    cell_h = TILE + 34
    img = Image.new("RGB", (COLS * TILE, 26 + rows * cell_h), "white")
    d = ImageDraw.Draw(img)
    d.text((6, 4), f"{ev['id']}  {ev['title'][:110]}", fill="black", font=bold)
    for i, t in enumerate(tiles):
        x, y = (i % COLS) * TILE, 26 + (i // COLS) * cell_h
        try:
            data = None
            # NASA names its smaller copies inconsistently (JPL's PIA items have no ~small)
            urls = [t["thumb"]] + ([t["thumb"].replace("~small.", s_) for s_ in ("~thumb.", "~medium.")]
                                   if "~small." in t["thumb"] else [])
            for u in urls:
                try:
                    data = _get(u, raw=True, timeout=40, tries=2)
                    break
                except Exception:
                    continue
            im = Image.open(io.BytesIO(data)).convert("RGB")
            im.thumbnail((TILE - 6, TILE - 6))
            img.paste(im, (x + (TILE - im.width) // 2, y + (TILE - im.height) // 2))
        except Exception:
            d.text((x + 10, y + TILE // 2), "(no thumbnail)", fill="gray", font=font)
        meta = " ".join(filter(None, [t["size"], short_license(t["license"]), t["date"][:4]]))
        d.text((x + 4, y + TILE), f"{t['key']} {meta}", fill="black", font=bold)
        d.text((x + 4, y + TILE + 17), t["title"][:30], fill="#444", font=font)
    img.save(path, quality=82)


def run(ev, registry, commons=True):
    q = registry.get(ev["id"], {})
    nasa_q = as_list(q.get("nasa"))
    cats = as_list(q.get("commons_cat"))
    searches = [] if NO_SEARCH else as_list(q.get("commons")) + [f"RIAN archive {r}" for r in as_list(q.get("rian"))]
    tiles = [dict(t, key=f"N{i + 1}") for i, t in enumerate(nasa_hits(nasa_q, MAX_NASA if commons else SHEET))]
    if commons:
        limit = min(10, max(6, SHEET - len(tiles)))
        tiles += [dict(t, key=f"C{i + 1}") for i, t in enumerate(commons_hits(cats, searches, limit))]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{ev['id']}.json").write_text(json.dumps(tiles, indent=1, ensure_ascii=False))
    (OUT / f"{ev['id']}.txt").write_text("\n".join(
        f"{t['key']:4} {t['ref'][:70]:70} {t['size']:10} {short_license(t['license']):10} {t['date'][:10]:10} {t['title'][:70]}"
        for t in tiles) + "\n")
    if tiles:
        sheet(ev, tiles, OUT / f"{ev['id']}.jpg")
    return len(tiles)


def show(event_id, keys):
    tiles = {t["key"]: t for t in json.loads((OUT / f"{event_id}.json").read_text())}
    for k in keys:
        t = tiles[k]
        print(f"{k} {t['ref']} {t['size']} {t['license']} {t['date']}\n   {t['title']}\n   {t['description']}\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--decade", help="e.g. 1970s: every web event (tier 3+) in it with no picture yet")
    ap.add_argument("--ids", nargs="*", default=[])
    ap.add_argument("--show", nargs="+", metavar=("EVENT", "KEY"))
    ap.add_argument("--no-search", action="store_true",
                    help="use Commons categories only (when Commons search keeps answering 'too busy')")
    ap.add_argument("--nasa-only", action="store_true",
                    help="skip Commons (when it's throttling hard): for events NASA covers well")
    a = ap.parse_args()
    global NO_SEARCH
    NO_SEARCH = a.no_search
    if a.show:
        return show(a.show[0], a.show[1:])
    registry = yaml.safe_load((ROOT / "data" / "media-sources.yaml").read_text(encoding="utf-8"))["events"]
    events = [e for e in load_events()
              if e["id"] in a.ids or (a.decade and str(e["date"])[:3] == a.decade[:3]
                                      and e.get("tier", 0) >= 3 and not has_picture(e))]
    for ev in events:
        if ev["id"] not in registry:
            print(f"{ev['id']}: no searches in data/media-sources.yaml, skipped", flush=True)
            continue
        if (OUT / f"{ev['id']}.jpg").exists() and not a.ids:
            continue  # done in an earlier run; --ids forces a redo
        if a.nasa_only and not registry[ev["id"]].get("nasa"):
            continue
        print(f"{ev['id']}: {run(ev, registry, commons=not a.nasa_only)} tiles", flush=True)


if __name__ == "__main__":
    main()
