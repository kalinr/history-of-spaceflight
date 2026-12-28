#!/usr/bin/env python3
"""
Build the web version: plain static HTML pages, one per event, plus the timeline,
the thread pages and a sitemap. No server code, no database, no WordPress: the
output folder can be uploaded anywhere (Kalin's site serves it at /spaceflight/).

    python3 scripts/fetch_media.py --with-images       # first: download any newly picked images
    python3 scripts/build_web.py --with-images         # public build    -> outputs/web/  (committed)
    python3 scripts/build_web.py --with-images --draft # private preview -> build/web-draft/  (gitignored)

The public build is committed, so Kalin can `git pull` and upload outputs/web/ to
www.kalinflash.com/spaceflight/ by FTP. Drafts never go in the repo: they can show
images whose license isn't cleared, and the repo is public.

Options:
    --with-images     only events with at least one picked image (the Phase 3 test run)
    --draft           also show `restricted` images (they need permission), with a banner,
                      noindex and a dashed outline on every uncleared image. Drafts are for
                      private previews only (PLAN, Phase 3).
    --explicit-index  links end in index.html instead of a folder ("1958-.../index.html"),
                      for previews that can't serve a folder's index page
    --out DIR         where to write (default outputs/web, or build/web-draft for drafts)

How it fits together:
- Events come from data/events/*.yaml through selection.py, like every other output.
- Site settings (address, title, noindex during the test run) are in web/site.yaml.
- Templates are in web/templates/ (Jinja2), CSS, script, fonts and flags in web/static/.
- Images come from media/web/ (made by fetch_media.py, gitignored). When an image isn't
  there (a fresh clone, say), the copy already committed in outputs/web/img/ is reused,
  so a rebuild doesn't have to download everything again. An image that's in neither
  place is linked from its original host instead, and listed in the report at the end.
- Every build rewrites the output folder from scratch, so an image that is deselected,
  or whose license changes to `unknown` or `restricted`, disappears from it.

Every link between pages is relative, so the folder works at any address. Only the
canonical URL, the social-preview tags and the sitemap use web/site.yaml's base_url.
"""

import argparse
import functools
import hashlib
import json
from datetime import date
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlencode, urlparse

from jinja2 import Environment, FileSystemLoader, select_autoescape

from build_text import (MONTHS, as_date, fmt_date, future_kind, future_label, future_status, headings,
                        load_events, load_yaml, ordered_quotes, shown_actors, sort_key, validate)
from fetch_media import (MANIFEST, WEB as MEDIA_WEB, WEB_SIZES, WEB_WIDTH, commons_thumb, has_picked_image,
                         is_file_url, item_name)
from media import video_embed  # noqa: E402
from selection import included, load_outputs
from videos import check_videos, film_view, load_videos, video_views
import teachers  # the teacher pages and downloads (Kalin, 2026-12-17)
import counters  # live counters on event pages and the home page (Kalin, 2026-12-18)
import right_now  # the "Right now" page: live counters and how far we've gone (Kalin, 2026-12-18)
import this_week  # "This week in spaceflight": the week's anniversaries, for teachers (Kalin, 2026-12-19)
import calendar_feed  # calendar feeds (.ics) and the build-your-own page (PLAN, Phase 8; Kalin, 2026-12-19)
import find_pictures  # the pictures still to find, for edit mode, and the page listing them (Kalin, 2026-12-21)
import book_maker  # the book page and "Make your own book" (Kalin, 2026-12-26)
import slideshow  # the full screen slideshow (Kalin, 2026-12-26)
import take_part  # the Downloads and Contribute pages, and "Suggest an edit" (Kalin, 2026-12-22)
import trivia  # the trivia page: questions to play, read and print (Kalin, 2026-12-27)
import card_game  # the card game: a deck of 100 events and four games' rules (Kalin, 2026-12-22)
import addresses  # "Page not found", and where old addresses go now (Kalin, 2026-12-28)
import page_dates  # when each event page last changed, for "Cite this page" (Kalin, 2026-12-28)
import search  # the search index, and the names to link on event pages (Kalin, 2026-12-28)
from edit_mode import fp, write_changes_js  # edit mode's fingerprints and change list (Kalin, 2026-12-18)

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
WEBSRC = ROOT / "web"
BUILD = ROOT / "build"
PUBLIC_OUT = ROOT / "outputs" / "web"     # committed; uploaded to the site as /spaceflight/

# Licenses that aren't cleared yet. Every image with one carries a visible tag.
# `restricted` (Getty, AFP, iStock ...) appears only in private drafts. `unknown`
# (source not traced yet) appears on the public pages too when web/site.yaml says
# show_unknown_licenses: true (Kalin, 2026-12-14), and in drafts either way.
NOT_CLEARED = {"unknown", "restricted"}


# ---------------------------------------------------------------- licenses

def license_label(lic):
    """Readable name and deed link for a license code from SCHEMA.md."""
    fixed = {
        "public-domain": ("Public domain", None),
        "CC0": ("CC0", "https://creativecommons.org/publicdomain/zero/1.0/"),
        "no-known-restrictions": ("No known copyright restrictions", "https://www.flickr.com/commons/usage/"),
        "KOGL-1": ("KOGL Type 1", "https://www.kogl.or.kr/info/licenseType1.do"),
        "GODL-India": ("GODL-India", "https://www.data.gov.in/Godl"),
        "GPL-2.0": ("GPL 2.0", "https://www.gnu.org/licenses/old-licenses/gpl-2.0.html"),
        "unknown": ("License unknown", None),
        "restricted": ("Needs permission", None),
    }
    if lic in fixed:
        return fixed[lic]
    m = re.match(r"^CC-(BY(?:-SA)?(?:-NC)?(?:-ND)?)-(\d\.\d)(-IGO)?$", lic or "")
    if not m:
        return (lic or "License not recorded", None)
    kind, version, igo = m.groups()
    url = f"https://creativecommons.org/licenses/{kind.lower()}/{version}/{'igo/' if igo else ''}"
    return (f"CC {kind} {version}{' IGO' if igo else ''}", url)


# ---------------------------------------------------------------- text helpers

def smart_quotes(text):
    """Straight quotes to curly ones, for display. The data keeps plain ASCII quotes.

    Good enough for this data: an opening quote follows a space, a bracket or the start;
    everything else closes. An apostrophe before a digit ('60s) is a closing one."""
    if not text:
        return text
    text = re.sub(r"(^|[\s(\[—–-])\"", "\\1\u201c", str(text))
    text = text.replace('"', "\u201d")
    text = re.sub(r"(^|[\s(\[—–-])'(?!\d)", "\\1\u2018", text)
    return text.replace("'", "\u2019")


def machine_date(ev, d):
    """The datetime attribute for an event's <time>: as precise as its date, and empty
    for undated future events (or a target given only as a quarter or decade)."""
    if d is None:
        return ""
    p = ev.get("date_precision", "day")
    return {"day": d.isoformat(), "month": f"{d:%Y-%m}", "year": str(d.year)}.get(p, "")


def section_anchor(label):
    """The id for a timeline section: '1960s' and 'Prologue' as they've always been; future
    sections get 'future-coming-up' and the like."""
    label = str(label)
    if label.isalnum():
        return label
    return "future-" + re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


# ---------------------------------------------------------------- the build

@functools.lru_cache(maxsize=None)
def version(name):
    """'?v=1a2b3c4d', from what's in the file, so a browser never runs a script or style it saved
    before an update with a page from after it (the slideshow went black that way, 2026-12-26).
    Not for the two files every page loads: each change to them would rewrite all 400 pages."""
    path = WEBSRC / "static" / name
    if path.suffix not in (".js", ".css") or name in ("style.css", "site.js") or not path.exists():
        return ""
    return "?v=" + hashlib.sha256(path.read_bytes()).hexdigest()[:8]


class Site:
    def __init__(self, args):
        self.args = args
        self.config = load_yaml(WEBSRC / "site.yaml")
        self.out = Path(args.out) if args.out else (BUILD / "web-draft" if args.draft else PUBLIC_OUT)
        # Web copies from an earlier public build: used when media/web/ doesn't have them.
        self.previous_img = PUBLIC_OUT / "img"
        self.draft = args.draft
        self.noindex = args.draft or bool(self.config.get("noindex"))
        self.manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
        self.report = {"local": 0, "linked": [], "left_out": 0, "tagged": 0, "pages": 0}
        self.copied_images = set()
        self.flags_used = set()

        self.actors = load_yaml(DATA / "actors.yaml")
        self.threads = load_yaml(DATA / "threads.yaml")
        outputs = load_outputs()
        events = load_events()
        self.all_events = events
        problems = validate(events, self.actors, self.threads, outputs)
        # YouTube videos for each page's Videos section (data/videos.yaml, Kalin 2026-12-17).
        self.videos = load_videos()
        problems += check_videos(self.videos, events)
        # The "Right now" page's data (data/right-now.yaml).
        problems += right_now.check(right_now.load(), {ev["id"] for ev in events})
        problems += this_week.check(this_week.load())
        problems += calendar_feed.check(calendar_feed.load(), outputs)
        # The card game's deck and rules (data/card-game/): every card needs a web page to link to.
        problems += card_game.check(card_game.load(), events, {ev["id"] for ev in events if included(ev, "web", outputs)})
        # The trivia questions (data/trivia/).
        problems += trivia.check(trivia.load(), events)
        # Search's extra words (web/search-words.yaml).
        problems += search.check(search.load(), {ev["id"] for ev in events}, self.actors)
        # The "For kids" set (data/kids.yaml).
        problems += teachers.check_kids({ev["id"] for ev in events})
        if problems:
            sys.exit("Data problems; run scripts/build_text.py --check:\n  " + "\n  ".join(problems[:20]))
        # Counters show their count as of the build day; site.js brings them up to the reader's today.
        self.today = date.today()

        web_events = [ev for ev in events if included(ev, "web", outputs)]
        self.web_total = len(web_events)
        chosen = [ev for ev in web_events if has_picked_image(ev)] if args.with_images else web_events
        self.events = sorted(chosen, key=sort_key)   # history, then the future (SCHEMA, "Future events")
        self.search = search.Search(search.load(), self.events, self.actors)
        # When each page last changed, for "Cite this page" (scripts/page_dates.py).
        self.page_dates = page_dates.load(web_events, self.today)

        self.env = Environment(loader=FileSystemLoader(WEBSRC / "templates"),
                               autoescape=select_autoescape(["html", "xml"]),
                               trim_blocks=True, lstrip_blocks=True)
        self.env.filters["sq"] = smart_quotes
        self.env.filters["anchor"] = section_anchor

    # ------------------------------------------------------------ links

    def link(self, depth, path=""):
        """Relative link from a page `depth` folders below the site root.
        path '' is the timeline; '1958-01-31-explorer-1/' an event; 'assets/x.css' a file.
        With depth None the link starts at the site's own folder ("/spaceflight/threads/"), for
        the "page not found" page, which is shown at whatever address was asked for."""
        prefix = urlparse(self.absolute()).path if depth is None else "../" * depth
        if (path == "" or path.endswith("/")) and self.args.explicit_index:
            path += "index.html"
        return (prefix + path) or "./"

    def absolute(self, path=""):
        return self.config["base_url"].rstrip("/") + "/" + path

    @staticmethod
    def fmt_day(d):
        return f"{d.day} {MONTHS[d.month - 1]} {d.year}"

    # ------------------------------------------------------------ media

    def media_view(self, ev, item, depth):
        """What a template needs to show one media item, or None if it's left out."""
        if item.get("type") == "document":
            # A page to read (a transcript, a mission journal): always a link, since linking
            # to a page needs no license (Kalin, 2026-12-16).
            host = urlparse(item["url"]).netloc.removeprefix("www.")
            return {"kind": "document", "href": item["url"], "host": host,
                    "caption": smart_quotes(item.get("caption") or host), "credit": item.get("credit") or "",
                    "hero": False, "ref": item.get("ref"), "fp": fp(item.get("caption"))}
        lic = item.get("license")
        cleared = lic not in NOT_CLEARED
        count = depth == 1          # event_view runs at three depths; count each item once
        if not self.shows(lic):
            self.report["left_out"] += count
            return None
        if not cleared:
            self.report["tagged"] += count
        label, deed = license_label(lic)
        view = {
            "kind": item.get("type", "image"),
            "subject": item.get("subject"),
            "caption": smart_quotes(item.get("caption") or ""),
            "credit": item.get("credit") or "",
            "license": label, "license_url": deed, "cleared": cleared,
            "source_page": item.get("source_page") or item.get("url"),
            "hero": bool(item.get("hero")),
            # Edit mode: which media item this is, and its caption's fingerprint.
            "ref": item.get("ref"), "fp": fp(item.get("caption")),
        }
        embed = video_embed(item) if view["kind"] == "video" else None
        if embed:
            # Videos play from their own host, not from a copy (Kalin, 2026-12-15).
            kind, src = embed
            w, h = item.get("width") or 4, item.get("height") or 3
            view.update(kind="embed" if kind == "iframe" else "video", src=src, poster=None,
                        ratio=f"{w} / {h}", width=item.get("width"), height=item.get("height"), local=False)
            if count:
                self.report["embedded"] = self.report.get("embedded", 0) + 1
            return view
        made = self.manifest.get(f"{ev['id']}|{item['ref']}") or self.from_previous(ev, item)
        img_dir = f"img/{ev['id']}/"
        if made and view["kind"] == "video":
            self.copy_media(ev["id"], [made["video"], made["poster"]])
            view.update(src=self.link(depth, img_dir + made["video"]),
                        poster=self.link(depth, img_dir + made["poster"]),
                        width=item.get("width"), height=item.get("height"), local=True)
            self.report["local"] += count
        elif made:
            sizes = made["sizes"]
            files = {s: f"{made['name']}-{s}.jpg" for s in sizes}
            self.copy_media(ev["id"], files.values())
            small = "800" if "800" in sizes else min(sizes)
            large = "1600" if "1600" in sizes else small
            view.update(
                src=self.link(depth, img_dir + files[small]),
                srcset=", ".join(f"{self.link(depth, img_dir + files[s])} {sizes[s][0]}w" for s in sorted(sizes, key=int)),
                full=self.link(depth, img_dir + files[large]),
                absolute=self.absolute(img_dir + files[large]),
                share={"url": self.absolute(img_dir + files[large]), "width": sizes[large][0], "height": sizes[large][1]},
                width=sizes[small][0], height=sizes[small][1], local=True)
            self.report["local"] += count
        elif view["kind"] == "image" and not is_file_url(item["url"]) and "gstatic.com/images" not in item["url"]:
            # The link is a page about the picture (a Library of Congress item, say), not
            # the file itself: nothing to show until the file's own URL is recorded.
            if count:
                self.report["linked"].append(f"{ev['id']}  {item['ref']}  (left out: a page, not an image file)")
            return None
        elif view["kind"] == "image":
            # Not fetched (a host the build machine couldn't reach, or Commons throttling
            # it): link the file on its own host. For Commons, a standard-size thumbnail
            # rather than a print-size original; browsers aren't throttled the way a
            # build script is.
            url, width, height = item["url"], item.get("width"), item.get("height")
            if commons_thumb(url, WEB_WIDTH) and (width or 0) > WEB_WIDTH:
                url = commons_thumb(url, WEB_WIDTH)
                if height:
                    height = round(height * WEB_WIDTH / width)
                width = WEB_WIDTH
            view.update(src=url, full=url, absolute=url, width=width, height=height, local=False,
                        share={"url": url, "width": width, "height": height})
            if count:
                self.report["linked"].append(f"{ev['id']}  {item['ref']}")
        else:
            # A web page (an Internet Archive details page), or a video that wasn't
            # fetched and converted: a link to watch it where it lives.
            href = item["url"] if not is_file_url(item["url"]) else view["source_page"]
            view.update(kind="link", href=href, host=urlparse(href).netloc.removeprefix("www."))
            if count and is_file_url(item["url"]):
                self.report["linked"].append(f"{ev['id']}  {item['ref']}  (video: linked to its page)")
        return view

    def shows(self, lic):
        """Whether this build includes an image with this license (see NOT_CLEARED)."""
        if lic == "restricted":
            return self.draft
        if lic == "unknown":
            return self.draft or bool(self.config.get("show_unknown_licenses"))
        return True

    def from_previous(self, ev, item):
        """A manifest-style entry for web copies left by an earlier public build, or None."""
        from PIL import Image
        name = item_name(item, ev)
        folder = self.previous_img / ev["id"]
        if item.get("type") == "video":
            video, poster = folder / f"{name}.mp4", folder / f"{name}-poster.jpg"
            return {"video": video.name, "poster": poster.name} if video.exists() and poster.exists() else None
        sizes = {}
        for size in WEB_SIZES:
            f = folder / f"{name}-{size}.jpg"
            if f.exists():
                with Image.open(f) as im:
                    sizes[str(size)] = list(im.size)
        return {"sizes": sizes, "name": name} if sizes else None

    def copy_media(self, ev_id, names):
        for name in names:
            src = MEDIA_WEB / ev_id / name
            if not src.exists():
                src = self.previous_img / ev_id / name
            dest = self.out / "img" / ev_id / name
            if src.exists() and dest not in self.copied_images:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
                self.copied_images.add(dest)

    def pick_hero(self, media):
        """The marked hero if it made the cut; else the first image, people first."""
        images = [m for m in media if m["kind"] == "image"]
        for m in images:
            if m["hero"]:
                return m
        people = [m for m in images if m["subject"] == "people" and m["cleared"]]
        return (people or [m for m in images if m["cleared"]] or images or [None])[0]

    # ------------------------------------------------------------ events

    def actor_views(self, ev, depth):
        views = []
        for a in shown_actors(ev):
            info = self.actors.get(a["country"], {})
            code = a["country"].lower()
            flag = None
            if info.get("flag", True) is not False:
                for candidate in (info.get("flag_file"), {"uk": "gb", "cs": "cz", "ussr": "su"}.get(code, code)):
                    if candidate and (WEBSRC / "static" / "flags" / f"{candidate}.svg").exists():
                        flag = self.link(depth, f"assets/flags/{candidate}.svg")
                        self.flags_used.add(f"{candidate}.svg")
                        break
            views.append({"name": info.get("name", a["country"]), "org": a.get("org"), "flag": flag})
        return views

    def quote_view(self, q, ev):
        if not q:
            return None
        return {"text": smart_quotes(q["text"]), "fp": fp(q["text"]), "speaker": q["speaker"],
                "context": smart_quotes(q.get("context") or ""), "source": q.get("source") or "",
                "url": q.get("url"), "note": smart_quotes(q.get("note") or "")}

    def event_view(self, ev, depth):
        media = [v for v in (self.media_view(ev, m, depth) for m in ev.get("media") or []
                             if m.get("selected") and m.get("url")) if v]
        hero = self.pick_hero(media)
        d = as_date(ev["date"]) if ev.get("date") is not None else None
        kind = future_kind(ev)
        return {
            "id": ev["id"], "url": self.link(depth, ev["id"] + "/"),
            "absolute": self.absolute(ev["id"] + "/"),
            "date": fmt_date(ev), "iso": machine_date(ev, d), "year": d.year if d else None,
            # Prologue events (before 1945, back to 1865) share one section instead of
            # spreading the timeline across empty decades. Future events are grouped by
            # kind ("Coming up", "Could happen", "Someday", "The far future").
            "decade": ("Prologue" if ev.get("prologue") else future_label(ev) if kind
                       else f"{d.year // 10 * 10}s"),
            # Future events (Kalin, 2026-12-20): their kind, label and "as of" line, and
            # their own headings for the story sections ("What they want", "What stands in the way").
            "future": {"kind": kind, "label": future_label(ev), "status": future_status(ev)} if kind else None,
            "headings": headings(ev),
            "date_note": ev.get("date_note"),
            "title": smart_quotes(ev["title"]),
            "teaser": smart_quotes(ev["teaser"]),
            "summary": [smart_quotes(p) for p in str(ev.get("summary") or "").split("\n\n") if p.strip()],
            # What they set out to do, and (losses and failures) what went wrong. Both optional.
            "goal": smart_quotes(ev["goal"]) if ev.get("goal") else None,
            "cause": smart_quotes(ev["cause"]) if ev.get("cause") else None,
            # What it meant: kept when the teaser is a hook rather than the event's significance.
            "meaning": smart_quotes(ev["meaning"]) if ev.get("meaning") else None,
            "moments": [smart_quotes(m) for m in ev.get("moments") or []],
            # Every quote is listed under "Voices", the featured one first. (There was a big
            # pull quote above "Moments" until 2026-12-17; Kalin had it folded into Voices.)
            "voices": [self.quote_view(q, ev) for q in ordered_quotes(ev)],
            "actors": self.actor_views(ev, depth),
            "craft": ev.get("craft"), "people": ev.get("people") or [],
            # The ones a search finds in other events too: linked in the sidebar (scripts/search.py).
            "people_linked": self.search.linked[ev["id"]],
            "threads": [{"id": t, "name": self.threads[t]["name"],
                         "url": self.link(depth, f"threads/{t}/")} for t in ev.get("threads") or []],
            "sources": ev["sources"], "verified": ev.get("verified"),
            # In a citation the title is in quotes, so its own quotes turn single (“‘We choose to go...’”).
            "cite_title": smart_quotes(ev["title"]).replace("“", "‘").replace("”", "’"),
            "changed": self.fmt_day(date.fromisoformat(self.page_dates[ev["id"]][1])),
            "hero": hero,
            "gallery": [m for m in media if m["kind"] == "image" and m is not hero],
            "docs": [m for m in media if m["kind"] == "document"],
            # YouTube videos, then the event's own films: the Videos section, under Pictures.
            "videos": self.video_list(ev, media),
            # A live count in the sidebar, e.g. time since anyone walked on the Moon (scripts/counters.py).
            "counter": counters.view(ev["counter"], self.today, self.fmt_day) if ev.get("counter") else None,
            "prologue": ev.get("prologue", False),
            # Edit mode (Kalin, 2026-12-18): every editable piece carries a fingerprint of its
            # text as the data holds it, so scripts/apply_edits.py can tell whether the page
            # an edit was made on is older than the data. See scripts/edit_mode.py.
            "tier": ev.get("tier"),
            "fp": {**{k: fp(ev.get(k)) for k in ("title", "teaser", "goal", "cause", "meaning", "summary", "craft")},
                   "people": fp(ev.get("people") or []), "date": fp(str(ev.get("date")))},
            "moments_fp": [fp(m) for m in ev.get("moments") or []],
            "sources_fp": [fp(s.get("url")) for s in ev["sources"]],
        }

    def video_list(self, ev, media):
        """The Videos section: YouTube's, then the films in the event's `media` (newsreels, NASA's
        and Commons' films), all in one shape (Kalin, 2026-12-23). `fp` is for edit mode."""
        views = video_views(self.videos.get(ev["id"]))
        for v in views:
            v["fp"] = fp(v["caption"])
        items = {m.get("ref"): m for m in ev.get("media") or []}
        return views + [film_view(items[m["ref"]], m) for m in media if m["kind"] in ("video", "embed", "link")]

    # ------------------------------------------------------------ pages

    def common(self, depth, page_path, **extra):
        base = {
            "site": self.config, "draft": self.draft, "noindex": self.noindex,
            "home": self.link(depth), "threads_url": self.link(depth, "threads/"),
            "teachers_url": self.link(depth, "teachers/"),
            "right_now_url": self.link(depth, "right-now/"),
            "this_week_url": self.link(depth, "this-week/"),
            "calendar_url": self.link(depth, "calendar/"),
            "card_game_url": self.link(depth, "card-game/"),
            "downloads_url": self.link(depth, "downloads/"),
            "book_url": self.link(depth, "book/"),
            "slideshow_url": self.link(depth, "slideshow/"),
            "trivia_url": self.link(depth, "trivia/"),
            "contribute_url": self.link(depth, "contribute/"),
            # appended to links to folder pages written by hand in templates (--explicit-index)
            "ix": "index.html" if self.args.explicit_index else "",
            "asset": lambda p: self.link(depth, "assets/" + p) + version(p),
            "canonical": self.absolute(page_path),
            "share": self.share_picture(extra.get("ev")),
            "page_here": page_path,          # edit mode names the page an edit was made on
        }
        label = ((extra.get("ev") or {}).get("title") or (extra.get("thread") or {}).get("name")
                 or extra.get("page_title") or ("Threads" if page_path == "threads/" else "the timeline"))
        base["report_url"] = self.report_url(page_path, label)
        base["has_form"] = bool(self.feedback_form_url())
        base["suggest"] = take_part.suggest_config(self, page_path) if extra.get("ev") else None
        base.update(extra)
        return base

    def share_picture(self, ev=None):
        """The picture chat apps and social sites show under a link to a page (og:image): an
        event's lead picture, or the site's own card (static/share.jpg, made by share_card.py;
        Kalin, 2026-12-27). The size saves them from measuring it. The card's address changes
        when the card does, because those sites keep old copies."""
        hero = (ev or {}).get("hero")
        if hero and hero.get("cleared") and hero.get("share"):
            return hero["share"]
        mark = hashlib.sha256((WEBSRC / "static" / "share.jpg").read_bytes()).hexdigest()[:8]
        return {"url": self.absolute(f"assets/share.jpg?v={mark}"), "width": 1200, "height": 630}

    def report_url(self, page_path, label):
        """Where "Send a note" goes: the feedback form with the page's address filled in, once
        site.yaml has the form (Kalin, 2026-12-22). Until then,
        a link that opens a new GitHub issue on the "Problem on a page" form
        (.github/ISSUE_TEMPLATE/page-problem.yml) with the page's address and title filled in,
        so a reader can report a mistake in two clicks (Kalin, 2026-12-17). The query keys are
        the form's field ids. None if site.yaml has no repo."""
        form = self.feedback_form_url(page=self.absolute(page_path))
        if form:
            return form
        repo = (self.config.get("repo") or "").rstrip("/")
        if not repo:
            return None
        return f"{repo}/issues/new?" + urlencode({"template": "page-problem.yml",
                                                  "title": f"Problem on: {label}",
                                                  "page": self.absolute(page_path)})

    def feedback_form_url(self, page=None, kind=None):
        """The Google Form (site.yaml, feedback_form) with its answers filled in, or None if
        there's no form yet. Shared by report_url, the teacher page (teachers.py) and the
        Contribute page (take_part.py)."""
        form = self.config.get("feedback_form") or {}
        if not form.get("url"):
            return None
        filled = {form.get("page_entry"): page, form.get("kind_entry"): kind}
        query = {k: v for k, v in filled.items() if k and v}
        return form["url"] + ("?" + urlencode({"usp": "pp_url", **query}) if query else "")

    def write(self, page_path, template, **context):
        dest = self.out / page_path / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(self.env.get_template(template).render(**context), encoding="utf-8")
        self.report["pages"] += 1

    def build(self):
        kept = None
        if self.out.exists():
            if self.out.resolve() == PUBLIC_OUT.resolve() and (self.out / "img").exists():
                # Set the last build's images aside: copy_media reuses them, and anything
                # no longer used is dropped when the folder is rebuilt.
                kept = BUILD / "previous-web-img"
                if kept.exists():
                    shutil.rmtree(kept)
                kept.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(self.out / "img"), kept)
                self.previous_img = kept
            shutil.rmtree(self.out)
        self.out.mkdir(parents=True)
        try:
            return self._build()
        finally:
            if kept and kept.exists():
                shutil.rmtree(kept)

    def _build(self):
        shutil.copytree(WEBSRC / "static", self.out / "assets")

        # Event pages, each with its neighbours in time, and in each thread it's part of.
        views1 = [self.event_view(ev, 1) for ev in self.events]
        members1 = {tid: [v for v in views1 if any(t["id"] == tid for t in v["threads"])] for tid in self.threads}
        for i, view in enumerate(views1):
            prev = views1[i - 1] if i > 0 else None
            nxt = views1[i + 1] if i + 1 < len(views1) else None
            self.write(view["id"], "event.html", **self.common(
                1, view["id"] + "/", ev=view, prev=prev, next=nxt, follow=self.follow(view, members1)))

        # The timeline (site root) and the per-year strip.
        views0 = [self.event_view(ev, 0) for ev in self.events]
        self.write("", "index.html", **self.common(
            0, "", events=views0, decades=self.decades(views0), strip=self.strip(views0),
            cover=self.cover(views0), subset=len(views0) < self.web_total,
            web_total=self.web_total))

        # Threads: an index and one page per thread that has events here.
        views2 = [self.event_view(ev, 2) for ev in self.events]
        thread_list = []
        for tid, info in self.threads.items():
            members = [v for v in views2 if any(t["id"] == tid for t in v["threads"])]
            if not members:
                continue
            thread_list.append({"id": tid, "name": info["name"], "description": info["description"],
                                "count": len(members), "picture": self.thread_picture(tid, views1),
                                "url": f"{tid}/index.html" if self.args.explicit_index else f"{tid}/"})
            self.write(f"threads/{tid}", "thread.html", **self.common(
                2, f"threads/{tid}/", thread={"id": tid, "name": info["name"], "description": info["description"]},
                events=members, decades=self.decades(members)))
        self.write("threads", "threads.html", **self.common(1, "threads/", threads=thread_list))
        # What the header's search looks through, loaded the first time someone searches (scripts/search.py).
        self.search.write(self.out / "assets", views0, [[t["id"], t["name"]] for t in thread_list])

        # For teachers: the teacher page, sample lessons, worksheets, cards and the downloads
        # (data/events.json and .csv, the timeline as text for AI apps). See scripts/teachers.py.
        teacher_pages = teachers.build(self, views0)
        # Right now: the live counters and how far we've gone (data/right-now.yaml).
        now_pages = right_now.build(self, views1)
        # This week in spaceflight: the week's anniversaries, worked out in the browser (data/this-week.yaml).
        week_pages = this_week.build(self, views1)
        # Calendar feeds: two subscribable .ics files and a build-your-own page (data/calendar.yaml).
        calendar_pages = calendar_feed.build(self, views1)
        # Downloads and Contribute (scripts/take_part.py). After the teacher pages, which write the files.
        part_pages = take_part.build(self, views1)
        # The book page and the book maker (data/book-maker.yaml).
        book_pages = book_maker.build(self, views1)
        # The slideshow, which plays the events the book page just wrote (scripts/slideshow.py).
        show_pages = slideshow.build(self)
        # Trivia: every marked question, to play, read or print (data/trivia/, scripts/trivia.py).
        trivia_pages = trivia.build(self)
        # The card game: the deck to print and four games' rules (data/card-game/, scripts/card_game.py).
        card_pages = card_game.build(self, views1, views2)

        self.write_sitemap(views0, thread_list,
                           list(teacher_pages) + now_pages + week_pages + calendar_pages + part_pages + book_pages + show_pages + trivia_pages + card_pages)
        # Pictures still to find, for edit mode, and the page that lists them all (not in the sitemap).
        self.report["to_find"] = find_pictures.build(self, views0)
        # Edit mode's "what changed" list: the data's changes since the edit round began
        # (data/edits/round.json), with the old text. Only loaded in edit mode.
        self.report["changes"] = write_changes_js(self.out / "assets", self.all_events, self.videos,
                                                  [ev["id"] for ev in self.events])
        # "Page not found", the redirects from old addresses and .htaccess (web/redirects.yaml). Last,
        # because it checks that every page an old address points to is there.
        addresses.build(self)
        # When each page last changed: next to the site's folder, since it's for the next build, not for readers.
        page_dates.write(self.page_dates, self.out.parent)
        for svg in (self.out / "assets" / "flags").glob("*.svg"):   # ship only the flags in use
            if svg.name not in self.flags_used:
                svg.unlink()
        return self.report

    # ------------------------------------------------------------ navigation data

    @staticmethod
    def follow(view, members):
        """An event's place in each of its threads, for a reader following one (Kalin, 2026-12-28):
        its number, how many there are, and the thread's events before and after it (None at the
        ends). `members` has each thread's events in order, the same order as the thread's page."""
        out = []
        for t in view["threads"]:
            line = members[t["id"]]
            i = next(n for n, v in enumerate(line) if v["id"] == view["id"])
            out.append({**t, "n": i + 1, "count": len(line), "prev": line[i - 1] if i else None,
                        "next": line[i + 1] if i + 1 < len(line) else None})
        return out

    def decades(self, views):
        """[(decade label, [event views])] in order."""
        out = []
        for v in views:
            if not out or out[-1][0] != v["decade"]:
                out.append((v["decade"], []))
            out[-1][1].append(v)
        return out

    def strip(self, views):
        """The timeline's chart and decade links in one (Kalin, 2026-12-22): a column per
        decade, with a bar per year over its name, as tall as the year's events. Quiet years
        keep an empty slot, so the strip shows the real shape of time. The prologue has bars
        only for the years it has events (from 1865 it would dwarf the rest), and Future has
        one per section (Coming up, Could happen...), on a scale of their own."""
        counts = {}
        for v in views:
            if not v["future"]:
                counts[v["year"]] = counts.get(v["year"], 0) + 1
        top, last = max(counts.values(), default=1), max(counts, default=0)

        def bar(label, anchor, n, of):
            return {"label": label, "anchor": anchor, "count": n, "pct": round(100 * n / of)}

        out, future = [], []
        for label, evs in self.decades(views):
            anchor = f"d{section_anchor(label)}"
            if evs[0]["future"]:
                future.append((label, anchor, len(evs)))
                continue
            kind = "prologue" if label == "Prologue" else "decade"
            start = evs[0]["year"] // 10 * 10
            years = (sorted({v["year"] for v in evs}) if kind == "prologue"
                     else range(start, min(start + 9, last) + 1))
            out.append({"kind": kind, "label": label, "key": label, "anchor": anchor,
                        "bars": [bar(y, f"y{y}", sum(v["year"] == y for v in evs), top) for y in years]})
        if future:
            most = max(n for *_, n in future)
            out.append({"kind": "future", "label": "Future", "key": "future", "anchor": future[0][1],
                        "bars": [bar(label, anchor, n, most) for label, anchor, n in future]})
        return out

    def thread_picture(self, tid, views):
        """The picture beside a thread on the Threads page: the main picture of the event named
        in site.yaml (thread_pictures), or else of the thread's first book event that has one."""
        members = [v for v in views if any(t["id"] == tid for t in v["threads"])
                   and v["hero"] and v["hero"]["cleared"] and v["hero"].get("local")]
        want = (self.config.get("thread_pictures") or {}).get(tid)
        members.sort(key=lambda v: (v["id"] != want, v["tier"] != 6))   # stable: stays in date order
        return members[0]["hero"] if members else None

    def cover(self, views):
        """The timeline's cover picture: the configured event's hero (Earthrise)."""
        want = self.config.get("cover_event")
        for v in views:
            if v["id"] == want and v["hero"] and v["hero"]["cleared"]:
                return {"image": v["hero"], "event": v}
        for v in views:
            if v["hero"] and v["hero"]["cleared"] and v["hero"].get("local"):
                return {"image": v["hero"], "event": v}
        return None

    def write_sitemap(self, views, thread_list, extra=()):
        urls = [self.absolute("")] + [v["absolute"] for v in views]
        urls += [self.absolute("threads/")] + [self.absolute(f"threads/{t['id']}/") for t in thread_list]
        urls += [self.absolute(p) for p in extra]
        # No <lastmod>: a date that changed on every build would make every build a diff.
        body = "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
        (self.out / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n",
            encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--with-images", action="store_true", help="only events with a picked image")
    parser.add_argument("--draft", action="store_true", help="private preview: show uncleared images, marked")
    parser.add_argument("--explicit-index", action="store_true", help="links end in index.html")
    parser.add_argument("--out", help="output folder")
    args = parser.parse_args()

    site = Site(args)
    report = site.build()
    size = sum(f.stat().st_size for f in site.out.rglob("*") if f.is_file())
    print(f"{report['pages']} pages, {len(site.events)} events ({'draft' if args.draft else 'public'}"
          f"{', noindex' if site.noindex else ''}) -> {site.out.resolve().relative_to(ROOT) if site.out.resolve().is_relative_to(ROOT) else site.out}  ({size / 1e6:.1f} MB)")
    print(f"  {report['local']} media files served from the site")
    if report.get("changes"):
        print(f"  {report['changes']} changes in the current edit round (edit mode shows them)")
    todo = report["to_find"]
    print(f"  {todo['shots']} shots still to find, {todo['people']} of people ({todo['book']} for the book); "
          f"{todo['no_people']} pages have no picture of people")
    if report["tagged"]:
        print(f"  {report['tagged']} images shown with a license tag (unknown{' or restricted' if args.draft else ''})")
    if report["left_out"]:
        print(f"  {report['left_out']} images left out until their license is cleared")
    if report["linked"]:
        print(f"  {len(report['linked'])} linked from their original host (not fetched; run fetch_media.py where it can reach them):")
        for line in report["linked"]:
            print(f"    {line}")


if __name__ == "__main__":
    sys.exit(main())
