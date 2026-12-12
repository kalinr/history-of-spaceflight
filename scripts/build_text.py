#!/usr/bin/env python3
"""
Build the text version of the timeline from the YAML data.

    python3 scripts/build_text.py                 # review drafts: outputs/timeline.md and outputs/timeline-no-prologue.md
    python3 scripts/build_text.py --check         # validate the data only, write nothing
    python3 scripts/build_text.py --emoji         # also add flag emoji (renders on Mac/phones, not Windows)
    python3 scripts/build_text.py --output book   # the list exactly as one output will use it: outputs/timeline-book.md
    python3 scripts/build_text.py --output book --draft   # same, plus its "maybe" events, marked

The review drafts hold every event that is still in at least one output, with
"maybe" events marked. Events with `status: drop` are soft-deleted: they stay in the
data but don't appear. `--output` applies that output's rules from data/outputs.yaml
(see scripts/selection.py).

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

import yaml

from selection import included, load_outputs, placement, review_status, validate_event, validate_outputs

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"

REQUIRED = ["id", "date", "title", "actors", "tier", "why_it_matters", "sources", "verified"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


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


def as_date(value):
    """YAML gives us datetime.date for unquoted ISO dates; accept strings too."""
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


# ---------------------------------------------------------------- validation

def validate(events, actors, threads, outputs):
    """Return a list of human-readable problems. Empty list = data is good."""
    problems = []
    ids = Counter(ev.get("id") for ev in events)
    for dup, n in ids.items():
        if n > 1:
            problems.append(f"duplicate id: {dup} ({n}x)")

    for ev in events:
        where = f"{ev.get('_file')}:{ev.get('id', '?')}"
        for field in REQUIRED:
            if field not in ev or ev[field] in (None, "", []):
                problems.append(f"{where}: missing '{field}'")
        try:
            as_date(ev.get("date"))
        except (TypeError, ValueError):
            problems.append(f"{where}: bad date {ev.get('date')!r}")
        for a in ev.get("actors") or []:
            if a.get("country") not in actors:
                problems.append(f"{where}: unknown actor code {a.get('country')!r} (add it to data/actors.yaml)")
        for t in ev.get("threads") or []:
            if t not in threads:
                problems.append(f"{where}: unknown thread {t!r} (add it to data/threads.yaml)")
        if ev.get("tier") not in (1, 2, 3):
            problems.append(f"{where}: tier must be 1, 2 or 3")
        moments = ev.get("moments", [])
        if not isinstance(moments, list) or not all(isinstance(m, str) and m.strip() for m in moments):
            problems.append(f"{where}: moments must be a list of non-empty strings")
        if ev.get("verified") not in (True, False, "disputed"):
            problems.append(f"{where}: verified must be true, false or disputed")
        problems += validate_event(ev, outputs, where)
        # Prologue events belong in prologue.yaml and nowhere else.
        if bool(ev.get("prologue")) != (ev.get("_file") == "prologue.yaml"):
            problems.append(f"{where}: prologue flag doesn't match file")
    return problems


# ---------------------------------------------------------------- formatting

def fmt_date(ev):
    d = as_date(ev["date"])
    precision = ev.get("date_precision", "day")
    if precision == "year":
        return str(d.year)
    if precision == "month":
        return f"{MONTHS[d.month - 1]} {d.year}"
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def fmt_actors(ev, actors, emoji):
    """'United States · Army', or with --emoji: '🇺🇸 United States · Army'.

    Plain names are the default because Windows doesn't render flag emoji: it shows
    the two letters instead ("US United States"). The web version will use SVG flags.
    """
    parts = []
    for a in ev["actors"]:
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
    year = as_date(ev["date"]).year
    return f"{year - year % 10}s"


def render(chosen, actors, threads, outputs, emoji=False, is_maybe=lambda ev: False, subtitle=""):
    """Render the given events (already chosen by the caller) as Markdown.

    is_maybe(ev) says which events to mark "(maybe)": undecided ones in a draft.
    """
    chosen = sorted(chosen, key=lambda ev: as_date(ev["date"]))
    maybes = sum(1 for ev in chosen if is_maybe(ev))

    lines = [
        "# History of Spaceflight",
        "",
        "*What each step off our planet meant to the people who took it, and to the rest of us.*",
        "",
        f"{len(chosen)} events" + (f" ({maybes} marked maybe)" if maybes else "")
        + (f" · {subtitle}" if subtitle else "")
        + f" · generated {dt.date.today().isoformat()} from `data/events/` "
        "· this file is generated, so edit the data, not this file.",
        "",
    ]

    current = None
    for ev in chosen:
        sec = section_name(ev)
        if sec != current:
            lines += [f"## {sec}", ""]
            current = sec

        lines.append(f"### {fmt_date(ev)} · {fmt_actors(ev, actors, emoji)}")
        title = ev["title"]
        if ev["verified"] is False:
            title += " *(unverified)*"
        elif ev["verified"] == "disputed":
            title += " *(disputed)*"
        if is_maybe(ev):
            title += " *(maybe)*"
        lines.append(f"**{title}**")
        lines.append("")
        lines.append(" ".join(ev["why_it_matters"].split()))
        if ev.get("quote"):
            q = ev["quote"]
            lines += ["", f"> “{q['text']}” — {q['speaker']}"]
        if ev.get("moments"):
            # Human moments: short, sourced details that make the event land.
            lines.append("")
            lines += [f"- {m}" for m in ev["moments"]]
        lines.append("")
        meta = []
        if ev.get("threads"):
            meta.append("Threads: " + ", ".join(threads[t]["name"] for t in ev["threads"]))
        meta.append("Sources: " + fmt_sources(ev))
        if ev.get("outputs"):
            # Per-event exceptions, so they're visible while reviewing.
            meta.append("Output exceptions: " + ", ".join(
                f"{outputs[o]['name']} {v}" for o, v in ev["outputs"].items()))
        lines.append(f"<sub>{' · '.join(meta)}</sub>")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="validate only")
    parser.add_argument("--emoji", action="store_true", help="add flag emoji (Mac/phones only; Windows shows letters)")
    parser.add_argument("--output", metavar="NAME", help="build the list for one output in data/outputs.yaml (text, web, pdf, book, video, tweets)")
    parser.add_argument("--draft", action="store_true", help="with --output: also include that output's maybe events, marked")
    args = parser.parse_args()

    actors = load_yaml(DATA / "actors.yaml")
    threads = load_yaml(DATA / "threads.yaml")
    outputs = load_outputs()
    events = load_events()

    problems = validate_outputs(outputs) + validate(events, actors, threads, outputs)
    if args.output and args.output not in outputs:
        problems.append(f"--output: unknown output {args.output!r} (choose from {', '.join(outputs)})")
    if problems:
        print("Data problems:", *problems, sep="\n  ")
        sys.exit(1)

    counts = Counter(ev["tier"] for ev in events)
    print(f"OK: {len(events)} events (tier 1: {counts[1]}, tier 2: {counts[2]}, tier 3: {counts[3]})")
    review = Counter(review_status(ev) for ev in events)
    print(f"Review: {review['keep']} keep, {review['maybe']} maybe, {review['drop']} drop, "
          f"{review[None]} not reviewed yet (counted as keep)")
    print("Per output (final, +maybe): " + " · ".join(
        f"{name} {sum(included(ev, name, outputs) for ev in events)}"
        f" (+{sum(placement(ev, name, outputs) == 'maybe' for ev in events)})"
        for name in outputs))
    if args.check:
        return

    OUT.mkdir(exist_ok=True)
    suffix = "-emoji" if args.emoji else ""

    if args.output:
        name = args.output
        chosen = [ev for ev in events if included(ev, name, outputs, draft=args.draft)]
        label = outputs[name]["name"] + (" (draft, with maybes)" if args.draft else "")
        is_maybe = lambda ev: placement(ev, name, outputs) == "maybe"
        filename = f"timeline-{name}{'-draft' if args.draft else ''}{suffix}.md"
        (OUT / filename).write_text(
            render(chosen, actors, threads, outputs, args.emoji, is_maybe, subtitle=label), encoding="utf-8")
        print(f"wrote outputs/{filename}")
        return

    # Review drafts: everything still in at least one output, maybes marked.
    alive = [ev for ev in events if any(included(ev, o, outputs, draft=True) for o in outputs)]
    is_maybe = lambda ev: review_status(ev) == "maybe"
    for include_prologue, name in [(True, f"timeline{suffix}.md"), (False, f"timeline-no-prologue{suffix}.md")]:
        chosen = [ev for ev in alive if include_prologue or not ev.get("prologue")]
        (OUT / name).write_text(render(chosen, actors, threads, outputs, args.emoji, is_maybe), encoding="utf-8")
        print(f"wrote outputs/{name}")


if __name__ == "__main__":
    main()
