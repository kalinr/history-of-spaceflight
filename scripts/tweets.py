#!/usr/bin/env python3
"""
The tweet series (PLAN, Phase 7; Kalin, 2026-12-30): each event tweeted on its own date.

The words and picture choices are in data/tweets.yaml. This puts each tweet together
("Today in 1959, ...", credit, link), checks it, and works out when it goes out. Claude makes
the Typefully drafts from the JSON; this script never posts anything.

    python3 scripts/tweets.py               the written tweets, in posting order, and any problems
    python3 scripts/tweets.py --json        the same as JSON, for making the drafts
    python3 scripts/tweets.py --next 20     the next 20 events, and what each still needs
"""

import argparse
import datetime as dt
import json
import sys
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

from selection import included, load_outputs

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "outputs" / "web" / "img"
EASTERN = ZoneInfo("America/New_York")
LIMIT = 280
LINK_LENGTH = 23        # X counts every link as 23 characters, however long it is
STATUSES = ("draft", "approved")

# Eastern hours to post at, by how many tweets share the day (up to five do).
HOURS = {1: [12], 2: [12, 17], 3: [10, 14, 18], 4: [9, 12, 15, 18], 5: [8, 11, 14, 17, 20]}


def read(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_events():
    """Events in the tweet series that have an exact day behind them, by id."""
    outputs, events = load_outputs(), {}
    for path in sorted((ROOT / "data" / "events").glob("*.yaml")):
        for ev in read(path):
            if included(ev, "tweets", outputs) and not ev.get("future") \
                    and (ev.get("date_precision") or "day") == "day":
                ev["has_page"] = included(ev, "web", outputs)
                events[ev["id"]] = ev
    return events


def next_date(ev, today):
    """The event's next anniversary, today included (29 February waits for a leap year)."""
    _, month, day = map(int, str(ev["date"]).split("-"))
    for year in range(today.year, today.year + 9):
        try:
            date = dt.date(year, month, day)
        except ValueError:
            continue
        if date >= today:
            return date


def x_length(text):
    """Length the way X counts it: most letters and punctuation 1, emoji and the like 2."""
    def weight(ch):
        n = ord(ch)
        return 1 if n <= 4351 or 8192 <= n <= 8205 or 8208 <= n <= 8223 or 8242 <= n <= 8247 else 2
    return sum(map(weight, text))


def picture_file(event_id, name):
    """The biggest web copy of a picture, or None."""
    for size in ("1600", "800"):
        path = IMAGES / event_id / f"{name}-{size}.jpg"
        if path.exists():
            return path


def compose(ev, tweet, base_url):
    """(the whole tweet, its length on X)"""
    body = f"Today in {str(ev['date'])[:4]}, {tweet['text'].strip()}\n\n"
    if tweet.get("credit"):
        body += tweet["credit"].strip() + "\n"
    return body + f"{base_url}{ev['id']}/", x_length(body) + LINK_LENGTH


def build(today):
    """(the tweets in posting order, problems)"""
    base_url = read(ROOT / "web" / "site.yaml")["base_url"]
    events, tweets = load_events(), read(ROOT / "data" / "tweets.yaml") or {}
    problems, by_day = [], defaultdict(list)
    for event_id, tweet in tweets.items():
        ev = events.get(event_id)
        if not ev:
            problems.append(f"{event_id}: not an event with an exact date in the tweet series")
            continue
        missing = [k for k in ("text", "picture", "alt") if not tweet.get(k)]
        if missing:
            problems.append(f"{event_id}: missing {', '.join(missing)}")
            continue
        if not ev["has_page"]:
            problems.append(f"{event_id}: has no web page to link to")
        if tweet.get("status") not in STATUSES:
            problems.append(f"{event_id}: status must be {' or '.join(STATUSES)}")
        picture = picture_file(event_id, tweet["picture"])
        if not picture:
            problems.append(f"{event_id}: no picture named {tweet['picture']} in outputs/web/img/{event_id}/")
        text, length = compose(ev, tweet, base_url)
        if length > LIMIT:
            problems.append(f"{event_id}: {length} characters, {length - LIMIT} too many")
        by_day[next_date(ev, today)].append({
            "id": event_id, "event_date": str(ev["date"]), "text": text, "length": length,
            "picture": str(picture.relative_to(ROOT)) if picture else None, "alt": tweet["alt"],
            "status": tweet.get("status"), "typefully": tweet.get("typefully")})
    out = []
    for day in sorted(by_day):
        group = sorted(by_day[day], key=lambda t: t["event_date"])
        for hour, tweet in zip(HOURS[len(group)], group):
            tweet["post_at"] = dt.datetime.combine(day, dt.time(hour), EASTERN).isoformat()
            out.append(tweet)
    return out, problems


def show_next(count, today):
    tweets = read(ROOT / "data" / "tweets.yaml") or {}
    dated = sorted(((next_date(ev, today), str(ev["date"]), ev) for ev in load_events().values()),
                   key=lambda row: row[:2])
    for day, _, ev in dated[:count]:
        has_picture = any(m.get("selected") and m.get("type") == "image" for m in ev.get("media") or [])
        needs = [what for what, ok in (("a tweet", ev["id"] in tweets), ("a page", ev["has_page"]),
                                       ("a picture", has_picture)) if not ok]
        print(f"{day:%a %d %b %Y}  {ev['id']}: {'needs ' + ', '.join(needs) if needs else 'written'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--next", type=int, metavar="N")
    args = parser.parse_args()
    today = dt.datetime.now(EASTERN).date()
    if args.next:
        show_next(args.next, today)
        return 0
    tweets, problems = build(today)
    if args.json:
        print(json.dumps(tweets, ensure_ascii=False, indent=2))
    else:
        for t in tweets:
            print(f"--- {t['post_at'][:16]} · {t['length']}/{LIMIT} · {t['status']} · {t['picture']}\n{t['text']}\n")
    for problem in problems:
        print("PROBLEM", problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
