#!/usr/bin/env python3
"""
The trivia page (Kalin, 2026-12-25 and 2026-12-27), run by build_web.py: /trivia/ has every question
in data/trivia/questions.yaml that Kalin has marked, to play one at a time, to read as a list, or to
make into a trivia night with sheets to print.

The questions are all in the page as plain HTML, so it reads (and search engines read it) without
JavaScript. web/static/trivia.js takes them from there; there is no second copy of the data. How it
works: docs/notes/trivia-2026-12-25.md.

Questions still waiting for his marks ("review" in the data) stay off the page. TRIVIA_ALL=1 in the
environment shows them too, for a look at the full page in a scratch build:
    TRIVIA_ALL=1 python3 scripts/build_web.py --out build/web-check
"""

import os
from pathlib import Path

from build_text import is_future, load_yaml

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS = ROOT / "data" / "trivia" / "questions.yaml"

TOPICS = {
    "astronauts": "Astronauts",
    "moon": "The Moon",
    "planets": "Planets and beyond",
    "rockets": "Rockets and satellites",
    "stations": "Life in orbit",
    "culture": "Movies, music and fun",
    "dreamers": "Dreamers and pioneers",
    "animals": "Animals",
}
LEVELS = {"easy": "Easy", "medium": "Medium", "hard": "Hard"}
KINDS = {      # only the ones worth picking by; what, who, why and where are just questions
    "picture": "Pictures",
    "true-false": "True or false",
    "closest": "Closest guess wins",
    "which-first": "Which came first",
    "quote": "Famous words",
}
ALL_KINDS = {"what", "who", "why", "where", *KINDS}
# Countries as players think of them, each from the codes in an event's `actors`.
PLACES = [
    ("us", "United States", {"US"}),
    ("russia", "Soviet Union and Russia", {"USSR", "RU", "RU-EMPIRE"}),
    ("china", "China", {"CN"}),
    ("europe", "Europe", {"ESA", "EU", "FR", "DE", "DE-NAZI", "UK", "IT"}),
    ("japan", "Japan", {"JP"}),
    ("india", "India", {"IN"}),
]


def load():
    return load_yaml(QUESTIONS)["questions"]


def check(questions, events):
    """Problems with the questions, as readable lines ([] if none)."""
    by_id = {ev["id"]: ev for ev in events}
    out, seen = [], set()
    for x in questions:
        name = f"trivia question {x.get('id')}"
        if x.get("id") in seen:
            out.append(f"{name}: used twice")
        seen.add(x.get("id"))
        for field in ("event", "q", "a", "story"):
            if not x.get(field):
                out.append(f"{name}: no {field}")
        for ev in [x.get("event"), *(x.get("also") or [])]:
            if ev not in by_id:
                out.append(f"{name}: no event {ev}")
        if x.get("level") not in LEVELS:
            out.append(f"{name}: level is {x.get('level')}")
        if x.get("kind") not in ALL_KINDS:
            out.append(f"{name}: kind is {x.get('kind')}")
        if x.get("cut"):
            continue
        if x.get("topic") not in TOPICS:
            out.append(f"{name}: topic is {x.get('topic')}")
        if x.get("kind") == "picture" and x.get("event") in by_id:
            if x.get("picture") not in {m.get("ref") for m in by_id[x["event"]].get("media") or []}:
                out.append(f"{name}: its event has no picture {x.get('picture')}")
    return out


def era_of(ev):
    """(key, name) of the era to pick by: decades, with the thin early ones together."""
    if is_future(ev):
        return "future", "The future"
    year = int(str(ev["date"])[:4])
    return ("early", "Before 1960") if year < 1960 else (f"{year // 10 * 10}s",) * 2


def picture(site, ev, x):
    """The question's picture, or None if this build can't show it. A `crop` (left, top, right,
    bottom, as fractions) becomes the CSS that shows only that part."""
    item = next(m for m in ev["media"] if m.get("ref") == x["picture"])
    view = site.media_view(ev, item, 1)
    if not view or view["kind"] != "image" or not view.get("width"):
        return None
    w, h = view["width"], view["height"]
    out = {"src": view["full"], "ratio": round(w / h, 3), "credit": view["credit"], "license": view["license"], "style": ""}
    if x.get("crop"):
        l, t, r, b = x["crop"]
        out["ratio"] = round((r - l) * w / ((b - t) * h), 3)
        out["style"] = (f"position:absolute;max-width:none;width:{100 / (r - l):.2f}%;"
                        f"left:{-100 * l / (r - l):.2f}%;top:{-100 * t / (b - t):.2f}%")
    return out


def build(site):
    """Write the page. Returns its path for the sitemap."""
    events = {ev["id"]: ev for ev in site.events}
    everything = {ev["id"]: ev for ev in site.all_events}
    show_all = bool(os.environ.get("TRIVIA_ALL"))
    rows, eras = [], {}
    for x in load():
        if x.get("cut") or (x.get("review") and not show_all):
            continue
        ev = everything[x["event"]]
        pic = picture(site, ev, x) if x["kind"] == "picture" else None
        if x["kind"] == "picture" and not pic:
            continue        # a picture question without its picture is no question
        codes = {a.get("country") for a in ev.get("actors") or []}
        places = [key for key, _, members in PLACES if codes & members]
        era, era_name = era_of(ev)
        eras[era] = era_name
        rows.append({**x, "pic": pic, "era": era, "era_name": era_name, "places": places or ["other"],
                     "topic_name": TOPICS[x["topic"]], "level_name": LEVELS[x["level"]], "title": ev["title"],
                     # a question can outlive its event's page (a lower tier): then it has no link
                     "url": site.link(1, f"{ev['id']}/") if ev["id"] in events else None})
    order = ["early", *(f"{d}s" for d in range(1960, 2100, 10)), "future"]
    used = lambda key: {v for r in rows for v in (r[key] if isinstance(r[key], list) else [r[key]])}
    filters = [
        ("level", "Difficulty", [("", "Any"), *((k, v) for k, v in LEVELS.items() if k in used("level"))]),
        ("era", "Era", [("", "Any"), *((k, eras[k]) for k in order if k in eras)]),
        ("place", "Country", [("", "Any"), *((k, n) for k, n, _ in PLACES if k in used("places")),
                              *([("other", "Everywhere else")] if "other" in used("places") else [])]),
        ("kind", "Kind", [("", "Any"), *((k, v) for k, v in KINDS.items() if k in used("kind"))]),
    ]
    site.write("trivia", "trivia.html", **site.common(
        1, "trivia/", page_title="Trivia", questions=rows, filters=filters,
        topics=[(k, v) for k, v in TOPICS.items() if k in used("topic")],
        config={"site": site.absolute("trivia/"), "name": site.config["title"]}, page_scripts=["trivia.js"]))
    return ["trivia/"]
