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


# ---------------------------------------------------------------- validation

def validate(events, actors, threads, outputs):
    """Return a list of human-readable problems. Empty list = data is good."""
    problems = []
    content_notes = load_content_notes()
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
        for field in ("goal", "cause", "summary"):
            if field in ev and not (isinstance(ev[field], str) and ev[field].strip()):
                problems.append(f"{where}: {field} must be non-empty text (leave it out instead)")
        if ev.get("verified") not in (True, False, "disputed"):
            problems.append(f"{where}: verified must be true, false or disputed")
        problems += validate_event(ev, outputs, where)
        problems += validate_media(ev, where)
        # Prologue events belong in prologue.yaml and nowhere else.
        if bool(ev.get("prologue")) != (ev.get("_file") == "prologue.yaml"):
            problems.append(f"{where}: prologue flag doesn't match file")
    problems += validate_led_to(events)
    return problems


# ---------------------------------------------------------------- cause and effect

LED_TO_KEYS = {"id", "how", "source"}
LED_TO_MAX = 3     # "few and strong" (PLAN, Phase 3, "Setting the site apart")


def validate_led_to(events):
    """`led_to` (SCHEMA, "Cause and effect"): a list of {id, how, source} naming later events
    this one led to. Ids must exist, point forward in time (or to the same day), never to the
    event itself or twice to the same event; `how` is one or two sentences; `source` is a URL
    that is also in this event's sources, and makes the connection."""
    problems = []
    by_id = {ev.get("id"): ev for ev in events}
    for ev in events:
        links = ev.get("led_to")
        if links is None:
            continue
        where = f"{ev.get('_file')}:{ev.get('id', '?')}"
        if not isinstance(links, list) or not links:
            problems.append(f"{where}: led_to must be a non-empty list (leave it out instead)")
            continue
        if len(links) > LED_TO_MAX:
            problems.append(f"{where}: led_to has {len(links)} links; keep it to {LED_TO_MAX} (few and strong)")
        source_urls = {s.get("url") for s in ev.get("sources") or []}
        seen = set()
        for i, link in enumerate(links, 1):
            if not isinstance(link, dict):
                problems.append(f"{where}: led_to {i} must be a mapping")
                continue
            target = link.get("id")
            extra = set(link) - LED_TO_KEYS
            if extra:
                problems.append(f"{where}: led_to {i} has unknown keys {sorted(extra)}")
            if target not in by_id:
                problems.append(f"{where}: led_to {i} names an unknown event {target!r}")
            elif target == ev.get("id"):
                problems.append(f"{where}: led_to {i} points to the event itself")
            else:
                try:
                    if as_date(by_id[target]["date"]) < as_date(ev["date"]):
                        problems.append(f"{where}: led_to {i} points back in time, to {target}")
                except (TypeError, ValueError, KeyError):
                    pass   # a bad date is reported above
            if target in seen:
                problems.append(f"{where}: led_to names {target} twice")
            seen.add(target)
            if not (isinstance(link.get("how"), str) and link["how"].strip()):
                problems.append(f"{where}: led_to {i} needs 'how' (one or two sentences)")
            if not link.get("source"):
                problems.append(f"{where}: led_to {i} needs a 'source' (a URL that makes the connection)")
            elif link["source"] not in source_urls:
                problems.append(f"{where}: led_to {i}'s source isn't in the event's sources")
    return problems


def led_from(events):
    """The reverse of every led_to: {target id: [(cause event, link), ...]} in date order."""
    back = {}
    for ev in sorted(events, key=lambda e: (as_date(e["date"]), e["id"])):
        for link in ev.get("led_to") or []:
            back.setdefault(link["id"], []).append((ev, link))
    return back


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


def render(chosen, actors, threads, outputs, emoji=False, subtitle=""):
    """Render the given events (already chosen by the caller) as Markdown."""
    chosen = sorted(chosen, key=lambda ev: as_date(ev["date"]))
    by_id = {ev["id"]: ev for ev in chosen}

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
        lines.append(f"**{title}**")
        lines.append("")
        lines.append(" ".join(ev["teaser"].split()))
        # Goal, cause and meaning get a label each, so they read as separate from the teaser.
        for field, label in (("goal", "What they wanted"), ("cause", "What went wrong"),
                             ("meaning", "Why it mattered")):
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
        links = [l for l in ev.get("led_to") or [] if l["id"] in by_id]
        if links:
            # Cause and effect: the later events this one led to (only those in this list).
            lines += ["", "*What it led to:*"]
            for l in links:
                target = by_id[l["id"]]
                lines.append(f"- → {target['title']} ({as_date(target['date']).year}): " + " ".join(l["how"].split()))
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
    problems += check_videos(load_videos(), {ev["id"] for ev in events})   # data/videos.yaml
    if args.output and args.output not in outputs:
        problems.append(f"--output: unknown output {args.output!r} (choose from {', '.join(outputs)})")
    if problems:
        print("Data problems:", *problems, sep="\n  ")
        sys.exit(1)

    counts = Counter(ev["tier"] for ev in events)
    print(f"OK: {len(events)} events")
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
