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


def load():
    import yaml
    return yaml.safe_load(DATA_FILE.read_text())


def km_of(item):
    return round(item["km"]) if "km" in item else round(item["miles"] * KM_PER_MILE)


def miles_of(item):
    return round(item["miles"]) if "miles" in item else round(item["km"] / KM_PER_MILE)


def check(data, event_ids=None):
    """Problems with data/right-now.yaml, as readable lines."""
    problems = [f"right-now.yaml: missing '{k}'" for k in ("title", "lead", "farthest") if k not in data]
    for item in (data.get("farthest") or {}).get("items") or []:
        where = f"right-now.yaml farthest {item.get('year')}"
        if ("km" in item) == ("miles" in item):
            problems.append(f"{where}: give exactly one of km or miles")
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
    items = [{"year": i["year"], "flight": i["flight"], "line": i["line"], "source": i["source"],
              "km": f"{km_of(i):,}", "miles": f"{miles_of(i):,}",
              "url": by_id[i["event"]]["url"] if i.get("event") in by_id else None}
             for i in far["items"]]
    site.write("right-now", "right_now.html", **site.common(
        1, "right-now/", page_title=data["title"], data=data, counters=counters,
        far=far, items=items))
    return ["right-now/"]


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    from build_text import load_events
    problems = check(load(), {ev["id"] for ev in load_events()})
    print("\n".join(problems) or "right-now.yaml: ok")
    sys.exit(1 if problems else 0)
