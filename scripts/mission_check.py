#!/usr/bin/env python3
"""The Coming up events, briefly, for the monthly mission check (docs/automation/mission-check.md).

    python3 scripts/mission_check.py                 # every event to check, soonest target first
    python3 scripts/mission_check.py --show ID ...   # one event's entry from future.yaml, without its pictures
    python3 scripts/mission_check.py --mark ID ...   # record that these were checked today (as_of)
    python3 scripts/mission_check.py --recent DATE   # what the timeline already has since DATE, cuts included

--mark changes only the `as_of` line, so the file's comments and layout stay as they are.
(Kalin, 2026-12-22)
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_text import DATA, as_date, fmt_date, future_kind, future_warnings, sort_key  # noqa: E402

FUTURE = DATA / "events" / "future.yaml"


def block_span(text, event_id):
    """Where one event's entry starts and ends in the file's text."""
    start = re.search(rf"^- id: {re.escape(event_id)}[ \t]*$", text, re.M)
    if not start:
        sys.exit(f"No event {event_id} in {FUTURE.name}")
    end = re.compile(r"^(?:- id: |# )", re.M).search(text, start.end())
    return start.start(), end.start() if end else len(text)


def mark(text, event_id, day):
    a, b = block_span(text, event_id)
    block, n = re.subn(r"^(    as_of: ).*$", rf"\g<1>{day}", text[a:b], count=1, flags=re.M)
    if not n:
        sys.exit(f"{event_id} has no as_of (only Coming up and Could happen events do)")
    return text[:a] + block + text[b:]


def recent(since):
    """Every event in the decade files since a day, cuts included, so nothing already decided is proposed again."""
    events = [e for path in sorted((DATA / "events").glob("*.yaml")) if path != FUTURE
              for e in yaml.safe_load(path.read_text(encoding="utf-8")) or []]
    events = sorted((e for e in events if as_date(e["date"]) >= since), key=sort_key)
    for ev in events:
        print(f"{ev['id']} (tier {ev.get('tier', 0)})\n  {ev['title']}")
        if not ev.get("tier"):
            print(f"  cut: {' '.join(str(ev.get('notes') or 'no reason given').split())[:200]}")
    print(f"\n{len(events)} events since {since}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--show", nargs="+", metavar="ID")
    ap.add_argument("--mark", nargs="+", metavar="ID")
    ap.add_argument("--recent", metavar="DATE", type=dt.date.fromisoformat)
    args = ap.parse_args()
    if args.recent:
        recent(args.recent)
        return
    text = FUTURE.read_text(encoding="utf-8")
    today = dt.date.today()

    if args.mark:
        for event_id in args.mark:
            text = mark(text, event_id, today)
        FUTURE.write_text(text, encoding="utf-8")
        print(f"Marked {len(args.mark)} as checked on {today}")
        return
    if args.show:
        for event_id in args.show:
            a, b = block_span(text, event_id)
            print(re.split(r"^  media:", text[a:b], flags=re.M)[0].rstrip(), "\n")
        return

    events = [e for e in yaml.safe_load(text)
              if future_kind(e) in ("planned", "possible") and e.get("tier", 0) > 0]
    for ev in sorted(events, key=sort_key):
        f = ev["future"]
        target = f.get("when") or fmt_date(ev)
        days = (today - as_date(f["as_of"])).days
        print(f"{ev['id']}\n  {ev['title']}\n  shown as: {target} | date: {ev.get('date')} "
              f"({ev.get('date_precision') or 'day'}) | checked {days} days ago")
    print(f"\n{len(events)} events")
    for warning in future_warnings(events, today):
        print("! " + warning)


if __name__ == "__main__":
    main()
