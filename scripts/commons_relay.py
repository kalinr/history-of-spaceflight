#!/usr/bin/env python3
"""
Answer Wikimedia Commons requests from bundles fetched through a browser.

Commons throttles and then refuses Claude's workspace (HTTP 429, "robot policy"), but
it answers a person's browser normally. So, when Kalin has the Claude desktop app open,
Claude runs `scripts/commons_relay.js` in the app's built-in browser, on a
commons.wikimedia.org page: it fetches what the scripts need, serially, and packs the
answers into one .tar that the browser saves to Downloads (Kalin clicks Save). Claude
copies the .tar into the workspace and ingests it here. With COMMONS_RELAY set, the
scripts then read Commons from that folder instead of the network:

    export COMMONS_RELAY=build/commons-relay
    python3 scripts/commons_relay.py ingest relay-1.tar     # unpack a bundle into the cache
    python3 scripts/starter_sheets.py --ids ...             # contact sheets from the cache
    python3 scripts/media_add.py spec.yaml --append         # credits and licenses from the cache
    python3 scripts/fetch_media.py --ids ...                # pictures from the cache
    python3 scripts/commons_relay.py needed                 # what the scripts asked for and didn't find
    python3 scripts/commons_relay.py needed --js            # the same, as a line to paste into the browser

What's cached (keys in <folder>/index.json, written by commons_relay.js the same way):
    api:  "cat|Category:X"        a generator=categorymembers listing (starter_sheets.category_files)
          "search|<query>"        a CirrusSearch title list (starter_sheets.commons_search_titles)
          "page|File:<title>"     one file's imageinfo|templates|categories page, with a 330 px
                                  thumburl (media_lookup.commons_items builds its answer from these)
    files: "<url>"                any upload.wikimedia.org file or thumbnail, by its URL
Anything not in the cache is written to <folder>/needed.json and fails the way a blocked
request does, so the scripts carry on and the next browser run can fetch it.
"""

import argparse
import json
import os
import re
import sys
import tarfile
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class RelayMiss(Exception):
    """Not in the relay cache (yet)."""


def folder():
    f = os.environ.get("COMMONS_RELAY")
    if not f:
        return None
    p = Path(f)
    return p if p.is_absolute() else ROOT / p


_index = {}


def index():
    f = folder()
    if f not in _index:
        path = f / "index.json"
        _index[f] = json.loads(path.read_text()) if path.exists() else {"api": {}, "files": {}}
    return _index[f]


def _record(kind, value):
    path = folder() / "needed.json"
    need = json.loads(path.read_text()) if path.exists() else {}
    need.setdefault(kind, [])
    if value not in need[kind]:
        need[kind].append(value)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(need, indent=1, ensure_ascii=False))


def norm_url(url):
    return url.split("?")[0].replace("//thumb.wikimedia.org/", "//upload.wikimedia.org/")


def norm_title(t):
    t = urllib.parse.unquote(t).replace("_", " ").strip()
    ns, _, rest = t.partition(":")
    if not rest:
        ns, rest = "File", t
    ns = ns.capitalize()
    return f"{ns}:{rest[:1].upper()}{rest[1:]}"


def get_file(url):
    """Bytes of an upload.wikimedia.org file from the cache, or RelayMiss."""
    url = norm_url(url)
    rel = index()["files"].get(url)
    if rel and (folder() / rel).exists():
        return (folder() / rel).read_bytes()
    _record("files", url)
    raise RelayMiss(f"not in the Commons relay yet: {url}")


def _api_entry(key):
    rel = index()["api"].get(key)
    if rel and (folder() / rel).exists():
        return json.loads((folder() / rel).read_text())
    return None


def api(params):
    """A Commons API answer from the cache, for the request shapes the scripts make."""
    if "gcmtitle" in params or "cmtitle" in params:
        key = "cat|" + norm_title(params.get("gcmtitle") or params.get("cmtitle"))
        got = _api_entry(key)
        if got is None:
            _record("cats", key[4:])
            raise RelayMiss(key)
        return got
    if "srsearch" in params:
        key = "search|" + params["srsearch"]
        got = _api_entry(key)
        if got is None:
            _record("searches", params["srsearch"])
            raise RelayMiss(key)
        return got
    if "titles" in params and "imageinfo" in params.get("prop", ""):
        width = params.get("iiurlwidth")
        pages, missing = {}, []
        for i, t in enumerate(params["titles"].split("|")):
            page = _api_entry("page|" + norm_title(t))
            if page is None:
                missing.append(norm_title(t))
                continue
            page = json.loads(json.dumps(page))
            if width:
                for ii in page.get("imageinfo") or []:
                    # cached with a 330 px thumbnail; other widths follow Commons' URL pattern
                    if ii.get("thumburl") and int(width) != 330:
                        ii["thumburl"] = re.sub(r"/330px-", f"/{width}px-", ii["thumburl"])
            pages[str(-1 - i) if "pageid" not in page else str(page["pageid"])] = page
        for t in missing:
            _record("pages", t)
        if missing and not pages:
            raise RelayMiss(f"{len(missing)} pages")
        return {"query": {"pages": pages}}
    raise RelayMiss(f"the relay doesn't cover this request: {params}")


# ---------------------------------------------------------------- command line

def ingest(tars):
    f = folder() or ROOT / "build" / "commons-relay"
    f.mkdir(parents=True, exist_ok=True)
    idx = index() if folder() else {"api": {}, "files": {}}
    for t in tars:
        with tarfile.open(t) as tar:
            members = [m for m in tar.getmembers() if m.isfile()]
            part = {"api": {}, "files": {}}
            for m in members:
                name = m.name.lstrip("/")
                if ".." in name.split("/") or not re.match(r"^(api|files)/[\w.-]+$|^index-[\w.-]+\.json$", name):
                    print(f"  skipped unexpected member {m.name!r}", file=sys.stderr)
                    continue
                data = tar.extractfile(m).read()
                if name.startswith("index-"):
                    p = json.loads(data)
                    part["api"].update(p.get("api", {}))
                    part["files"].update(p.get("files", {}))
                else:
                    (f / name).parent.mkdir(parents=True, exist_ok=True)
                    (f / name).write_bytes(data)
            idx["api"].update(part["api"])
            idx["files"].update({norm_url(u): r for u, r in part["files"].items()})
            print(f"{t}: {len(part['api'])} API answers, {len(part['files'])} files")
    (f / "index.json").write_text(json.dumps(idx, indent=0, ensure_ascii=False))
    need = f / "needed.json"
    if need.exists():   # drop what this bundle answered
        n = json.loads(need.read_text())
        n["files"] = [u for u in n.get("files", []) if u not in idx["files"]]
        n["pages"] = [t for t in n.get("pages", []) if "page|" + t not in idx["api"]]
        n["cats"] = [c for c in n.get("cats", []) if "cat|" + c not in idx["api"]]
        n["searches"] = [s for s in n.get("searches", []) if "search|" + s not in idx["api"]]
        need.write_text(json.dumps(n, indent=1, ensure_ascii=False))


def compact_url(u):
    """Short form for pasting into commons_relay.js: 'T1280 a/ab/Name.tif .jpg' for a
    thumbnail (the suffix only when Commons adds one), 'O a/ab/Name.jpg' for an original."""
    m = re.match(r"https://upload\.wikimedia\.org/wikipedia/commons/thumb/(\w/\w\w/([^/]+))/(\d+)px-(.*)$", u)
    if m and m.group(4).startswith(m.group(2)):
        suffix = m.group(4)[len(m.group(2)):]
        return f"T{m.group(3)} {m.group(1)}" + (f" {suffix}" if suffix else "")
    m = re.match(r"https://upload\.wikimedia\.org/wikipedia/commons/(\w/\w\w/[^/]+)$", u)
    return f"O {m.group(1)}" if m else u


def needed(as_js):
    f = folder() or ROOT / "build" / "commons-relay"
    path = f / "needed.json"
    n = json.loads(path.read_text()) if path.exists() else {}
    if not as_js:
        for k, v in n.items():
            print(f"{k}: {len(v)}")
            for x in v:
                print("   ", x)
        return
    job = {k: v for k, v in n.items() if v}
    if "files" in job:
        job["files"] = [compact_url(u) for u in job["files"]]
    print(json.dumps(job, ensure_ascii=False, separators=(",", ":")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("ingest")
    s.add_argument("tars", nargs="+")
    s = sub.add_parser("needed")
    s.add_argument("--js", action="store_true")
    s = sub.add_parser("clear-needed")
    a = ap.parse_args()
    if a.cmd == "ingest":
        ingest(a.tars)
    elif a.cmd == "needed":
        needed(a.js)
    else:
        (folder() / "needed.json").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
