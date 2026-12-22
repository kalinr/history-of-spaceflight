"""
Pictures to find, for edit mode (Kalin, 2026-12-21; PLAN, Phase 3, "Finding pictures in edit mode").

Kalin finds the photos of people himself. Every web event already has something to go on: the
`wanted` items in its `media` (a shot to find, and where to look), its searches in
data/media-sources.yaml, and the names in its `people`. This module gathers them into
assets/find-pictures.js (window.HSF_FIND), which only edit mode loads. edit.js shows them in
two places, with a box to paste links into:

- on every event page, above its pictures ("Find pictures");
- on one page listing every missing shot, /find-pictures/, book events first.

Pasted links join the other edits in the tray, and scripts/apply_edits.py hands them on to
finds_to_spec.py. The page is for Kalin, not readers: nothing links to it outside edit mode,
it isn't in the sitemap, and it always carries a noindex tag.

Run on its own, it prints what's missing:

    python3 scripts/find_pictures.py
"""

import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, quote, quote_plus, unquote, urlparse

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_text import DATA  # noqa: E402
from image_map import ORDER, as_list, encode  # noqa: E402
from media_review import short_label  # noqa: E402

PAGE = "find-pictures/"
URL = re.compile(r"https?://[^\s;]+")
COMMONS_SEARCH = "https://commons.wikimedia.org/w/index.php?search={}&title=Special:MediaSearch&type=image"
NASA_SEARCH = "https://images.nasa.gov/search?q={}&media=image"
# Short names for the buttons; the collections' full names are in media-sources.yaml.
SHORT = {"nasa": "NASA Images", "commons_cat": "Commons category", "commons": "Commons", "rian": "RIA Novosti on Commons",
         "newsreels": "Newsreels", "loc": "Library of Congress", "si": "Smithsonian (CC0)", "nssdca": "NSSDCA",
         "apollo_archive": "Project Apollo Archive", "afj": "Apollo Flight Journal", "alsj": "Lunar Surface Journal",
         "flickr_free": "Flickr (free to use)", "esa_mission": "ESA", "esa_kw": "ESA", "svs": "NASA SVS",
         "spacesnaps": "SpaceSnaps (finder only)"}


def split_parts(text):
    """Split on semicolons, except inside parentheses."""
    parts, depth, cur = [], 0, ""
    for c in text:
        depth += (c == "(") - (c == ")")
        if c == ";" and depth <= 0:
            parts.append(cur)
            cur = ""
        else:
            cur += c
    return [p.strip() for p in parts + [cur] if p.strip()]


def tidy_url(u):
    """Drop punctuation that belongs to the sentence, not the address: 'Enos_(chimpanzee)' keeps its bracket."""
    while u and (u[-1] in ".," or (u[-1] == ")" and u.count(")") > u.count("("))):
        u = u[:-1]
    return u


def what_it_opens(u):
    """The words a known address searches for, or the page it opens, to tell two buttons apart."""
    at = urlparse(u)
    q = parse_qs(at.query)
    if at.netloc == "images.nasa.gov":
        return (q.get("q") or [unquote(at.path.rsplit("/", 1)[-1])])[0]
    if at.netloc == "commons.wikimedia.org":
        words = (q.get("search") or [""])[0] or unquote(at.path.rsplit("/wiki/", 1)[-1]).replace("_", " ")
        return re.sub(r"^RIAN archive ", "", re.sub(r"^(Category|File):", "", words))
    if at.netloc == "www.flickr.com":
        return (q.get("text") or [""])[0]
    return ""


def button(name, hint, url):
    more = what_it_opens(url)
    if "MediaSearch" not in url and "/wiki/Category:" in url:
        name = "Commons category"
    if name in ("Commons search", "Category"):
        name = "Commons"
    if more and more.lower() not in name.lower():
        name = f"{name}: {more}"
    # What Kalin should know before he clicks goes on the button; the rest is its tooltip.
    for word, say in (("needs permission", "needs permission"), ("ask", "ask first"), ("check terms", "check terms")):
        if re.search(rf"\b{word}\b", hint):
            name += f" ({say})"
            break
    return [name, hint, url]


def where_links(where):
    """A wanted item's `where` as [label, hint, url] buttons, plus any words left over.
    Most end in a search URL after a label ("Commons: https://... ; ESA: https://...");
    the oldest name a category or a quoted search instead, which are turned into links."""
    links, rest = [], []
    for part in split_parts(" ".join(str(where or "").split())):
        urls = [tidy_url(u) for u in URL.findall(part)]
        if urls:
            label = part[: part.index(urls[0])].strip(" :(,")
            m = re.match(r"(.*?)\s*\((.*)\)\s*(.*)$", label) or re.match(r"(.*?)\s*\((.*)()$", label)
            name, hint = (f"{m.group(1)} {m.group(3)}".strip(), m.group(2)) if m else (label, "")
            name = re.sub(r', search ".*"$', "", name)
            if not name or len(name) > 60:
                name, hint = urlparse(urls[0]).netloc.removeprefix("www."), label
            links += [button(name, hint, u) for u in urls]
            continue
        made = [button("Commons category", "", "https://commons.wikimedia.org/wiki/Category:" + quote(c.strip().replace(" ", "_")))
                for c in re.findall(r"Category:(.+?)(?=\s*(?:\(|,|$|\band Category:))", part)]
        site = (NASA_SEARCH if part.startswith("NASA") else
                COMMONS_SEARCH if "Commons" in part and "Flickr" not in part else None)
        if site and "search" in part:
            enc = quote if site is NASA_SEARCH else quote_plus
            made += [button("NASA Images" if site is NASA_SEARCH else "Commons", "", site.format(enc(q)))
                     for q in re.findall(r'"([^"]+)"', part.split("search", 1)[1])]
        links += made
        if not made or "permission" in part:
            rest.append(part)
    return links, "; ".join(rest)


def searches(ev, registry):
    """The event's own searches from data/media-sources.yaml, as [label, hint, url]."""
    sources, q = registry["sources"], registry["events"].get(ev["id"], {})
    y0, y1 = q.get("nasa_years", (1920, 2030))
    out = []
    for key in ORDER:
        for term in as_list(q.get(key, [])):
            src = sources[key]
            url = src["url"].replace("{q}", encode(key, str(term))).replace("{y0}", str(y0)).replace("{y1}", str(y1))
            out.append([f"{SHORT.get(key, src['name'])}: {term}", src.get("license", ""), url])
    out += [[x["label"], x.get("license", ""), x["url"]] for x in q.get("extra", [])]
    for key, src in sources.items():
        if src.get("every_event"):
            term = q.get(key) or q.get("short") or short_label(ev)
            out.append([SHORT.get(key, src["name"]), src.get("license", ""),
                        src["url"].replace("{q}", encode(key, str(as_list(term)[0])))])
    return out, q.get("look_for", "")


def is_shot(m):
    return bool(m.get("wanted")) and not m.get("url")


def event_entry(ev, view, registry):
    """One web event for HSF_FIND. `view` is build_web.py's event_view at the site root."""
    shown = [m for m in ev.get("media") or [] if m.get("selected") and m.get("url") and m.get("type") == "image"]
    shots = []
    for m in ev.get("media") or []:
        if is_shot(m):
            links, rest = where_links(m.get("where"))
            shots.append({"ref": m["ref"], "people": m.get("subject") == "people", "wanted": m["wanted"],
                          "links": links, "rest": rest})
    found, look_for = searches(ev, registry)
    hero = view.get("hero")
    return {"id": ev["id"], "title": view["title"], "date": view["date"], "era": view["decade"], "tier": ev["tier"],
            "pics": len(shown), "ppl": sum(m.get("subject") == "people" for m in shown),
            "thumb": hero["src"] if hero else None,
            # What the event already has, so a link pasted twice is caught on the page.
            "have": [m["ref"] for m in ev.get("media") or [] if m.get("url")]
                    + [m["source_page"] for m in ev.get("media") or [] if m["ref"].startswith("wanted:") and m.get("source_page")],
            "shots": sorted(shots, key=lambda s: not s["people"]), "names": ev.get("people") or [],
            "searches": found, "look": look_for}


def build(site, views0):
    """Write assets/find-pictures.js and the /find-pictures/ page. Returns the counts."""
    registry = yaml.safe_load((DATA / "media-sources.yaml").read_text(encoding="utf-8"))
    entries = [event_entry(ev, view, registry) for ev, view in zip(site.events, views0)]
    text = ("// Pictures still to find, event by event (scripts/find_pictures.py). Only edit mode loads this.\n"
            "window.HSF_FIND = " + json.dumps({"page": PAGE, "events": entries}, ensure_ascii=False,
                                              separators=(",", ":")).replace('{"id":', '\n{"id":') + ";\n")
    (site.out / "assets" / "find-pictures.js").write_text(text, encoding="utf-8")
    # noindex always, and not returned for the sitemap: it's a work page.
    site.write(PAGE.rstrip("/"), "find_pictures.html", **{
        **site.common(1, PAGE, page_title="Pictures to find"), "noindex": True, "report_url": None})
    return tally(entries)


def tally(entries):
    people = [(e, s) for e in entries for s in e["shots"] if s["people"]]
    return {"shots": sum(len(e["shots"]) for e in entries), "people": len(people),
            "book": sum(e["tier"] == 6 for e, _ in people),
            "no_people": sum(not e["ppl"] for e in entries),
            "no_people_no_shot": sum(not e["ppl"] and not any(s["people"] for s in e["shots"]) for e in entries)}


def main():
    from build_text import load_events, load_outputs
    from selection import included
    outputs = load_outputs()
    registry = yaml.safe_load((DATA / "media-sources.yaml").read_text(encoding="utf-8"))
    entries = [event_entry(ev, {"title": ev["title"], "date": str(ev.get("date") or ""), "decade": ""}, registry)
               for ev in load_events() if included(ev, "web", outputs)]
    t = tally(entries)
    print(f"{t['shots']} shots to find, {t['people']} of them of people ({t['book']} for the book)")
    print(f"{t['no_people']} web events have no picture of people; {t['no_people_no_shot']} of those have no suggested shot")
    for e in entries:
        for s in e["shots"]:
            if not s["links"]:
                print(f"  no link: {e['id']} {s['ref']}: {s['rest']}")


if __name__ == "__main__":
    main()
