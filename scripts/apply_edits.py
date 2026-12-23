#!/usr/bin/env python3
"""
Apply a batch of edits from the pages' edit mode to the data (Kalin, 2026-12-18; PLAN,
Phase 3, "Edit mode").

    python3 scripts/apply_edits.py batch.json              # apply what it can; list the rest for Claude
    python3 scripts/apply_edits.py batch.json --dry-run    # say what would happen; change nothing
    python3 scripts/apply_edits.py batch.json --continue   # a follow-up batch in the same round

The batch is what edit mode's "Copy for Claude" puts on the clipboard (one line of text,
then JSON) or what "Save as file" downloads. Save a pasted batch to a file as it is; the
line of text in front is skipped.

What it applies itself, editing only the lines concerned (like set_text.py), so the YAML
diff shows exactly what changed:
- Kalin's wording for a title, teaser, "What they wanted", "What went wrong", "Why it
  mattered" (also adding one that isn't there yet), craft, a moment, a quote's text, a
  picture's, film's or link's caption, and a video's caption
- removing a moment, a quote, a picture (selected: false) or a video (selected: false)
- the main picture (hero), the order of the pictures and of the moments
- a video's start and stop times, an event's tier
- new moments (appended; Claude then checks them and adds a source)
- a shot to find that Kalin marked "not needed" (its `wanted` item goes; Git keeps it)

Links Kalin pasted under "Find pictures" (Kalin, 2026-12-21) need credits, licenses and
captions, so they're left for Claude with the commands to run: finds_to_spec.py reads them
straight from the saved batch.

What it leaves for Claude, as a checklist in the round's report: every "Ask Claude" note,
notes on anything else on a page (design included), wording for pieces it doesn't write
(people, date, quote credits, sources, the summary), emptied fields, "make it a rule"
(VISION gets the rule, then a sweep), and conflicts.

A conflict is an edit made on a page that's older than the data: each piece carries a
fingerprint of its text as it was when the page was built (scripts/edit_mode.py), and if
the data has changed since, the edit isn't applied; the report shows the page's text, the
data's and Kalin's, for Claude to merge (or ask). An edit that's already in the data (the
same batch applied twice) is skipped.

Every run also:
- saves the batch in data/edits/batches/ (the record of what Kalin asked for);
- starts a new edit round (data/edits/round.json, with the commit it started from) unless
  --continue is given or the batch is from Claude. The pages' "What changed" view shows
  everything that changed in the data since that commit;
- appends its report to data/edits/rounds/<round>.md, with the checklist;
- validates the data (build_text.py's checks, and the videos check) and puts every file
  back if anything fails.

Claude's own fixes can go through here too: a batch with "from": "claude" and the same
entries (ev, f, fp, text ...) continues the round.

Then: work through the checklist, run build_text.py --check, commit and push. GitHub builds the
pages (CLAUDE.md, "Several chats at once").
"""

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_text import DATA, load_events, load_yaml, validate  # noqa: E402
from edit_mode import EDITS, EMPTY_FP, LABELS, ROUND, change_key, fp, git, same_text, straighten  # noqa: E402
from selection import load_outputs  # noqa: E402
from set_text import edit_event, field_span, scalar  # noqa: E402
from videos import VIDEOS, check_videos, load_videos, parse_youtube, seconds  # noqa: E402

EVENTS = DATA / "events"
FORMAT = "hsf-edits/1"
TEXT = ["title", "teaser", "goal", "cause", "meaning", "craft"]
BY_HAND = {"summary", "people", "date", "quote-credit", "source"}     # wording Claude applies by hand
TIERS = {6: "book", 5: "video", 4: "PDF", 3: "web", 2: "text", 1: "tweets", 0: "not used"}


# ---------------------------------------------------------------- text

def one_line(text):
    return " ".join(straighten(text).split())


def prose(text):
    """Kalin's wording as the data keeps it: straight quotes, paragraphs kept, spaces tidied."""
    paras = [" ".join(p.split()) for p in straighten(text).replace("\r", "").split("\n\n")]
    return "\n\n".join(p for p in paras if p)


def clock(sec):
    h, rest = divmod(int(sec), 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def short(text, n=110):
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[: n - 1] + "…"


# ---------------------------------------------------------------- YAML, line by line

def items(block, key, item_indent=4, span=None):
    """[(start, end, end_without_trailing_blanks, value)] for the items of a list field."""
    span = span or field_span(block, key)
    if not span:
        return []
    prefix = " " * item_indent + "- "
    starts = [j for j in range(span[0] + 1, span[1]) if block[j].startswith(prefix)]
    out = []
    for a, b in zip(starts, starts[1:] + [span[1]]):
        c = b
        while c > a + 1 and not block[c - 1].strip():
            c -= 1
        value = yaml.safe_load("\n".join(line[item_indent:] for line in block[a:c]))[0]
        out.append((a, b, c, value))
    return out


def key_span(block, a, c, key, indent):
    """(start, end) of `key:` inside the list item block[a:c] (keys at `indent` spaces; the
    item's first line has `- key:` two spaces in)."""
    for j in range(a, c):
        line = block[j]
        if line.startswith(" " * indent + key + ":") or (j == a and line.startswith(" " * (indent - 2) + "- " + key + ":")):
            k = j + 1
            while k < c and block[k].startswith(" " * (indent + 2)):
                k += 1
            return j, k
    return None


def set_key(block, item, key, value, indent, before=()):
    """Set (or add) `key: value` in a list item; value None removes the key."""
    a, _, c, _ = item
    span = key_span(block, a, c, key, indent)
    if span:
        first = block[span[0]]
        prefix = first[: len(first) - len(first.lstrip())] + ("- " if first.lstrip().startswith("- ") else "")
        block[span[0]:span[1]] = [] if value is None else [f"{prefix}{key}: {value}"]
        return
    if value is None:
        return
    at = c
    for other in before:
        s = key_span(block, a, c, other, indent)
        if s:
            at = min(at, s[0]) if s[0] > a else at
    block[at:at] = [" " * indent + f"{key}: {value}"]


def drop_empty_list(block, key):
    span = field_span(block, key)
    if span and span[1] == span[0] + 1 and block[span[0]].strip() == f"{key}:":
        del block[span[0]]


class EventFile:
    """One data/events/*.yaml split into event blocks (lists of lines) that can be edited in place."""

    def __init__(self, path):
        self.path = path
        self.original = path.read_text(encoding="utf-8")
        lines = self.original.split("\n")
        starts = [i for i, line in enumerate(lines) if line.startswith("- id: ")] + [len(lines)]
        self.head = lines[: starts[0]]
        self.blocks = {}
        self.order = []
        for a, b in zip(starts, starts[1:]):
            ev_id = lines[a][len("- id: "):].strip()
            self.blocks[ev_id] = lines[a:b]
            self.order.append(ev_id)

    def text(self):
        return "\n".join(self.head + [line for ev_id in self.order for line in self.blocks[ev_id]])


class VideoFile:
    """data/videos.yaml: event ids at the left margin, their videos as `  - url:` items."""

    def __init__(self):
        self.path = VIDEOS
        self.original = VIDEOS.read_text(encoding="utf-8") if VIDEOS.exists() else ""
        self.lines = self.original.split("\n")

    def section(self, ev_id):
        for i, line in enumerate(self.lines):
            if line.startswith(f"{ev_id}:"):
                j = i + 1
                while j < len(self.lines) and (not self.lines[j].strip() or self.lines[j].startswith(" ")):
                    j += 1
                return i, j
        return None

    def items(self, ev_id):
        span = self.section(ev_id)
        return items(self.lines, None, item_indent=2, span=span) if span else []

    def text(self):
        return "\n".join(self.lines)


# ---------------------------------------------------------------- applying a batch

class Batch:
    def __init__(self, dry_run, who="Kalin"):
        self.dry_run = dry_run
        self.who = who           # whose wording this batch carries, for the report
        self.files = {p: EventFile(p) for p in sorted(EVENTS.glob("*.yaml"))}
        self.where = {ev_id: f for f in self.files.values() for ev_id in f.blocks}
        self.videos = VideoFile()
        self.applied, self.already, self.conflicts, self.todo, self.rules = [], [], [], [], []
        self.kalin = []          # change keys of what this batch changed (edit_mode.change_key)
        self.touched = set()

    # -------------------------------------------------- helpers

    def block(self, ev_id):
        f = self.where.get(ev_id)
        return f.blocks[ev_id] if f else None

    def parsed(self, ev_id):
        return yaml.safe_load("\n".join(self.block(ev_id)))[0]

    def did(self, e, what, key):
        self.applied.append((e, what))
        self.kalin.append(key)
        if e.get("ev") in self.where:
            self.touched.add(self.where[e["ev"]].path)

    def conflict(self, e, now, why="the data changed after the page was built"):
        self.conflicts.append((e, now, why))

    def leave(self, e, kind, detail=""):
        self.todo.append((e, kind, detail))

    # -------------------------------------------------- one edit

    def apply(self, e):
        f, ev = e.get("f"), e.get("ev")
        if e.get("rule"):
            self.rules.append(e)
        if f in ("note", "page") or not ev:
            self.leave(e, "note")
            return
        if self.block(ev) is None:
            self.conflict(e, None, f"there's no event {ev} in the data")
            return
        if f == "find":
            self.find_shot(e)
            return
        handler = {
            **{k: self.text_field for k in TEXT},
            "moments": self.moment, "quote": self.quote,
            "image": self.media, "film": self.media, "doc": self.media,
            "gallery": self.order, "moments-order": self.order,
            "video": self.video, "event": self.event, "add-moment": self.add_moment,
        }.get(f)
        if handler:
            handler(e)
        elif e.get("text") is not None and f in BY_HAND:
            self.leave(e, "wording")
        if e.get("ask"):
            self.leave(e, "ask")
        elif f == "section" and not e.get("rule"):
            self.leave(e, "ask")

    def text_field(self, e):
        f, ev = e["f"], e["ev"]
        if e.get("text") is None:
            return
        new = one_line(e["text"]) if f in ("title", "craft") else prose(e["text"])
        cur = self.parsed(ev).get(f)
        if not new:
            if cur:
                self.leave(e, "emptied")
            return
        if same_text(cur, new):
            self.already.append(e)
            return
        if fp(cur) != e.get("fp"):
            self.conflict(e, cur)
            return
        block = self.block(ev)
        if f in ("title", "craft"):
            span = field_span(block, f) or (lambda t: (t[1], t[1]))(field_span(block, "title"))
            block[span[0]:span[1]] = [f"  {f}: {scalar(new)}"]
        else:
            edit_event(block, {f: new}, [])
        self.did(e, f"{self.who}'s wording" if cur else f"added, {self.who}'s wording", change_key(ev, f, fp(new)))

    def find_item(self, e, key, field, attr=None):
        """The list item an edit points at: by fingerprint (moments, quotes) or by ref."""
        for it in items(self.block(e["ev"]), key):
            value = it[3]
            if attr == "ref" and isinstance(value, dict) and value.get("ref") == e.get("ref"):
                return it
            if attr is None and fp(value if field is None else value.get(field)) == e.get("fp"):
                return it
        return None

    def moment(self, e):
        ev, block = e["ev"], self.block(e["ev"])
        it = self.find_item(e, "moments", None)
        if it is None:
            have = [v for *_, v in items(block, "moments")]
            if e.get("text") is not None and any(same_text(v, e["text"]) for v in have):
                self.already.append(e)
            elif e.get("remove") or e.get("text") is not None:
                self.conflict(e, None, "that moment isn't in the data any more (changed or removed since the page was built)")
            return
        a, b, c, old = it
        if e.get("remove"):
            del block[a:b]
            drop_empty_list(block, "moments")
            self.did(e, "removed", change_key(ev, "moments", "-" + fp(old)))
            return
        if e.get("text") is not None:
            new = one_line(e["text"])
            if not new:
                self.leave(e, "emptied")
                return
            block[a:c] = ["    - " + json.dumps(new, ensure_ascii=False)]
            self.did(e, f"{self.who}'s wording", change_key(ev, "moments", fp(new)))

    def quote(self, e):
        ev, block = e["ev"], self.block(e["ev"])
        it = self.find_item(e, "quotes", "text")
        if it is None:
            have = [v.get("text") for *_, v in items(block, "quotes")]
            if e.get("text") is not None and any(same_text(v, e["text"]) for v in have):
                self.already.append(e)
            elif e.get("remove") or e.get("text") is not None:
                self.conflict(e, None, "that quote isn't in the data any more")
            return
        a, b, c, old = it
        if e.get("remove"):
            del block[a:b]
            drop_empty_list(block, "quotes")
            self.did(e, "removed", change_key(ev, "quote", "-" + fp(old.get("text"))))
            return
        if e.get("text") is not None:
            new = one_line(e["text"])
            if not new:
                self.leave(e, "emptied")
                return
            set_key(block, it, "text", json.dumps(new, ensure_ascii=False), 6)
            self.did(e, f"{self.who}'s wording", change_key(ev, "quote", fp(new)))
            self.leave(e, "check-quote")

    def media(self, e):
        ev = e["ev"]
        it = self.find_item(e, "media", None, attr="ref")
        if it is None:
            self.conflict(e, None, f"there's no media item {e.get('ref')!r} on this event any more")
            return
        block, what = self.block(ev), []
        if e.get("text") is not None:
            new = one_line(e["text"])
            cur = it[3].get("caption")
            if same_text(cur, new):
                self.already.append(e)
            elif fp(cur) != e.get("fp"):
                self.conflict(e, cur)
            else:
                set_key(block, it, "caption", scalar(new) if new else None, 6, before=("note", "hero", "selected"))
                what.append(f"caption, {self.who}'s wording")
        for key in ("start", "end"):        # a film's times, like a YouTube video's
            if e.get(key) is None:
                continue
            raw = str(e[key]).strip()
            try:
                sec = seconds(raw) if raw else None
            except ValueError:
                self.conflict(e, None, f"can't read {raw!r} as a {key} time (use m:ss or h:mm:ss)")
                continue
            it = self.find_item(e, "media", None, attr="ref")
            set_key(block, it, key, None if sec is None else f'"{clock(sec)}"', 6,
                    before=("end", "still", "caption", "note", "selected") if key == "start" else ("still", "caption", "note", "selected"))
            what.append(f"{key} {clock(sec) if sec is not None else 'removed'}")
        if e.get("remove"):
            it = self.find_item(e, "media", None, attr="ref")
            set_key(block, it, "selected", "false", 6)
            what.append("removed from the page (selected: false)")
        if e.get("hero"):
            while True:      # one hero per event: take the flag off any other item
                other = next((o for o in items(block, "media") if o[3].get("hero") and o[3].get("ref") != e.get("ref")), None)
                if not other:
                    break
                set_key(block, other, "hero", None, 6)
            it = self.find_item(e, "media", None, attr="ref")
            set_key(block, it, "hero", "true", 6, before=("selected",))
            what.append("made the main picture")
        if what:
            self.did(e, "; ".join(what), change_key(ev, "image", e.get("ref")))

    def find_shot(self, e):
        """Under a shot to find (or, with no ref, for the event): links to pictures, a note, or "not needed"."""
        ev = e["ev"]
        if e.get("links") or e.get("ask"):
            self.leave(e, "find")
            if e.get("links") and e.get("ref"):
                self.kalin.append(change_key(ev, "image", e["ref"]))     # once filled, it shows as his
        if e.get("remove"):
            it = self.find_item(e, "media", None, attr="ref")
            if it is None:
                self.already.append(e)
            elif it[3].get("url") or not it[3].get("wanted"):
                self.conflict(e, None, "that shot has been found since the page was built")
            else:
                block = self.block(ev)
                del block[it[0]:it[1]]
                drop_empty_list(block, "media")
                self.did(e, f"taken off the shots to find: \"{short(it[3]['wanted'], 80)}\"", change_key(ev, "find", e.get("ref")))

    def order(self, e):
        ev, block = e["ev"], self.block(e["ev"])
        key = "media" if e["f"] == "gallery" else "moments"
        its = items(block, key)
        ident = (lambda v: v.get("ref")) if key == "media" else fp
        index = {ident(v): k for k, (*_, v) in enumerate(its)}
        want = e.get("order") or []
        missing = [x for x in want if x not in index]
        if missing:
            self.conflict(e, None, f"{len(missing)} of the {'pictures' if key == 'media' else 'moments'} in the new order aren't on the event any more")
            return
        current = [ident(v) for *_, v in its if ident(v) in want]
        if current == want:
            self.already.append(e)
            return
        chunks = {ident(v): block[a:b] for a, b, c, v in its}
        queue = iter(want)
        rebuilt = []
        for a, b, c, v in its:
            rebuilt += chunks[next(queue)] if ident(v) in want else block[a:b]
        block[its[0][0]:its[-1][1]] = rebuilt
        self.did(e, "new order", change_key(ev, "gallery" if key == "media" else "moments-order"))

    def video(self, e):
        ev = e["ev"]
        vf = self.videos
        found = None
        for it in vf.items(ev):
            try:
                if parse_youtube(it[3].get("url"))[0] == e.get("yt"):
                    found = it
            except ValueError:
                continue
        if not found:
            self.conflict(e, None, f"video {e.get('yt')} isn't listed for this event any more")
            return
        what = []
        if e.get("text") is not None:
            new = one_line(e["text"])
            cur = found[3].get("caption")
            if same_text(cur, new):
                self.already.append(e)
            elif fp(cur) != e.get("fp"):
                self.conflict(e, cur)
            else:
                set_key(vf.lines, found, "caption", json.dumps(new, ensure_ascii=False) if new else None, 4,
                        before=("start", "end", "duration", "published", "kind", "picked_by", "note", "selected"))
                what.append(f"caption, {self.who}'s wording")
        for key, later in (("start", ("end", "duration", "published", "kind", "picked_by", "note", "selected")),
                           ("end", ("duration", "published", "kind", "picked_by", "note", "selected"))):
            if e.get(key) is None:
                continue
            raw = str(e[key]).strip()
            try:
                sec = seconds(raw) if raw else None
            except ValueError:
                self.conflict(e, None, f"can't read {raw!r} as a {key} time (use m:ss or h:mm:ss)")
                continue
            found = self.refind_video(ev, e.get("yt"))
            set_key(vf.lines, found, key, None if sec is None else f'"{clock(sec)}"', 4, before=later)
            what.append(f"{key} {clock(sec) if sec is not None else 'removed'}")
        if e.get("remove"):
            found = self.refind_video(ev, e.get("yt"))
            set_key(vf.lines, found, "selected", "false", 4)
            what.append("removed from the page (selected: false)")
        if what:
            self.did(e, "; ".join(what), change_key(ev, "video", e.get("yt")))
            self.touched.add(vf.path)

    def refind_video(self, ev, yt):
        for it in self.videos.items(ev):
            try:
                if parse_youtube(it[3].get("url"))[0] == yt:
                    return it
            except ValueError:
                pass
        return None

    def event(self, e):
        ev = e["ev"]
        if e.get("tier") is None:
            return
        tier = int(e["tier"])
        if tier not in TIERS:
            self.conflict(e, None, f"tier {tier} isn't 0-6")
            return
        block = self.block(ev)
        old = self.parsed(ev).get("tier")
        if old == tier:
            self.already.append(e)
            return
        span = field_span(block, "tier")
        block[span[0]:span[1]] = [f"  tier: {tier}"]
        self.did(e, f"tier {old} → {tier} ({TIERS[tier]})" + (" — leaves the web" if old >= 3 > tier else ""),
                 change_key(ev, "tier"))
        if tier == 0:
            self.leave(e, "tier0")

    def add_moment(self, e):
        ev, text = e["ev"], one_line(e.get("add") or "")
        if not text:
            return
        if any(same_text(v, text) for *_, v in items(self.block(ev), "moments")):
            self.already.append(e)
            return
        edit_event(self.block(ev), {}, [], [], [text])
        self.did(e, "new moment added", change_key(ev, "moments", fp(text)))
        self.leave(e, "new-moment")

    # -------------------------------------------------- writing

    def write(self):
        changed = []
        for f in self.files.values():
            text = f.text()
            if text != f.original:
                changed.append((f.path, f.original, text))
        if self.videos.text() != self.videos.original:
            changed.append((self.videos.path, self.videos.original, self.videos.text()))
        if self.dry_run or not changed:
            return changed, []
        for path, _, text in changed:
            path.write_text(text, encoding="utf-8")
        events = load_events()
        problems = validate(events, load_yaml(DATA / "actors.yaml"), load_yaml(DATA / "threads.yaml"), load_outputs())
        problems += check_videos(load_videos(), events)
        if problems:
            for path, original, _ in changed:
                path.write_text(original, encoding="utf-8")
        return changed, problems


# ---------------------------------------------------------------- the report

def where(e):
    ev = e.get("ev")
    title = e.get("event") or ev or ""
    name = f"**{short(title, 70)}**" if title else "**(no event)**"
    return f"{name} ({ev})" if ev and ev != title else name


def piece(e):
    label = e.get("label") or LABELS.get(e.get("f"), e.get("f"))
    if e.get("f") == "section":
        label = f"Section: {e.get('s')}"
    if e.get("f") == "note":
        label = f"Note on {e.get('element', 'an element')} \"{short(e.get('snippet'), 60)}\" on page `{e.get('page') or '(timeline)'}` (`{e.get('selector')}`)"
    if e.get("f") == "page":
        label = f"Note on page `{e.get('page') or '(timeline)'}`"
    if e.get("ref"):
        label += f" `{e['ref']}`"
    if e.get("yt"):
        label += f" (YouTube {e['yt']})"
    return label


def todo_line(e, kind, detail):
    was = f" Now: \"{short(e.get('was'), 160)}\"." if e.get("was") else ""
    if kind == "ask":
        text = f"Kalin asks: \"{e['ask']}\"" if e.get("ask") else "Kalin flagged this section."
        if e.get("text") is not None:
            text += f" (after his own wording: \"{short(e['text'], 160)}\")"
        return f"{where(e)}, {piece(e)}.{was} {text}"
    if kind == "note":
        bits = []
        if e.get("ask"):
            bits.append(f"Kalin asks: \"{e['ask']}\"")
        if e.get("text"):
            bits.append(f"his wording: \"{e['text']}\"")
        return f"{where(e) + ', ' if e.get('ev') else ''}{piece(e)}. {'; '.join(bits) or '(no text)'}"
    if kind == "wording":
        return f"{where(e)}, {piece(e)}: apply Kalin's wording by hand: \"{e['text']}\".{was}"
    if kind == "emptied":
        return f"{where(e)}, {piece(e)}: Kalin emptied it. Remove it, keeping anything worth keeping (notes, or meaning for a teaser).{was}"
    if kind == "check-quote":
        return f"{where(e)}, {piece(e)}: Kalin reworded a quote. Check it still matches the source (shorten with … rather than paraphrase)."
    if kind == "new-moment":
        src = f" He gave this source: {e['source']}" if e.get("source") else " No source given."
        return f"{where(e)}: Kalin added a moment: \"{e['add']}\". Check it and add a source.{src}"
    if kind == "find":
        shot = f" for \"{short(e.get('was'), 100)}\" (`{e['ref']}`)" if e.get("ref") else ""
        got = f"Kalin found {len(e['links'])} picture{'s' if len(e['links']) != 1 else ''}{shot}: {' '.join(e['links'])}" if e.get("links") else f"About the shots to find{shot}."
        return f"{where(e)}: {got}" + (f" His note: \"{e['ask']}\"" if e.get("ask") else "")
    if kind == "tier0":
        return f"{where(e)}: Kalin set tier 0. Add a one-line reason in `notes`."
    if kind == "conflict":
        return detail
    return f"{where(e)}, {piece(e)}: {detail}"


def report(batch, meta, b, changed, problems):
    pages = {e.get("page") for e in batch}
    lines = [f"## Batch {meta['name']}: {len(batch)} edits on {len(pages)} page{'s' if len(pages) != 1 else ''} "
             f"(from {meta.get('from', 'pages')}{', dry run' if b.dry_run else ''})", ""]
    if problems:
        lines += ["**Not applied: the data failed its checks afterwards, so every file was put back.**", ""]
        lines += [f"- {p}" for p in problems[:30]] + [""]
    lines.append(f"Applied ({len(b.applied)}):")
    lines += [f"- {where(e)}, {piece(e)}: {what}" + (f" → \"{short(e['text'], 120)}\"" if e.get("text") and "wording" in what else "")
              for e, what in b.applied] or ["- nothing"]
    if b.already:
        lines += ["", f"Already in the data ({len(b.already)}): " + "; ".join(f"{e.get('ev')} {piece(e)}" for e in b.already)]
    if b.conflicts:
        lines += ["", f"Couldn't apply ({len(b.conflicts)}):"]
        for e, now, why in b.conflicts:
            bits = [f"- [ ] {where(e)}, {piece(e)}: {why}."]
            if e.get("was"):
                bits.append(f"  - The page showed: \"{short(e['was'], 300)}\"")
            if now is not None:
                bits.append(f"  - The data now says: \"{short(now, 300)}\"")
            if e.get("text") is not None:
                bits.append(f"  - {b.who}'s wording: \"{short(e['text'], 300)}\"")
            lines += bits
    lines += ["", f"For Claude ({len(b.todo)}):"]
    lines += [f"- [ ] {todo_line(e, kind, detail)}" for e, kind, detail in b.todo] or ["- nothing"]
    if any(kind == "find" and e.get("links") for e, kind, _ in b.todo):
        lines += ["", "To bring the pictures in (PLAN, Phase 3, \"Finding pictures in edit mode\"):",
                  f"`python3 scripts/finds_to_spec.py data/edits/batches/{meta['name']}.json > /tmp/spec.yaml`, rewrite the captions "
                  "and check the subjects, then `python3 scripts/media_add.py /tmp/spec.yaml --append`, `build_text.py --check` "
                  "and `fetch_media.py --ids ...`, and commit the new pictures (CLAUDE.md, \"Several chats at once\")."]
    if b.rules:
        lines += ["", f"Rules to add to VISION, then sweep the timeline ({len(b.rules)}):"]
        lines += [f"- [ ] From {where(e)}, {piece(e)}: " +
                  "; ".join(x for x in (f"his wording \"{short(e.get('text'), 140)}\"" if e.get("text") else "",
                                        f"\"{e['ask']}\"" if e.get("ask") else "") if x) +
                  (f" (was \"{short(e.get('was'), 140)}\")" if e.get("was") else "") for e in b.rules]
    lines += ["", "Files: " + (", ".join(str(p.relative_to(DATA.parent)) for p, *_ in changed) or "none"), ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- main

def read_batch(path):
    text = Path(path).read_text(encoding="utf-8")
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        sys.exit("No JSON in that file. It should be what edit mode's Copy for Claude gives.")
    data = json.loads(text[start:end + 1])
    if data.get("format") != FORMAT:
        sys.exit(f"Unknown format {data.get('format')!r} (expected {FORMAT}).")
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("batch")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--continue", dest="cont", action="store_true", help="add to the current round")
    args = ap.parse_args()

    data = read_batch(args.batch)
    edits = data.get("edits") or []
    made = data.get("made") or dt.datetime.now(dt.timezone.utc).isoformat()
    try:
        stamp = dt.datetime.fromisoformat(made.replace("Z", "+00:00")).strftime("%Y-%m-%d-%H%M%S")
    except ValueError:
        stamp = dt.datetime.now().strftime("%Y-%m-%d-%H%M%S")
    source = data.get("from", "pages")
    name = f"{stamp}-{source}"

    b = Batch(args.dry_run, "Claude" if source == "claude" else "Kalin")
    for e in edits:
        b.apply(e)
    changed, problems = b.write()

    # The round: a new one for a batch from the pages, unless told to continue.
    rnd = json.loads(ROUND.read_text()) if ROUND.exists() else None
    new_round = not (args.cont or source == "claude") or rnd is None
    if new_round:
        head = (git("rev-parse", "HEAD") or "").strip()
        dirty = git("status", "--porcelain", "data/events", "data/videos.yaml")
        rnd = {"id": stamp, "base": head, "started": made, "batches": [], "kalin": []}
        if dirty and dirty.strip() and not args.dry_run:
            print("Note: data/ had uncommitted changes before this batch; they'll show as part of this round.")
    rnd["batches"].append(name)
    if source == "pages":
        rnd["kalin"] = sorted(set(rnd.get("kalin") or []) | set(b.kalin))

    text = report(edits, {"name": name, "from": source}, b, changed, problems)
    print(text)
    if args.dry_run:
        print("(dry run: nothing written)")
        return
    if problems:
        sys.exit(1)
    (EDITS / "batches").mkdir(parents=True, exist_ok=True)
    (EDITS / "rounds").mkdir(parents=True, exist_ok=True)
    batch_file = EDITS / "batches" / f"{name}.json"
    batch_file.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ROUND.write_text(json.dumps(rnd, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    rep = EDITS / "rounds" / f"{rnd['id']}.md"
    if not rep.exists():
        rep.write_text(f"# Edit round {rnd['id']}\n\nStarted from commit `{rnd['base'][:7]}`. "
                       "The checklists are Claude's to work through (tick each with what was done); "
                       "anything only Kalin can settle also goes in docs/notes/open-questions.md.\n\n", encoding="utf-8")
    with rep.open("a", encoding="utf-8") as fh:
        fh.write(text + "\n")
    print(f"Saved {batch_file.relative_to(DATA.parent)}; report in {rep.relative_to(DATA.parent)}.")
    print("Next: the checklist, then build_text.py --check, then commit and push. GitHub builds the pages (CLAUDE.md).")


if __name__ == "__main__":
    main()
