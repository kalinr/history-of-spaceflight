#!/usr/bin/env python3
"""
Build the image map: for each event, links into the collections most likely to have its
pictures, so Kalin can browse and paste back the ones he likes (PLAN, Phase 2).

    python3 scripts/image_map.py out.json --years 1950 1969           # tier 6 events in those years
    python3 scripts/image_map.py out.json --years 1970 1979 --tier 6

Reads data/media-sources.yaml (collections and per-event queries) and the events. Checks
what it can before sending Kalin anywhere: NASA searches get their hit count from the
NASA API (a search with no hits is dropped), and Commons categories are looked up in one
API call (a missing category becomes a Commons search for the same words; a found one
shows its file count). The other collections can't be checked from the workspace, so
their links are search URLs in each site's own format.

The output JSON feeds the image map page (a claude.ai artifact). Picks come back from the
page's database as pasted links, one event at a time.
"""

import argparse
import json
import sys
import urllib.parse
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from build_text import DATA, as_date, load_events  # noqa: E402
from media_lookup import _commons, nasa_search  # noqa: E402
from media_review import short_label  # noqa: E402

ORDER = ["nasa", "apollo_archive", "commons_cat", "commons", "rian", "si", "newsreels",
         "loc", "nssdca", "afj", "alsj"]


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


def build(years, tier, ids):
    reg = yaml.safe_load((DATA / "media-sources.yaml").read_text(encoding="utf-8"))
    sources, queries = reg["sources"], reg["events"]
    events = [e for e in load_events()
              if (e["id"] in ids) or (years and years[0] <= int(str(e["date"])[:4]) <= years[1]
                                      and e.get("tier", 0) >= tier)]
    events.sort(key=lambda e: as_date(e["date"]))

    cats = commons_categories({q["commons_cat"] for e in events
                               for q in [queries.get(e["id"], {})] if q.get("commons_cat")})
    rows = []
    for ev in events:
        q = queries.get(ev["id"], {})
        links = []
        for key in ORDER:
            if key not in q:
                continue
            term, src, count = q[key], sources[key], None
            extra_params = ""
            if key == "nasa":
                y0, y1 = q.get("nasa_years", (None, None))
                count, _ = nasa_search(term, page_size=1, year_start=y0, year_end=y1)
                if y0:
                    extra_params = f"&yearStart={y0}&yearEnd={y1}"
                if not count:
                    print(f"  {ev['id']}: no NASA hits for {term!r}, dropped", file=sys.stderr)
                    continue
            subcats = 0
            if key == "commons_cat":
                count = cats.get(term)
                if count is not None:
                    count, subcats = count
                if count is None:
                    print(f"  {ev['id']}: no Commons category {term!r}, using a search", file=sys.stderr)
                    key, src = "commons", sources["commons"]
            if key == "newsreels" and int(str(ev["date"])[:4]) > 1967:
                continue
            enc = (urllib.parse.quote(term.replace(" ", "_")) if key == "commons_cat"
                   else urllib.parse.quote_plus(term) if key in ("commons", "rian", "newsreels", "loc")
                   else urllib.parse.quote(term))
            links.append({"source": key, "label": src["name"], "detail": term,
                          "url": src["url"].replace("{q}", enc) + extra_params, "count": count,
                          "subcats": subcats,
                          "license": src["license"], "free": bool(src.get("free"))})
        for x in q.get("extra", []):
            links.append({"source": "extra", "label": x["label"], "detail": "", "url": x["url"],
                          "count": None, "license": x.get("license", ""), "free": False})
        picked = [m.get("caption") or m.get("wanted") for m in ev.get("media") or [] if m.get("selected")]
        rows.append({"id": ev["id"], "date": str(ev["date"]), "title": ev["title"], "short": q.get("short") or short_label(ev),
                     "tier": ev.get("tier"), "people": ev.get("people") or [],
                     "moments": (ev.get("moments") or [])[:2], "picked": picked, "links": links})
    legend = [{"key": k, "name": s["name"], "license": s["license"], "free": bool(s.get("free")),
               "good_for": s.get("good_for", "")} for k, s in sources.items()
              if any(l["source"] == k for r in rows for l in r["links"])]
    return {"events": rows, "sources": legend}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--years", nargs=2, type=int)
    ap.add_argument("--tier", type=int, default=6)
    ap.add_argument("--ids", nargs="*", default=[])
    a = ap.parse_args()
    data = build(a.years, a.tier, set(a.ids))
    Path(a.out).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    n = sum(len(e["links"]) for e in data["events"])
    print(f"wrote {a.out}: {len(data['events'])} events, {n} links")


if __name__ == "__main__":
    main()
