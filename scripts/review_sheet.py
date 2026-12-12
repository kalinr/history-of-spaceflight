#!/usr/bin/env python3
"""
Round-trip the keep / maybe / drop review between the YAML data and a spreadsheet.

    python3 scripts/review_sheet.py export review.xlsx      # one row per event, for the review Sheet
    python3 scripts/review_sheet.py apply decisions.json    # write the marks back into data/events/*.yaml

The YAML stays the only source of truth. The Sheet is just a form for marking events:
Claude reads its Status and per-output columns (through the Claude Docs connector),
saves them as decisions.json, and runs `apply`, which edits only the `status` and
`outputs` lines of each event and leaves the rest of the file exactly as it was.

decisions.json maps event ids to their marks. Leave a key out to leave it alone;
use null (or {}) to clear it back to "not reviewed yet" / "no exceptions":

    {"1961-04-12-gagarin-vostok-1": {"status": "keep", "outputs": {"book": "drop"}}}

Comments typed in the Sheet aren't written anywhere by this script: they're notes to
Claude (retitle this, merge with that) and get handled by hand.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from build_text import DATA, as_date, fmt_actors, load_events, load_yaml
from selection import STATUSES, load_outputs

HEADERS = ["Date", "Title", "Tier", "Status", "Why it matters", "Who", "Your comments"]
TRAILING = ["Threads", "Decade", "ID"]


def date_text(ev):
    """ISO text that sorts correctly, at the precision we actually know."""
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
    events = sorted(load_events(), key=lambda ev: as_date(ev["date"]))

    out_names = list(outputs)
    # Short column headers for the outputs, so six of them fit side by side.
    short = {"text": "Text", "web": "Web", "pdf": "PDF", "book": "Book", "video": "Video", "tweets": "Tweets"}
    header = HEADERS + [short.get(o, o) for o in out_names] + TRAILING

    wb = Workbook()
    ws = wb.active
    ws.title = "Review"
    ws.append(header)
    for ev in events:
        exceptions = ev.get("outputs") or {}
        ws.append(
            [date_text(ev), ev["title"], ev["tier"], ev.get("status"),
             " ".join(ev["why_it_matters"].split()), fmt_actors(ev, actors, emoji=False), None]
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
            cell.alignment = wrap if cell.column_letter in ("B", "E", "G") else top

    widths = {"A": 12, "B": 40, "C": 6, "D": 10, "E": 56, "F": 28, "G": 32, "N": 34, "O": 10, "P": 44}
    for i, _ in enumerate(out_names):
        widths[chr(ord("H") + i)] = 9
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    ws.add_table(Table(displayName="Events", ref=f"A1:{last_col}{last_row}"))

    key = wb.create_sheet("Key")
    for line in [
        ["How to use this sheet"],
        [],
        ["Status", "keep, maybe or drop. Applies to every output. Blank = not reviewed yet (counts as keep)."],
        ["drop", "Soft delete: the event stays in the data but appears in no output."],
        ["maybe", "Left out of final builds, shown marked in drafts."],
        ["Text … Tweets", "Exceptions for one output only. Leave blank to follow the output's default rule."],
        ["", "Example: Status keep, Book drop = everywhere except the print book."],
        ["", "Example: Status drop, Tweets keep = tweets only."],
        ["Your comments", "Anything else for Claude: retitle, merge with another event, check a fact."],
        [],
        ["The YAML in the GitHub repo stays the source of truth. When you're done, ask Claude to apply the sheet."],
    ]:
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
        if marks.get("status") not in (None, *STATUSES):
            problems.append(f"{ev_id}: status must be keep, maybe, drop or null")
        for name, value in (marks.get("outputs") or {}).items():
            if name not in outputs:
                problems.append(f"{ev_id}: unknown output {name!r}")
            if value not in STATUSES:
                problems.append(f"{ev_id}: outputs.{name} must be keep, maybe or drop")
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
                # Drop the old lines for any key we're setting; re-add them after `tier:`.
                if "status" in marks and re.match(r"^  status:", line):
                    continue
                if "outputs" in marks and re.match(r"^  outputs:", line):
                    continue
            out.append(line)
            if marks is not None and re.match(r"^  tier:", line):
                if marks.get("status"):
                    out.append(f"  status: {marks['status']}")
                if marks.get("outputs"):
                    pairs = ", ".join(f"{k}: {v}" for k, v in marks["outputs"].items())
                    out.append(f"  outputs: {{{pairs}}}")
                changed += 1
        p.write_text("\n".join(out), encoding="utf-8")

    print(f"applied marks to {changed} events in {len(by_file)} files; now run scripts/build_text.py")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("export").add_argument("path")
    sub.add_parser("apply").add_argument("path")
    args = parser.parse_args()
    export(args.path) if args.cmd == "export" else apply(args.path)


if __name__ == "__main__":
    main()
