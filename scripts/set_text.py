#!/usr/bin/env python3
"""Write prose fields (goal, cause, summary) into data/events/*.yaml from a spec, and add sources.

    python3 scripts/set_text.py spec.yaml            # write
    python3 scripts/set_text.py spec.yaml --dry-run  # show what would change

The spec maps event ids to the fields to set:

    1957-10-04-sputnik-1:
      goal: >-
        Officially, Sputnik was ...
      cause: ...                    # optional; losses and failures only
      sources:                      # optional; added to the event's sources unless the URL is there already
        - title: NASA, Korolev, Sputnik, and the International Geophysical Year
          url: https://www.nasa.gov/history/sputnik/siddiqi.html

Why a script instead of loading and dumping the YAML: a dump would reformat every file
(quotes, line wrapping, key order), and the diffs would bury the real change. This edits
only the lines it owns. Prose fields go right after `why_it_matters` (in the order goal,
cause, summary, whatever is already there), and an existing field of the same name is
replaced in place. Run build_text.py afterwards; it validates the result.
"""
import argparse
import re
import sys
import textwrap
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
EVENTS = ROOT / "data" / "events"
PROSE = ["goal", "cause", "summary"]   # order they appear in, after why_it_matters
WIDTH = 92                             # matches the wrapping already in the files


def folded(key, text):
    """A `key: >-` block, wrapped like the rest of the data. Blank lines separate paragraphs."""
    lines = [f"  {key}: >-"]
    paras = [" ".join(p.split()) for p in str(text).strip().split("\n\n")]
    for i, para in enumerate(paras):
        if i:
            lines.append("")
        lines += textwrap.wrap(para, WIDTH - 4, initial_indent="    ", subsequent_indent="    ",
                               break_long_words=False, break_on_hyphens=False)
    return lines


def field_span(block, key):
    """(start, end) line indexes of a top-level `  key:` field in an event block, or None."""
    for i, line in enumerate(block):
        if line.startswith(f"  {key}:"):
            j = i + 1
            # Continuation lines are indented deeper than the key, or blank inside a folded block.
            while j < len(block) and (block[j].startswith("    ") or
                                      (block[j] == "" and j + 1 < len(block) and block[j + 1].startswith("    "))):
                j += 1
            return i, j
    return None


def edit_event(block, fields, sources):
    changed = []
    for key in PROSE:
        if key not in fields:
            continue
        new = folded(key, fields[key])
        span = field_span(block, key)
        if span:
            if block[span[0]:span[1]] != new:
                block[span[0]:span[1]] = new
                changed.append(key)
            continue
        # Insert after why_it_matters and after any prose field that comes before this one.
        anchor = field_span(block, "why_it_matters")
        for earlier in PROSE[:PROSE.index(key)]:
            span = field_span(block, earlier)
            if span:
                anchor = span
        block[anchor[1]:anchor[1]] = new
        changed.append(key)

    if sources:
        span = field_span(block, "sources")
        have = {m.group(1) for line in block[span[0]:span[1]] if (m := re.match(r"\s+url:\s*(\S+)", line))}
        add = []
        for s in sources:
            if s["url"] in have:
                continue
            title = s["title"]
            if re.search(r"[:#'\"]|^\W", title):
                title = '"' + title.replace('"', '\\"') + '"'
            add += [f"    - title: {title}", f"      url: {s['url']}"]
        if add:
            block[span[1]:span[1]] = add
            changed.append(f"+{len(add) // 2} sources")
    return changed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    spec = yaml.safe_load(open(args.spec))
    todo = dict(spec)
    for path in sorted(EVENTS.glob("*.yaml")):
        lines = path.read_text().split("\n")
        starts = [i for i, line in enumerate(lines) if line.startswith("- id: ")] + [len(lines)]
        out, touched = lines[:starts[0]], False
        for a, b in zip(starts, starts[1:]):
            block = lines[a:b]
            ev_id = block[0][len("- id: "):].strip()
            if ev_id in todo:
                entry = todo.pop(ev_id) or {}
                fields = {k: v for k, v in entry.items() if k in PROSE}
                unknown = set(entry) - set(PROSE) - {"sources"}
                if unknown:
                    sys.exit(f"{ev_id}: unknown keys {sorted(unknown)}")
                changed = edit_event(block, fields, entry.get("sources") or [])
                if changed:
                    touched = True
                    print(f"{path.name}: {ev_id}: {', '.join(changed)}")
            out += block
        if touched and not args.dry_run:
            path.write_text("\n".join(out))
    if todo:
        sys.exit(f"not found: {', '.join(todo)}")


if __name__ == "__main__":
    main()
