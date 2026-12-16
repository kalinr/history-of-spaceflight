#!/usr/bin/env python3
"""
Turn the links Kalin pasted into the image map into a draft spec for media_add.py.

    python3 scripts/finds_to_spec.py finds.json > spec.yaml    # then edit captions, then:
    python3 scripts/media_add.py spec.yaml --append

finds.json is the image map's `finds` collection as Claude read it with the artifact
tools: {"<event id>": "<the links, one per line>"} (a list of links works too).

For each link it works out what it is (a NASA Image Library page, a Commons file in any of
its URL forms, an Internet Archive item, a Library of Congress item, or some other site),
skips search and category pages and anything the event already has, and looks up what it
can: title, description, credit, license and size. Each entry gets a draft caption from the
source's own title and a guessed subject, with the source's description as a comment
above it, so Claude only has to rewrite the captions in our own words and check the
subjects before applying it. Everything is marked as Kalin's pick (selected: true).

Links to sites that aren't NASA, Commons, the Internet Archive or the Library of Congress
become `web:` items with `license: unknown` (see SCHEMA.md).
"""

import argparse
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from build_text import DATA  # noqa: E402
from media_lookup import UA, commons_items, nasa_item  # noqa: E402

GENERIC_TITLES = {"mercury project", "early rockets", "wernher von braun", "n/a", "apollo", ""}
PEOPLE_WORDS = re.compile(
    r"\b(astronaut|cosmonaut|crew|president|portrait|pilot|engineer|scientist|team|crowd|"
    r"visitor|wom[ae]n|men|man|people|students?|testif|press conference|poses?|smil|waves?)\b", re.I)


def classify(u):
    u = u.strip()
    if not u.startswith("http"):
        return None
    m = re.match(r"https://images\.nasa\.gov/details/([^?#\s]+)", u)
    if m:
        return "nasa", urllib.parse.unquote(m.group(1))
    m = (re.search(r"/media/File:([^?#\s]+?)(?:/\d+)?$", u)
         or re.match(r"https://commons\.wikimedia\.org/wiki/File:([^?#\s]+)", u))
    if m:
        return "commons", urllib.parse.unquote(m.group(1)).replace("_", " ")
    m = re.match(r"https://(?:upload|thumb)\.wikimedia\.org/wikipedia/commons/(?:thumb/)?\w/\w\w/([^/?#]+)", u)
    if m:
        return "commons", urllib.parse.unquote(m.group(1)).replace("_", " ")
    if re.match(r"https://commons\.wikimedia\.org/", u):
        return "skip", "a Commons search or category page, not a file"
    m = re.match(r"https://archive\.org/details/([^?#/\s]+)", u)
    if m:
        return "archive", m.group(1)
    m = re.match(r"https://www\.loc\.gov/(?:item|pictures/item)/([\w-]+)", u)
    if m:
        return "loc", m.group(1)
    return "web", u


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read())


def archive_item(ident):
    base = {"ref": f"archive:{ident}", "type": "video", "url": f"https://archive.org/details/{ident}",
            "source_page": f"https://archive.org/details/{ident}"}
    try:
        d = get_json(f"https://archive.org/metadata/{ident}")
        m = d.get("metadata", {})
        cols = m.get("collection") or []
        cols = cols if isinstance(cols, list) else [cols]
        base["_title"] = m.get("title", "")
        base["_description"] = re.sub(r"<[^>]+>|\s+", " ", str(m.get("description", "")))[:400]
        if "universal_newsreels" in cols:
            base.update(credit="Universal Newsreels", license="public-domain",
                        license_note="Universal Newsreels (Universal gave the library and its copyright to the US government)")
        else:
            base.update(credit=m.get("creator") or "Internet Archive", license="unknown",
                        license_note=f"Internet Archive item; rights: {m.get('licenseurl') or m.get('rights') or 'not stated'}")
        mp4 = [f for f in d.get("files", []) if str(f.get("name", "")).endswith(".mp4") and f.get("width")]
        if mp4:
            base.update(width=int(mp4[0]["width"]), height=int(mp4[0]["height"]))
        if m.get("runtime") or mp4:
            secs = float(mp4[0].get("length", 0)) if mp4 and mp4[0].get("length") else None
            if secs:
                base["duration"] = round(secs)
    except Exception as e:  # host not reachable from here: keep what the ID tells us
        newsreel = re.match(r"\d{4}-\d\d-\d\d_", ident)
        base.update(credit="Universal Newsreels" if newsreel else "Internet Archive",
                    license="public-domain" if newsreel else "unknown",
                    license_note=("Universal Newsreels (Universal gave the library and its copyright to the US government)"
                                  if newsreel else "Internet Archive item; rights not checked"),
                    _title=ident.replace("_", " "), _description=f"(not looked up: {str(e)[:60]})")
    return base


def loc_item(ident):
    url = f"https://www.loc.gov/item/{ident}/"
    base = {"ref": f"loc:{ident}", "type": "image", "url": url, "source_page": url,
            "credit": "Library of Congress", "license": "unknown",
            "license_note": "Library of Congress item; check its Rights Advisory"}
    try:
        d = get_json(url + "?fo=json")
        item = d.get("item", {})
        rights = " ".join(item.get("rights_advisory") or item.get("rights") or [])
        imgs = [u for u in d.get("resources", [{}])[0].get("image_url", [])] if d.get("resources") else []
        if imgs:
            base["url"] = imgs[-1].split("#")[0]
        base["_title"] = item.get("title", "")
        base["_description"] = " ".join(item.get("summary") or item.get("notes") or [])[:400]
        creator = ", ".join(item.get("creators") or item.get("contributor_names") or [])
        base["credit"] = f"{creator} / Library of Congress".strip(" /") if creator else "Library of Congress"
        if "no known restrictions" in rights.lower():
            base["license"] = "no-known-restrictions"
        base["license_note"] = f"Library of Congress rights advisory: {rights or 'not stated'}"
    except Exception as e:
        base["_title"], base["_description"] = f"LOC item {ident}", f"(not looked up: {str(e)[:60]})"
    return base


def web_item(url):
    host = urllib.parse.urlparse(url).netloc.removeprefix("www.")
    slug = re.sub(r"[^a-z0-9]+", "-", host.split(".")[-2] if "." in host else host).strip("-")
    return {"ref": f"web:{slug}-{hashlib.sha1(url.encode()).hexdigest()[:8]}", "type": "image",
            "url": url, "source_page": f"https://{host}/", "credit": f"Unknown (found on {host})",
            "license": "unknown", "license_note": f"{host} isn't the original source; trace it",
            "_title": "", "_description": ""}


def draft_caption(e):
    title = re.sub(r"\.(jpe?g|png|tiff?|ogv|webm|mp4)$", "", (e.get("_title") or ""), flags=re.I).strip()
    desc = re.sub(r"\s+", " ", e.get("_description") or "").strip()
    desc = re.sub(r"^(KENNEDY SPACE CENTER, FLA\. -- |S\d\d-\d+ \([^)]*\) --- )", "", desc)
    if title.lower() in GENERIC_TITLES or re.fullmatch(r"[A-Z0-9-]+", title):
        first = re.split(r"(?<=[.!?])\s", desc)[0] if desc else ""
        return first[:180]
    return title[:180]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("finds")
    a = ap.parse_args()
    finds = json.loads(Path(a.finds).read_text(encoding="utf-8"))
    existing = {}
    for p in (DATA / "events").glob("*.yaml"):
        for ev in yaml.safe_load(p.read_text(encoding="utf-8")) or []:
            existing[ev["id"]] = {m["ref"] for m in ev.get("media") or []} | {m.get("url") for m in ev.get("media") or []}

    plan = {}
    for ev_id, links in finds.items():
        if ev_id not in existing:
            print(f"# unknown event {ev_id}, skipped", file=sys.stderr)
            continue
        links = links.splitlines() if isinstance(links, str) else links
        seen = set()
        for u in links:
            c = classify(u)
            if not c:
                continue
            kind, val = c
            if kind == "skip":
                print(f"# {ev_id}: skipped {u[:80]} ({val})", file=sys.stderr)
                continue
            ref = {"nasa": f"nasa:{val}", "commons": f"commons:{val}", "archive": f"archive:{val}",
                   "loc": f"loc:{val}"}.get(kind)
            if (ref and ref in existing[ev_id]) or u.strip() in existing[ev_id] or (ref or u) in seen:
                continue
            seen.add(ref or u)
            plan.setdefault(ev_id, []).append((kind, val, u.strip()))

    commons = sorted({v for items in plan.values() for k, v, _ in items if k == "commons"})
    looked = {e["ref"]: e for e in (commons_items(commons) if commons else [])}
    cache_path = Path("/tmp/media_lookup_cache.json")
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    out = {}
    for ev_id, items in plan.items():
        rows = []
        for kind, val, u in items:
            if kind == "nasa":
                e = cache.get(f"nasa:{val}") or nasa_item(val)
            elif kind == "commons":
                e = looked.get(f"commons:{val}", {"ref": f"commons:{val}", "_error": "not found"})
            elif kind == "archive":
                e = archive_item(val)
            elif kind == "loc":
                e = loc_item(val)
            else:
                e = web_item(u)
            if e.get("_error"):
                print(f"# {ev_id}: {e['ref']} {e['_error']}", file=sys.stderr)
                continue
            cache[e["ref"]] = e
            text = f"{e.get('_title', '')} {e.get('_description', '')}"
            subject = "other" if e.get("type") != "image" else ("people" if PEOPLE_WORDS.search(text) else "craft")
            row = {"ref": e["ref"], "subject": subject, "caption": draft_caption(e),
                   "note": "Kalin's pick from the image map.", "selected": True,
                   "_comment": f"{e.get('type')} {e.get('width')}x{e.get('height')} {e.get('license')} | "
                               f"{e.get('_title', '')[:80]} | {re.sub(chr(10), ' ', e.get('_description', ''))[:300]}"}
            if not e["ref"].startswith(("nasa:", "commons:")):  # media_add can't look these up: carry every field
                row.update({k: v for k, v in e.items() if not k.startswith("_") and k not in row})
            rows.append(row)
        out[ev_id] = rows
    cache_path.write_text(json.dumps(cache, ensure_ascii=False))

    print("# Draft spec from the image map. Rewrite each caption in our own words and check the subjects,")
    print("# then: python3 scripts/media_add.py <this file> --append\n")
    for ev_id, rows in out.items():
        print(f"{ev_id}:")
        for r in rows:
            print(f"  # {r.pop('_comment')}")
            print("  - " + json.dumps(r, ensure_ascii=False))
        print()


if __name__ == "__main__":
    main()
