#!/usr/bin/env python3
"""
Look up image and video candidates in the NASA Image and Video Library and on
Wikimedia Commons, and print them as ready-to-paste `media` entries (see SCHEMA.md).

    python3 scripts/media_lookup.py nasa-search "apollo 8 launch"           # list hits
    python3 scripts/media_lookup.py nasa-search "challenger" --video        # video hits
    python3 scripts/media_lookup.py nasa as08-14-2383 [more ids...]         # media entries
    python3 scripts/media_lookup.py commons-search "Sputnik 1 replica"      # list File: hits
    python3 scripts/media_lookup.py commons-cat "Sputnik 1"                 # files in a category
    python3 scripts/media_lookup.py commons "File:NASA-Apollo8-Dec24-Earthrise.jpg" [more...]

Every number comes from the source, not from a search snippet:
- NASA: credit and description from the item's metadata.json; pixel size read from
  the first bytes of the original file (a range request, not a full download).
- Commons: size, credit and license from the imageinfo API (extmetadata), plus the
  license templates the file page uses, so a "public domain" claim says why.

Licenses: NASA media is public domain unless the metadata names another rights
holder, so the NASA lookup flags any credit, photographer or description that
mentions an outside source (Getty, AP, SpaceX, "courtesy of" ...) for a closer look.

With COMMONS_RELAY set, Commons answers come from bundles fetched through a browser
instead (scripts/commons_relay.py), since Commons refuses the workspace.
Only the hosts Kalin allowed for the workspace are used: images-api.nasa.gov,
images-assets.nasa.gov, commons.wikimedia.org and upload.wikimedia.org. Commons asks
for a descriptive User-Agent and polite pacing, so requests there are spaced out.
"""

import argparse
import html
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request

import commons_relay  # noqa: E402  (scripts/commons_relay.py: Commons via a browser, when COMMONS_RELAY is set)

UA = ("HistoryOfSpaceflight/0.1 (https://github.com/kalinr/history-of-spaceflight) "
      f"Python-urllib/{sys.version_info.major}.{sys.version_info.minor}")
NASA_API = "https://images-api.nasa.gov"
NASA_ASSETS = "https://images-assets.nasa.gov"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"

# Words in NASA metadata that suggest someone other than NASA holds the rights.
OUTSIDE_RIGHTS = re.compile(
    r"courtesy|copyright|©|\(c\)|getty|associated press|\bap\b|reuters|afp|"
    r"spacex|boeing|lockheed|blue origin|roscosmos|tass|ria novosti|esa\b|jaxa|"
    r"used with permission|not for commercial", re.I)

_last_commons = [0.0]


def _get(url, headers=None, timeout=40, raw=False, tries=5):
    if commons_relay.folder() and "upload.wikimedia.org" in url:
        data = commons_relay.get_file(url)        # Commons through the browser relay
        if headers and "Range" in headers:
            data = data[:524288]
        return data if raw else json.loads(data)
    h = {"User-Agent": UA}
    h.update(headers or {})
    for attempt in range(tries):
        if "wikimedia.org" in url:  # be polite: about one request a second
            wait = 1.0 - (time.time() - _last_commons[0])
            if wait > 0:
                time.sleep(wait)
            _last_commons[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
                data = r.read()
            return data if raw else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < tries - 1:
                # Commons throttles shared addresses: wait as long as it asks
                wait = int(e.headers.get("Retry-After") or 30)
                print(f"  ({e.code} from {url.split('/')[2]}, waiting {wait + 5}s)", file=sys.stderr)
                time.sleep(min(wait + 5, 180))
                continue
            raise


def image_size(url):
    """Pixel size from the first 512 KB of an image file (a range request)."""
    from PIL import Image
    data = _get(url, headers={"Range": "bytes=0-524287"}, raw=True, timeout=60)
    try:
        return Image.open(io.BytesIO(data)).size
    except Exception:
        return None, None


# ---------------------------------------------------------------- NASA

def nasa_search(q, video=False, page_size=25, year_start=None, year_end=None):
    params = {"q": q, "media_type": "video" if video else "image", "page_size": page_size}
    if year_start:
        params["year_start"] = year_start
    if year_end:
        params["year_end"] = year_end
    d = _get(f"{NASA_API}/search?{urllib.parse.urlencode(params)}")
    out = []
    for it in d["collection"]["items"]:
        m = it["data"][0]
        out.append({
            "nasa_id": m["nasa_id"],
            "title": m.get("title", ""),
            "date": m.get("date_created", "")[:10],
            "center": m.get("center", ""),
            "photographer": m.get("photographer") or m.get("secondary_creator") or "",
            "description": re.sub(r"\s+", " ", m.get("description", ""))[:240],
        })
    return d["collection"]["metadata"].get("total_hits"), out


def _pick_orig(files, video):
    if video:
        for suffix in ("~orig.mp4", "~large.mp4", "~medium.mp4", ".mp4", "~orig.mov", ".mov"):
            for f in files:
                if f.endswith(suffix):
                    return f
        return None
    for suffix in ("~orig.jpg", "~orig.jpeg", "~orig.png", "~orig.tif", "~orig.tiff", "~large.jpg"):
        for f in files:
            if f.lower().endswith(suffix):
                return f
    return None


def nasa_item(nasa_id):
    assets = _get(f"{NASA_API}/asset/{urllib.parse.quote(nasa_id)}")
    files = [i["href"].replace("http://", "https://") for i in assets["collection"]["items"]]
    meta_url = next((f for f in files if f.endswith("metadata.json")), None)
    meta = _get(meta_url.replace(" ", "%20")) if meta_url else {}
    media_type = meta.get("AVAIL:MediaType", "image")
    video = media_type == "video"
    orig = _pick_orig(files, video)

    photographer = (meta.get("AVAIL:Photographer") or "").strip()
    secondary = (meta.get("AVAIL:SecondaryCreator") or "").strip()
    exif_credit = " ".join(str(meta.get(k, "")) for k in ("EXIF:Artist", "EXIF:Copyright", "IPTC:By-line", "XMP:Credit"))
    who = photographer or secondary
    credit = f"NASA/{who}" if who and "nasa" not in who.lower() else (who or "NASA")
    description = re.sub(r"\s+", " ", meta.get("AVAIL:Description", "")).strip()

    width = height = None
    if video:
        for wk, hk in (("QuickTime:ImageWidth", "QuickTime:ImageHeight"),
                       ("QuickTime:SourceImageWidth", "QuickTime:SourceImageHeight"),
                       ("Track1:ImageWidth", "Track1:ImageHeight")):
            if meta.get(wk):
                width, height = int(meta[wk]), int(meta[hk])
                break
        duration = meta.get("QuickTime:Duration") or meta.get("Composite:Duration")
    else:
        if meta.get("File:ImageWidth"):
            width, height = int(meta["File:ImageWidth"]), int(meta["File:ImageHeight"])
        elif meta.get("EXIF:ExifImageWidth"):
            width, height = int(meta["EXIF:ExifImageWidth"]), int(meta["EXIF:ExifImageHeight"])
        if orig and (not width or orig.lower().endswith(".jpg")):
            w, h = image_size(orig.replace(" ", "%20"))
            if w:
                width, height = w, h
        duration = None

    # NASA's own boilerplate ("For copyright and restrictions, refer to nasa.gov/...") is not a flag
    rights_text = re.sub(r"for copyright and restrictions,? refer to \S+", "", " ".join([who, exif_credit, description]), flags=re.I)
    flags = sorted({m.group(0).lower() for m in OUTSIDE_RIGHTS.finditer(rights_text)})
    entry = {
        "ref": f"nasa:{nasa_id}",
        "type": "video" if video else "image",
        "url": orig.replace(" ", "%20") if orig else None,
        "source_page": f"https://images.nasa.gov/details/{urllib.parse.quote(nasa_id)}",
        "credit": credit,
        "license": "public-domain",
        "license_note": "NASA media, not copyrighted in the US (NASA media usage guidelines)",
        "width": width,
        "height": height,
    }
    if duration:
        entry["duration"] = str(duration)
    if flags:
        entry["license"] = "check"
        entry["license_note"] = "NASA metadata mentions: " + ", ".join(flags) + "; check before use"
    entry["_title"] = meta.get("AVAIL:Title", "")
    entry["_date"] = (meta.get("AVAIL:DateCreated") or "")[:10]
    entry["_description"] = description[:400]
    return entry


# ---------------------------------------------------------------- Commons

def _commons(params):
    if commons_relay.folder():
        return commons_relay.api(params)          # Commons through the browser relay
    params = dict(params, format="json", maxlag=5)
    return _get(f"{COMMONS_API}?{urllib.parse.urlencode(params)}")


def commons_search(q, limit=30):
    """File titles with pixel size, in one request (generator=search + imageinfo)."""
    d = _commons({"action": "query", "generator": "search", "gsrsearch": q, "gsrnamespace": 6,
                  "gsrlimit": limit, "prop": "imageinfo", "iiprop": "size"})
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    return [(p["title"], "{}x{}".format(p["imageinfo"][0]["width"], p["imageinfo"][0]["height"])
             if p.get("imageinfo") else "") for p in pages]


def commons_category(cat, limit=200):
    cat = cat if cat.startswith("Category:") else f"Category:{cat}"
    d = _commons({"action": "query", "list": "categorymembers", "cmtitle": cat,
                  "cmlimit": limit, "cmtype": "file|subcat"})
    return [m["title"] for m in d["query"]["categorymembers"]]


def _strip(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


LICENSE_MAP = [
    (r"^public domain$|^pd", "public-domain"),
    (r"^cc0", "CC0"),
    (r"^no restrictions|^no known copyright", "no-known-restrictions"),
    (r"^kogl[ -]?type[ -]?1", "KOGL-1"),
    (r"^godl", "GODL-India"),
    (r"^esa standard", "ESA-standard"),
    (r"^gpl[ -]?v?2", "GPL-2.0"),
    (r"^cc[ -]by[ -]sa[ -]([\d.]+)[ -]igo", r"CC-BY-SA-\1-IGO"),
    (r"^cc[ -]by[ -]sa[ -]([\d.]+)", r"CC-BY-SA-\1"),
    (r"^cc[ -]by[ -]([\d.]+)[ -]igo", r"CC-BY-\1-IGO"),
    (r"^cc[ -]by[ -]([\d.]+)", r"CC-BY-\1"),
]


def norm_license(short):
    s = (short or "").strip()
    for pat, rep in LICENSE_MAP:
        if re.search(pat, s, re.I):
            return re.sub(pat + ".*", rep, s, flags=re.I) if "\\1" in rep else rep
    return s or "unknown"


def commons_items(titles, thumb_width=500):
    """Media entries for up to 50 Commons files per request."""
    out = []
    titles = [t if t.startswith("File:") else f"File:{t}" for t in titles]
    for i in range(0, len(titles), 50):
        chunk = titles[i:i + 50]
        d = _commons({"action": "query", "titles": "|".join(chunk), "prop": "imageinfo|templates|categories",
                      "iiprop": "url|size|extmetadata|mime|metadata", "iiurlwidth": thumb_width,
                      "tlnamespace": 10, "tllimit": 500, "clshow": "hidden", "cllimit": 500})
        pages = d["query"]["pages"].values()
        for p in pages:
            if "imageinfo" not in p:
                out.append({"ref": f"commons:{p['title'][5:]}", "_error": "not found"})
                continue
            ii = p["imageinfo"][0]
            m = {k: v.get("value") for k, v in ii.get("extmetadata", {}).items()}
            templates = [t["title"][9:] for t in p.get("templates", [])]
            lic_templates = [t for t in templates if re.match(
                r"(PD|Cc-|CC-|GFDL|FAL|Attribution|Copyrighted free use|Russian|Soviet|RIAN|Roscosmos|ESA|JAXA)",
                t, re.I) and "/" not in t and not t.lower().startswith(("pd-layout", "pd-icon"))]
            hidden = [c["title"][9:] for c in p.get("categories", [])]
            artist = _strip(m.get("Artist"))
            credit_line = _strip(m.get("Credit"))
            attribution = _strip(m.get("Attribution"))
            credit = re.sub(r"\s*\[\d+\]", "", attribution or artist or credit_line).strip()
            mime = ii.get("mime", "")
            ext = p["title"].rsplit(".", 1)[-1].lower()
            kind = ("video" if ext in ("ogv", "webm", "mp4", "mpg", "mpeg") or mime.startswith("video")
                    else "audio" if ext in ("ogg", "oga", "mp3", "wav", "flac", "opus") or mime.startswith("audio")
                    else "image")
            meta = {m["name"]: m.get("value") for m in (ii.get("metadata") or []) if isinstance(m, dict)}
            length = meta.get("length") or meta.get("playtime_seconds")
            entry = {
                "ref": f"commons:{p['title'][5:]}",
                "type": kind,
                "url": ii["url"].split("?")[0],
                "source_page": ii.get("descriptionurl", "").split("?")[0],
                "credit": credit,
                "license": norm_license(m.get("LicenseShortName")),
                "license_note": "; ".join(filter(None, [
                    "Commons: " + (m.get("LicenseShortName") or "?"),
                    ("templates: " + ", ".join(lic_templates[:6])) if lic_templates else "",
                    ("restrictions: " + _strip(m.get("Restrictions"))) if m.get("Restrictions") else "",
                ])),
                "width": ii.get("width"),
                "height": ii.get("height"),
            }
            if kind != "image" and length:
                entry["duration"] = round(float(length))
            entry["_thumb"] = (ii.get("thumburl") or "").split("?")[0].replace("//thumb.wikimedia.org/", "//upload.wikimedia.org/")
            entry["_title"] = re.sub(r"\s*label QS:.*", "", _strip(m.get("ObjectName"))) or p["title"]
            entry["_date"] = _strip(m.get("DateTimeOriginal"))[:40]
            entry["_description"] = _strip(m.get("ImageDescription"))[:400]
            entry["_source_line"] = credit_line[:300]
            entry["_hidden_cats"] = [c for c in hidden if re.search(r"PD|license|review|copyright|Flickr", c, re.I)][:8]
            out.append(entry)
    return out


# ---------------------------------------------------------------- CLI

def dump(entries):
    import yaml
    print(yaml.safe_dump(entries, sort_keys=False, allow_unicode=True, width=110))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("nasa-search"); s.add_argument("q"); s.add_argument("--video", action="store_true")
    s.add_argument("--n", type=int, default=25); s.add_argument("--from", dest="y0"); s.add_argument("--to", dest="y1")
    s = sub.add_parser("nasa"); s.add_argument("ids", nargs="+")
    s = sub.add_parser("commons-search"); s.add_argument("q"); s.add_argument("--n", type=int, default=30)
    s = sub.add_parser("commons-cat"); s.add_argument("cat")
    s = sub.add_parser("commons"); s.add_argument("titles", nargs="+")
    a = ap.parse_args()

    if a.cmd == "nasa-search":
        total, hits = nasa_search(a.q, a.video, a.n, a.y0, a.y1)
        print(f"# {total} hits")
        for h in hits:
            print(f"{h['nasa_id']:<36} {h['date']}  {h['center']:<5} {h['title'][:70]}")
    elif a.cmd == "nasa":
        dump([nasa_item(i) for i in a.ids])
    elif a.cmd == "commons-search":
        for t, size in commons_search(a.q, a.n):
            print(f"{size:>11}  {t}")
    elif a.cmd == "commons-cat":
        for t in commons_category(a.cat):
            print(t)
    elif a.cmd == "commons":
        dump(commons_items(a.titles))


if __name__ == "__main__":
    main()
