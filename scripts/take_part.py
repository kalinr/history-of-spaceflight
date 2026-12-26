#!/usr/bin/env python3
"""
Downloads and Contribute (Kalin, 2026-12-22), the two small links at the top right of every page.

- /downloads/: the book as a PDF (Kalin, 2026-12-26; made by book/screen.py --publish, kept in web/book/
  and copied to /book/ here), and the timeline as text, a spreadsheet and JSON, for anyone, not just teachers.
  The files themselves are written by scripts/teachers.py, at the addresses they've always had
  (/teachers/text/ and /data/), so links to them keep working.
- /contribute/: how to suggest wording, facts, stories, pictures and missing events, with the
  pictures of people the book's events still need.
- "Suggest an edit" on every event page (web/static/suggest.js): a reader clicks a piece of
  text, rewords it, and gets the feedback form filled in, to send. Nothing changes on the site
  until it has been checked: docs/automation/feedback.md. It isn't Kalin's edit mode (?edit),
  which has the tiers and the notes for Claude; the two share only the pages' data-f marks.

Run by build_web.py, after teachers.build. The words are in web/templates/downloads.html and
contribute.html; the form's address and field numbers are in web/site.yaml, feedback_form.
"""

import json
import shutil
from pathlib import Path

import find_pictures
from build_text import load_yaml

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "web" / "book"


def kinds(site):
    return (site.config.get("feedback_form") or {}).get("kinds") or {}


def suggest_config(site, page_path):
    """What suggest.js needs to fill in the form for one page, or None without a full form."""
    form = site.config.get("feedback_form") or {}
    if not (form.get("url") and form.get("page_entry") and form.get("text_entry")):
        return None
    return {"form": form["url"], "page": site.absolute(page_path), "kinds": kinds(site),
            "entries": {k: form.get(f"{k}_entry") for k in ("page", "kind", "text", "source")}}


def size(path):
    n = path.stat().st_size
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{max(1, round(n / 1e3))} KB"


def dataset(site, count):
    """schema.org's description of the data, which search engines for datasets read."""
    base = site.config["base_url"]
    data = {
        "@context": "https://schema.org", "@type": "Dataset", "name": site.config["title"],
        "description": f"{count} events in the history of spaceflight, from 1865 to what's planned next: dates, "
                       "countries, people, spacecraft, what each set out to do, what went wrong, why it mattered, "
                       "human moments, quotes and sources.",
        "url": site.absolute("downloads/"), "license": "https://creativecommons.org/publicdomain/zero/1.0/",
        "isAccessibleForFree": True, "creator": {"@type": "Person", "name": site.config["author"]},
        "distribution": [
            {"@type": "DataDownload", "encodingFormat": fmt, "contentUrl": base + path}
            for fmt, path in (("text/csv", "data/events.csv"), ("application/json", "data/events.json"),
                              ("text/plain", "teachers/text/timeline-all.txt"))],
    }
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def wanted_people(site, views):
    """The pictures of people that the book's events still need, by era: the same list edit
    mode shows Kalin (find_pictures.py), without its notes on where he has already looked."""
    eras = []
    for ev, view in zip(site.events, views):
        if ev.get("tier") != 6:
            continue
        shots = [m["wanted"] for m in ev.get("media") or []
                 if find_pictures.is_shot(m) and m.get("subject") == "people"]
        if not shots:
            continue
        if not eras or eras[-1]["name"] != view["decade"]:
            eras.append({"name": view["decade"], "shots": []})
        eras[-1]["shots"] += [{"what": w, "title": view["title"], "id": ev["id"]} for w in shots]
    return eras


def book(site):
    """Copy the book's PDF and pictures to /book/, and return what the page says about it."""
    if BOOK.exists():
        shutil.copytree(BOOK, site.out / "book")
    return book_info()


def book_info():
    """The book's PDF, for Downloads and for /book/ (book_maker.py), or None if it hasn't been published."""
    pdf = BOOK / "history-of-spaceflight.pdf"
    if not pdf.exists():
        return None
    plan = load_yaml(ROOT / "data" / "book.yaml")
    return {"href": f"../book/{pdf.name}", "cover": "../book/cover.jpg", "size": f"{pdf.stat().st_size / 1e6:.0f} MB",
            "stories": sum(len(p["events"]) for p in plan["pages"]), "pages": plan["total"]}


def build(site, views):
    """Write /downloads/ and /contribute/. `views` are event views at depth 1. Returns their
    paths for the sitemap."""
    count = len(views)
    texts = [{**d, "href": "../teachers/" + d["href"], "size": size(site.out / "teachers" / d["href"])}
             for d in site.text_downloads]
    site.write("downloads", "downloads.html", **site.common(
        1, "downloads/", page_title="Downloads", count=count, texts=texts, book=book(site),
        csv_size=size(site.out / "data" / "events.csv"), json_size=size(site.out / "data" / "events.json"),
        dataset=dataset(site, count)))

    wanted = wanted_people(site, views)
    by_id = {v["id"]: v for v in views}
    # The event the steps invite people to try "Suggest an edit" on.
    sample = by_id.get("1957-10-04-sputnik-1") or views[0]
    site.write("contribute", "contribute.html", **site.common(
        1, "contribute/", page_title="Contribute", form_url=site.feedback_form_url(), wanted=wanted, sample=sample,
        wanted_total=sum(len(e["shots"]) for e in wanted)))
    return ["downloads/", "contribute/"]
