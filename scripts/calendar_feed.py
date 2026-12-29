#!/usr/bin/env python3
"""
Calendar feeds (PLAN, Phase 8; Kalin, 2026-12-18, built 2026-12-19).

Writes into the web build:
- calendar/<file>.ics, one per feed in data/calendar.yaml: "highlights" (the book's events) and
  "everything" (the web's). People subscribe to a file's address once; calendar apps re-read it
  on their own schedule, so each upload of the site reaches every subscriber.
- calendar/index.html, the one place with the subscribe links (Apple's webcal://, Google's and
  Outlook's add-by-address pages, and the plain address to copy), and a "build your own" form:
  readers pick threads, countries or single events and their browser writes a one-time .ics
  (web/static/calendar.js), labeled as one that won't update.
- calendar/.htaccess, so Apache serves .ics as text/calendar (GoDaddy may not by default). It
  sits in calendar/ rather than the site root, so if the host ever refused it only this folder
  would be affected.

Each event is an all-day event on its date in its own year, repeating yearly with no end and
no "N years ago" in the title (Kalin: no upkeep). Title "1969: <title>", description the teaser
and the page's address. Only events with an exact day (date_precision day) are included.

Each event says when it last changed (DTSTAMP and LAST-MODIFIED), because a calendar app may
skip an event whose date isn't newer than its own copy's. A build compares each event with the
last committed .ics: the same words keep their old date, anything new or edited gets the
build's (see Revisions). So an .ics still only changes in Git when its events do. UIDs are
built from the feed and event id (and uid_host in calendar.yaml), so an edited event updates in people's calendars instead of
appearing twice. The builder's file
uses the event id alone, so importing a newer download over an older one updates rather than
doubles in apps that match by UID.

web/static/calendar.js writes the same format; keep escape(), fold(), summary() and
description() in step with it.

Run by build_web.py (calendar_feed.build). `python3 scripts/calendar_feed.py` checks the data
and prints what each feed would hold.
"""

import json
import re
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote, urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "calendar.yaml"

PRODID = "-//History of Spaceflight//Calendar feeds//EN"


def load():
    import yaml
    return yaml.safe_load(DATA_FILE.read_text())


def check(data, outputs=None):
    """Problems with data/calendar.yaml, as readable lines."""
    problems = [f"calendar.yaml: missing '{k}'" for k in ("title", "lead", "feeds", "builder", "note") if not data.get(k)]
    ids, files = set(), set()
    for i, feed in enumerate(data.get("feeds") or []):
        where = f"calendar.yaml: feeds[{i}]"
        for k in ("id", "name", "file", "follows", "heading", "blurb"):
            if not feed.get(k):
                problems.append(f"{where}: missing '{k}'")
        if outputs is not None and feed.get("follows") not in outputs:
            problems.append(f"{where}: follows {feed.get('follows')!r}, which isn't an output in data/outputs.yaml")
        if not str(feed.get("file", "")).endswith(".ics") or "/" in str(feed.get("file", "")):
            problems.append(f"{where}: file must be a plain name ending in .ics")
        if feed.get("id") in ids or feed.get("file") in files:
            problems.append(f"{where}: id and file must be unique")
        ids.add(feed.get("id"))
        files.add(feed.get("file"))
    b = data.get("builder") or {}
    for k in ("heading", "intro", "warning", "default_name", "how"):
        if not b.get(k):
            problems.append(f"calendar.yaml: builder: missing '{k}'")
    return problems


# ---------------------------------------------------------------- iCalendar text (RFC 5545)

def escape(text):
    """A TEXT value: backslash, semicolon, comma and newline escaped."""
    return (str(text).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace("\r\n", "\n").replace("\n", "\\n"))


def fold(line):
    """Fold a content line at 75 octets (continuations start with a space), never inside a
    UTF-8 character."""
    out, current, size = [], "", 0
    for ch in line:
        n = len(ch.encode("utf-8"))
        if size + n > (75 if not out else 74):
            out.append(current)
            current, size = "", 0
        current += ch
        size += n
    out.append(current)
    return "\r\n ".join(out)


def ics(lines):
    return "".join(fold(line) + "\r\n" for line in lines)


def calendar_lines(name, description, url, events, uid_prefix, host, revisions):
    """The whole VCALENDAR as unfolded lines. `events` are entries from items()."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{PRODID}", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
             f"X-WR-CALNAME:{escape(name)}", f"NAME:{escape(name)}"]
    if description:
        lines += [f"X-WR-CALDESC:{escape(description)}", f"DESCRIPTION:{escape(description)}"]
    if url:
        lines.append(f"URL:{url}")
    # Hints that a subscribed copy should be re-read daily (Apple and Outlook take note; Google
    # keeps its own schedule).
    lines += ["REFRESH-INTERVAL;VALUE=DURATION:P1D", "X-PUBLISHED-TTL:P1D"]
    for e in events:
        lines += event_lines(e, uid_prefix, host, revisions)
    lines.append("END:VCALENDAR")
    return lines


def summary(e):
    """An event's title in calendars: the year first, since there's no "N years ago"."""
    return f"{e['y']}: {e['t']}"


def description(e):
    """An event's notes in calendars: the teaser, then its page (Google ignores URL:)."""
    return f"{e['v']}\n\n{e['a']}"


def event_lines(e, uid_prefix, host, revisions):
    d = date(e["y"], e["m"], e["d"])
    end = d + timedelta(days=1)
    # A 29 February event repeats on the last day of February, so it shows in ordinary years too.
    rule = "FREQ=YEARLY;BYMONTH=2;BYMONTHDAY=-1" if (e["m"], e["d"]) == (2, 29) else "FREQ=YEARLY"
    lines = ["BEGIN:VEVENT",
             f"UID:{uid_prefix}{e['id']}@{host}",
             f"DTSTART;VALUE=DATE:{d:%Y%m%d}",
             f"DTEND;VALUE=DATE:{end:%Y%m%d}",
             f"RRULE:{rule}",
             f"SUMMARY:{escape(summary(e))}",
             f"DESCRIPTION:{escape(description(e))}",
             f"URL:{e['a']}",
             "TRANSP:TRANSPARENT",       # free time: an anniversary shouldn't block anyone's day
             "END:VEVENT"]
    stamp = revisions.stamp(lines)
    return lines[:2] + [f"DTSTAMP:{stamp}", f"LAST-MODIFIED:{stamp}"] + lines[2:]


# ---------------------------------------------------------------- when each event last changed

class Revisions:
    """The date each event in one feed last changed, worked out from the last committed copy of
    the file (Git, not the folder: build_web.py empties the folder first). An event with the
    same lines as last time keeps its date; a new or edited one gets `now`. Without Git or an
    earlier file, everything gets `now`, which is safe: calendars just take every event again."""

    def __init__(self, previous, now):
        self.now = now
        self.last = {}                              # UID line: (its other lines, its date)
        text = re.sub(r"\r?\n[ \t]", "", previous or "")
        for block in re.findall(r"BEGIN:VEVENT\r?\n(.*?)END:VEVENT", text, re.S):
            lines = block.splitlines()
            # Files from before 2026-12-22 have no LAST-MODIFIED, only one fixed DTSTAMP that
            # hid edits, so their events all count as changed once.
            when = next((x.split(":", 1)[1] for x in lines if x.startswith("LAST-MODIFIED:")), None)
            if when:
                self.last[lines[0]] = (self.words(lines), when)

    @staticmethod
    def words(lines):
        return [x for x in lines if not x.startswith(("DTSTAMP:", "LAST-MODIFIED:", "BEGIN:", "END:"))]

    def stamp(self, lines):
        before = self.last.get(next(x for x in lines if x.startswith("UID:")))
        return before[1] if before and before[0] == self.words(lines) else self.now


def committed(file):
    """The last committed copy of a feed, or None."""
    r = subprocess.run(["git", "show", f"HEAD:outputs/web/calendar/{file}"], cwd=ROOT, capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None


# ---------------------------------------------------------------- the events

def items(events, views, actors, threads, outputs):
    """One entry per web event with an exact day, in date order: what both the .ics files and
    the builder need. `views` are event views (any depth) keyed by id."""
    from selection import included
    out = []
    # Anniversaries only: future events (SCHEMA, "Future events") have none yet.
    for ev in sorted((e for e in events if not e.get("future")), key=lambda ev: (ev["date"], ev["id"])):
        v = views.get(ev["id"])
        if not v or (ev.get("date_precision") or "day") != "day":
            continue
        d = ev["date"]
        out.append({
            "id": ev["id"], "y": d.year, "m": d.month, "d": d.day,
            "t": v["title"], "v": v["teaser"], "a": v["absolute"],
            "h": [t for t in ev.get("threads") or [] if t in threads],
            "c": sorted({a["country"] for a in ev["actors"] if a["country"] in actors}),
            "o": [o for o in outputs if included(ev, o, outputs)],   # which outputs it's in
        })
    return out


def feed_url(site, feed):
    return site.absolute("calendar/" + feed["file"])


def subscribe_links(url, name):
    """Apple's webcal:// link, Google's and Outlook's add-by-address pages, the plain address.
    Google's page takes only the webcal:// form. Outlook's addfromweb page isn't documented by
    Microsoft but is what the common add-to-calendar widgets use; if it ever moved, the plain
    address beside it still works."""
    webcal = "webcal://" + url.split("://", 1)[1]
    enc = quote(webcal, safe="")
    outlook = f"/calendar/0/addfromweb?url={enc}&name={quote(name, safe='')}"
    return {"url": url, "webcal": webcal,
            "google": f"https://calendar.google.com/calendar/r?cid={enc}",
            "outlook": "https://outlook.live.com" + outlook,
            "outlook_work": "https://outlook.office.com" + outlook}


def build(site, views):
    """Write calendar/ (the .ics feeds, the page and .htaccess). `views` are event views at
    depth 1. Returns the page path for the sitemap."""
    from selection import load_outputs
    data = load()
    outputs = load_outputs()
    host = data.get("uid_host") or urlparse(site.config["base_url"]).netloc or "history-of-spaceflight"
    entries = items(site.events, {v["id"]: v for v in views}, site.actors, site.threads, outputs)
    folder = site.out / "calendar"
    folder.mkdir(parents=True, exist_ok=True)
    page_url = site.absolute("calendar/")

    now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    feeds = []
    for feed in data["feeds"]:
        chosen = [e for e in entries if feed["follows"] in e["o"]]
        lines = calendar_lines(feed["name"], " ".join(feed["blurb"].split()), page_url, chosen,
                               f"{feed['id']}-", host, Revisions(committed(feed["file"]), now))
        (folder / feed["file"]).write_bytes(ics(lines).encode("utf-8"))
        url = feed_url(site, feed)
        feeds.append({**feed, "count": len(chosen), "days": len({(e["m"], e["d"]) for e in chosen}),
                      "links": subscribe_links(url, feed["name"])})

    (folder / ".htaccess").write_text(
        "# Serve calendar files as calendars (scripts/calendar_feed.py). Safe to delete if the\n"
        "# host already does; if this folder ever shows a server error, delete this file.\n"
        "<IfModule mod_mime.c>\n  AddType \"text/calendar; charset=utf-8\" .ics\n</IfModule>\n")

    # The builder's data: the events, plus the threads and countries that have any.
    used_threads = {t for e in entries for t in e["h"]}
    used_countries = {}
    for e in entries:
        for c in e["c"]:
            used_countries[c] = used_countries.get(c, 0) + 1
    payload = {
        # The builder works out each event's page as base + id + "/" (URL:) and rel + id + "/"
        # + ix (its link on this page), so the addresses aren't repeated 300 times.
        "host": host, "prodid": PRODID, "page": page_url,
        "base": site.absolute(""), "rel": "../", "ix": "index.html" if site.args.explicit_index else "",
        "threads": [[t, info["name"]] for t, info in site.threads.items() if t in used_threads],
        "countries": [[c, site.actors[c].get("name", c)]
                      for c in sorted(used_countries, key=lambda c: (-used_countries[c], site.actors[c].get("name", c)))],
        "feeds": [{"id": f["id"], "follows": f["follows"], "heading": f["heading"]} for f in feeds],
        "events": [{k: e[k] for k in ("id", "y", "m", "d", "t", "v", "h", "c", "o")} for e in entries],
    }
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    site.write("calendar", "calendar.html", **site.common(
        1, "calendar/", page_title=data["title"], data=data, feeds=feeds, payload=text,
        count=len(entries), page_scripts=["calendar.js"]))
    return ["calendar/"]


if __name__ == "__main__":
    from build_text import load_events, load_yaml
    from selection import included, load_outputs
    data, outputs = load(), load_outputs()
    problems = check(data, outputs)
    if not problems:
        evs = load_events()
        for feed in data["feeds"]:
            chosen = [ev for ev in evs if included(ev, feed["follows"], outputs)
                      and (ev.get("date_precision") or "day") == "day" and not ev.get("future")]
            days = len({(ev["date"].month, ev["date"].day) for ev in chosen})
            print(f"{feed['file']}: {len(chosen)} events on {days} days of the year (follows {feed['follows']})")
    print("\n".join(problems) or "calendar.yaml: ok")
    sys.exit(1 if problems else 0)
