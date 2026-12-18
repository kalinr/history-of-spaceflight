#!/usr/bin/env python3
"""Write prose fields (teaser, goal, cause, meaning, summary) and led_to links into data/events/*.yaml from a spec, and add sources.

    python3 scripts/set_text.py spec.yaml            # write
    python3 scripts/set_text.py spec.yaml --dry-run  # show what would change

The spec maps event ids to the fields to set:

    1957-10-04-sputnik-1:
      teaser: >-                    # optional; replaces the teaser (move the old text to meaning or moments, never drop it)
        One or two sentences: the most interesting thing about the event.
      goal: >-
        Officially, Sputnik was ...
      cause: ...                    # optional; losses and failures only
      meaning: ...                  # optional; what the event meant, when the teaser is a different hook
      quotes:                       # optional; added to the event's quotes unless the same text is there
        - text: "We're breathing again."
          speaker: Charlie Duke
          context: capcom, just after the landing
          source: NASA, Apollo 11 transcript
          url: https://...          # must also be one of the event's sources (list it under sources)
          featured: true            # optional: listed first under "Voices"
      moments:                      # optional; new human moments, appended to the event's list
        - "Short of silver for solder, members melted down their own spoons."
      led_to:                       # optional; cause and effect (SCHEMA, "Cause and effect"): later events this one led to
        - id: 1958-07-29-nasa-created   # a link to an id already listed is replaced; others are appended
          how: >-
            One or two sentences on how, readable from either event's page.
          source: https://...       # must also be one of the event's sources (list it under sources)
      sources:                      # optional; added to the event's sources unless the URL is there already
        - title: NASA, Korolev, Sputnik, and the International Geophysical Year
          url: https://www.nasa.gov/history/sputnik/siddiqi.html

Why a script instead of loading and dumping the YAML: a dump would reformat every file
(quotes, line wrapping, key order), and the diffs would bury the real change. This edits
only the lines it owns. Prose fields go right after `teaser` (in the order goal, cause,
meaning, summary, whatever is already there), and an existing field of the same name is
replaced in place. Quotes go after the prose fields and before moments; new ones are appended
to an existing list. `led_to` goes after moments, just before sources. Run build_text.py
afterwards; it validates the result.
"""
import argparse
import json
import re
import sys
import textwrap
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
EVENTS = ROOT / "data" / "events"
PROSE = ["teaser", "goal", "cause", "meaning", "summary"]   # the order they appear in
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


QUOTE_ORDER = ["text", "speaker", "context", "source", "url", "note", "featured"]


def scalar(text, force_quotes=False):
    """Plain YAML when that's safe (as the hand-written data does), else double-quoted."""
    if not force_quotes:
        dumped = yaml.safe_dump(text, allow_unicode=True, width=100000).strip()
        if dumped.endswith("\n..."):
            dumped = dumped[:-4].strip()
        if dumped == text:
            return text
    return json.dumps(text, ensure_ascii=False)


def quote_lines(q):
    out = []
    for key in QUOTE_ORDER:
        if q.get(key) in (None, ""):
            continue
        value = "true" if q[key] is True else scalar(str(q[key]), force_quotes=(key == "text"))
        out.append(("    - " if not out else "      ") + f"{key}: {value}")
    return out


def add_quotes(block, quotes):
    span = field_span(block, "quotes")
    if span:
        have = {m.group(1) for line in block[span[0]:span[1]]
                if (m := re.match(r'\s+(?:- )?text:\s*"?(.*?)"?\s*$', line))}
        if any(q.get("featured") for q in quotes):
            # A new featured quote takes over; drop the old flag.
            block[span[0]:span[1]] = [l for l in block[span[0]:span[1]] if l.strip() != "featured: true"]
            span = field_span(block, "quotes")
        new = [l for q in quotes if json.loads(json.dumps(q["text"])) not in have for l in quote_lines(q)]
        block[span[1]:span[1]] = new
        return len([q for q in quotes if q["text"] not in have])
    anchor = field_span(block, "teaser")
    for key in PROSE:
        span = field_span(block, key)
        if span:
            anchor = span
    block[anchor[1]:anchor[1]] = ["  quotes:"] + [l for q in quotes for l in quote_lines(q)]
    return len(quotes)


LINK_ORDER = ["id", "how", "source"]


def link_lines(link):
    """One `led_to` entry: id, a folded `how`, and the source URL."""
    out = [f"    - id: {link['id']}", "      how: >-"]
    out += textwrap.wrap(" ".join(str(link["how"]).split()), WIDTH - 8, initial_indent="        ",
                         subsequent_indent="        ", break_long_words=False, break_on_hyphens=False)
    out.append(f"      source: {link['source']}")
    return out


def entry_spans(block, span):
    """[(start, end, id)] for each `    - id:` entry inside a list field's span."""
    starts = [i for i in range(span[0] + 1, span[1]) if block[i].startswith("    - id: ")]
    ends = starts[1:] + [span[1]]
    return [(a, b, block[a][len("    - id: "):].strip()) for a, b in zip(starts, ends)]


def set_links(block, links):
    """Replace or append `led_to` entries by id. Returns how many changed."""
    span = field_span(block, "led_to")
    changed = 0
    if span:
        for link in links:
            new = link_lines(link)
            span = field_span(block, "led_to")
            match = [e for e in entry_spans(block, span) if e[2] == link["id"]]
            if match:
                a, b, _ = match[0]
                if block[a:b] != new:
                    block[a:b] = new
                    changed += 1
            else:
                block[span[1]:span[1]] = new
                changed += 1
        return changed
    anchor = None
    for key in ["teaser"] + PROSE + ["quotes", "moments"]:
        found = field_span(block, key)
        if found and (anchor is None or found[1] > anchor[1]):
            anchor = found
    block[anchor[1]:anchor[1]] = ["  led_to:"] + [l for link in links for l in link_lines(link)]
    return len(links)


def edit_event(block, fields, sources, quotes=(), moments=(), links=()):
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
        # Insert after the teaser and after any prose field that comes before this one.
        anchor = field_span(block, "teaser")
        for earlier in PROSE[:PROSE.index(key)]:
            span = field_span(block, earlier)
            if span:
                anchor = span
        block[anchor[1]:anchor[1]] = new
        changed.append(key)

    if quotes:
        n = add_quotes(block, quotes)
        if n:
            changed.append(f"+{n} quotes")

    if moments:
        span = field_span(block, "moments")
        lines = ["    - " + json.dumps(m, ensure_ascii=False) for m in moments]
        if span:
            have = "\n".join(block[span[0]:span[1]])
            lines = [l for l, m in zip(lines, moments) if json.dumps(m, ensure_ascii=False) not in have]
            block[span[1]:span[1]] = lines
        else:
            anchor = field_span(block, "quotes") or field_span(block, "teaser")
            for key in PROSE:
                span = field_span(block, key)
                if span and span[1] > anchor[1]:
                    anchor = span
            block[anchor[1]:anchor[1]] = ["  moments:"] + lines
        if lines:
            changed.append(f"+{len(lines)} moments")

    if links:
        n = set_links(block, links)
        if n:
            changed.append(f"{n} led_to")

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
                unknown = set(entry) - set(PROSE) - {"sources", "quotes", "moments", "led_to"}
                if unknown:
                    sys.exit(f"{ev_id}: unknown keys {sorted(unknown)}")
                changed = edit_event(block, fields, entry.get("sources") or [], entry.get("quotes") or [],
                                     entry.get("moments") or [], entry.get("led_to") or [])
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
