#!/usr/bin/env python3
"""
Download the selected media files and make web-sized copies of them.

    python3 scripts/fetch_media.py                     # every selected item in the web set
    python3 scripts/fetch_media.py --with-images       # only events that have a picked image (the Phase 3 test run)
    python3 scripts/fetch_media.py --ids 1958-01-31-explorer-1 1961-04-12-gagarin-vostok-1
    python3 scripts/fetch_media.py --refs flickr:       # only items whose ref starts with this

Image files never go in Git (PLAN, Phase 2): the YAML holds the link, credit and
license, and this script rebuilds the local copies from those links, so a fork gets
the same files by running it. Everything lands in the gitignored `media/` folder:

    media/originals/<event-id>/<name>.<ext>    the file as the host serves it (see below)
    media/web/<event-id>/<name>-800.jpg        web copies, long side capped (never upscaled)
    media/web/<event-id>/<name>-1600.jpg
    media/web/<event-id>/<name>.mp4            videos, re-encoded to H.264 so every browser
                                               plays them (Chrome dropped Ogg Theora in 2024)

Files already on disk are skipped, so re-running only fetches what's new.

Web builds don't need print-size originals, and the hosts prefer smaller requests:
- NASA images come as the library's "~large" version (about 1920 px), or "~orig" when
  there is no large one.
- Wikimedia Commons images come as a standard 1280 px thumbnail when the original is
  wider (Commons only serves a fixed set of thumbnail widths, and throttles requests
  for originals from busy addresses with HTTP 429). Smaller originals are fetched as
  they are; if Commons throttles that, the largest standard thumbnail narrower than
  the original stands in, marked "reduced" in the manifest so a later run upgrades it.
`--originals` fetches the full files instead, for the PDF and print book (Phases 4, 6).

Some hosts may not be reachable from where the script runs (Claude's workspace only
reaches NASA's and Wikimedia's file hosts). Those items are listed at the end as
"not fetched"; build_web.py then links to the original file instead of a local copy.
Items whose url is a web page rather than a file (an Internet Archive details page,
say) are skipped too: the page links to them.
"""

import argparse
import hashlib
import gzip
import json
import re
import subprocess
import sys
import urllib.parse
import unicodedata
import urllib.request
from pathlib import Path

from build_text import load_events
from media import video_embed  # noqa: E402
from media_lookup import _get
from selection import included, load_outputs

ROOT = Path(__file__).resolve().parent.parent
MEDIA = ROOT / "media"
ORIGINALS = MEDIA / "originals"
WEB = MEDIA / "web"
MANIFEST = MEDIA / "manifest.json"   # what was fetched, for build_web.py

WEB_SIZES = (800, 1600)              # long side, in pixels
JPEG_QUALITY = 82
FILE_EXT = re.compile(r"\.(jpe?g|png|gif|tiff?|webp|svg|ogv|ogg|webm|mp4|mov|m4v)$", re.I)


# ---------------------------------------------------------------- choosing items

def selected_media(events):
    """(event, item) for every selected media item that has a url."""
    for ev in events:
        for item in ev.get("media") or []:
            if item.get("selected") and item.get("url"):
                yield ev, item


def has_picked_image(ev):
    return any(m.get("selected") and m.get("url") and m.get("type") == "image"
               for m in ev.get("media") or [])


def pick_events(args):
    events = load_events()
    outputs = load_outputs()
    chosen = [ev for ev in events if included(ev, "web", outputs)]
    if args.ids:
        chosen = [ev for ev in chosen if ev["id"] in set(args.ids)]
    if args.with_images:
        chosen = [ev for ev in chosen if has_picked_image(ev)]
    return chosen


# ---------------------------------------------------------------- names

def item_name(item, ev=None):
    """A short, readable file name from the ref: 'nasa:5800245' -> 'nasa-5800245',
    'commons:Explorer 1 conference 1958.jpg' -> 'explorer-1-conference-1958'.
    Readable names help search engines a little and people a lot.

    Names are cut at 60 characters, so two long file names in one event can come out the
    same (two NASA SVS stills of the Habitable Worlds Observatory, 2026-12-20). Given the
    event, every item after the first with the same name gets a short hash of its ref, so
    neither overwrites the other; names that were already unique don't change."""
    name = _base_name(item)
    if ev is not None:
        same = [m["ref"] for m in ev.get("media") or [] if m.get("url") and _base_name(m) == name]
        if len(same) > 1 and item["ref"] in same and same.index(item["ref"]) > 0:
            name += "-" + hashlib.sha1(item["ref"].encode("utf-8")).hexdigest()[:6]
    return name


def _base_name(item):
    ref = item["ref"]
    prefix, _, rest = ref.partition(":")
    rest = FILE_EXT.sub("", urllib.parse.unquote(rest))
    rest = "".join(CYRILLIC.get(c, c) for c in rest.lower())
    rest = "".join(c for c in unicodedata.normalize("NFKD", rest) if not unicodedata.combining(c))
    slug = re.sub(r"[^a-z0-9]+", "-", rest).strip("-")[:60].strip("-")
    if not slug or any(ord(c) > 127 and c.isalnum() for c in rest):
        # Names in other scripts (Arabic, Chinese) leave little or nothing, and two such
        # files in one event would overwrite each other, so add a short hash of the ref.
        digest = hashlib.sha1(ref.encode("utf-8")).hexdigest()[:8]
        return f"{prefix}-{slug}-{digest}" if slug and prefix not in ("nasa", "svs") else f"{prefix}-{slug or digest}"
    # Keep the host prefix where the rest is just a number, so 'nasa-5800245' stays recognizable.
    return f"{prefix}-{slug}" if prefix in ("nasa", "svs") or slug.isdigit() else slug


# Russian file names on Commons, spelled in Latin letters for the file name.
CYRILLIC = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюяіїєў",
                    "a b v g d e yo zh z i y k l m n o p r s t u f kh ts ch sh shch - y - e yu ya i yi ye w".split()))
CYRILLIC.update({"ъ": "", "ь": ""})


def file_ext(url):
    path = urllib.parse.urlparse(url).path
    m = FILE_EXT.search(path)
    return m.group(0).lower() if m else None


def is_file_url(url):
    """True for a link to a file; false for a web page (archive.org/details/..., say)."""
    return file_ext(url) is not None


# ---------------------------------------------------------------- downloading

COMMONS_FILE = re.compile(r"^https://upload\.wikimedia\.org/wikipedia/commons/(\w/\w\w)/([^/]+)$")
COMMONS_WIDTHS = (500, 960, 1280)   # standard thumbnail widths we use (https://w.wiki/GHai)
WEB_WIDTH = 1280


def commons_thumb(url, width):
    """The URL of a standard-width Commons thumbnail, or None if url isn't a Commons file."""
    m = COMMONS_FILE.match(url)
    if not m:
        return None
    path, name = m.groups()
    ext = name.rsplit(".", 1)[-1].lower()
    suffix = {"tif": ".jpg", "tiff": ".jpg", "svg": ".png"}.get(ext, "")
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{path}/{name}/{width}px-{name}{suffix}"


def commons_transcode(url, height):
    """Commons' own WebM re-encode of a video file at a standard height (360, 480, 720 ...)."""
    m = COMMONS_FILE.match(url)
    if not m:
        return None
    path, name = m.groups()
    return f"https://upload.wikimedia.org/wikipedia/commons/transcoded/{path}/{name}/{name}.{height}p.vp9.webm"


def web_sources(item, originals=False):
    """Where to fetch an item from, best first: [(url, label)]. The label goes in the
    manifest: 'original', 'nasa-large', 'commons-1280', 'commons-480p', or 'reduced'
    (a stand-in)."""
    url = item["url"]
    if not originals and item.get("type") == "video" and COMMONS_FILE.match(url):
        return [(commons_transcode(url, 480), "commons-480p"), (url, "original")]
    if originals or item.get("type") != "image":
        return [(url, "original")]
    if "images-assets.nasa.gov/image/" in url and "~orig." in url:
        return [(url.replace("~orig.", "~large."), "nasa-large"), (url, "original")]
    if COMMONS_FILE.match(url):
        width = item.get("width") or 0
        if width > WEB_WIDTH:
            return [(commons_thumb(url, WEB_WIDTH), f"commons-{WEB_WIDTH}"), (url, "original")]
        smaller = [w for w in COMMONS_WIDTHS if w < width]
        return [(url, "original")] + ([(commons_thumb(url, smaller[-1]), "reduced")] if smaller else [])
    return [(url, "original")]


def download(url, dest):
    """Fetch url to dest. Returns None on success, or a short reason it failed.
    One try per URL (plus _get's waits for 503): a throttled original falls through
    to the next source instead of waiting ten minutes."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = _get(url, raw=True, timeout=180, tries=1)
    except Exception as e:  # unreachable host, 403, 404, 429 ...
        return f"{type(e).__name__}: {e}"[:160]
    if data[:2] == b"\x1f\x8b":
        # Some servers gzip the response whether or not it was asked for, and urllib
        # doesn't unpack it. No image or video format starts with these two bytes.
        data = gzip.decompress(data)
    tmp = dest.with_suffix(dest.suffix + ".part")
    tmp.write_bytes(data)
    tmp.rename(dest)
    return None


def fetch(item, src_dir, name, originals=False, previous=None):
    """Download the best available source for one item into src_dir.
    Returns (path, label) or (None, reasons). Skips the download when the file from an
    earlier run is already as good as this run can get (anything but 'reduced')."""
    if previous and previous.get("fetched") != "reduced" and not originals:
        path = ROOT / previous["source_file"]
        if path.exists():
            return path, previous["fetched"]
    reasons = []
    for url, label in web_sources(item, originals):
        ext = file_ext(url) or file_ext(item["url"]) or ".jpg"   # image URLs without an extension
        dest = src_dir / f"{name}{'' if label == 'original' else '.' + label}{ext}"
        if dest.exists() and dest.stat().st_size > 0:
            return dest, label
        problem = download(url, dest)
        if not problem:
            return dest, label
        reasons.append(f"{label}: {problem}")
    return None, "; ".join(reasons)


# ---------------------------------------------------------------- web copies

def make_web_images(src, out_dir, name):
    """JPEG copies with the long side capped at each WEB_SIZES value; returns their sizes.

    Never upscales: a 650 px scan gets one 650 px copy (written under the 800 name) and
    the 1600 copy is skipped. Returns {"800": [w, h], "1600": [w, h]} for what exists."""
    from PIL import Image, ImageOps

    Image.MAX_IMAGE_PIXELS = None          # NASA scans can be 40+ megapixels
    made = {}
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "L"):
            # flatten transparency onto the page background rather than black
            bg = Image.new("RGB", im.size, (16, 18, 24))
            im = im.convert("RGBA")
            bg.paste(im, mask=im.split()[-1])
            im = bg
        long_side = max(im.size)
        for size in WEB_SIZES:
            if size > WEB_SIZES[0] and long_side <= WEB_SIZES[WEB_SIZES.index(size) - 1]:
                break                       # the smaller copy is already full size
            dest = out_dir / f"{name}-{size}.jpg"
            if not dest.exists():
                copy = im.copy()
                copy.thumbnail((size, size), Image.LANCZOS)
                dest.parent.mkdir(parents=True, exist_ok=True)
                copy.convert("RGB").save(dest, "JPEG", quality=JPEG_QUALITY, progressive=True)
            with Image.open(dest) as done:
                made[str(size)] = list(done.size)
    return made


def make_web_video(src, out_dir, name):
    """H.264/AAC MP4 at most 960 px wide, plus a poster frame. Returns file names."""
    dest = out_dir / f"{name}.mp4"
    poster = out_dir / f"{name}-poster.jpg"
    out_dir.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-i", str(src),
             "-vf", "scale='min(960,iw)':-2", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "26", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
             "-c:a", "aac", "-b:a", "96k", str(dest)],
            check=True)
    if not poster.exists():
        # a frame a few seconds in: newsreels open on a title card
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "4", "-i", str(dest),
                        "-frames:v", "1", "-q:v", "3", str(poster)], check=True)
    return {"video": dest.name, "poster": poster.name}


# ---------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ids", nargs="*", help="only these event ids")
    parser.add_argument("--refs", nargs="*",
                        help="only items whose ref starts with one of these (e.g. flickr: or nasa:AS12)")
    parser.add_argument("--with-images", action="store_true",
                        help="only events with at least one picked image (the Phase 3 test run)")
    parser.add_argument("--originals", action="store_true",
                        help="fetch full-size originals (for the PDF and print book), not web sizes")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    not_fetched = []
    for ev, item in selected_media(pick_events(args)):
        if args.refs and not item["ref"].startswith(tuple(args.refs)):
            continue
        url, key = item["url"], f"{ev['id']}|{item['ref']}"
        if not is_file_url(url) and item.get("type") != "image":
            not_fetched.append((ev["id"], item["ref"], "a web page, not a file: linked instead"))
            manifest.pop(key, None)
            continue
        if item.get("type") == "document":
            continue   # pages to read are linked, never downloaded
        if item.get("type") == "video" and video_embed(item) and not args.originals:
            # Videos play from their own host on the web pages (Kalin, 2026-12-15).
            manifest.pop(key, None)
            continue
        name = item_name(item, ev)
        previous = manifest.get(key)
        src, label = fetch(item, ORIGINALS / ev["id"], name, args.originals, previous)
        if not src:
            not_fetched.append((ev["id"], item["ref"], label))
            if not previous:
                continue
            src, label = ROOT / previous["source_file"], previous["fetched"]   # keep the stand-in
        out_dir = WEB / ev["id"]
        if previous and previous.get("source_file") != str(src.relative_to(ROOT)):
            for old in out_dir.glob(f"{name}*"):   # a better source arrived: remake the copies
                old.unlink()
        try:
            if item.get("type") == "video":
                entry = make_web_video(src, out_dir, name)
            else:
                entry = {"sizes": make_web_images(src, out_dir, name), "name": name}
        except Exception as e:
            not_fetched.append((ev["id"], item["ref"], f"couldn't convert: {e}"[:160]))
            continue
        entry["source_file"] = str(src.relative_to(ROOT))
        entry["fetched"] = label
        manifest[key] = entry
        print(f"ok  {ev['id']}  {item['ref']}  ({label})", flush=True)

    MEDIA.mkdir(exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=1, sort_keys=True))
    if not_fetched:
        print(f"\nNot fetched ({len(not_fetched)}); build_web.py links to the original instead:")
        for ev_id, ref, why in not_fetched:
            print(f"  {ev_id}  {ref}\n      {why}")
    total = sum(f.stat().st_size for f in WEB.rglob("*") if f.is_file()) if WEB.exists() else 0
    print(f"\n{len(manifest)} items ready; web copies take {total / 1e6:.1f} MB")


if __name__ == "__main__":
    sys.exit(main())
