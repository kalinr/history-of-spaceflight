#!/usr/bin/env python3
"""
When each event page last changed, for "Cite this page" (Kalin, 2026-12-28).

A page has changed when its words, sources or pictures have: what a student would quote or point to.
A new neighbour, a restyled page or a rebuilt site doesn't count.

The dates live in outputs/page-dates.json, one line per event: its id, a fingerprint of those pieces
and the date. Each build compares the fingerprints with the last committed copy of that file. A page
with the same fingerprint keeps its date; a new or edited one gets the build's day. (The calendar
feeds do the same with their own files: Revisions in calendar_feed.py.) It's a built file, so GitHub's
build writes and commits it like the rest of outputs/; don't commit it by hand.

    python3 scripts/page_dates.py        # work every date out again from Git's history

That is how the file began, on 2026-12-28. It needs the full history (git fetch --unshallow) and a
minute or so. Use it if the file is ever lost: without it, every page would say it changed today.
"""

import hashlib
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FILE = "outputs/page-dates.json"
WORDS = ("title", "date", "date_note", "teaser", "summary", "goal", "cause", "meaning", "moments",
         "quotes", "craft", "people", "future")
PICTURE = ("ref", "caption", "credit", "license", "start", "end")


def fingerprint(ev):
    """Changes exactly when the page's words, sources or pictures do. (Adding a name to WORDS or
    PICTURE changes only the events that have it, because empty pieces are left out.)"""
    seen = {k: ev[k] for k in WORDS if ev.get(k)}
    seen["sources"] = [[s.get("title"), s.get("url")] for s in ev.get("sources") or []]
    seen["pictures"] = [{k: m[k] for k in PICTURE if m.get(k)} for m in ev.get("media") or []
                        if m.get("selected") and m.get("url")]
    return hashlib.sha256(json.dumps(seen, sort_keys=True, default=str, ensure_ascii=False).encode()).hexdigest()[:12]


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None


def load(events, today):
    """{event id: [fingerprint, "YYYY-MM-DD"]} for this build. The earlier copy comes from Git, not the
    folder, so building twice in a day, or into a scratch folder, gives the same dates."""
    before = json.loads(git("show", f"HEAD:{FILE}") or "{}")
    now = {}
    for ev in events:
        fp, last = fingerprint(ev), before.get(ev["id"])
        now[ev["id"]] = last if last and last[0] == fp else [fp, today.isoformat()]
    return now


def write(dates, folder):
    lines = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(dates.items()))
    (Path(folder) / Path(FILE).name).write_text("{\n" + lines + "\n}\n", encoding="utf-8")


# ---------------------------------------------------------------- from Git's history

def from_history(events):
    """Walk back through every commit that touched data/events until each event's fingerprint differs;
    it last changed in the commit after that one."""
    want = {ev["id"]: fingerprint(ev) for ev in events}
    found, files = {}, {}                           # files: a file's id in Git -> its events' fingerprints
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    since = {i: date.today().isoformat() for i in want}
    for line in git("log", "--format=%H %cs", "--", "data/events").split("\n"):
        if not line or len(found) == len(want):
            break
        commit, day = line.split()
        then = {}
        for row in git("ls-tree", commit, "data/events/").split("\n"):
            if not row.endswith(".yaml"):
                continue
            blob = row.split()[2]
            if blob not in files:
                try:
                    data = yaml.load(git("cat-file", "blob", blob), Loader=loader) or []
                    files[blob] = {ev["id"]: fingerprint(ev) for ev in data if isinstance(ev, dict) and ev.get("id")}
                except (yaml.YAMLError, AttributeError, TypeError):
                    files[blob] = {}                # an early shape of the data: counts as different
            then.update(files[blob])
        for i, fp in want.items():
            if i not in found:
                if then.get(i) == fp:
                    since[i] = day
                else:
                    found[i] = since[i]
    return {i: [fp, found.get(i, since[i])] for i, fp in want.items()}


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    from build_text import load_events
    from selection import included, load_outputs
    outputs = load_outputs()
    dates = from_history([ev for ev in load_events() if included(ev, "web", outputs)])
    write(dates, ROOT / "outputs")
    days = {}
    for _, d in dates.values():
        days[d] = days.get(d, 0) + 1
    print(f"{len(dates)} pages: " + ", ".join(f"{d} ({n})" for d, n in sorted(days.items())))
