#!/usr/bin/env python3
"""
Shared pieces of the pages' edit mode (Kalin, 2026-12-18; PLAN, Phase 3, "Edit mode").

Kalin fine-tunes the site by turning on edit mode on any page (?edit, then E toggles it)
and clicking what he wants changed: his own wording, a note for Claude, or both. The
edits collect in a tray in his browser; he copies them into a chat, and
scripts/apply_edits.py writes them into the data. This module holds what the page build
and the apply script must agree on:

- fp(value): a short fingerprint of a field's text as the data holds it. The build puts it
  on every editable piece of a page (data-fp); the apply script recomputes it from the
  data, so an edit made on a page that's older than the data (the live site before an
  upload, say) is caught instead of overwriting newer text.
- the "what changed" list: everything that changed in the data since the current edit
  round began (data/edits/round.json), field by field, with the old text. The build
  writes it to assets/edit-changes.js, and edit mode highlights those pieces on the pages
  so Kalin can review the round where he made his edits. An event added after the round
  began is listed as added; if round.json has a `later_base` commit that already holds
  the event, its changes since that commit are listed too, with the old text (the polish
  pass on the future events, 2026-12-20, was made after they were drafted mid-round).

Run on its own, it prints the current round's changes:

    python3 scripts/edit_mode.py
"""

import difflib
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EDITS = DATA / "edits"
ROUND = EDITS / "round.json"

CURLY = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'})
EMPTY_FP = hashlib.sha1(b"").hexdigest()[:8]     # da39a3ee: a field that isn't there yet

# Readable names for the pieces of a page, as edit mode and the reports call them.
LABELS = {
    "title": "Title", "teaser": "Teaser", "goal": "What they wanted", "cause": "What went wrong",
    "meaning": "Why it mattered", "summary": "Summary", "craft": "Craft", "people": "People",
    "date": "Date", "tier": "Tier", "moments": "Moment", "quote": "Quote", "quote-credit": "Quote credit",
    "image": "Picture", "film": "Video", "doc": "Read more link", "video": "Video", "source": "Source",
    "gallery": "Picture order", "moments-order": "Moment order", "event": "Whole event",
    "section": "Section", "note": "Note", "page": "Page note", "find": "Pictures found",
}
TEXT_FIELDS = ["title", "teaser", "goal", "cause", "meaning", "summary", "craft"]


# ---------------------------------------------------------------- fingerprints

def fp(value):
    """8 hex characters identifying a field's text. Whitespace runs count as one space, so a
    folded YAML block and the same text on one line match. Lists are joined with ", "."""
    if value is None:
        value = ""
    if isinstance(value, (list, tuple)):
        value = ", ".join(str(v) for v in value)
    text = " ".join(str(value).split())
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]


def straighten(text):
    """Curly quotes back to the straight ones the data keeps (the pages show curly ones,
    and phone keyboards type them)."""
    return str(text or "").translate(CURLY)


def same_text(a, b):
    return " ".join(straighten(a).split()) == " ".join(straighten(b).split())


def change_key(ev, f, ident=""):
    """How apply_edits.py records what Kalin changed himself, and how the changes list
    recognises it: event id, piece, and the new text's fingerprint (or a picture's ref, a
    video's id; a leading '-' marks a removed list item)."""
    return f"{ev}|{f}|{ident}"


# ---------------------------------------------------------------- the current round

def load_round():
    if ROUND.exists():
        return json.loads(ROUND.read_text(encoding="utf-8"))
    return None


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def events_at(commit):
    """{id: event} from data/events/*.yaml as they were at a commit, or None if git can't say."""
    names = git("ls-tree", "--name-only", commit, "data/events/")
    if names is None:
        return None
    out = {}
    for name in names.split():
        if name.endswith(".yaml"):
            text = git("show", f"{commit}:{name}")
            for ev in yaml.safe_load(text or "") or []:
                out[ev["id"]] = ev
    return out


def videos_at(commit):
    text = git("show", f"{commit}:data/videos.yaml")
    return (yaml.safe_load(text) or {}) if text is not None else {}


def _shown_media(ev):
    """{ref: item} for the media an event's page can show, in order."""
    return {m["ref"]: m for m in ev.get("media") or [] if m.get("selected") and m.get("url") and m.get("ref")}


def _shown_videos(items):
    from videos import parse_youtube
    out = {}
    for v in items or []:
        if v.get("selected", True) is False:
            continue
        try:
            out[parse_youtube(v["url"])[0]] = v
        except (ValueError, KeyError):
            continue
    return out


def _credit(q):
    bits = [q.get("speaker") or "", q.get("context") or "", q.get("source") or "", q.get("url") or "",
            q.get("note") or "", "featured" if q.get("featured") else ""]
    return " / ".join(b for b in bits if b)


def _list_changes(ev_id, f, old, new):
    """Changes between two lists of strings, item by item (difflib's opcodes)."""
    out = []
    sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        a, b = old[i1:i2], new[j1:j2]
        for k in range(max(len(a), len(b))):
            if k < len(a) and k < len(b):
                out.append({"f": f, "kind": "changed", "old": a[k], "new": b[k], "fp": fp(b[k])})
            elif k < len(b):
                out.append({"f": f, "kind": "added", "old": None, "new": b[k], "fp": fp(b[k])})
            else:
                out.append({"f": f, "kind": "removed", "old": a[k], "new": None, "fp": None, "gone": fp(a[k])})
    return out


def event_changes(old, new):
    """Every displayed difference between two versions of one event."""
    out = []
    for f in TEXT_FIELDS:
        a, b = old.get(f), new.get(f)
        if " ".join(str(a or "").split()) != " ".join(str(b or "").split()):
            out.append({"f": f, "kind": "changed" if a and b else ("added" if b else "removed"),
                        "old": a, "new": b, "fp": fp(b)})
    for f, conv in (("people", lambda v: ", ".join(v or [])), ("date", str), ("tier", str)):
        a, b = conv(old.get(f)), conv(new.get(f))
        if a != b:
            out.append({"f": f, "kind": "changed", "old": a, "new": b, "fp": fp(new.get(f) if f == "people" else b)})
    out += _list_changes(new["id"], "moments", [str(m) for m in old.get("moments") or []],
                         [str(m) for m in new.get("moments") or []])
    oq = {str(q["text"]): q for q in old.get("quotes") or []}
    nq = {str(q["text"]): q for q in new.get("quotes") or []}
    out += _list_changes(new["id"], "quote", list(oq), list(nq))
    # Lists, not sets, from here on: a set's order changes from run to run, and every build
    # then rewrote edit-changes.js with nothing new in it.
    for text in [t for t in nq if t in oq]:
        if _credit(oq[text]) != _credit(nq[text]):
            out.append({"f": "quote-credit", "kind": "changed", "old": _credit(oq[text]),
                        "new": _credit(nq[text]), "fp": fp(text)})
    om, nm = _shown_media(old), _shown_media(new)
    for ref in [r for r in om if r not in nm]:
        out.append({"f": "image", "ref": ref, "kind": "removed", "old": om[ref].get("caption") or ref, "new": None})
    for ref in [r for r in nm if r not in om]:
        out.append({"f": "image", "ref": ref, "kind": "added", "old": None, "new": nm[ref].get("caption") or ref})
    for ref in [r for r in nm if r in om]:
        a, b = om[ref], nm[ref]
        if " ".join(str(a.get("caption") or "").split()) != " ".join(str(b.get("caption") or "").split()):
            out.append({"f": "image", "ref": ref, "kind": "changed", "old": a.get("caption"), "new": b.get("caption"),
                        "what": "caption"})
        for key in ("start", "end") if b.get("type") == "video" else ():
            if str(a.get(key) or "") != str(b.get(key) or ""):
                out.append({"f": "image", "ref": ref, "kind": "changed", "what": key,
                            "old": str(a.get(key) or "") or "(none)", "new": str(b.get(key) or "") or "(none)"})
        if bool(a.get("hero")) != bool(b.get("hero")):
            out.append({"f": "image", "ref": ref, "kind": "changed", "what": "main picture",
                        "old": "main picture" if a.get("hero") else "not the main picture",
                        "new": "main picture" if b.get("hero") else "not the main picture"})
    common = [r for r in om if r in nm]
    if common != [r for r in nm if r in om]:
        out.append({"f": "gallery", "kind": "changed", "old": ", ".join(common),
                    "new": ", ".join(r for r in nm if r in om)})
    return out


def video_changes(old_items, new_items):
    out = []
    ov, nv = _shown_videos(old_items), _shown_videos(new_items)
    for yt in [y for y in ov if y not in nv]:
        out.append({"f": "video", "yt": yt, "kind": "removed", "old": ov[yt].get("caption") or ov[yt].get("title"), "new": None})
    for yt in [y for y in nv if y not in ov]:
        out.append({"f": "video", "yt": yt, "kind": "added", "old": None, "new": nv[yt].get("caption") or nv[yt].get("title")})
    for yt in [y for y in nv if y in ov]:
        a, b = ov[yt], nv[yt]
        for key in ("caption", "start", "end"):
            if str(a.get(key) or "") != str(b.get(key) or ""):
                out.append({"f": "video", "yt": yt, "kind": "changed", "what": key,
                            "old": str(a.get(key) or "") or "(none)", "new": str(b.get(key) or "") or "(none)"})
    order_a = [y for y in ov if y in nv]
    order_b = [y for y in nv if y in ov]
    if order_a != order_b:
        out.append({"f": "video-order", "kind": "changed", "old": ", ".join(order_a), "new": ", ".join(order_b)})
    return out


def changes_since(base, events_now, videos_now, web_ids, kalin_keys=(), later_base=None):
    """The round's changes as a list of dicts, in timeline order. `by` is "kalin" for the
    edits apply_edits.py applied from his batch, "claude" for everything else. An event
    that isn't in `base` is listed as added, plus its changes since `later_base` if that
    commit has it."""
    old_events = events_at(base)
    if old_events is None:
        return None
    later_events = (events_at(later_base) or {}) if later_base else {}
    old_videos = videos_at(base)
    kalin = set(kalin_keys)
    items = []
    for ev in events_now:
        ev_id = ev["id"]
        old = old_events.get(ev_id)
        if old:
            found = event_changes(old, ev)
        else:
            found = [{"f": "event", "kind": "added", "old": None, "new": ev["title"]}]
            if ev_id in later_events:
                found += event_changes(later_events[ev_id], ev)
        found += video_changes(old_videos.get(ev_id), videos_now.get(ev_id))
        for c in found:
            ident = c.get("ref") or c.get("yt") or (("-" + c["gone"]) if c.get("gone") else c.get("fp") or "")
            mine = change_key(ev_id, c["f"], ident) in kalin or (c["f"] in ("tier", "gallery", "video-order")
                                                                and change_key(ev_id, c["f"]) in kalin)
            c.update(ev=ev_id, event=str(ev["title"]), page=(ev_id + "/") if ev_id in web_ids else None,
                     label=LABELS.get(c["f"], c["f"]), by="kalin" if mine else "claude")
            c.pop("gone", None)
            items.append(c)
    ids_now = {ev["id"] for ev in events_now}
    for ev_id in [i for i in old_events if i not in ids_now]:
        items.append({"ev": ev_id, "event": str(old_events[ev_id]["title"]), "page": None, "f": "event",
                      "label": "Whole event", "kind": "removed", "old": ev_id, "new": None, "by": "claude"})
    return items


def write_changes_js(assets, events_now, videos_now, web_ids):
    """assets/edit-changes.js: window.HSF_CHANGES for edit mode. Loaded only in edit mode."""
    rnd = load_round()
    data = None
    if rnd:
        items = changes_since(rnd["base"], events_now, videos_now, set(web_ids), rnd.get("kalin") or [],
                              rnd.get("later_base"))
        if items is not None:
            data = {"round": rnd["id"], "base": rnd["base"][:7], "started": rnd.get("started"), "items": items}
        else:      # a shallow clone (`git clone --depth 1`): it left the pages' list empty on 2026-12-21
            print(f"WARNING: \"What changed\" will be empty: this clone doesn't have the round's first commit, "
                  f"{rnd['base'][:7]}. Run `git fetch --unshallow origin main`, then build again.", file=sys.stderr)
    text = ("// What changed in the data since the current edit round began (scripts/edit_mode.py).\n"
            "// Edit mode highlights these on the pages. Rewritten by every build.\n"
            "window.HSF_CHANGES = " + json.dumps(data, ensure_ascii=False, default=str, indent=None) + ";\n")
    (assets / "edit-changes.js").write_text(text, encoding="utf-8")
    return len(data["items"]) if data else 0


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_text import load_events
    from videos import load_videos
    rnd = load_round()
    if not rnd:
        print("No edit round yet (data/edits/round.json).")
        return
    events = load_events()
    items = changes_since(rnd["base"], events, load_videos(), {e["id"] for e in events}, rnd.get("kalin") or [],
                          rnd.get("later_base"))
    if items is None:
        sys.exit(f"git can't show the round's base commit {rnd['base']}")
    print(f"Round {rnd['id']} (since {rnd['base'][:7]}): {len(items)} changes")
    for c in items:
        print(f"  [{c['by']}] {c['ev']}  {c['label']} {c['kind']}: {str(c['old'])[:60]!r} -> {str(c['new'])[:60]!r}")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
