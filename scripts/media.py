"""
Shared helpers for each event's `media` list (SCHEMA.md, "Media items").

- validate_media(): the checks build_text.py runs on every event.
- render_media() / replace_media_block() / set_item_fields(): line-level edits to the
  event YAML, so a script can write or update media without reformatting the rest of
  the file (the same approach review_sheet.py takes for tiers).
"""

import json
import re

TYPES = {"image", "video", "audio", "document"}  # document: a page to read (a transcript, a journal), linked
SUBJECTS = {"people", "craft", "earth", "space", "place", "other"}
LICENSE_RE = re.compile(
    r"^(public-domain|CC0|no-known-restrictions|restricted|unknown|KOGL-1|GODL-India|Attribution|ESA-standard|GPL-2\.0|"
    r"CC-BY(-SA)?(-NC)?(-ND)?-\d\.\d(-IGO)?)$")

# Order fields are written in. Anything else goes after these, before `selected`.
FIELD_ORDER = ["ref", "type", "subject", "wanted", "where", "url", "source_page", "credit",
               "license", "license_note", "width", "height", "duration", "start", "end", "still", "caption", "note",
               "hero", "selected"]


def is_free(license_):
    """True when no permission is needed for any use, the at-cost book and forks included."""
    # KOGL-1 and GODL-India are Korea's and India's attribution-only government licenses;
    # Attribution is an owner's own "use it, but credit us" (Jodrell Bank);
    # the GPL allows any use that keeps the license.
    # ESA-standard (ESA's own terms) is left out: anything sold needs ESA's written permission, as with -NC.
    return license_ in ("public-domain", "CC0", "no-known-restrictions", "KOGL-1", "GODL-India",
                        "Attribution", "GPL-2.0") or (
        license_.startswith("CC-BY") and "-NC" not in license_ and "-ND" not in license_)


def validate_media(ev, where):
    problems = []
    media = ev.get("media", [])
    if media in (None, []):
        return problems
    if not isinstance(media, list):
        return [f"{where}: media must be a list"]
    refs = set()
    heroes = 0
    for i, m in enumerate(media):
        at = f"{where}: media[{i}] {m.get('ref', '')}".rstrip()
        if not isinstance(m, dict):
            problems.append(f"{at}: not a mapping")
            continue
        ref = m.get("ref")
        if not ref:
            problems.append(f"{at}: missing ref")
        elif ref in refs:
            problems.append(f"{at}: duplicate ref")
        refs.add(ref)
        if m.get("type") not in TYPES:
            problems.append(f"{at}: type must be one of {sorted(TYPES)}")
        if m.get("subject") not in SUBJECTS:
            problems.append(f"{at}: subject must be one of {sorted(SUBJECTS)}")
        has_url, has_wanted = bool(m.get("url")), bool(m.get("wanted"))
        if not has_url and not has_wanted:
            problems.append(f"{at}: needs a url, or a wanted description")
        if has_url and m.get("type") == "document":
            if not m.get("credit"):
                problems.append(f"{at}: missing credit (who publishes the page)")
        elif has_url:
            for field in ("credit", "license", "source_page"):  # width/height can wait when a host can't be reached
                if not m.get(field):
                    problems.append(f"{at}: missing {field}")
            if m.get("license") and not LICENSE_RE.match(str(m["license"])):
                problems.append(f"{at}: unknown license {m['license']!r} (see SCHEMA.md)")
            for field in ("width", "height"):
                if field in m and not isinstance(m[field], int):
                    problems.append(f"{at}: {field} must be the published pixel size")
        if has_wanted and not m.get("where"):
            problems.append(f"{at}: a wanted item needs a where")
        if not isinstance(m.get("selected", False), bool):
            problems.append(f"{at}: selected must be true or false")
        heroes += bool(m.get("hero"))
    if heroes > 1:
        problems.append(f"{where}: more than one media item has hero: true")
    return problems


# ---------------------------------------------------------------- writing YAML by lines

def scalar(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    s = str(v)
    if _plain_ok(s):
        return s
    return json.dumps(s, ensure_ascii=False)  # JSON strings are valid YAML


def _plain_ok(s):
    """Whether a string can be written unquoted and still read back as the same string."""
    import yaml
    if not s or s != s.strip() or "\n" in s or s[0] in "!&*-?{}[]|>%@`\"',#" \
            or ": " in s or " #" in s or s.endswith(":"):
        return False
    try:
        return yaml.safe_load(s) == s
    except yaml.YAMLError:
        return False


def render_item(m, indent="    "):
    keys = [k for k in FIELD_ORDER if k in m and m[k] not in (None, "")]
    extra = [k for k in m if k not in FIELD_ORDER and not k.startswith("_") and m[k] not in (None, "")]
    keys = keys[:-1] + extra + keys[-1:] if keys and keys[-1] == "selected" else keys + extra
    lines = []
    for j, k in enumerate(keys):
        lead = indent + ("- " if j == 0 else "  ")
        lines.append(f"{lead}{k}: {scalar(m[k])}")
    return lines


def render_media(items):
    out = ["  media:"]
    for m in items:
        out += render_item(m)
    return out


def event_span(lines, event_id):
    """(start, end) line indexes of an event block: its `- id:` line up to the next one."""
    start = next((i for i, l in enumerate(lines) if l.rstrip() == f"- id: {event_id}"), None)
    if start is None:
        raise KeyError(event_id)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("- id:")), len(lines))
    # trailing blank lines and column-0 comments belong to whatever comes next
    while end > start + 1 and (not lines[end - 1].strip() or lines[end - 1].startswith("#")):
        end -= 1
    return start, end


def media_span(lines, start, end):
    """(m_start, m_end) of the `  media:` key and its block inside an event, or None."""
    m_start = next((i for i in range(start, end) if re.match(r"^  media:", lines[i])), None)
    if m_start is None:
        return None
    m_end = m_start + 1
    while m_end < end and (lines[m_end].startswith("    ") or not lines[m_end].strip()):
        m_end += 1
    return m_start, m_end


def replace_media_block(text, event_id, items):
    lines = text.split("\n")
    start, end = event_span(lines, event_id)
    span = media_span(lines, start, end)
    block = render_media(items)
    if span:
        lines[span[0]:span[1]] = block
    else:
        lines[end:end] = block
    return "\n".join(lines)


def set_item_fields(text, event_id, ref, fields):
    """Set (or add) fields on one media item, found by its ref. None removes a field."""
    lines = text.split("\n")
    start, end = event_span(lines, event_id)
    span = media_span(lines, start, end)
    if not span:
        raise KeyError(f"{event_id}: no media")
    i = next((k for k in range(*span) if lines[k].strip() == f"- ref: {scalar(ref)}"
              or lines[k].strip() == f"- ref: {ref}"), None)
    if i is None:
        raise KeyError(f"{event_id}: no media item {ref}")
    j = i + 1
    while j < span[1] and lines[j].startswith("      "):
        j += 1
    # the item's lines are i..j-1; rebuild it with the changes
    import yaml
    item = yaml.safe_load("\n".join(l[6:] for l in lines[i:j]))  # "    - ref: x" and "      key: v"
    for k, v in fields.items():
        if v is None:
            item.pop(k, None)
        else:
            item[k] = v
    lines[i:j] = render_item(item)
    return "\n".join(lines)


# ---------------------------------------------------------------- video on its host

VIDEO_EXT = re.compile(r"\.(ogv|webm|mp4|mov|m4v|mpe?g)$", re.I)


def commons_video(url):
    """("6/62", "1957-10-07_New_Moon.ogv") for a video file on Commons, else None."""
    m = re.match(r"https://upload\.wikimedia\.org/wikipedia/commons/(\w/\w\w)/([^/?#]+)$", url or "")
    return m.groups() if m and VIDEO_EXT.search(m.group(2)) else None


def video_embed(item):
    """How a web page shows a video without a copy of its own (Kalin, 2026-12-15):
    ("iframe", url) for the host's own player (Commons, the Internet Archive), ("video", url)
    for a plain file to play in a <video> tag (NASA's MP4s), or None if neither fits.
    Both hosts invite embedding; credit and license still go beside the player."""
    import urllib.parse
    url = item.get("url") or ""
    commons = commons_video(url)
    if commons:
        return "iframe", f"https://commons.wikimedia.org/wiki/File:{commons[1]}?embedplayer=yes"
    m = re.match(r"https://archive\.org/(?:details|embed)/([^/?#]+)", url)
    if m:
        return "iframe", f"https://archive.org/embed/{m.group(1)}"
    if "images-assets.nasa.gov/video/" in url and url.lower().endswith(".mp4"):
        return "video", url
    return None
