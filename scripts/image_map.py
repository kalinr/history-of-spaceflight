#!/usr/bin/env python3
"""
Build the image map: for each event, links into the collections most likely to have its
pictures, so Kalin can browse and paste back the ones he likes (PLAN, Phase 2).

    python3 scripts/image_map.py build/image-map/data.json \
        --era "1950s and 60s" 1950 1969 --era "1970s and 80s" 1970 1989 \
        --html outputs/image-map/index.html --title "Image map"
    python3 scripts/image_map.py build/image-map/data.json --years 1950 1969 --html ...   # one era, no tabs

Each --era becomes a tab on the page; the last one opens first. Links saved for any era
stay in the page's database, so earlier eras keep their pasted links when a new one is
added.

Reads data/media-sources.yaml (collections and per-event queries) and the events. Checks
what it can before sending Kalin anywhere: NASA searches get their hit count from the
NASA API, and Flickr searches from Flickr's own results page (a search with no hits is
dropped); Commons categories are looked up in one API call (a missing category becomes a
Commons search for the same words; a found one shows its file count). The other
collections can't be checked from the workspace, so their links are search URLs in each
site's own format.

The output JSON feeds the image map page; --html also writes the page itself from
web/image-map/template.html. The page is published as a claude.ai artifact with a `db`
capability, where Kalin's pasted links are saved (collection `finds`, one document per
event). PLAN, Phase 2, "The image map", says how to publish it again or start a new one.
"""

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from build_text import DATA, as_date, load_events, sort_key  # noqa: E402
ROOT = DATA.parent
from media_lookup import UA, _commons, nasa_search  # noqa: E402
from media_review import short_label  # noqa: E402

ORDER = ["nasa", "apollo_archive", "commons_cat", "commons", "rian", "flickr_free", "esa_mission",
         "esa_kw", "svs", "si", "newsreels", "loc", "nssdca", "afj", "alsj"]
# How each collection wants its query written in the URL.
PLUS_ENCODED = {"commons", "rian", "newsreels", "loc", "flickr_free", "svs"}
UNDERSCORED = {"commons_cat", "esa_mission", "esa_kw"}   # ESA keywords are written as ESA spells them (Ariane-1)


def commons_categories(names):
    """{name: (files, subcategories), or None if the category doesn't exist}."""
    out = {}
    names = list(names)
    for i in range(0, len(names), 50):
        chunk = names[i:i + 50]
        d = _commons({"action": "query", "titles": "|".join(f"Category:{n}" for n in chunk),
                      "prop": "categoryinfo"})
        norm = {n["to"]: n["from"] for n in d["query"].get("normalized", [])}
        for p in d["query"]["pages"].values():
            name = norm.get(p["title"], p["title"])[9:]
            info = p.get("categoryinfo", {})
            out[name] = None if "missing" in p else (info.get("files", 0), info.get("subcats", 0))
    return out


_last_flickr = [0.0]


def flickr_count(url):
    """Hits for a Flickr search page, read from the totalItems the page embeds; None if
    Flickr can't be reached. About one request a second."""
    wait = 1.0 - (time.time() - _last_flickr[0])
    if wait > 0:
        time.sleep(wait)
    _last_flickr[0] = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=40) as r:
            m = re.search(rb'"totalItems":(\d+)', r.read())
        return int(m.group(1)) if m else None
    except Exception as e:
        print(f"  (Flickr not checked: {str(e)[:60]})", file=sys.stderr)
        return None


def encode(key, term):
    if key in UNDERSCORED:
        return urllib.parse.quote(term.replace(" ", "_"))
    if key in PLUS_ENCODED:
        return urllib.parse.quote_plus(term)
    return urllib.parse.quote(term)


def as_list(v):
    return v if isinstance(v, list) else [v]


def build(eras, tier, ids):
    """eras: [(label, first year, last year)]. Returns the page data."""
    reg = yaml.safe_load((DATA / "media-sources.yaml").read_text(encoding="utf-8"))
    sources, queries = reg["sources"], reg["events"]

    def era_of(ev):
        if ev.get("date") is None:      # undated future events belong to no era
            return None
        y = int(str(ev["date"])[:4])
        return next((label for label, y0, y1 in eras if y0 <= y <= y1), None)

    events = [e for e in load_events()
              if e["id"] in ids or (era_of(e) and e.get("tier", 0) >= tier)]
    events.sort(key=sort_key)

    cats = commons_categories({c for e in events for c in as_list(queries.get(e["id"], {}).get("commons_cat", []))})
    rows = []
    for ev in events:
        q = queries.get(ev["id"], {})
        y0, y1 = q.get("nasa_years", (None, None))
        links = []
        for key in ORDER:
            for term in as_list(q.get(key, [])):
                link = make_link(ev, key, term, sources, cats, y0, y1)
                if link:
                    links.append(link)
        for x in q.get("extra", []):
            links.append({"source": "extra", "label": x["label"], "detail": "", "url": x["url"],
                          "count": None, "license": x.get("license", ""), "free": bool(x.get("free"))})
        short = q.get("short") or short_label(ev)
        links += every_event_links(q, short, sources)
        picked = [m.get("caption") or m.get("wanted") for m in ev.get("media") or [] if m.get("selected")]
        rows.append({"id": ev["id"], "date": str(ev["date"]), "title": ev["title"],
                     "short": short, "era": era_of(ev) or eras[-1][0],
                     "tier": ev.get("tier"), "people": ev.get("people") or [],
                     "moments": (ev.get("moments") or [])[:2], "picked": picked, "links": links,
                     "look_for": q.get("look_for", "")})
    legend = [{"key": k, "name": s["name"], "license": s["license"], "free": bool(s.get("free")),
               "good_for": s.get("good_for", "")} for k, s in sources.items()
              if any(l["source"] == k for r in rows for l in r["links"])]
    return {"eras": [label for label, _, _ in eras], "events": rows, "sources": legend}


def every_event_links(q, short, sources):
    """Links for the sources marked `every_event: true` (finders such as SpaceSnaps), which
    every event gets without its own entry: searched by the event's query for that source if
    it has one, otherwise by its short name. Not checked, so no hit count."""
    out = []
    for key, src in sources.items():
        if not src.get("every_event"):
            continue
        for term in as_list(q.get(key) or short):
            out.append({"source": key, "label": src["name"], "detail": term,
                        "url": src["url"].replace("{q}", encode(key, term)), "count": None,
                        "subcats": 0, "license": src["license"], "free": bool(src.get("free"))})
    return out


def make_link(ev, key, term, sources, cats, y0, y1):
    """One link into a collection, checked where the workspace can check it; None to drop it."""
    src, count, subcats = sources[key], None, 0
    if key == "newsreels" and int(str(ev["date"])[:4]) > 1967:
        return None                                     # the Universal reels end in 1967
    if key == "nasa":
        count, _ = nasa_search(term, page_size=1, year_start=y0, year_end=y1)
        if not count:
            print(f"  {ev['id']}: no NASA hits for {term!r}, dropped", file=sys.stderr)
            return None
    if key == "commons_cat":
        found = cats.get(term)
        if found is None:
            print(f"  {ev['id']}: no Commons category {term!r}, using a search", file=sys.stderr)
            key, src = "commons", sources["commons"]
        else:
            count, subcats = found
    url = (src["url"].replace("{q}", encode(key, term)).replace("{y0}", str(y0 or 1920))
           .replace("{y1}", str(y1 or date.today().year)))
    if key == "flickr_free":
        count = flickr_count(url)
        if count == 0:
            print(f"  {ev['id']}: no free Flickr photos for {term!r}, dropped", file=sys.stderr)
            return None
    return {"source": key, "label": src["name"], "detail": term, "url": url, "count": count,
            "subcats": subcats, "license": src["license"], "free": bool(src.get("free"))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--era", nargs=3, action="append", metavar=("LABEL", "FROM", "TO"), default=[],
                    help="a tab of events from FROM to TO (years, inclusive); repeat for more tabs")
    ap.add_argument("--years", nargs=2, type=int, help="one era with no tabs (the old form)")
    ap.add_argument("--tier", type=int, default=6)
    ap.add_argument("--ids", nargs="*", default=[])
    ap.add_argument("--html", help="also write the page here")
    ap.add_argument("--title", default="Image map")
    a = ap.parse_args()
    eras = [(label, int(y0), int(y1)) for label, y0, y1 in a.era]
    if a.years:
        eras.append((f"{a.years[0]}–{a.years[1]}", *a.years))
    if not eras:
        ap.error("give --era (or --years)")
    data = build(eras, a.tier, set(a.ids))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.html:
        tpl = (ROOT / "web" / "image-map" / "template.html").read_text(encoding="utf-8")
        blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")   # safe inside <script>
        page = tpl.replace("__TITLE__", a.title.replace("&", "&amp;").replace("<", "&lt;")).replace("__DATA__", blob)
        Path(a.html).parent.mkdir(parents=True, exist_ok=True)
        Path(a.html).write_text(page, encoding="utf-8")
        print(f"wrote {a.html}")
    for label in data["eras"]:
        evs = [e for e in data["events"] if e["era"] == label]
        print(f"  {label}: {len(evs)} events, {sum(len(e['links']) for e in evs)} links")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
