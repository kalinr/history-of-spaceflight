#!/usr/bin/env python3
"""
Try every search behind edit mode's "Find pictures" buttons and record how many pictures each
finds, in data/search-counts.json (Kalin, 2026-12-22: most of the people searches came up empty).
find_pictures.py reads that file: a button shows its count, and one that finds nothing is left out.

    python3 scripts/check_searches.py                   # try the NASA searches not tried yet
    python3 scripts/check_searches.py --all             # try every NASA search again
    python3 scripts/check_searches.py --commons-js      # print a script for the untried Commons ones
    python3 scripts/check_searches.py --commons-in F    # read that script's answer (JSON) from a file

Commons usually refuses Claude's workspace, so --commons-js makes a script to run on any page in the
desktop app's built-in browser. It answers with bare numbers in a fixed order, so save its answer
before changing any searches. With --all it covers every Commons search again.
"""

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import find_pictures as fp  # noqa: E402
from media_lookup import NASA_API, _get  # noqa: E402
from urllib.parse import urlencode  # noqa: E402

COMMONS_JS = """// Counts Commons search results; run on any page, and call again until it answers with a list.
window.HSC = window.HSC || {q: %s, c: %s, n: {}, busy: false};
if (!HSC.busy) { HSC.busy = true; (async () => {
  const api = async p => { for (;;) {
    const r = await fetch("https://commons.wikimedia.org/w/api.php?" + new URLSearchParams({...p, format: "json", origin: "*", maxlag: "5"}));
    const j = r.status === 200 ? await r.json() : null;
    if (j && j.query) return j.query;
    await new Promise(z => setTimeout(z, 1000 * (+r.headers.get("Retry-After") || 20)));
  } };
  for (let i = 0; i < HSC.c.length; i += 50) {
    const some = HSC.c.slice(i, i + 50), q = await api({action: "query", prop: "categoryinfo", titles: some.map(c => "Category:" + c).join("|")});
    const to = Object.fromEntries((q.normalized || []).map(n => [n.from, n.to])), by = {};
    Object.values(q.pages).forEach(p => by[p.title] = p.categoryinfo ? p.categoryinfo.files + p.categoryinfo.subcats : 0);
    some.forEach(c => HSC.n["cat:" + c] = by[to["Category:" + c] || "Category:" + c] || 0);
  }
  for (const s of HSC.q) HSC.n[s] = (await api({action: "query", list: "search", srnamespace: "6", srlimit: "1", srprop: "", srinfo: "totalhits", srsearch: "filetype:bitmap|drawing " + s})).searchinfo.totalhits;
  HSC.done = true;
})(); }
// a hidden pane slows a page down between calls, so hold this one open
for (const t = Date.now(); !HSC.done && Date.now() - t < 25000;) await new Promise(z => setTimeout(z, 500));
HSC.done ? [...HSC.c.map(c => HSC.n["cat:" + c]), ...HSC.q.map(s => HSC.n[s])] : Object.keys(HSC.n).length + " so far"
"""


def nasa_count(key):
    q, media, y0, y1 = fp.nasa_parts(key)
    params = {"q": q, "media_type": media, "page_size": 1}
    if (y0, y1) != fp.NASA_YEARS:
        params |= {"year_start": y0, "year_end": y1}
    return key, _get(f"{NASA_API}/search?{urlencode(params)}")["collection"]["metadata"]["total_hits"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--commons-js", action="store_true")
    ap.add_argument("--commons-in")
    a = ap.parse_args()
    counts = fp.load_counts()
    keys = sorted({k for k in fp.every_key() if a.all or k not in counts})
    cats = [k[4:] for k in keys if k.startswith("cat:")]
    words = [k[8:] for k in keys if k.startswith("commons:")]
    if a.commons_js:
        print(COMMONS_JS % (json.dumps(words, ensure_ascii=False), json.dumps(cats, ensure_ascii=False)))
        return
    if a.commons_in:
        got = json.loads(Path(a.commons_in).read_text(encoding="utf-8"))
        if len(got) != len(cats) + len(words):
            sys.exit(f"{len(got)} numbers for {len(cats) + len(words)} searches: the searches changed since --commons-js")
        counts |= dict(zip([f"cat:{c}" for c in cats] + [f"commons:{w}" for w in words], got))
    else:
        with ThreadPoolExecutor(6) as ex:
            counts |= dict(ex.map(nasa_count, [k for k in keys if k.startswith("nasa:")]))
    used = set(fp.every_key())
    counts = {k: n for k, n in sorted(counts.items()) if k in used}
    fp.COUNTS.write_text(json.dumps({"checked": date.today().isoformat(), "counts": counts}, ensure_ascii=False, indent=0) + "\n",
                         encoding="utf-8")
    print(f"{len(counts)} of {len(used)} searches counted, {sum(not n for n in counts.values())} of them empty")


if __name__ == "__main__":
    main()
