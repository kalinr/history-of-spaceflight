#!/usr/bin/env python3
"""Helpers for laying out book pages. Everything they make goes in the gitignored build/book/.

    python3 book/tools.py info 114 143       words and pictures for those pages' events
    python3 book/tools.py sheets 114 143     contact sheets of those pictures: build/book/sheet-*.jpg
    python3 book/tools.py big EVENT/STEM ... named pictures larger, with a tick every tenth, for crops
    python3 book/tools.py look 114 143       previews four to a sheet: build/book/look-*.jpg (build first)
    python3 book/tools.py overlap 114        words that touch other words or run off the page (build first)
    python3 book/tools.py originals          gets the full-size files for print (NASA's), and lists the ones still missing
    python3 book/tools.py licenses           pictures used so far that aren't plain public domain
"""
import importlib, re, sys, unicodedata
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO, OUT = HERE.parent, HERE.parent / "build/book"
sys.path.insert(0, str(HERE))
import build  # noqa: E402

WEB = REPO / "outputs/web/img"


def planned(lo, hi):
    """(page, size, event id) for each event whose page starts between lo and hi."""
    page = 9
    for p in yaml.safe_load((REPO / "data/book.yaml").read_text())["pages"]:
        if lo <= page <= hi:
            yield from ((page, p["size"], i) for i in p["events"])
        page += 2 if p["size"] == "spread" else 1


def info(lo, hi):
    for page, size, i in planned(int(lo), int(hi)):
        e = build.E[i]
        print(f"\n=== p{page} {size} {i}\nTITLE {e['title']}\nTEASER {e.get('teaser')}")
        for k, m in enumerate(e.get("moments") or []):
            print(f"  M{k} {m}")
        for k, q in enumerate(e.get("quotes") or []):
            print(f"  Q{k} {q['text']} | {q['speaker']} | {q.get('context')}")
        for m in e["media"]:
            if m["type"] == "image" and m.get("selected"):
                print("   IMG", m["ref"][:70], m.get("width"), m.get("height"), m.get("license"), "|", (m.get("caption") or "-")[:140])


def copies(event):
    """The largest web copy of each of an event's pictures, by stem."""
    found = {}
    for f in sorted((WEB / event).glob("*")):
        stem = f.stem.rsplit("-", 1)[0]
        if f.suffix.lower() in (".jpg", ".jpeg", ".png") and (stem not in found or f.stat().st_size > found[stem].stat().st_size):
            found[stem] = f
    return found


def sheets(lo, hi):
    items = [(i, s, f) for _, _, i in planned(int(lo), int(hi)) for s, f in copies(i).items()]
    for k in range(0, len(items), 40):
        sheet = Image.new("RGB", (8 * 196, 5 * 212), (34, 34, 34))
        draw = ImageDraw.Draw(sheet)
        for j, (i, s, f) in enumerate(items[k:k + 40]):
            im = Image.open(f).convert("RGB")
            size, x, y = im.size, j % 8 * 196, j // 8 * 212
            im.thumbnail((192, 164))
            sheet.paste(im, (x, y))
            for n, words in enumerate((i[:30], s[:32], f"{size[0]}x{size[1]}")):
                draw.text((x, y + 166 + 13 * n), words, fill="white")
        sheet.save(OUT / f"sheet-{k // 40}.jpg", quality=88)
    print(len(items), "pictures")


def big(*names):
    sheet = Image.new("RGB", (4 * 490, -(-len(names) // 4) * 490), (34, 34, 34))
    draw = ImageDraw.Draw(sheet)
    for j, name in enumerate(names):
        event, stem = name.split("/")
        im = Image.open(build.source(event, stem)).convert("RGB")
        im.thumbnail((480, 480))
        x, y = j % 4 * 490, j // 4 * 490
        sheet.paste(im, (x, y))
        for k in range(1, 10):
            draw.line((x + im.width * k / 10, y, x + im.width * k / 10, y + 8), fill="yellow")
            draw.line((x, y + im.height * k / 10, x + 8, y + im.height * k / 10), fill="yellow")
    sheet.save(OUT / "big.jpg", quality=88)


def look(lo, hi):
    files = [f for f in sorted(OUT.glob("p*-*.jpg")) if int(lo) <= int(f.stem[1:4]) <= int(hi)]
    for k in range(0, len(files), 4):
        sheet = Image.new("RGB", (2010, 1346), "grey")
        for j, f in enumerate(files[k:k + 4]):
            sheet.paste(Image.open(f).convert("RGB").resize((1000, 667), Image.LANCZOS), (j % 2 * 1010, j // 2 * 677))
        sheet.save(OUT / f"look-{k // 4}.jpg", quality=90)


OVERLAP = """()=>[...document.querySelectorAll('.sp')].flatMap((s,i)=>{const o=s.getBoundingClientRect();
const T=[...s.querySelectorAll('div.b')].filter(d=>d.textContent.trim()).map(d=>{const q=document.createRange();q.selectNodeContents(d);const R=[...q.getClientRects()];
return {t:d.textContent.slice(0,30),l:Math.min(...R.map(r=>r.left))-o.left,r:Math.max(...R.map(r=>r.right))-o.left,a:Math.min(...R.map(r=>r.top))-o.top,b:Math.max(...R.map(r=>r.bottom))-o.top}});
const Q=[...s.querySelectorAll('svg')].map(d=>{const r=d.getBoundingClientRect();return {t:'QR',l:r.left-o.left,r:r.right-o.left,a:r.top-o.top,b:r.bottom-o.top}});
const A=[...T,...Q],out=[];A.forEach((x,j)=>{if(x.b>1042||x.r>1554)out.push([i,'near the edge',x.t]);
A.slice(j+1).forEach(y=>{if(x.l<y.r&&y.l<x.r&&x.a<y.b-3&&y.a<x.b-3)out.push([i,x.t,y.t])})});return out})"""


def overlap(lo):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        g = b.new_page(viewport={"width": 1584, "height": 1056})
        g.goto((OUT / "book.html").as_uri())
        g.evaluate("document.fonts.ready")
        for n, *what in g.evaluate(OVERLAP):
            if 2 * n >= int(lo):
                print(f"p{2 * n}:", " | ".join(what))
        b.close()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")


def licenses():
    """Matches pictures to the data by name, so a few come back with two licenses or none: look those up."""
    used, find = {}, build.source
    build.source = lambda ev, stem: used.setdefault((ev, stem), find(ev, stem))
    sys.modules["build"] = build
    for f in sorted(HERE.glob("pages_*.py")):
        for _, _, draw in importlib.import_module(f.stem).SPREADS:
            draw()
    for ev, stem in used:
        names = lambda r: (r.replace(":", "-"), r.split(":", 1)[-1], r.split("/")[-1])  # noqa: E731
        found = {str(m.get("license")) for m in build.E[ev]["media"] if any(slug(n).startswith(slug(stem)[:18]) for n in names(m["ref"]))}
        if found != {"public-domain"}:
            print(ev, "|", stem, "|", ", ".join(sorted(found)) or "not matched")


def originals():
    """Full-size files go in the gitignored media/originals. NASA's library lets this workspace download them; Commons and
    Flickr allow only a file every ten minutes or so, so those come through Kalin's browser (PLAN, "The Commons relay")."""
    import subprocess
    sys.path.insert(0, str(REPO / "scripts"))
    from fetch_media import item_name
    sys.modules["build"] = build
    need = {}
    for n, _, make in build.spreads():
        if n in (144, 146, 150):
            continue
        build.draw(n, make)
        for ev, stem, _, _ in build.drawn[n][1]:
            name = re.sub(r"-(800|1600)$", "", build.source(ev, stem).stem)
            need[ev, name] = next(m for m in build.E[ev]["media"] if m["type"] == "image" and item_name(m, build.E[ev]) == name)
    # The cover's picture of the crowd is on Commons in the data, but NASA's library has it too
    need["2026-04-01-artemis-ii", "artemis2-families"] = {"url": "https://images-assets.nasa.gov/image/NHQ202604010110/NHQ202604010110~orig.jpg"}
    missing = []
    for (ev, name), m in need.items():
        folder = REPO / "media/originals" / ev
        if any((folder / (name + end)).exists() for end in (".jpg", ".png")):
            continue
        url = m["url"].replace("http://", "https://")
        if "nasa.gov" not in url:
            missing.append(f"{ev}/{name} {url}")
            continue
        folder.mkdir(parents=True, exist_ok=True)
        part = folder / (name + ".part")
        if subprocess.run(["curl", "-sfL", "--max-time", "150", "-o", str(part), url]).returncode:
            missing.append(f"{ev}/{name} {url}")
            continue
        im = Image.open(part)
        if im.format in ("JPEG", "PNG"):
            part.rename(folder / (name + (".jpg" if im.format == "JPEG" else ".png")))
        else:                                  # NASA's TIFFs
            im.convert("RGB").save(folder / (name + ".jpg"), quality=95)
            part.unlink()
    print(len(need) - len(missing), "of", len(need), "are here. Still missing:", *missing, sep="\n")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("info", "sheets", "big", "look", "overlap", "originals", "licenses"):
        sys.exit(__doc__)
    globals()[sys.argv[1]](*sys.argv[2:])
