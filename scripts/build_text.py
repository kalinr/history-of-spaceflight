#!/usr/bin/env python3
"""
Build the text version of the timeline from the YAML data.

    python3 scripts/build_text.py                 # review drafts: outputs/timeline.md and outputs/timeline-no-prologue.md
    python3 scripts/build_text.py --check         # validate the data only, write nothing
    python3 scripts/build_text.py --emoji         # also add flag emoji (renders on Mac/phones, not Windows)
    python3 scripts/build_text.py --output book   # the list exactly as one output will use it: outputs/timeline-book.md

The review drafts hold every event that appears in at least one output, each labeled
with its tier. Tier 0 events are soft-deleted: they stay in the data but don't appear.
`--output` applies that output's min_tier from data/outputs.yaml plus any per-event
exceptions (see scripts/selection.py).

Data lives in data/events/*.yaml (one file per decade, plus prologue.yaml), with
lookup tables in data/actors.yaml and data/threads.yaml. See docs/SCHEMA.md.

The script also validates the data and exits non-zero on problems (unknown actor
codes, unknown threads, duplicate ids, missing required fields), so it doubles as
a lint step before committing.
"""

import argparse
import datetime as dt
import sys
from collections import Counter
from pathlib import Path

import counters  # live counters on event pages (scripts/counters.py)

import yaml

from media import validate_media
from selection import TIERS, included, load_outputs, tier_label, validate_event, validate_outputs
from videos import check_videos, load_videos

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"

REQUIRED = ["id", "date", "title", "actors", "tier", "teaser", "sources", "verified"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
DATE_PRECISIONS = ("day", "month", "quarter", "year", "decade")

# Future events (Kalin, 2026-12-20; SCHEMA, "Future events"). The timeline runs on past a
# "today" line: first what's in the works (dated by its target), then what could happen,
# then Someday ideas and the far future (undated, in `future.order`). Each kind has its own
# label and its own headings for the goal, cause and meaning sections.
PAST_HEADINGS = {"goal": "What they wanted", "cause": "What went wrong", "meaning": "Why it mattered"}
FUTURE_KINDS = {
    "planned":  {"label": "Coming up", "goal": "What they want",
                 "cause": "What stands in the way", "meaning": "Why it would matter"},
    "possible": {"label": "Could happen", "goal": "How we're trying to stop it",
                 "cause": "What could set it off", "meaning": "If it happens"},
    "someday":  {"label": "Someday", "goal": "The dream",
                 "cause": "What stands in the way", "meaning": "Why it would matter"},
    "far":      {"label": "The far future", "goal": "The dream",
                 "cause": "What stands in the way", "meaning": "Why it would matter"},
}
FUTURE_KEYS = {"kind", "as_of", "when", "order", "since"}
TODAY_LINE = "Today. Everything after this hasn't happened yet."
STALE_DAYS = 183            # a Planned event's "as of" older than this gets a warning


# ---------------------------------------------------------------- loading

def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or []


def load_events():
    """Load every event file. prologue.yaml first, then decades in name order."""
    files = sorted((DATA / "events").glob("*.yaml"), key=lambda p: (p.stem != "prologue", p.stem))
    events = []
    for path in files:
        for ev in load_yaml(path):
            ev["_file"] = path.name
            events.append(ev)
    return events


def load_content_notes():
    """{id: {label, description}} from data/content-notes.yaml (SCHEMA, "Content notes")."""
    path = DATA / "content-notes.yaml"
    return load_yaml(path) if path.exists() else {}


def as_date(value):
    """YAML gives us datetime.date for unquoted ISO dates; accept strings too."""
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


# ---------------------------------------------------------------- future events

def future_kind(ev):
    """'planned', 'possible', 'someday' or 'far' for a future event; None for history."""
    return (ev.get("future") or {}).get("kind") if isinstance(ev.get("future"), dict) else None


def is_future(ev):
    return future_kind(ev) is not None


def headings(ev):
    """The section headings for this event's goal, cause and meaning."""
    kind = future_kind(ev)
    return {k: FUTURE_KINDS[kind][k] for k in PAST_HEADINGS} if kind in FUTURE_KINDS else dict(PAST_HEADINGS)


def future_label(ev):
    """'Coming up', 'Could happen', 'Someday', 'The far future', or None."""
    kind = future_kind(ev)
    return FUTURE_KINDS[kind]["label"] if kind in FUTURE_KINDS else None


def shown_actors(ev):
    """The countries and organizations an output shows. None for Someday ideas: they belong to
    no one country (Kalin, 2026-12-27). The data keeps them in `actors`."""
    return [] if future_kind(ev) == "someday" else ev["actors"]


def sort_key(ev):
    """Timeline order: everything with a date (history, then Planned targets) by date; then
    undated Could happen, Someday and far-future events, each kind in its `future.order`.
    Every output sorts with this, so the order lives in one place."""
    kind = future_kind(ev)
    f = ev.get("future") or {}
    order = f.get("order", 0) if isinstance(f, dict) else 0
    if ev.get("date") is not None and kind in (None, "planned", "possible"):
        # Same start date: the narrower target first (Q1 2027 before "2027").
        end = period_end(ev) if ev.get("date_precision", "day") in DATE_PRECISIONS else as_date(ev["date"])
        return (0, as_date(ev["date"]), end, order, ev["id"])
    group = {"planned": 1, "possible": 2, "someday": 3, "far": 4}.get(kind, 0)
    return (group, dt.date.max, dt.date.max, order, ev.get("id", ""))


def period_end(ev):
    """The last day of the period an event's date stands for (its date_precision)."""
    d = as_date(ev["date"])
    p = ev.get("date_precision", "day")
    if p == "day":
        return d
    if p == "month":
        nxt = dt.date(d.year + (d.month == 12), d.month % 12 + 1, 1)
    elif p == "quarter":
        q_end = (d.month - 1) // 3 * 3 + 3
        nxt = dt.date(d.year + (q_end == 12), q_end % 12 + 1, 1)
    elif p == "year":
        nxt = dt.date(d.year + 1, 1, 1)
    else:   # decade
        nxt = dt.date(d.year // 10 * 10 + 10, 1, 1)
    return nxt - dt.timedelta(days=1)


def validate_future(ev, where, today):
    """Problems with an event's dates and its `future` block (SCHEMA, "Future events")."""
    problems = []
    f = ev.get("future")
    has_date = ev.get("date") is not None
    precision = ev.get("date_precision", "day")
    if precision not in DATE_PRECISIONS:
        problems.append(f"{where}: date_precision must be one of {', '.join(DATE_PRECISIONS)}")
    if f is None:
        if has_date:
            try:
                if as_date(ev["date"]) > today:
                    problems.append(f"{where}: dated after today; a future event needs a `future` block")
            except (TypeError, ValueError):
                pass
            if precision in ("quarter", "decade"):
                problems.append(f"{where}: date_precision {precision} is only for future events' targets")
        return problems
    if not isinstance(f, dict):
        return problems + [f"{where}: future must be a mapping (kind, as_of, when, order, since)"]
    kind = f.get("kind")
    if kind not in FUTURE_KINDS:
        problems.append(f"{where}: future.kind must be one of {', '.join(FUTURE_KINDS)}")
    extra = set(f) - FUTURE_KEYS
    if extra:
        problems.append(f"{where}: future has unknown keys {sorted(extra)}")
    if kind == "planned" and not has_date:
        problems.append(f"{where}: a Planned event needs a target `date` (and date_precision)")
    if kind in ("someday", "far") and has_date:
        problems.append(f"{where}: Someday and far-future events have no date (use future.when and future.order)")
    if kind in ("planned", "possible"):
        try:
            as_date(f.get("as_of"))
        except (TypeError, ValueError):
            problems.append(f"{where}: future.as_of (the day the status was last checked) is required")
        else:
            if as_date(f["as_of"]) > today:
                problems.append(f"{where}: future.as_of is after today")
    if kind == "far" and not (isinstance(f.get("when"), str) and f["when"].strip()):
        problems.append(f"{where}: a far-future event needs future.when (e.g. 'In about a billion years')")
    if "when" in f and not (isinstance(f["when"], str) and f["when"].strip()):
        problems.append(f"{where}: future.when must be text")
    if not has_date and not isinstance(f.get("order"), int):
        problems.append(f"{where}: an undated future event needs a whole-number future.order")
    if "since" in f and not (isinstance(f["since"], int) and f["since"] <= today.year):
        problems.append(f"{where}: future.since is the year the idea was first put forward (a past year)")
    if ev.get("counter"):
        problems.append(f"{where}: future events can't have a counter (nothing has happened yet)")
    return problems


def future_warnings(events, today):
    """Upkeep reminders, not errors: Planned events whose status is getting old, or whose
    target has passed (it flew, slipped or was cancelled). PLAN: check these on every pass."""
    out = []
    for ev in events:
        kind = future_kind(ev)
        if kind not in ("planned", "possible") or ev.get("tier", 0) == 0:
            continue
        try:
            as_of = as_date(ev["future"]["as_of"])
        except (KeyError, TypeError, ValueError):
            continue
        if (today - as_of).days > STALE_DAYS:
            out.append(f"{ev['id']}: status last checked {as_of} (over six months ago)")
        if kind == "planned" and period_end(ev) < today:
            out.append(f"{ev['id']}: target ({fmt_date(ev)}) has passed: it flew, slipped or was cancelled")
    return out


# ---------------------------------------------------------------- validation

def validate(events, actors, threads, outputs):
    """Return a list of human-readable problems. Empty list = data is good."""
    problems = []
    content_notes = load_content_notes()
    ids = Counter(ev.get("id") for ev in events)
    for dup, n in ids.items():
        if n > 1:
            problems.append(f"duplicate id: {dup} ({n}x)")

    today = dt.date.today()
    for ev in events:
        where = f"{ev.get('_file')}:{ev.get('id', '?')}"
        undated = future_kind(ev) in ("someday", "far") or (future_kind(ev) == "possible" and ev.get("date") is None)
        for field in REQUIRED:
            if field == "date" and undated:
                continue
            if field not in ev or ev[field] in (None, "", []):
                problems.append(f"{where}: missing '{field}'")
        if ev.get("date") is not None:
            try:
                as_date(ev.get("date"))
            except (TypeError, ValueError):
                problems.append(f"{where}: bad date {ev.get('date')!r}")
        problems += validate_future(ev, where, today)
        for a in ev.get("actors") or []:
            if a.get("country") not in actors:
                problems.append(f"{where}: unknown actor code {a.get('country')!r} (add it to data/actors.yaml)")
        for t in ev.get("threads") or []:
            if t not in threads:
                problems.append(f"{where}: unknown thread {t!r} (add it to data/threads.yaml)")
        moments = ev.get("moments", [])
        if not isinstance(moments, list) or not all(isinstance(m, str) and m.strip() for m in moments):
            problems.append(f"{where}: moments must be a list of non-empty strings")
        problems += validate_quotes(ev, where)
        # Content notes (data/content-notes.yaml): hard topics a teacher may want to know about.
        notes = ev.get("content_notes")
        if notes is not None:
            if not isinstance(notes, list) or not notes:
                problems.append(f"{where}: content_notes must be a non-empty list (leave it out instead)")
            else:
                for n in notes:
                    if n not in content_notes:
                        problems.append(f"{where}: unknown content note {n!r} (see data/content-notes.yaml)")
        # Optional prose: what they set out to do, and for losses and failures, what went wrong.
        for field in ("goal", "cause", "meaning", "summary"):
            if field in ev and not (isinstance(ev[field], str) and ev[field].strip()):
                problems.append(f"{where}: {field} must be non-empty text (leave it out instead)")
        if ev.get("verified") not in (True, False, "disputed"):
            problems.append(f"{where}: verified must be true, false or disputed")
        problems += validate_event(ev, outputs, where)
        problems += validate_media(ev, where)
        problems += counters.validate(ev, where)   # live counters (SCHEMA, "Counters")
        # Prologue events belong in prologue.yaml and nowhere else.
        if bool(ev.get("prologue")) != (ev.get("_file") == "prologue.yaml"):
            problems.append(f"{where}: prologue flag doesn't match file")
    return problems


QUOTE_KEYS = {"text", "speaker", "context", "source", "url", "note", "featured"}


def validate_quotes(ev, where):
    """`quotes` is a list of {text, speaker, source or url, [context, note, featured]}."""
    problems = []
    if "quote" in ev:
        problems.append(f"{where}: 'quote' is now a list called 'quotes' (see SCHEMA.md)")
    quotes = ev.get("quotes")
    if quotes is None:
        return problems
    if not isinstance(quotes, list) or not quotes:
        return problems + [f"{where}: quotes must be a non-empty list (leave it out instead)"]
    source_urls = {s.get("url") for s in ev.get("sources") or []}
    for i, q in enumerate(quotes, 1):
        if not isinstance(q, dict):
            problems.append(f"{where}: quote {i} must be a mapping")
            continue
        for key in ("text", "speaker"):
            if not (isinstance(q.get(key), str) and q[key].strip()):
                problems.append(f"{where}: quote {i} needs '{key}'")
        if not (q.get("source") or q.get("url")):
            problems.append(f"{where}: quote {i} needs a 'source' or 'url'")
        if q.get("url") and q["url"] not in source_urls:
            problems.append(f"{where}: quote {i}'s url isn't in the event's sources")
        extra = set(q) - QUOTE_KEYS
        if extra:
            problems.append(f"{where}: quote {i} has unknown keys {sorted(extra)}")
    if sum(bool(q.get("featured")) for q in quotes if isinstance(q, dict)) > 1:
        problems.append(f"{where}: only one quote can be featured")
    return problems


def ordered_quotes(ev):
    """The featured quote (or the first one) leads; the rest keep their order."""
    quotes = list(ev.get("quotes") or [])
    lead = next((q for q in quotes if q.get("featured")), quotes[0] if quotes else None)
    return ([lead] + [q for q in quotes if q is not lead]) if lead else []


# ---------------------------------------------------------------- formatting

def fmt_day(d):
    d = as_date(d)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def fmt_date(ev):
    """'20 July 1969', 'July 1969', '1969'; for a future event its `future.when` if it has
    one ('Early 2027', 'In about a billion years'), else the target ('2027', '2040s') or,
    undated, its label ('Someday')."""
    f = ev.get("future") if isinstance(ev.get("future"), dict) else {}
    if f.get("when"):
        return f["when"]
    if ev.get("date") is None:
        return future_label(ev) or ""
    d = as_date(ev["date"])
    precision = ev.get("date_precision", "day")
    if precision == "decade":
        return f"{d.year // 10 * 10}s"
    if precision == "year":
        return str(d.year)
    if precision == "quarter":
        return f"Q{(d.month - 1) // 3 + 1} {d.year}"
    if precision == "month":
        return f"{MONTHS[d.month - 1]} {d.year}"
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def future_status(ev):
    """One line on where a future event stands: 'Coming up, as of 20 December 2026.',
    'Someday. An idea since 1895.' None for history."""
    kind = future_kind(ev)
    if not kind:
        return None
    f = ev["future"]
    line = FUTURE_KINDS[kind]["label"]
    if f.get("as_of"):
        line += f", as of {fmt_day(f['as_of'])}"
    line += "."
    if f.get("since"):
        line += f" An idea since {f['since']}."
    return line


def fmt_actors(ev, actors, emoji):
    """'United States · Army', or with --emoji: '🇺🇸 United States · Army'.

    Plain names are the default because Windows doesn't render flag emoji: it shows
    the two letters instead ("US United States"). The web version will use SVG flags.
    """
    parts = []
    for a in shown_actors(ev):
        info = actors[a["country"]]
        label = info["name"]
        if emoji and info.get("emoji"):
            label = f"{info['emoji']} {label}"
        if a.get("org"):
            label += f" · {a['org']}"
        parts.append(label)
    return " + ".join(parts)


def fmt_sources(ev):
    """Short linked labels, e.g. [nasa.gov](...) · [airandspace.si.edu](...)."""
    links = []
    for s in ev["sources"]:
        host = s["url"].split("/")[2].removeprefix("www.")
        if host == "web.archive.org":
            host = "archive.org"
        links.append(f"[{host}]({s['url']})")
    return " · ".join(links)


def section_name(ev):
    if ev.get("prologue"):
        return "Prologue: before 1945"
    if is_future(ev):
        return future_label(ev)
    year = as_date(ev["date"]).year
    return f"{year - year % 10}s"


def render(chosen, actors, threads, outputs, emoji=False, subtitle=""):
    """Render the given events (already chosen by the caller) as Markdown."""
    chosen = sorted(chosen, key=sort_key)

    lines = [
        "# History of Spaceflight",
        "",
        "*What each step off our planet meant to the people who took it, and to the rest of us.*",
        "",
        f"{len(chosen)} events"
        + (f" · {subtitle}" if subtitle else "")
        + f" · generated {dt.date.today().isoformat()} from `data/events/` "
        "· this file is generated, so edit the data, not this file.",
        "",
    ]

    current = None
    crossed_today = False
    for ev in chosen:
        if is_future(ev) and not crossed_today:
            lines += ["---", "", f"*{TODAY_LINE}*", ""]
            crossed_today = True
        sec = section_name(ev)
        if sec != current:
            lines += [f"## {sec}", ""]
            current = sec

        lines.append("### " + " · ".join(p for p in (fmt_date(ev), fmt_actors(ev, actors, emoji)) if p))
        title = ev["title"]
        if ev["verified"] is False:
            title += " *(unverified)*"
        elif ev["verified"] == "disputed":
            title += " *(disputed)*"
        lines.append(f"**{title}**")
        if future_status(ev):
            lines.append(f"*{future_status(ev)}*")
        lines.append("")
        lines.append(" ".join(ev["teaser"].split()))
        # Goal, cause and meaning get a label each, so they read as separate from the teaser.
        # Future events have their own headings ("What they want", "What stands in the way").
        for field, label in headings(ev).items():
            if ev.get(field):
                lines += ["", f"*{label}:* " + " ".join(ev[field].split())]
        if ev.get("quotes"):
            # Voices: the featured quote first, then the rest.
            lines.append("")
            for q in ordered_quotes(ev):
                who = q["speaker"] + (f", {q['context']}" if q.get("context") else "")
                note = f" *({q['note']})*" if q.get("note") else ""
                lines.append(f"> “{q['text']}” — {who}{note}  ")
        if ev.get("moments"):
            # Human moments: short, sourced details that make the event land.
            lines.append("")
            lines += [f"- {m}" for m in ev["moments"]]
        lines.append("")
        meta = [f"Tier {tier_label(ev['tier'], outputs)}"]
        if ev.get("threads"):
            meta.append("Threads: " + ", ".join(threads[t]["name"] for t in ev["threads"]))
        if ev.get("content_notes"):
            notes = load_content_notes()
            meta.append("Content notes: " + ", ".join(notes[n]["label"] for n in ev["content_notes"]))
        meta.append("Sources: " + fmt_sources(ev))
        if ev.get("outputs"):
            # Per-event exceptions, so they're visible while reviewing.
            meta.append("Output exceptions: " + ", ".join(
                f"{outputs[o]['name']}: {v}" for o, v in ev["outputs"].items()))
        lines.append(f"<sub>{' · '.join(meta)}</sub>")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="validate only")
    parser.add_argument("--emoji", action="store_true", help="add flag emoji (Mac/phones only; Windows shows letters)")
    parser.add_argument("--output", metavar="NAME", help="build the list for one output in data/outputs.yaml (text, web, pdf, book, video, tweets)")
    args = parser.parse_args()

    actors = load_yaml(DATA / "actors.yaml")
    threads = load_yaml(DATA / "threads.yaml")
    outputs = load_outputs()
    events = load_events()

    problems = validate_outputs(outputs) + validate(events, actors, threads, outputs)
    problems += check_videos(load_videos(), events)   # data/videos.yaml
    if args.output and args.output not in outputs:
        problems.append(f"--output: unknown output {args.output!r} (choose from {', '.join(outputs)})")
    if problems:
        print("Data problems:", *problems, sep="\n  ")
        sys.exit(1)

    counts = Counter(ev["tier"] for ev in events)
    future = Counter(future_kind(ev) for ev in events if is_future(ev))
    print(f"OK: {len(events)} events" + (f" ({sum(future.values())} future: " + ", ".join(
        f"{FUTURE_KINDS[k]['label']} {future[k]}" for k in FUTURE_KINDS if future[k]) + ")" if future else ""))
    for w in future_warnings(events, dt.date.today()):
        print(f"  Upkeep: {w}")
    print("By tier: " + " · ".join(f"{tier_label(t, outputs)} {counts[t]}" for t in reversed(TIERS)))
    print("Per output: " + " · ".join(
        f"{name} {sum(included(ev, name, outputs) for ev in events)}" for name in outputs))
    if args.check:
        return

    OUT.mkdir(exist_ok=True)
    suffix = "-emoji" if args.emoji else ""

    if args.output:
        name = args.output
        chosen = [ev for ev in events if included(ev, name, outputs)]
        filename = f"timeline-{name}{suffix}.md"
        (OUT / filename).write_text(
            render(chosen, actors, threads, outputs, args.emoji, subtitle=outputs[name]["name"]), encoding="utf-8")
        print(f"wrote outputs/{filename}")
        return

    # Review drafts: every event that appears in at least one output, labeled with its tier.
    alive = [ev for ev in events if any(included(ev, o, outputs) for o in outputs)]
    for include_prologue, name in [(True, f"timeline{suffix}.md"), (False, f"timeline-no-prologue{suffix}.md")]:
        chosen = [ev for ev in alive if include_prologue or not ev.get("prologue")]
        (OUT / name).write_text(render(chosen, actors, threads, outputs, args.emoji), encoding="utf-8")
        print(f"wrote outputs/{name}")


if __name__ == "__main__":
    main()
