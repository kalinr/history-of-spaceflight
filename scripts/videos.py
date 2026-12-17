#!/usr/bin/env python3
"""
YouTube videos for the "Watch" row on event pages (Kalin, 2026-12-17).

The videos live in data/videos.yaml, keyed by event id, rather than in each event's
`media` list. They're links to someone else's video, not media we keep or license, so
they need none of the media fields (size, license, credit beyond the channel). Keeping
them in their own file also means a chat picking videos never touches the same lines
as a chat picking images.

    python3 scripts/videos.py          # check data/videos.yaml and list what's there

A video entry (see docs/SCHEMA.md, "Videos to watch"):

    1967-01-27-apollo-1-fire:
      - url: https://youtu.be/55Jas5HrzcQ?t=343   # any YouTube link; a ?t= start is read from it
        title: "Apollo Program: Tragedy and Triumph (All Parts)"   # the video's own title
        channel: Epic History
        caption: Four minutes on the test that went wrong, and why the crew couldn't get out.
        end: "9:31"          # optional: stop here (start comes from the link, or `start:`)
        duration: "54:08"    # optional: the whole video's length
        published: 2021-07-20
        kind: explainer      # explainer (default) | footage | interview
        picked_by: claude    # optional, like starter images
        note: Start and end are the video's own chapter marks.   # for Kalin, not shown
        selected: false      # optional: keep a candidate without showing it

Times can be "5:43", "1:02:03", "343" or "5m43s". Quote them: unquoted, YAML reads
5:43 as the number 343 (base 60), which also works, but reads oddly.

Used by build_web.py (the pages) and build_text.py (checks the file with the rest of
the data).
"""

import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import yaml

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "data" / "videos.yaml"

YT_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
YT_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com",
            "youtu.be", "www.youtube-nocookie.com", "youtube-nocookie.com"}
KINDS = {"explainer", "footage", "interview"}
MAX_SHOWN = 3      # at most three per event: three fill the row (Kalin, 2026-12-17)
KEYS = {"url", "title", "channel", "caption", "start", "end", "duration", "published",
        "kind", "picked_by", "note", "selected"}


def load_videos():
    """{event id: [video entries]} from data/videos.yaml ({} if there's no file yet)."""
    if not VIDEOS.exists():
        return {}
    return yaml.safe_load(VIDEOS.read_text(encoding="utf-8")) or {}


# ---------------------------------------------------------------- links and times

def seconds(value):
    """A time as whole seconds: 343, "343", "5:43", "1:02:03", "343s", "5m43s", "1h2m3s".
    None for nothing; raises ValueError for anything else."""
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        raise ValueError(f"not a time: {value!r}")
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip()
    if re.fullmatch(r"\d+", text):
        return int(text)
    if re.fullmatch(r"\d+(:[0-5]\d){1,2}", text):
        total = 0
        for part in text.split(":"):
            total = total * 60 + int(part)
        return total
    m = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", text)
    if m and any(m.groups()):
        h, mi, s = (int(g or 0) for g in m.groups())
        return h * 3600 + mi * 60 + s
    raise ValueError(f"not a time: {value!r}")


def clock(total):
    """343 -> "5:43", 3723 -> "1:02:03"."""
    h, rest = divmod(int(total), 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def span(total):
    """A length in words for a card: 228 -> "4 min", 40 -> "40 sec", 6456 -> "1 hr 48 min"."""
    total = int(total)
    if total < 60:
        return f"{total} sec"
    minutes = round(total / 60)
    if minutes < 60:
        return f"{minutes} min"
    h, m = divmod(minutes, 60)
    return f"{h} hr {m} min" if m else f"{h} hr"


def parse_youtube(url):
    """(video id, start in seconds or None) from any YouTube link: watch?v=, youtu.be/,
    shorts/, live/, embed/, with or without t= / start=. Raises ValueError otherwise."""
    u = urlparse(str(url).strip())
    host = (u.hostname or "").lower()
    if host not in YT_HOSTS:
        raise ValueError(f"not a YouTube link: {url!r}")
    q = parse_qs(u.query)
    if host == "youtu.be":
        vid = u.path.strip("/").split("/")[0]
    elif u.path == "/watch":
        vid = (q.get("v") or [""])[0]
    else:
        m = re.match(r"^/(?:shorts|live|embed|v)/([^/?#]+)", u.path)
        vid = m.group(1) if m else ""
    if not YT_ID.match(vid):
        raise ValueError(f"can't find a video id in {url!r}")
    start = (q.get("t") or q.get("start") or [None])[0]
    if start is None and "t=" in u.fragment:          # old style: ...#t=1m20s
        start = parse_qs(u.fragment).get("t", [None])[0]
    return vid, seconds(start)


# ---------------------------------------------------------------- checks

def check_videos(videos, event_ids):
    """Problems in data/videos.yaml, as strings (empty when it's fine)."""
    problems = []
    if not isinstance(videos, dict):
        return ["data/videos.yaml: must map event ids to lists of videos"]
    for eid, items in videos.items():
        where = f"videos.yaml {eid}"
        if eid not in event_ids:
            problems.append(f"{where}: no event has this id")
        if not isinstance(items, list):
            problems.append(f"{where}: must be a list of videos")
            continue
        shown = sum(1 for v in items if isinstance(v, dict) and v.get("selected", True) is not False)
        if shown > MAX_SHOWN:
            problems.append(f"{where}: {shown} videos selected; at most {MAX_SHOWN} per event "
                            f"(mark the rest selected: false)")
        seen = set()
        for i, v in enumerate(items, 1):
            w = f"{where} #{i}"
            if not isinstance(v, dict):
                problems.append(f"{w}: must be a mapping")
                continue
            extra = set(v) - KEYS
            if extra:
                problems.append(f"{w}: unknown keys {sorted(extra)}")
            for key in ("url", "title", "channel"):
                if not str(v.get(key) or "").strip():
                    problems.append(f"{w}: missing '{key}'")
            try:
                vid, link_start = parse_youtube(v.get("url") or "")
            except ValueError as e:
                problems.append(f"{w}: {e}")
                continue
            try:
                start = seconds(v.get("start"))
                start = link_start if start is None else start
                end, length = seconds(v.get("end")), seconds(v.get("duration"))
            except ValueError as e:
                problems.append(f"{w}: {e}")
                continue
            if start is not None and end is not None and end <= start:
                problems.append(f"{w}: end ({clock(end)}) must come after start ({clock(start)})")
            if length is not None and max(start or 0, end or 0) > length:
                problems.append(f"{w}: start or end is past the video's duration ({clock(length)})")
            if v.get("kind", "explainer") not in KINDS:
                problems.append(f"{w}: kind must be one of {', '.join(sorted(KINDS))}")
            if v.get("published") is not None and not isinstance(v["published"], date):
                problems.append(f"{w}: published must be a date (YYYY-MM-DD)")
            if v.get("selected", True) not in (True, False):
                problems.append(f"{w}: selected must be true or false")
            key = (vid, start, end)
            if key in seen:
                problems.append(f"{w}: the same video and start time appear twice")
            seen.add(key)
    return problems


# ---------------------------------------------------------------- for the web pages

def video_views(items):
    """What an event page's Watch row needs, for the selected videos in order."""
    views = []
    for v in items or []:
        if v.get("selected", True) is False:
            continue
        vid, link_start = parse_youtube(v["url"])
        start = seconds(v.get("start"))
        start = link_start if start is None else start
        start = start or None                                # 0 means from the beginning
        end, length = seconds(v.get("end")), seconds(v.get("duration"))
        watch = f"https://www.youtube.com/watch?v={vid}" + (f"&t={start}s" if start else "")
        if start or end:
            badge = f"from {clock(start or 0)}"
            seg = (end or length) and span((end or length) - (start or 0))
            what = f"{seg} clip" if seg else None
        else:
            badge = clock(length) if length else None
            what = None
        published = v.get("published")
        kind = v.get("kind", "explainer")
        meta = [str(v["channel"]).strip()]
        if isinstance(published, date):
            meta.append(str(published.year))
        if kind != "explainer":
            meta.append(kind)
        if what:
            meta.append(what)
        views.append({
            "id": vid, "title": str(v["title"]).strip(), "channel": str(v["channel"]).strip(),
            "caption": str(v.get("caption") or "").strip() or None,
            "start": start, "end": end, "watch": watch, "badge": badge, "meta": " · ".join(meta),
            # hqdefault exists for every video. It's 4:3 with black bars on a 16:9 video;
            # the card crops it to 16:9 (object-fit: cover), which cuts exactly the bars.
            "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
        })
    return views


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_text import load_events
    events = load_events()
    videos = load_videos()
    problems = check_videos(videos, {ev["id"] for ev in events})
    if problems:
        print("Problems in data/videos.yaml:", *problems, sep="\n  ")
        return 1
    shown = sum(len(video_views(items)) for items in videos.values())
    held = sum(len(items) for items in videos.values()) - shown
    print(f"OK: {shown} videos on {sum(1 for items in videos.values() if video_views(items))} events"
          + (f" ({held} more not selected)" if held else ""))
    for eid, items in videos.items():
        for v in video_views(items):
            extra = f"  from {clock(v['start'])}" if v["start"] else ""
            extra += f" to {clock(v['end'])}" if v["end"] else ""
            print(f"  {eid}  {v['id']}  {v['channel']}{extra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
