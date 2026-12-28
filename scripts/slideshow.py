#!/usr/bin/env python3
"""
The slideshow (Kalin, 2026-12-26), run by build_web.py: /slideshow/ plays the timeline's pictures
full screen, for a TV or a classroom, from events and choices the reader makes in a form.

It has no data of its own. The page reads book/events.json, which book_maker.py writes (each
event's words, up to eight pictures with credits, its QR code) along with the same sets, so run
this after book_maker.build. The suggested titles come from data/book-maker.yaml too. Everything
else is in web/static/slideshow.js. How it works: docs/notes/slideshow-2026-12-26.md.
"""

from pathlib import Path

from build_text import load_yaml
from selection import load_outputs
from teachers import KIDS_SHOW, event_sets, grouped

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = {"set": "book", "count": 0}      # 0 is all of them (Kalin, 2026-12-26)

def build(site):
    """Write the page. Returns its path for the sitemap."""
    words = load_yaml(ROOT / "data" / "book-maker.yaml")
    sets = [s for s in event_sets(site, site.events, load_outputs()) if s["id"] != "all"]
    sets.append({"id": "all", "name": "Everything", "group": "Other", "ids": [ev["id"] for ev in site.events]})
    default = {**DEFAULT, "title": words["titles"].get(DEFAULT["set"], site.config["title"])}
    config = {"site": site.config["base_url"], "name": site.config["title"], "titles": words["titles"], "covers": words["covers"]}
    site.write("slideshow", "slideshow.html", **site.common(
        1, "slideshow/", page_title="Slideshow", kids_show=KIDS_SHOW, config=config, default=default,
        set_groups=grouped([{**s, "count": len(s["ids"])} for s in sets]), page_scripts=["slideshow.js"]))
    return ["slideshow/"]
