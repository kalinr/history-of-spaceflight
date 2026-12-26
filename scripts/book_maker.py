#!/usr/bin/env python3
"""
The book page and "Make your own book" (Kalin, 2026-12-26), run by build_web.py.

    book/                  the book: read it, or make your own (the print version comes later)
    book/make/             pick events, or paste an AI's recipe, and save the book as a PDF
    book/make/events.json  what the layout needs: each event's words, up to eight pictures with
                           their sizes and credits, and the code that opens its page

The pages are laid out in the reader's browser by web/static/book-layout.js, so nothing has to
be installed; web/static/book-maker.js is the form, the recipe box and the prompt. book/make.py
makes the same PDF from a recipe on a computer with this repo. Words: data/book-maker.yaml.
How it all works: docs/make-your-own-book.md.
"""

import json
import re
import shutil
from pathlib import Path

import qrcode

from build_text import is_future, load_yaml
from media import is_free
from selection import included, load_outputs
from teachers import event_sets, flat, grouped

ROOT = Path(__file__).resolve().parent.parent
MAX_PICTURES = 8
BOOK = ROOT / "web" / "book"      # the book's PDF, made by book/screen.py --publish, with its cover and the sample pages


def code(url):
    """A QR code as [modules per side, rows as hex], small enough to send for every event."""
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_L)
    q.add_data(url)
    m = q.get_matrix()
    n = len(m)
    bits = "".join("1" if v else "0" for row in m for v in row)
    return [n, f"{int(bits, 2):0{-(-n * n // 4)}x}"]


def picture(view, item):
    """One picture for the layout, or None if it can't go in a book anyone may print."""
    lic = str(item.get("license") or "")
    # Cropping and combining count as changes, so nothing marked "no derivatives".
    if view["kind"] != "image" or not view["cleared"] or not view.get("local") or "-ND" in lic:
        return None
    root = lambda src: re.sub(r"^(\.\./)+", "", src)  # noqa: E731
    widths = [int(w) for w in re.findall(r" (\d+)w", view.get("srcset") or "")]
    return {"s": root(view["src"]), "f": root(view["full"]), "w": view["width"], "h": view["height"],
            "fw": max(widths, default=view["width"]), "c": view["caption"], "by": view["credit"], "l": view["license"],
            **({"u": view["license_url"]} if view["license_url"] else {}),
            **({"p": 1} if view["subject"] == "people" else {}), **({} if is_free(lic) else {"nc": 1})}


def record(site, ev, view, outputs, weight):
    items = {m.get("ref"): m for m in ev.get("media") or []}
    pictures = [p for v in [view["hero"], *view["gallery"]] if v for p in [picture(v, items[v["ref"]])] if p]
    names = list(dict.fromkeys(a["name"] for a in view["actors"]))
    who = ", ".join(names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")
    # The year is set large, with the day under it: "24 December".
    year = str(view["year"]) if view["year"] else view["future"]["label"] if view["future"] else ""
    day = re.sub(rf",?\s*\b{re.escape(year)}\b", "", view["date"]).strip() if view["year"] else ""
    notes = ev.get("content_notes") or []
    out = {
        "id": ev["id"], "y": year, "d": day, "who": who, "title": view["title"], "teaser": view["teaser"],
        "goal": view["goal"], "cause": view["cause"], "meaning": view["meaning"], "heads": view["headings"],
        "moments": view["moments"], "quotes": [{"t": q["text"], "s": q["speaker"], "c": q["context"]} for q in view["voices"]],
        "threads": ev.get("threads") or [], "wt": weight, "hard": bool(notes),
        # The lost crews get quiet gray pages, as in the printed book.
        "loss": "the-fallen" in (ev.get("threads") or []) and "deaths" in notes,
        "future": is_future(ev), "qr": code(site.absolute(ev["id"] + "/")), "pics": pictures[:MAX_PICTURES],
    }
    return {k: v for k, v in out.items() if v not in (None, "", [], False)}


def weights():
    """How much room each event has in the printed book, which stands in for how big a story it is."""
    size = {"spread": 4, "page": 3, "shared": 2}
    plan = load_yaml(ROOT / "data" / "book.yaml")
    return {i: size.get(p["size"], 2) for p in plan["pages"] for i in p["events"]}


def the_book(site):
    """Copy the book's PDF and pictures to /book/, and return what the page says about it, or None without a PDF."""
    if BOOK.exists():
        shutil.copytree(BOOK, site.out / "book")
    pdf = BOOK / "history-of-spaceflight.pdf"
    if not pdf.exists():
        return None
    plan = load_yaml(ROOT / "data" / "book.yaml")
    return {"href": pdf.name, "cover": "cover.jpg", "size": f"{pdf.stat().st_size / 1e6:.0f} MB",
            "stories": sum(len(p["events"]) for p in plan["pages"]), "pages": plan["total"]}


def build(site, views):
    """Write both pages. `views` are event views."""
    book = the_book(site)
    words = load_yaml(ROOT / "data" / "book-maker.yaml")
    outputs, weight = load_outputs(), weights()
    sets = event_sets(site, site.events, outputs)
    ids = {s["id"]: s for s in sets}
    missing = [s["set"] for s in [words["default"], *words["starts"]] if s["set"] not in ids]
    if missing:
        raise SystemExit(f"data/book-maker.yaml: no such set: {', '.join(missing)}")

    folder = site.out / "book" / "make"
    folder.mkdir(parents=True, exist_ok=True)
    events = [record(site, ev, v, outputs, weight.get(ev["id"], 1)) for ev, v in zip(site.events, views)]
    picker = [{"id": s["id"], "name": s["name"], "group": s["group"], "ids": s["ids"]} for s in sets if s["id"] != "all"]
    picker.append({"id": "all", "name": "Everything", "group": "Other", "ids": ids["all"]["ids"]})
    (folder / "events.json").write_text(json.dumps(
        {"events": events, "sets": picker}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    prompt = {k: ([flat(s) for s in v] if isinstance(v, list) else v if k == "recipe" else flat(v))
              for k, v in words["prompt"].items()}
    config = {"site": site.config["base_url"], "repo": site.config["repo"], "make_url": site.absolute("book/make/"),
              "default": words["default"], "covers": words["covers"], "starts": {s["set"]: s["title"] for s in words["starts"]}, "prompt": prompt}
    groups = grouped([{**s, "count": len(s["ids"])} for s in picker])
    repo_prompt = flat(words["code_prompt"]).replace("{repo}", site.config["repo"])
    starts = [{**s, "url": f"make/{site.common(1, '')['ix']}?set={s['set']}&count={s['count']}"} for s in words["starts"]]
    site.write("book", "book.html", **site.common(1, "book/", page_title="The book", book=book, starts=starts))
    site.write("book/make", "book_make.html", **site.common(
        2, "book/make/", page_title="Make your own book", config=config, set_groups=groups, default=words["default"],
        code_prompt=repo_prompt, book_home=site.link(2, "book/"),
        page_scripts=["teachers.js", "book-layout.js", "book-maker.js"]))
    return ["book/", "book/make/"]
