#!/usr/bin/env python3
"""
"This week in spaceflight" (Kalin, 2026-12-19): the web events whose anniversaries fall in the
current Monday-to-Sunday week, for anyone, and a no-prep warm-up teachers can project at the
start of class. A standard secondary page at /this-week/ with its own header link, between
Right now and For teachers (Kalin, 2026-12-19), also linked from For teachers.

The build embeds every web event that has an exact date (month, day, year, title, teaser,
link and main picture) as JSON in the page, and web/static/this-week.js picks the week in the
reader's browser, so the page stays current without a rebuild. Page text: data/this-week.yaml.
PLAN, Phase 3, "For teachers".

Run by build_web.py (this_week.build). `python3 scripts/this_week.py` just checks the data.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "this-week.yaml"


def load():
    import yaml
    return yaml.safe_load(DATA_FILE.read_text())


def check(data):
    """Problems with data/this-week.yaml, as readable lines."""
    problems = [f"this-week.yaml: missing '{k}'" for k in ("title", "lead", "empty", "note") if not data.get(k)]
    prompts = data.get("prompts") or {}
    if not prompts.get("heading") or not prompts.get("questions"):
        problems.append("this-week.yaml: prompts needs a heading and questions")
    return problems


def items(events, views):
    """The page's data: one entry per web event with an exact date, in date order."""
    by_id = {v["id"]: v for v in views}
    out = []
    for ev in events:
        v = by_id.get(ev["id"])
        # Anniversaries only: future events (SCHEMA, "Future events") have none yet.
        if not v or v.get("future") or (ev.get("date_precision") or "day") != "day":
            continue
        y, m, d = (int(x) for x in v["iso"].split("-"))
        item = {"y": y, "m": m, "d": d, "t": v["title"], "s": v["teaser"], "u": v["url"]}
        hero = v.get("hero")
        if hero and hero.get("src"):
            item["i"] = hero["src"]
            item["a"] = hero.get("caption") or ""
        out.append(item)
    return out


def build(site, views):
    """Write /this-week/. `views` are event views at depth 1. Returns the page path for the sitemap."""
    data = load()
    entries = items(site.events, views)
    # "</" can't appear inside a <script> element, even one holding JSON.
    payload = json.dumps(entries, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    site.write("this-week", "this_week.html", **site.common(
        1, "this-week/", page_title=data["title"], data=data, payload=payload,
        count=len(entries), page_scripts=["this-week.js"]))
    return ["this-week/"]


if __name__ == "__main__":
    problems = check(load())
    print("\n".join(problems) or "this-week.yaml: ok")
    sys.exit(1 if problems else 0)
