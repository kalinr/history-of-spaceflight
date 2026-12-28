#!/usr/bin/env python3
"""
The teacher pages and the downloads, written by build_web.py after the event pages
(Kalin, 2026-12-17: "set up a link for teachers on the pages with some kind of instructions
they can use, maybe prompts they can use with their favorite AI"). Not run on its own.

What it adds to the web build (outputs/web/):

    teachers/                    the teacher page: quick start, sample lessons, lesson ideas,
                                 the lesson builder (an AI prompt made to order), downloads,
                                 hard topics, reusing the pictures, other free lessons, feedback
    teachers/lessons/<id>/       a sample lesson with its printables and an "adapt it with AI" box
    teachers/worksheets/         printable worksheets that fit any event page
    teachers/cards/              printable cards for any set of events (built in the browser)
    teachers/text/*.txt          the timeline as plain text for AI apps: everything, the book
                                 picks, one file per decade
    teachers/events-ai.json      the same text, per event, for the lesson builder
    data/events.json, .csv       the web events as data (PLAN, "The data as a download")

Its content lives in data/teachers/ (prompts, lesson ideas, sample lessons, worksheets, other
free lessons) and data/content-notes.yaml; the facts all come from data/events/. Templates are
web/templates/teachers*.html, lesson.html, worksheets.html and cards.html, with
web/static/teachers.js for the copy buttons, the lesson builder and the cards.
"""

import csv
import io
import json
import re
from pathlib import Path

from build_text import fmt_date, future_status, headings, is_future, load_content_notes, load_yaml, ordered_quotes, shown_actors
from selection import included, load_outputs

ROOT = Path(__file__).resolve().parent.parent
TEACH = ROOT / "data" / "teachers"


# ---------------------------------------------------------------- loading

def load_teaching():
    """Everything in data/teachers/, loaded."""
    lessons = [load_yaml(p) for p in sorted((TEACH / "lessons").glob("*.yaml"))]
    lessons.sort(key=lambda les: (les.get("order", 99), les["id"]))
    return {
        "prompts": load_yaml(TEACH / "prompts.yaml"),
        "ideas": load_yaml(TEACH / "ideas.yaml"),
        "resources": load_yaml(TEACH / "resources.yaml"),
        "worksheets": load_yaml(TEACH / "worksheets.yaml"),
        "lessons": lessons,
    }


def flat(text):
    """Folded YAML text on one line, with no doubled spaces."""
    return " ".join(str(text or "").split())


# ---------------------------------------------------------------- the timeline as text

def who(site, ev):
    """'Soviet Union (OKB-1)' style, for the text versions."""
    out = []
    for a in shown_actors(ev):
        name = site.actors.get(a["country"], {}).get("name", a["country"])
        out.append(f"{name} ({a['org']})" if a.get("org") else name)
    return "; ".join(out)


def ai_text(site, ev, notes_table, short=False):
    """One event as plain text for an AI app (or a person). The short version keeps what a
    lesson plan needs most: the teaser, what they wanted and what went wrong."""
    by = who(site, ev)
    lines = [f"## {fmt_date(ev)}{f' | {by}' if by else ''}: {flat(ev['title'])}",
             f"Page: {site.absolute(ev['id'] + '/')}"]
    if is_future(ev):
        # Future events (SCHEMA, "Future events"): say plainly that it hasn't happened.
        lines.append(f"Not yet happened: {future_status(ev)}")
    lines.append(f"In short: {flat(ev['teaser'])}")
    heads = headings(ev)
    if ev.get("goal"):
        lines.append(f"{heads['goal']}: {flat(ev['goal'])}")
    if ev.get("cause"):
        lines.append(f"{heads['cause']}: {flat(ev['cause'])}")
    if not short:
        if ev.get("meaning"):
            lines.append(f"{heads['meaning']}: {flat(ev['meaning'])}")
        if ev.get("moments"):
            lines.append("Moments:")
            lines += [f"- {flat(m)}" for m in ev["moments"]]
        quotes = ordered_quotes(ev)
        if quotes:
            lines.append("Voices:")
            for q in quotes:
                ctx = f", {flat(q['context'])}" if q.get("context") else ""
                lines.append(f"- \"{flat(q['text'])}\" ({q['speaker']}{ctx})")
        if ev.get("people"):
            lines.append("People: " + ", ".join(ev["people"]))
        if ev.get("threads"):
            lines.append("Threads: " + ", ".join(site.threads[t]["name"] for t in ev["threads"]))
    if ev.get("verified") == "disputed":
        lines.append("Note: sources disagree on part of this story.")
    if ev.get("content_notes"):
        lines.append("Content notes: " + ", ".join(notes_table[n]["label"] for n in ev["content_notes"]))
    return "\n".join(lines)


def text_file(site, title, events, notes_table):
    """A whole download: a short header, then every event."""
    head = [
        f"HISTORY OF SPACEFLIGHT: {title}",
        f"{len(events)} events, from {site.config['base_url']}",
        "",
        "Every event has its own web page (the Page line), with pictures, videos and sources.",
        "\"What they wanted\" is what the people behind it set out to do; \"What went wrong\" is",
        "what investigators found, for losses and failures. \"Content notes\" mark hard topics:",
        "people die, animals die, forced labor, war and weapons, prison and persecution.",
        "Unconfirmed reports are labeled with words like \"reportedly\" or \"according to\".",
        "",
        "The text is in the public domain (CC0): copy it, change it, share it. Pictures on the web",
        "pages keep their own licenses, shown beside each one.",
        f"Using it with an AI app to plan a lesson: {site.absolute('teachers/')}",
        "",
    ]
    return "\n".join(head) + "\n" + "\n\n".join(ai_text(site, ev, notes_table) for ev in events) + "\n"


# ---------------------------------------------------------------- sets of events

def grouped(sets):
    """[(group, [sets])] in first-seen order, for <optgroup>s (Jinja's groupby sorts)."""
    out = []
    for s in sets:
        if not out or out[-1][0] != s["group"]:
            out.append((s["group"], []))
        out[-1][1].append(s)
    return out


def decade_of(ev):
    if ev.get("prologue"):
        return "Prologue"
    if is_future(ev):
        return "Future"
    return f"{int(str(ev['date'])[:4]) // 10 * 10}s"


def kids(events):
    """The "For kids" set's events (data/kids.yaml; Kalin, 2026-12-28), in timeline order. One that has a
    content note now, or isn't among `events`, is left out; an id that never existed stops the build."""
    listed = load_yaml(ROOT / "data" / "kids.yaml")["events"]
    return [ev["id"] for ev in events if ev["id"] in set(listed) and not ev.get("content_notes")]


# The slideshow's address for them, after the page's own (Kalin, 2026-12-28): one picture each, ten seconds to
# read the title. "hard" is ticked too, so it still holds if someone adds events. /slideshow/ and /teachers/ link to it.
KIDS_SHOW = "#set=kids&each=1&pace=10&hard=1"


def check_kids(all_ids):
    return [f"data/kids.yaml: no such event: {i}" for i in load_yaml(ROOT / "data" / "kids.yaml")["events"] if i not in all_ids]


def event_sets(site, events, outputs):
    """The groups of events a teacher can pick from: decades, threads, and a few others.
    [{id, name, group, ids}] in display order."""
    sets = []
    decades = []
    for ev in events:
        d = decade_of(ev)
        if not decades or decades[-1][0] != d:
            decades.append((d, []))
        decades[-1][1].append(ev["id"])
    for d, ids in decades:
        name = ("The prologue (before 1945)" if d == "Prologue"
                else "The future (what hasn't happened yet)" if d == "Future" else f"The {d}")
        sets.append({"id": f"decade:{d}", "name": name, "group": "A decade", "ids": ids})
    for tid, info in site.threads.items():
        ids = [ev["id"] for ev in events if tid in (ev.get("threads") or [])]
        if ids:
            sets.append({"id": f"thread:{tid}", "name": info["name"], "group": "A thread (a story across the decades)",
                         "ids": ids})
    sets.append({"id": "cause", "name": "Failures and losses (events with \u201cWhat went wrong\u201d)", "group": "Other",
                 "ids": [ev["id"] for ev in events if ev.get("cause") and not is_future(ev)]})
    sets.append({"id": "book", "name": "The biggest moments (the book picks)", "group": "Other",
                 "ids": [ev["id"] for ev in events if included(ev, "book", outputs)]})
    sets.append({"id": "kids", "name": load_yaml(ROOT / "data" / "kids.yaml")["name"], "group": "Other", "ids": kids(events)})
    # The whole timeline is far too long to paste, so the builder asks for the file instead.
    # Last, not first: attaching a file is the hardest path for the teacher the builder is
    # written for, so it's an option rather than the default (teacher review, 2026-12-19).
    sets.append({"id": "all", "name": "The whole timeline: I'll attach the file", "group": "The whole timeline",
                 "ids": [ev["id"] for ev in events]})
    return sets


# The lesson builder's starting set: one copy-and-paste decade, the one most teachers come for
# (teacher review, 2026-12-19). About 14,000 words with everything, 9,000 in the short version.
BUILDER_DEFAULT_SET = "decade:1960s"


# ---------------------------------------------------------------- prompts

def fill(template, **values):
    """str.format for the prompt pieces, leaving unknown {placeholders} alone."""
    return re.sub(r"\{(\w+)\}", lambda m: str(values.get(m.group(1), m.group(0))), template)


def simple_prompt(prompts):
    """The prompt to use with the whole-timeline file attached: the AI asks about everything."""
    names = prompts["ask_missing_names"]
    ask = fill(prompts["ask_missing"], list=join_list([names["grade"], names["subject"], names["time"]]))
    steps = [fill(flat(s), where=prompts["where_attached"], ask_missing=ask, hard_line="") for s in prompts["steps"]]
    return "\n\n".join([flat(prompts["intro"]), flat(prompts["attach_line"]),
                        prompts["steps_heading"] + "\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))])


def adapt_prompt(prompts, lesson_plain, events_text, site_url):
    """The "adapt it with AI" prompt on a sample lesson page: the plan and its events included."""
    steps = [flat(s) for s in prompts["adapt_steps"]] + [
        fill(flat(s), where=prompts["where_below"], ask_missing="", hard_line="") for s in prompts["steps"][2:]]
    return "\n\n".join([
        flat(prompts["adapt_intro"]),
        prompts["steps_heading"] + "\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)),
        lesson_plain,
        fill(prompts["adapt_events_heading"], site=site_url) + "\n\n" + events_text,
    ]) + "\n"


def join_list(items):
    items = [i for i in items if i]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


# ---------------------------------------------------------------- lessons

def lesson_counts(lesson, sets_by_id, outputs, by_id):
    """{count}, {book} and {decade} for a lesson built on a whole set (You're the editor)."""
    if not lesson.get("set") or lesson["set"] not in sets_by_id:
        return {}
    ids = sets_by_id[lesson["set"]]["ids"]
    picks = [i for i in ids if included(by_id[i], "book", outputs)]
    return {"count": len(ids), "book": len(picks), "decade": lesson["set"].split(":", 1)[-1]}


def formatted(value, counts):
    """Fill {count}/{book}/{decade} through a lesson's strings, lists and mappings."""
    if isinstance(value, str):
        return fill(value, **counts) if counts else value
    if isinstance(value, list):
        return [formatted(v, counts) for v in value]
    if isinstance(value, dict):
        return {k: formatted(v, counts) for k, v in value.items()}
    return value


def lesson_plain(lesson):
    """The lesson plan as plain text, for the "adapt it with AI" prompt."""
    out = [fill_heading(lesson), f"For: {lesson['grades']}. Subjects: {lesson['subjects']}. Time: {lesson['time']}.",
           f"Summary: {flat(lesson['summary'])}", f"Big idea: {flat(lesson['big_idea'])}", "Goals:"]
    out += [f"- {flat(g)}" for g in lesson["goals"]]
    out.append("Steps:")
    for s in lesson["steps"]:
        out.append(f"- {s['name']} ({s['minutes']} minutes): {flat(s['do'])}")
    if lesson.get("questions"):
        out.append("Discussion questions:")
        out += [f"- {flat(q)}" for q in lesson["questions"]]
    if lesson.get("timing"):
        out.append(f"About the time: {flat(lesson['timing'])}")
    out.append(f"Check for understanding: {flat(lesson['check'])}")
    out.append(f"To make it easier: {flat(lesson['easier'])}")
    out.append(f"To make it harder: {flat(lesson['harder'])}")
    if lesson.get("words"):
        out.append("Words to know:")
        out += [f"- {w['word']}: {flat(w['means'])}" for w in lesson["words"]]
    if lesson.get("standards"):
        out.append("Standards it fits:")
        out += [f"- {s['code']}: {flat(s['about'])}" for s in lesson["standards"]]
    for e in lesson.get("events") or []:
        if e.get("read_aloud"):
            out.append(f"Read-aloud line for {e['id']}: {flat(e['read_aloud'])}")
        if e.get("card_text"):
            out.append(f"Short card text for {e['id']}: {flat(e['card_text'])}")
        if e.get("note"):
            out.append(f"Teacher note on {e['id']}: {flat(e['note'])}")
    return "\n".join(out)


def fill_heading(lesson):
    return f"THE LESSON PLAN: {lesson['title']}"


# ---------------------------------------------------------------- the build

def build(site, views0):
    """Write the teacher pages and downloads into site.out. Returns their paths for the sitemap."""
    teach = load_teaching()
    prompts = teach["prompts"]
    outputs = load_outputs()
    notes_table = load_content_notes()
    events = site.events
    by_id = {ev["id"]: ev for ev in events}
    view0 = {v["id"]: v for v in views0}
    sets = event_sets(site, events, outputs)
    sets_by_id = {s["id"]: s for s in sets}
    pages = []

    # ---- downloads: the data, and the timeline as text
    data_dir = site.out / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    records = [event_record(site, ev, view0[ev["id"]], outputs) for ev in events]
    (data_dir / "events.json").write_text(json.dumps({
        "title": site.config["title"], "url": site.config["base_url"],
        "license": "Text: CC0 1.0 (public domain). Each image keeps its own license, given with it.",
        "about": "One record per event on the web timeline. Fields are described in the project's docs/SCHEMA.md.",
        "content_notes": notes_table,
        "threads": {t: {"name": i["name"], "description": i["description"]} for t, i in site.threads.items()},
        "sets": [{k: s[k] for k in ("id", "name", "group", "ids")} for s in sets],
        "events": records,
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (data_dir / "events.csv").write_text(events_csv(site, records), encoding="utf-8")

    text_dir = site.out / "teachers" / "text"
    text_dir.mkdir(parents=True, exist_ok=True)
    downloads = []

    def add_text(name, title, evs, describe):
        body = text_file(site, title, evs, notes_table)
        (text_dir / name).write_text(body, encoding="utf-8")
        downloads.append({"name": describe, "file": name, "count": len(evs),
                          "words": len(body.split()), "href": f"text/{name}"})

    add_text("timeline-all.txt", "the whole timeline", events, "The whole timeline")
    add_text("timeline-book.txt", "the biggest moments (the book picks)",
             [by_id[i] for i in sets_by_id["book"]["ids"]], "The biggest moments (the book picks)")
    for s in sets:
        if s["id"].startswith("decade:"):
            d = s["id"].split(":", 1)[1]
            add_text(f"timeline-{d.lower()}.txt", s["name"][0].lower() + s["name"][1:],
                     [by_id[i] for i in s["ids"]], s["name"])

    site.text_downloads = downloads   # listed on the Downloads page (scripts/take_part.py), not here (Kalin, 2026-12-25)

    # The lesson builder's text, per event (full and short), loaded when the builder is used.
    # Each event carries what the builder filters on, so the sets don't have to list ids.
    (site.out / "teachers" / "events-ai.json").write_text(json.dumps({
        "events": [{"id": ev["id"], "decade": decade_of(ev), "threads": ev.get("threads") or [],
                    "book": included(ev, "book", outputs), "cause": bool(ev.get("cause")),
                    "notes": ev.get("content_notes") or [],
                    "full": ai_text(site, ev, notes_table), "short": ai_text(site, ev, notes_table, short=True)}
                   for ev in events],
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # ---- hard topics: every event with a content note, grouped by note
    hard = []
    for nid, info in notes_table.items():
        evs = [view0[ev["id"]] for ev in events if nid in (ev.get("content_notes") or [])]
        if evs:
            hard.append({"id": nid, "label": info["label"], "description": info["description"],
                         "events": [{"title": v["title"], "date": v["date"], "path": v["id"] + "/"} for v in evs]})

    # ---- the sample lessons
    lesson_cards = []
    for lesson in teach["lessons"]:
        counts = lesson_counts(lesson, sets_by_id, outputs, by_id)
        les = formatted(lesson, counts)
        path = f"teachers/lessons/{les['id']}/"
        depth = 3
        if les.get("events_from_set"):
            ids = sets_by_id.get(les.get("set"), {}).get("ids", [])
            entries = [{"id": i} for i in ids]
        else:
            entries = [e for e in les.get("events") or [] if e["id"] in by_id]
        views = []
        for e in entries:
            v = site.event_view(by_id[e["id"]], depth)
            v["note"] = flat(e.get("note")) or None
            v["read_aloud"] = flat(e.get("read_aloud")) or None   # printed on the card, for young readers
            v["card_text"] = flat(e.get("card_text")) or None     # a plain "What they wanted" for the cards
            v["content_notes"] = [notes_table[n]["label"] for n in by_id[e["id"]].get("content_notes") or []]
            v["book"] = included(by_id[e["id"]], "book", outputs)
            views.append(v)
        sheets = []
        for sheet in les.get("sheets") or []:
            sh = dict(sheet)
            if "event_list" in sh:
                spec = sh["event_list"]
                sh["rows"] = [v for v in views if v["book"]] if spec.get("picks") else views
                sh["show"] = spec.get("show", ["date", "title"])
            sheets.append(sh)
        key = {k["id"]: k for k in les.get("key") or []}
        flagged = [v for v in views if v["content_notes"]]
        events_text = "\n\n".join(ai_text(site, by_id[v["id"]], notes_table) for v in views)
        adapt = adapt_prompt(prompts, lesson_plain(les), events_text, site.config["base_url"])
        site.write(path.rstrip("/"), "lesson.html", **site.common(
            depth, path, lesson=les, events=views, sheets=sheets, key=key, flagged=flagged,
            cards=les.get("cards"), adapt=adapt, adapt_words=len(adapt.split()),
            teachers_home=site.link(depth, "teachers/"), page_scripts=["teachers.js"], page_title=les["title"]))
        pages.append(path)
        lesson_cards.append({"id": les["id"], "title": les["title"], "grades": les["grades"], "subjects": les["subjects"],
                             "time": les["time"], "summary": flat(les["summary"]), "url": rel(site, f"lessons/{les['id']}/")})

    # ---- worksheets and cards
    site.write("teachers/worksheets", "worksheets.html", **site.common(
        2, "teachers/worksheets/", worksheets=teach["worksheets"], teachers_home=site.link(2, "teachers/"),
        page_scripts=["teachers.js"], page_title="Worksheets for teachers"))
    pages.append("teachers/worksheets/")
    picker_sets = [{k: s[k] for k in ("id", "name", "group")} | {"count": len(s["ids"])} for s in sets if s["id"] != "all"]
    picker_sets.append({"id": "all", "name": "Everything", "group": "Other", "count": len(events)})
    site.write("teachers/cards", "cards.html", **site.common(
        2, "teachers/cards/", set_groups=grouped(picker_sets), data_url=site.link(2, "data/events.json"),
        teachers_home=site.link(2, "teachers/"), root="../../", page_scripts=["teachers.js"],
        page_title="Printable cards"))
    pages.append("teachers/cards/")

    # ---- the teacher page
    ideas = []
    for idea in teach["ideas"]:
        ideas.append({**idea, "blurb": flat(idea["blurb"]), "brief": flat(idea["brief"]),
                      "lesson_url": rel(site, f"lessons/{idea['lesson']}/") if idea.get("lesson") else None})
    builder = {
        # flat() drops a leading space, which the sentences added on the end need.
        "prompts": {k: ((" " if v.startswith(" ") else "") + flat(v) if isinstance(v, str) else v)
                    for k, v in prompts.items()},
        "ideas": [{k: i.get(k) for k in ("id", "name", "brief", "set", "attach", "notes")} for i in ideas],
        "sets": [{k: s[k] for k in ("id", "name", "group")} | {"count": len(s["ids"])} for s in sets],
        "site": site.config["base_url"],
        "data": "events-ai.json",
        "files": {"all": {"name": "timeline-all.txt", "href": "text/timeline-all.txt"},
                  "csv": {"name": "events.csv", "href": "../data/events.csv"}},
    }
    builder["prompts"]["steps"] = [flat(s) for s in prompts["steps"]]
    site.write("teachers", "teachers.html", **site.common(
        1, "teachers/", kids_show=KIDS_SHOW, kids_count=len(kids(events)),
        kids_minutes=round(len(kids(events)) * 10 / 60),   # ten seconds each, as KIDS_SHOW says
        lessons=lesson_cards, ideas=ideas,
        hard=hard, notes_table=notes_table, resources=teach["resources"], simple_prompt=simple_prompt(prompts),
        builder=builder, set_groups=grouped(sets), builder_default=BUILDER_DEFAULT_SET,
        feedback_url=feedback_url(site),
        event_total=len(events), page_scripts=["teachers.js"], page_title="For teachers"))
    pages.insert(0, "teachers/")
    return pages


def rel(site, path):
    """A relative link to a folder page, ending in index.html for --explicit-index builds."""
    return path + "index.html" if site.args.explicit_index and path.endswith("/") else path


def feedback_url(site):
    """The feedback form with the teachers' answer picked (site.yaml, feedback_form), or, until
    there is one, a new GitHub issue on the teacher-feedback form (.github/ISSUE_TEMPLATE/)."""
    form = site.feedback_form_url(page=site.absolute("teachers/"),
                                  kind=(site.config.get("feedback_form") or {}).get("teacher_kind"))
    if form:
        return form
    repo = (site.config.get("repo") or "").rstrip("/")
    return f"{repo}/issues/new?template=teacher-feedback.yml" if repo else None


# ---------------------------------------------------------------- the data download

def event_record(site, ev, view, outputs):
    """One event for data/events.json."""
    hero = view.get("hero")
    image = None
    if hero and hero.get("cleared") and hero.get("local"):
        image = {"src": hero["src"], "width": hero.get("width"), "height": hero.get("height"),
                 "caption": hero.get("caption"), "credit": hero.get("credit"), "license": hero.get("license"),
                 "license_url": hero.get("license_url"), "source_page": hero.get("source_page")}
    return {
        "id": ev["id"], "url": site.absolute(ev["id"] + "/"), "page": ev["id"] + "/",
        "date": view["iso"], "date_text": view["date"], "year": view["year"], "decade": view["decade"],
        # Future events: "Coming up", "Could happen", "Someday" or "The far future" (else null).
        "future": (view.get("future") or {}).get("label"),
        "title": flat(ev["title"]),
        "actors": [{"code": a["country"], "name": site.actors.get(a["country"], {}).get("name", a["country"]),
                    "org": a.get("org"), "flag": av["flag"]} for a, av in zip(shown_actors(ev), view["actors"])],
        "craft": ev.get("craft"), "people": ev.get("people") or [],
        "categories": ev.get("categories") or [], "threads": ev.get("threads") or [],
        "book": included(ev, "book", outputs),
        "teaser": flat(ev["teaser"]), "goal": flat(ev.get("goal")) or None, "cause": flat(ev.get("cause")) or None,
        "meaning": flat(ev.get("meaning")) or None,
        "moments": [flat(m) for m in ev.get("moments") or []],
        "quotes": [{k: (flat(q[k]) if isinstance(q.get(k), str) else q.get(k))
                    for k in ("text", "speaker", "context", "source", "url") if q.get(k)} for q in ordered_quotes(ev)],
        "content_notes": ev.get("content_notes") or [],
        "verified": ev.get("verified"),
        "sources": [{"title": s.get("title"), "url": s.get("url")} for s in ev["sources"]],
        "image": image,
    }


def events_csv(site, records):
    """The spreadsheet download: one row per event, the columns a class would chart."""
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["date", "year", "decade", "future", "title", "countries", "organizations", "craft", "people", "threads",
                "categories", "content_notes", "in_book", "has_what_went_wrong", "teaser", "what_they_wanted",
                "what_went_wrong", "why_it_mattered", "page"])
    for r in records:
        w.writerow([r["date"], r["year"] or "", r["decade"], r["future"] or "", r["title"],
                    "; ".join(dict.fromkeys(a["name"] for a in r["actors"])),
                    "; ".join(a["org"] for a in r["actors"] if a.get("org")),
                    r["craft"] or "", "; ".join(r["people"]),
                    "; ".join(site.threads[t]["name"] for t in r["threads"]),
                    "; ".join(r["categories"]), "; ".join(r["content_notes"]),
                    "yes" if r["book"] else "no", "yes" if r["cause"] else "no",
                    r["teaser"], r["goal"] or "", r["cause"] or "", r["meaning"] or "", r["url"]])
    return buf.getvalue()
