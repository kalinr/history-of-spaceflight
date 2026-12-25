#!/usr/bin/env python3
"""
Check the print book's page plan (data/book.yaml) and print it with page numbers.

    python3 scripts/book_plan.py             # the plan, then anything wrong with it
    python3 scripts/book_plan.py --pictures  # only the events whose pictures are too small for their size

It reads, and never writes. Problems it looks for:
- a spread that would start on a right-hand page
- a page count that doesn't add up to `total`
- an event listed twice, unknown, or listed but not picked for the book (tier), or the reverse

It isn't part of the site build on purpose: Kalin changes tiers from the pages' edit mode, and a plan
that's briefly behind the tiers shouldn't stop the site from publishing.
"""

import argparse
import sys

from build_text import DATA, load_events, load_yaml
from selection import included, load_outputs

PAGES = {"spread": 2, "page": 1, "shared": 1}
EVENTS = {"spread": 1, "page": 1, "shared": 2}
# The space each size gives one picture, in inches (width, height), and the sharpness to aim for.
# A picture is measured at the biggest it fits there uncropped, so a wide one on a page only has to be
# sharp across 8.25 in. A spread is measured across both pages.
SPACE = {"spread": (16.5, 11), "page": (8.25, 11), "shared": (8.25, 5.5)}
DPI = 190
# Pictures under these can't go in the book (PLAN, Phase 6).
NOT_PRINTABLE = {"unknown", "restricted"}


def sharpness(ev, size):
    """Dots per inch of the event's sharpest printable picture at this size (0 if there's none)."""
    wide, tall = SPACE[size]
    best = 0
    for m in ev.get("media") or []:
        if m.get("type") != "image" or not m.get("selected") or m.get("license") in NOT_PRINTABLE:
            continue
        w, h = m.get("width") or 0, m.get("height") or 0
        best = max(best, w / wide if size == "spread" else max(w / wide, h / tall))
    return round(best)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pictures", action="store_true")
    args = parser.parse_args()

    plan, outputs = load_yaml(DATA / "book.yaml"), load_outputs()
    events = {ev["id"]: ev for ev in load_events()}
    problems, small, seen = [], [], set()
    page = plan["front"] + 1

    for entry in plan["pages"]:
        size, ids = entry["size"], entry["events"]
        if size not in PAGES:
            sys.exit(f"data/book.yaml: unknown size {size!r} (use {', '.join(PAGES)})")
        if len(ids) != EVENTS[size]:
            problems.append(f"page {page}: a {size} takes {EVENTS[size]} event(s), not {len(ids)}")
        if size == "spread" and page % 2:
            problems.append(f"page {page}: {ids[0]} is a spread but starts on a right-hand page")
        for i in ids + (entry.get("also") or []):
            if i not in events:
                problems.append(f"page {page}: unknown event {i}")
        for i in ids:
            if i in seen:
                problems.append(f"page {page}: {i} is listed twice")
            seen.add(i)
            if i in events and (dpi := sharpness(events[i], size)) < DPI:
                small.append(f"page {page}: {i} ({size}): {dpi} dpi at best, wants {DPI}")
        if not args.pictures:
            where = f"{page}-{page + 1}" if size == "spread" else str(page)
            print(f"{where:>8}  {size:<7} {' + '.join(events[i]['title'] for i in ids if i in events)}")
        page += PAGES[size]

    count = page - 1 + plan["back"]
    if count != plan["total"]:
        problems.append(f"{count} pages, not {plan['total']}")
    picked = {i for i, ev in events.items() if included(ev, "book", outputs)}
    problems += [f"{i} is picked for the book but has no page" for i in sorted(picked - seen)]
    problems += [f"{i} has a page but isn't picked for the book (tier)" for i in sorted(seen - picked)]

    print(f"\n{len(seen)} events, {count} pages. {len(small)} need a bigger picture for their size:")
    print(*small, sep="\n")
    if problems:
        print("\nProblems:", *problems, sep="\n  ")
        sys.exit(1)
    print("\nThe plan adds up.")


if __name__ == "__main__":
    main()
