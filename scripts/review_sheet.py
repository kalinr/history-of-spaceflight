#!/usr/bin/env python3
"""
Round-trip the tier review between the YAML data and a spreadsheet.

    python3 scripts/review_sheet.py export review.xlsx      # one row per event, for the review Sheet
    python3 scripts/review_sheet.py apply decisions.json    # write the marks back into data/events/*.yaml

The YAML stays the only source of truth. The Sheet is just a form for setting tiers:
Claude reads its Tier and per-output exception columns (through the Claude Docs
connector), saves them as decisions.json, and runs `apply`, which edits only the `tier`
and `outputs` lines of each event and leaves the rest of the file exactly as it was.

The Sheet shows tiers as labels like "6 Book"; only the leading number matters.
decisions.json maps event ids to their values. Leave a key out to leave it alone; use
null (or {}) for outputs to clear the exceptions:

    {"1961-04-12-gagarin-vostok-1": {"tier": 6, "outputs": {"video": "drop"}}}

Comments typed in the Sheet aren't written anywhere by this script: they're notes to
Claude (retitle this, merge with that) and get handled by hand.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from build_text import DATA, as_date, fmt_actors, load_events, load_yaml, sort_key
from selection import EXCEPTION_VALUES, TIERS, load_outputs, short_name, tier_label

HEADERS = ["Date", "Title", "Tier", "Teaser", "Who", "Your comments"]
TRAILING = ["Threads", "Decade", "ID"]


KEY_LINES = [
    ["How to use this sheet"],
    [],
    ["Tier", "Where the event appears. Each output takes its own tier and everything above it."],
    ["6 Book", "Book, video, PDF, web, text and tweets"],
    ["5 Video", "Video, PDF, web, text and tweets"],
    ["4 PDF", "PDF, web, text and tweets"],
    ["3 Web", "Web, text and tweets"],
    ["2 Text", "Text and tweets"],
    ["1 Tweets", "Tweets only"],
    ["0 Not used", "Nowhere. The event stays in the data (a soft delete)."],
    [],
    ["Tweets … Book", "Rare exceptions for one output: keep or drop. Leave blank to follow the tier."],
    [None, "Example: tier 6 with Video drop = in the book, but not the video."],
    ["Your comments", "Anything else for Claude: retitle, merge with another event, check a fact."],
    [],
    ["Starting tiers (13 Dec 2026): the old headline events are at 6, everything else at 4. Tweets, text, web and PDF will probably share one set, and so will the video and book."],
    ["The YAML in the GitHub repo stays the source of truth. When you're done, ask Claude to apply the sheet."],
]


def date_text(ev):
    """ISO text that sorts correctly, at the precision we actually know."""
    if ev.get("date") is None:      # Someday and far-future events (SCHEMA, "Future events")
        return (ev.get("future") or {}).get("when") or "Someday"
    d = as_date(ev["date"])
    precision = ev.get("date_precision", "day")
    if precision == "year":
        return str(d.year)
    if precision == "month":
        return f"{d.year}-{d.month:02d}"
    return d.isoformat()


def decade(ev):
    if ev.get("prologue"):
        return "Prologue"
    if ev.get("future"):
        return "Future"
    y = as_date(ev["date"]).year
    return f"{y - y % 10}s"


# ---------------------------------------------------------------- export

def export(path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.table import Table

    actors = load_yaml(DATA / "actors.yaml")
    threads = load_yaml(DATA / "threads.yaml")
    outputs = load_outputs()
    events = sorted(load_events(), key=sort_key)

    out_names = list(outputs)  # largest output first, as listed in data/outputs.yaml
    header = HEADERS + [short_name(o) for o in out_names] + TRAILING

    wb = Workbook()
    ws = wb.active
    ws.title = "Review"
    ws.append(header)
    for ev in events:
        exceptions = ev.get("outputs") or {}
        ws.append(
            [date_text(ev), ev["title"], tier_label(ev["tier"], outputs),
             " ".join(ev["teaser"].split()), fmt_actors(ev, actors, emoji=False), None]
            + [exceptions.get(o) for o in out_names]
            + [", ".join(threads[t]["name"] for t in ev.get("threads") or []), decade(ev), ev["id"]]
        )

    last_row = len(events) + 1
    last_col = ws.cell(row=1, column=len(header)).column_letter
    fill = PatternFill("solid", fgColor="F3F3F3")
    for cell in ws[1]:
        cell.fill = fill
        cell.font = Font(bold=True)
    wrap = Alignment(wrap_text=True, vertical="top")
    top = Alignment(vertical="top")
    for row in ws.iter_rows(min_row=2, max_row=last_row):
        for cell in row:
            cell.alignment = wrap if cell.column_letter in ("B", "D", "F") else top

    widths = {"A": 12, "B": 40, "C": 12, "D": 56, "E": 28, "F": 32, "M": 34, "N": 10, "O": 44}
    for i, _ in enumerate(out_names):
        widths[chr(ord("G") + i)] = 9
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    ws.add_table(Table(displayName="Events", ref=f"A1:{last_col}{last_row}"))

    key = wb.create_sheet("Key")
    for line in KEY_LINES:
        key.append(line)
    key["A1"].font = Font(bold=True, size=12)
    key.column_dimensions["A"].width = 16
    key.column_dimensions["B"].width = 90

    wb.save(path)
    print(f"wrote {path}: {len(events)} events, columns {', '.join(header)}")


# ---------------------------------------------------------------- apply

def apply(path):
    decisions = json.loads(Path(path).read_text(encoding="utf-8"))
    outputs = load_outputs()
    known = {ev["id"]: ev["_file"] for ev in load_events()}

    problems = []
    for ev_id, marks in decisions.items():
        if ev_id not in known:
            problems.append(f"unknown event id {ev_id!r}")
            continue
        if "tier" in marks and marks["tier"] not in TIERS:
            problems.append(f"{ev_id}: tier must be a whole number from 0 to 6")
        for name, value in (marks.get("outputs") or {}).items():
            if name not in outputs:
                problems.append(f"{ev_id}: unknown output {name!r}")
            if value not in EXCEPTION_VALUES:
                problems.append(f"{ev_id}: outputs.{name} must be keep or drop")
    if problems:
        print("Not applied:", *problems, sep="\n  ")
        sys.exit(1)

    by_file = {}
    for ev_id, marks in decisions.items():
        by_file.setdefault(known[ev_id], {})[ev_id] = marks

    changed = 0
    for filename, marks_by_id in by_file.items():
        p = DATA / "events" / filename
        lines = p.read_text(encoding="utf-8").split("\n")
        out, current = [], None
        for line in lines:
            m = re.match(r"^- id: (\S+)", line)
            if m:
                current = m.group(1)
            marks = marks_by_id.get(current)
            if marks is not None:
                # Drop the old lines for any key we're setting; re-add them at `tier:`.
                if "outputs" in marks and re.match(r"^  outputs:", line):
                    continue
                if "tier" in marks and re.match(r"^  tier:", line):
                    line = f"  tier: {marks['tier']}"
            out.append(line)
            if marks is not None and re.match(r"^  tier:", line):
                if marks.get("outputs"):
                    pairs = ", ".join(f"{k}: {v}" for k, v in marks["outputs"].items())
                    out.append(f"  outputs: {{{pairs}}}")
                changed += 1
        p.write_text("\n".join(out), encoding="utf-8")

    print(f"applied values to {changed} events in {len(by_file)} files; now run scripts/build_text.py")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("export").add_argument("path")
    sub.add_parser("apply").add_argument("path")
    args = parser.parse_args()
    export(args.path) if args.cmd == "export" else apply(args.path)


if __name__ == "__main__":
    main()
