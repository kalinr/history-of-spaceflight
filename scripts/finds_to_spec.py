#!/usr/bin/env python3
"""
Turn the links Kalin pasted into the image map into a draft spec for media_add.py.

    python3 scripts/finds_to_spec.py finds.json > spec.yaml    # then edit captions, then:
    python3 scripts/media_add.py spec.yaml --append

    python3 scripts/finds_to_spec.py data/edits/batches/<batch>.json > spec.yaml   # links from edit mode

finds.json is the image map's `finds` collection as Claude read it with the artifact
tools: {"<event id>": "<the links, one per line>"} (a list of links works too). Or it's a
batch from the pages' edit mode (Kalin, 2026-12-21; PLAN, Phase 3, "Finding pictures in edit
mode"), whose `find` entries hold the links Kalin pasted under each shot to find: the first
new link of a shot gets `fill: wanted:<slug>`, so media_add.py puts it into that item, and
his note is printed above it.

For each link it works out what it is (a NASA Image Library page, a Commons file in any of
its URL forms, an Internet Archive item, a Library of Congress item, or some other site),
skips search and category pages and anything the event already has, and looks up what it
can: title, description, credit, license and size. Each entry gets a draft caption from the
source's own title and a guessed subject, with the source's description as a comment
above it, so Claude only has to rewrite the captions in our own words and check the
subjects before applying it. Everything is marked as Kalin's pick (selected: true).

Links to pages to read (mission journals, transcripts, reports: `.html` pages and known
document sites) become `type: document` items, which the web pages show as links. Flickr
photo pages become `flickr:` items (Flickr's oEmbed gives the file when flickr.com can be
reached). Links to other sites become `web:` items with `license: unknown` (see SCHEMA.md).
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
    if re.match(r"https?://(?:www\.)?google\.[a-z.]+/imgres", u):     # Google Images: the picture's own address is inside
        inner = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
        u = (inner.get("imgurl") or inner.get("imgrefurl") or [""])[0]
    if re.match(r"https?://(?:www\.)?(google\.[a-z.]+|bing\.com|duckduckgo\.com)/", u) or not u:
        return "skip", "a web search page, not a picture"
    if re.match(r"https?://images\.nasa\.gov/(search|\?|$)", u):
        return "skip", "a NASA search page, not a picture"
    m = (re.match(r"https?://images\.nasa\.gov/details[/-]([^?#\s]+)", u)
         or re.match(r"https?://images-assets\.nasa\.gov/(?:image|video)/([^/?#\s]+)/", u))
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
    if re.match(r"https?://(?:www\.)?spacesnaps\.com/", u):
        return "skip", ("SpaceSnaps is a finder only: find the same picture in NASA's library or on "
                        "Commons and record that instead (their pages give no photo ID)")
    m = re.match(r"https://archive\.org/details/([^?#/\s]+)", u)
    if m:
        return "archive", m.group(1)
    m = re.match(r"https://www\.loc\.gov/(?:item|pictures/item)/([\w-]+)", u)
    if m:
        return "loc", m.group(1)
    m = re.match(r"https://(?:www\.)?flickr\.com/photos/([^/]+)/(\d+)", u)
    if m:
        return "flickr", f"https://www.flickr.com/photos/{m.group(1)}/{m.group(2)}/"
    if DOC_HOSTS.search(u) or re.search(r"\.(s?html?|php|aspx?|pdf)(?:[?#].*)?$", u, re.I):
        return "document", u
    return "web", u


# Pages to read rather than pictures: mission journals, transcripts, reports.
DOC_HOSTS = re.compile(r"https?://(?:www\.)?(apollojournals\.org|history\.nasa\.gov|hq\.nasa\.gov/office/pao/History|"
                       r"jfklibrary\.org|govinfo\.gov|babel\.hathitrust\.org)/", re.I)
DOC_NAMES = {"apollojournals.org/afj": "Apollo Flight Journal (ed. W. David Woods)",
             "apollojournals.org/alsj": "Apollo Lunar Surface Journal (founded by Eric M. Jones)"}


def document_item(url):
    host = urllib.parse.urlparse(url).netloc.removeprefix("www.")
    credit = next((v for k, v in DOC_NAMES.items() if k in url), host)
    title = ""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            m = re.search(rb"<title[^>]*>(.*?)</title>", r.read(200000), re.I | re.S)
            title = re.sub(r"\s+", " ", m.group(1).decode("utf-8", "replace")).strip() if m else ""
    except Exception:
        pass
    ref = "doc:" + re.sub(r"^https?://(www\.)?", "", url).rstrip("/")
    return {"ref": ref, "type": "document", "url": url, "credit": credit,
            "_title": title or credit, "_description": "" if title else "(page not reachable; title is a guess)"}


def flickr_item(page):
    """A Flickr photo page. Flickr's oEmbed gives the file and its title when the host can be
    reached; otherwise the page is recorded and the web build leaves it out until it can."""
    user, pid = re.search(r"/photos/([^/]+)/(\d+)", page).groups()
    paa = user == "projectapolloarchive"
    base = {"ref": f"flickr:{user}/{pid}", "type": "image", "url": page, "source_page": page,
            "credit": "NASA (scan: Project Apollo Archive)" if paa else f"{user} (Flickr)",
            "license": "public-domain" if paa else "unknown",
            "license_note": ("NASA photo; the Project Apollo Archive marks its scans public domain" if paa
                             else "Flickr photo; check its license on the page"),
            "_title": "", "_description": ""}
    try:
        d = get_json("https://www.flickr.com/services/oembed/?format=json&url=" + urllib.parse.quote(page, safe=""))
        if d.get("url"):
            base.update(url=d["url"], width=int(d.get("width") or 0) or None, height=int(d.get("height") or 0) or None)
            base["note_size"] = "size is Flickr's large copy"
        base["_title"] = d.get("title", "")
    except Exception as e:
        base["_description"] = f"(not looked up: {str(e)[:60]}; the build leaves it out until the file URL is known)"
    return base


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


def nasa_any_case(ident):
    """A NASA Image Library item. Its IDs are case-sensitive (S70-15530 but s70-35368), so try
    the other cases before giving up; one bad link mustn't stop the rest."""
    why = "not found"
    for i in dict.fromkeys((ident, ident.lower(), ident.upper())):
        try:
            return nasa_item(i)
        except Exception as e:
            why = str(e)[:80]
    return {"ref": f"nasa:{ident}", "_error": f"not found in NASA's library ({why})"}


def from_batch(batch):
    """[(event id, the wanted shot's ref or None, Kalin's note, links)] from an edit-mode batch."""
    return [(e["ev"], e.get("ref"), " ".join(str(e.get("ask") or "").split()), e["links"])
            for e in batch.get("edits") or [] if e.get("f") == "find" and e.get("links")]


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
    text = Path(a.finds).read_text(encoding="utf-8")
    finds = json.loads(text[text.index("{"): text.rindex("}") + 1])
    shots = from_batch(finds) if finds.get("format") else [
        (ev_id, None, "", links.splitlines() if isinstance(links, str) else links) for ev_id, links in finds.items()]
    pick = "Kalin's pick, from edit mode" if finds.get("format") else "Kalin's pick from the image map"
    existing, open_shots = {}, {}
    for p in (DATA / "events").glob("*.yaml"):
        for ev in yaml.safe_load(p.read_text(encoding="utf-8")) or []:
            existing[ev["id"]] = {str(m.get(k)).lower() for m in ev.get("media") or [] for k in ("ref", "url", "source_page")}
            open_shots[ev["id"]] = {m["ref"] for m in ev.get("media") or [] if m.get("wanted") and not m.get("url")}

    plan, seen_in = {}, {}
    for ev_id, fill, said, links in shots:
        if ev_id not in existing:
            print(f"# unknown event {ev_id}, skipped", file=sys.stderr)
            continue
        if fill and fill not in open_shots.get(ev_id, ()):
            print(f"# {ev_id}: {fill} isn't waiting for a picture any more, so its links are added as new pictures", file=sys.stderr)
            fill = None
        seen = seen_in.setdefault(ev_id, set())
        for u in links:
            c = classify(u)
            if not c:
                continue
            kind, val = c
            if kind == "skip":
                print(f"# {ev_id}: skipped {u[:80]} ({val})", file=sys.stderr)
                continue
            ref = {"nasa": f"nasa:{val}", "commons": f"commons:{val}", "archive": f"archive:{val}",
                   "loc": f"loc:{val}",
                   "flickr": "flickr:" + "/".join(re.search(r"/photos/([^/]+)/(\d+)", val).groups()) if kind == "flickr" else None,
                   "document": "doc:" + re.sub(r"^https?://(www\.)?", "", val).rstrip("/") if kind == "document" else None,
                   }.get(kind)
            page = f"https://images.nasa.gov/details/{val}" if kind == "nasa" else None   # a filled shot keeps its wanted: ref
            if existing[ev_id] & {x.lower() for x in (ref, u.strip(), page) if x} or (ref or u) in seen:
                print(f"# {ev_id}: already there, skipped {u.strip()[:100]}", file=sys.stderr)
                continue
            seen.add(ref or u)
            plan.setdefault(ev_id, []).append((kind, val, u.strip(), fill, said))

    commons = sorted({v for items in plan.values() for k, v, *_ in items if k == "commons"})
    looked = {e["ref"]: e for e in (commons_items(commons) if commons else [])}
    cache_path = Path("/tmp/media_lookup_cache.json")
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    out = {}
    for ev_id, items in plan.items():
        rows, filled = [], set()
        for kind, val, u, fill, said in items:
            if kind == "nasa":
                e = cache.get(f"nasa:{val}") or nasa_any_case(val)
            elif kind == "commons":
                e = looked.get(f"commons:{val}", {"ref": f"commons:{val}", "_error": "not found"})
            elif kind == "archive":
                e = archive_item(val)
            elif kind == "loc":
                e = loc_item(val)
            elif kind == "flickr":
                e = flickr_item(val)
                e.pop("note_size", None)
            elif kind == "document":
                e = document_item(val)
            else:
                e = web_item(u)
            if e.get("_error"):
                print(f"# {ev_id}: {e['ref']} {e['_error']}", file=sys.stderr)
                continue
            cache[e["ref"]] = e
            text = f"{e.get('_title', '')} {e.get('_description', '')}"
            subject = "other" if e.get("type") != "image" else ("people" if PEOPLE_WORDS.search(text) else "craft")
            if e.get("type") == "document":
                rows.append({"ref": e["ref"], "type": "document", "subject": "other", "url": e["url"],
                             "credit": e["credit"], "caption": e["_title"], "selected": True,
                             "note": f"{pick}.",
                             "_comment": f"document | {e['_title']} {e.get('_description', '')}" + (f" | KALIN'S NOTE: {said}" if said else "")})
                cache[e["ref"]] = e
                continue
            row = {"ref": e["ref"], "subject": subject, "caption": draft_caption(e),
                   "note": f"{pick}.", "selected": True,
                   "_comment": re.sub(r"\s+", " ", f"{e.get('type')} {e.get('width')}x{e.get('height')} {e.get('license')} | "
                                      f"{e.get('_title', '')[:80]} | {e.get('_description', '')[:300]}"
                                      + (f" | KALIN'S NOTE: {said}" if said else ""))}
            if fill and fill not in filled:     # the shot's first picture fills it; the rest are extra pictures
                filled.add(fill)
                row["fill"] = fill
            if not e["ref"].startswith(("nasa:", "commons:")):  # media_add can't look these up: carry every field
                row.update({k: v for k, v in e.items() if not k.startswith("_") and k not in row})
            rows.append(row)
        out[ev_id] = rows
    cache_path.write_text(json.dumps(cache, ensure_ascii=False))

    print("# Draft spec from Kalin's links. Rewrite each caption in our own words and check the subjects,")
    print("# then: python3 scripts/media_add.py <this file> --append\n")
    for ev_id, rows in out.items():
        print(f"{ev_id}:")
        for r in rows:
            print(f"  # {r.pop('_comment')}")
            print("  - " + json.dumps(r, ensure_ascii=False))
        print()


if __name__ == "__main__":
    main()
