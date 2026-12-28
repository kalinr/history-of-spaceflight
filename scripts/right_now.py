#!/usr/bin/env python3
"""
The "Right now" page (Kalin, 2026-12-18): the live counters, then "How far we've gone",
a few flights that mark how far from Earth people have been. Built from data/right-now.yaml
and the events' `counter` fields; linked from the site's header.

Run by build_web.py (right_now.build). `python3 scripts/right_now.py` just checks the data.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "right-now.yaml"
KM_PER_MILE = 1.609344
KM_PER_FOOT = 0.0003048
UNITS = ("km", "miles", "feet")


def load():
    import yaml
    return yaml.safe_load(DATA_FILE.read_text())


def km_exact(item):
    if "km" in item:
        return item["km"]
    return item["miles"] * KM_PER_MILE if "miles" in item else item["feet"] * KM_PER_FOOT


def two_figures(x):
    """Round to two significant figures: 402 -> 400, 10.67 -> 11, 1408 -> 1400."""
    from math import floor, log10
    if x == 0:
        return 0
    step = 10 ** (floor(log10(abs(x))) - 1)
    return round(x / step) * step


def km_of(item):
    """The distance in whole km, rounded to two figures when the item says `about`."""
    km = km_exact(item)
    return round(two_figures(km) if item.get("about") else km)


def miles_of(item):
    miles = item["miles"] if "miles" in item else km_exact(item) / KM_PER_MILE
    return round(two_figures(miles) if item.get("about") else miles)


def second_unit(item):
    """What goes in parentheses after the km (Kalin, 2026-12-28): miles, or the source's own feet for
    an everyday height (a jet's 35,000 feet says more than 7 miles)."""
    return f"{item['feet']:,} feet" if "feet" in item else f"{miles_of(item):,} miles"


def check(data, event_ids=None):
    """Problems with data/right-now.yaml, as readable lines."""
    problems = [f"right-now.yaml: missing '{k}'" for k in ("title", "lead", "farthest") if k not in data]
    for item in (data.get("farthest") or {}).get("items") or []:
        where = f"right-now.yaml farthest {item.get('year') or item.get('when')}"
        if sum(u in item for u in UNITS) != 1:
            problems.append(f"{where}: give exactly one of km, miles or feet")
        if not (item.get("when") or item.get("year")):
            problems.append(f"{where}: needs 'year' or 'when'")
        if not (item.get("source") or {}).get("url"):
            problems.append(f"{where}: needs a source with a url")
        for key in ("flight", "line"):
            if not item.get(key):
                problems.append(f"{where}: needs '{key}'")
        if event_ids is not None and item.get("event") and item["event"] not in event_ids:
            problems.append(f"{where}: unknown event {item['event']!r}")
    return problems


def build(site, views):
    """Write /right-now/. `views` are event views at depth 1. Returns the page path for the sitemap."""
    data = load()
    by_id = {v["id"]: v for v in views}
    counters = sorted((v for v in views if v["counter"] and v["counter"]["right_now"] is not None),
                      key=lambda v: v["counter"]["right_now"])
    far = data["farthest"]
    items = [{"when": i.get("when") or i["year"], "flight": i["flight"], "line": i["line"],
              "source": i["source"], "about": bool(i.get("about")),
              "km": f"{km_of(i):,}", "second": second_unit(i),
              "url": by_id[i["event"]]["url"] if i.get("event") in by_id else None}
             for i in far["items"]]
    # Rows of three when the counters divide into them evenly, otherwise rows of two, so a
    # card is never left alone on a row (four counters: two by two; six: three by two).
    columns = 3 if len(counters) % 3 == 0 else 2
    site.write("right-now", "right_now.html", **site.common(
        1, "right-now/", page_title=data["title"], data=data, counters=counters,
        columns=columns, far=far, items=items))
    return ["right-now/"]


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    from build_text import load_events
    problems = check(load(), {ev["id"] for ev in load_events()})
    print("\n".join(problems) or "right-now.yaml: ok")
    sys.exit(1 if problems else 0)
