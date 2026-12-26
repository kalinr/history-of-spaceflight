#!/usr/bin/env python3
"""
Lay out the print book, one two-page spread at a time.

    python3 book/build.py              # the PDF, and a preview JPEG of each spread
    python3 book/build.py --only 10    # just the spread that has page 10, for quick looks

What goes where:
- data/book.yaml says which events are in the book, in what order and how much room each gets.
- data/events has every word: titles, teasers, moments, quotes, captions. Nothing is written here.
  A layout may use part of a text (its first sentence, say) but never changes the wording.
- book/pages_*.py places things by hand, in inches, on a 16.5 x 11 in spread (two facing
  8.25 x 11 in pages). Style rules: docs/book-sample/README.md.

Everything is written to the gitignored build/book/. Pictures come from full-size files in
media/originals when they're there (scripts/fetch_media.py --originals), else from the site's
web copies, which are fine on a screen but too small to print. The build lists each picture's
sharpness at its printed size.

Needs PyYAML, Pillow, numpy, qrcode, playwright and Google Chrome.
"""
import argparse, html, importlib, io, os, re, sys
from pathlib import Path

import numpy as np
import qrcode
from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageOps

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "scripts"), str(REPO / "book")]
from build_text import load_events, load_yaml  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
OUT = REPO / "build" / "book"
DPI = 240            # pictures are scaled down to this at their printed size
PAGE = 8.25          # inches; the right-hand page starts here
QUALITY = 88         # of the JPEGs
BLEED = 0            # inches that anything touching the spread's outer edge is carried past it (print.py sets this)
E = {e["id"]: e for e in load_events()}
MONTHS = "January February March April May June July August September October November December".split()
report = []
used = []            # [event, stem, x, width] of each picture on the spread being drawn, for the credits
drawn = {}           # page number of each spread: (its HTML, its `used`)
# White words on a dark page are set a little heavier (see .w in the CSS): ink spreads, and thin
# strokes can fill in.


# ---------------------------------------------------------------- words

MONTH = "(?:January|February|March|April|May|June|July|August|September|October|November|December)"


def curly(s):
    s = html.escape(str(s), quote=False)
    s = re.sub(r"(^|[\s(\[—])'", r"\1‘", s).replace("'", "’")
    s = re.sub(r'(^|[\s(\[—])"', r"\1“", s).replace('"', "”")
    # Keep "3 June" and "Apollo 1" on one line
    s = re.sub(r"V-2\b|Spacelab-J|Chandrayaan-\d|empty-looking|Tianwen-\d|T-shaped|15-story|star-forming", r'<span style="white-space:nowrap">\g<0></span>', s)
    s = re.sub(rf"\b(\d{{1,2}}) (?={MONTH})", "\\1\u00a0", s)
    return re.sub(r"\b(Apollo|Gemini|Luna|Mariner|Sputnik|Voskhod|Vostok|Soyuz|Pioneer|Telstar|Orbiter) (?=\d)", "\\1\u00a0", s)


def sents(t):
    return re.split(r"(?<=[.!?])\s+(?=[A-Z\"])", t)


def box(x, y, w, inner, cls="", style=""):
    return f'<div class="b {cls}" style="left:{x}in;top:{y}in;width:{w}in;{style}">{inner}</div>'


def paras(*texts):
    return "".join(f"<p>{curly(t)}</p>" for t in texts)


def when(e, x, y=.52, cls=""):
    parts, precision = str(e["date"]).split("-"), e.get("date_precision")
    day = "" if precision == "year" or len(parts) < 2 else MONTHS[int(parts[1]) - 1]
    if day and precision != "month" and len(parts) > 2:
        day = f"{int(parts[2])} {day}"
    return box(x, y, 3, f"<b>{parts[0]}</b>" + (f"<span>{day}</span>" if day else ""), "when " + cls)


def qr(e, x, y=.5):
    code = qrcode.QRCode(border=2, error_correction=qrcode.constants.ERROR_CORRECT_L)
    code.add_data(f"https://www.kalinflash.com/spaceflight/{e['id']}/")
    m = code.get_matrix()
    n = len(m)
    path = "".join(f"M{c} {r}h1v1h-1z" for r, row in enumerate(m) for c, v in enumerate(row) if v)
    return (f'<svg class="b" style="left:{x}in;top:{y}in;width:.62in;height:.62in" viewBox="0 0 {n} {n}">'
            f'<rect width="{n}" height="{n}" fill="#fff"/><path d="{path}" fill="#141821"/></svg>')


def quote(q, x, y, w, cls="", who="speaker"):
    by = q["speaker"] + (f", {q['context']}" if who == "full" and q.get("context") else "")
    return box(x, y, w, f"<p>“{curly(q['text'])}”</p><span>{curly(by)}</span>", "q " + cls)


# ---------------------------------------------------------------- pictures

def source(ev, stem):
    """The best local file of a picture, by the start of its web copy's name."""
    folders = [(REPO / "media/originals" / ev, ""), (REPO / "outputs/web/img" / ev, "-1600"),
               (REPO / "outputs/web/img" / ev, "-800")]
    for folder, size in folders:
        found = sorted(f for f in folder.glob(f"{stem}*{size}.*") if f.suffix.lower() in (".jpg", ".jpeg", ".png")) \
            if folder.is_dir() else []
        if found:
            return found[0]
    raise SystemExit(f"no picture {stem!r} for {ev}")


def media(ev, ref):
    """The data's item for a picture, by any part of its ref."""
    items = E[ev]["media"]
    found = [m for m in items if m["ref"] == ref] or [m for m in items if ref in m["ref"]]
    if len(found) != 1:
        raise SystemExit(f"{ev}: {len(found)} pictures match {ref!r}")
    return found[0]


def cap(ev, ref, first=False):
    c = media(ev, ref)["caption"]
    return curly(sents(c)[0] if first else c)


def original(path, ev):
    """A full-size file made to match its web copy: turned upright, in sRGB, with the same color behind any
    see-through parts, and without the white strip with the photo's number that some of NASA's files have
    along the bottom."""
    im = ImageOps.exif_transpose(Image.open(path))
    profile = im.info.get("icc_profile")
    if profile and im.mode in ("RGB", "CMYK"):
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(profile)), ImageCms.createProfile("sRGB"), outputMode="RGB")
    copy = next((f for size in ("1600", "800") if (f := REPO / "outputs/web/img" / ev / f"{path.stem}-{size}.jpg").exists()), None)
    web = Image.open(copy).convert("RGB") if copy else None
    if im.mode not in ("RGB", "L"):
        clear = im.convert("RGBA")
        behind = (255, 255, 255)
        if web and clear.getchannel("A").getextrema()[0] < 255:
            # The web copy's color where the picture is most see-through
            alpha = np.asarray(clear.getchannel("A").resize(web.size))
            behind = tuple(int(v) for v in np.median(np.asarray(web)[alpha == alpha.min()], axis=0))
        im = Image.new("RGB", clear.size, behind)
        im.paste(clear, mask=clear.getchannel("A"))
    im = im.convert("RGB")
    if web:
        tall = round(im.width * web.height / web.width)
        if tall < im.height * .99:
            im = im.crop((0, 0, im.width, tall))
    return im


def open_picture(ev, stem, crop=None):
    path = source(ev, stem)
    im = original(path, ev) if "originals" in path.parts else Image.open(path).convert("RGB")
    used.append([ev, stem, None, None])
    if crop:       # left, top, right, bottom as fractions
        im = im.crop([round(v * s) for v, s in zip(crop, im.size * 2)])
    return im


def save(im, name, w, h, dpi, cls="", style="", x=0, y=0):
    (OUT / "web").mkdir(parents=True, exist_ok=True)
    kind = "png" if im.mode == "RGBA" else "jpg"
    im.save(OUT / "web" / f"{name}.{kind}", quality=QUALITY)
    report.append((round(dpi), name, w, h))
    if used and used[-1][2] is None:
        used[-1][2:] = x, w
    return (f'<img class="p {cls}" src="web/{name}.{kind}" '
            f'style="left:{x}in;top:{y}in;width:{w}in;height:{h}in;{style}">')


def past_edge(x, y, w, h):
    """How far a box should be carried past the spread's left, top, right and bottom edges: BLEED where it touches."""
    return [BLEED * on for on in (x <= .001, y <= .001, x + w >= 2 * PAGE - .001, y + h >= 10.999)]


def pic(ev, stem, x, y, w, h, fx=.5, fy=.5, zoom=1, crop=None, cls="", style="", edit=None):
    """A picture cropped to w x h inches around a focal point, at most DPI."""
    im = open_picture(ev, stem, crop)
    W, H = im.size
    s = min(W / w, H / h) / zoom
    cw, ch = w * s, h * s
    l, t = min(max(fx * W - cw / 2, 0), W - cw), min(max(fy * H - ch / 2, 0), H - ch)
    r = min(s, DPI)
    more = past_edge(x, y, w, h)
    if any(more) and not edit:       # carry on with the picture itself as far as it goes, then its mirror image
        want = [l - more[0] * s, t - more[1] * s, l + cw + more[2] * s, t + ch + more[3] * s]
        have = [max(want[0], 0), max(want[1], 0), min(want[2], W), min(want[3], H)]
        im = im.crop([round(v) for v in have]).resize((round((have[2] - have[0]) * r / s), round((have[3] - have[1]) * r / s)), Image.LANCZOS)
        im = mirror_out(im, [round(abs(a - b) * r / s) for a, b in zip(want, have)])
    else:
        im = im.crop([round(v) for v in (l, t, l + cw, t + ch)]).resize((round(w * r), round(h * r)), Image.LANCZOS)
        if edit:
            im = edit(im)
        im = mirror_out(im, [round(m * r) for m in more])
    x, y, w, h = [round(v, 4) for v in (x - more[0], y - more[1], w + more[0] + more[2], h + more[1] + more[3])]
    # Two crops of one picture need two names
    part = "-" + "-".join(str(round(v * 1000)) for v in crop) if crop else ""
    return save(im, f"{ev[:10]}-{stem[:24]}-{round(w * 100)}x{round(h * 100)}{part}", w, h, s, cls, style, x, y)


def mirror_out(im, pad):
    l, t, r, b = pad
    return Image.fromarray(np.pad(np.asarray(im), ((t, b), (l, r), (0, 0)), "reflect")) if any(pad) else im


def disc(ev, stem, x, y, d, cx, cy, r, style=""):
    """A round picture: center and radius as fractions of the picture's width."""
    im = open_picture(ev, stem)
    W = im.width
    im = im.crop([round(v * W) for v in (cx - r, cy - r, cx + r, cy + r)])
    s = im.width / d
    im = im.resize((min(im.width, round(d * DPI)),) * 2, Image.LANCZOS)
    m = Image.new("L", (im.width * 3,) * 2, 0)
    ImageDraw.Draw(m).ellipse((2, 2, im.width * 3 - 3, im.width * 3 - 3), fill=255)
    im.putalpha(m.resize(im.size, Image.LANCZOS))
    return save(im, f"{ev[:10]}-{stem[:24]}-disc{round(d * 100)}", d, d, s, x=x, y=y, style=style)


def cutout(ev, stem, x, y, w, outline, of, style=""):
    """A picture cut out along a hand-drawn outline, given in pixels of a copy `of` wide."""
    im = open_picture(ev, stem)
    k, S = im.width / of, 2
    m = Image.new("L", (im.width * S, im.height * S), 0)
    ImageDraw.Draw(m).polygon([(a * k * S, b * k * S) for a, b in outline], fill=255)
    m = m.resize(im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(k * 1.6))
    im.putalpha(m.point(lambda v: 0 if v < 110 else 255 if v > 190 else int((v - 110) * 255 / 80)))
    im = im.crop(im.getbbox())
    W, tall = im.width, round(w * im.height / im.width, 3)
    im.thumbnail((round(w * DPI), round(tall * DPI)), Image.LANCZOS)
    return save(im, f"{ev[:10]}-{stem[:24]}-cut", w, tall, W / w,
                style=style, x=x, y=y)


def fill(x, y, w, h, color):
    l, t, r, b = past_edge(x, y, w, h)
    x, y, w, h = x - l, y - t, w + l + r, h + t + b
    return f'<div class="b" style="left:{x}in;top:{y}in;width:{w}in;height:{h}in;background:{color}"></div>'


def shade(x, y, w, h, css):
    """A soft gradient, so words stay readable over a picture."""
    l, t, r, b = past_edge(x, y, w, h)
    css = css.replace("at 0 0", f"at {l}in {t}in")       # a corner's shadow stays where it was
    x, y, w, h = x - l, y - t, w + l + r, h + t + b
    return f'<div class="b" style="left:{x}in;top:{y}in;width:{w}in;height:{h}in;background:{css}"></div>'


def folio(left, right, lc="", rc=""):
    return box(.6, 10.62, 1, left or "", "folio " + lc) + box(14.9, 10.62, 1, right or "", "folio r " + rc)


CSS = """
@font-face{font-family:Jost;src:url(../../web/static/fonts/jost-latin-wght-normal.woff2);font-weight:100 900}
@font-face{font-family:Serif4;src:url(../../web/static/fonts/source-serif-4-latin-wght-normal.woff2);font-weight:200 900}
@font-face{font-family:Serif4;src:url(../../web/static/fonts/source-serif-4-latin-wght-italic.woff2);font-weight:200 900;font-style:italic}
@page{size:16.5in 11in;margin:0}*{box-sizing:border-box}body{margin:0;-webkit-print-color-adjust:exact}p{margin:0}
.sp{position:relative;width:16.5in;height:11in;overflow:hidden;break-after:page;color:#141821;background:#f3f4f0;font-family:Serif4}
.sp:last-child{break-after:auto}.p,.b{position:absolute;display:block}.w{color:#fff}
.when{font-family:Jost;line-height:1}.when b{display:block;font-size:30pt;font-weight:600;letter-spacing:-.01em}
.when span{font-size:10.5pt;font-weight:500;display:block;margin-top:4pt}
.h{font:600 25pt/1.1 Jost;text-wrap:balance;letter-spacing:-.01em}.h.big{font-size:33pt}.h.md{font-size:20pt;line-height:1.14}
.h.sm{font-size:17pt;font-weight:500;line-height:1.2}
.t{font-size:14pt;line-height:1.45;text-wrap:pretty}.s{font-size:11.5pt;line-height:1.5;text-wrap:pretty}.s p+p{margin-top:8pt}
.c{font:400 8.5pt/1.32 Jost;text-wrap:pretty;opacity:.88}.c p+p{margin-top:7pt}.k{border:.035in solid #fff}
.q{font-size:25pt;line-height:1.22;font-style:italic;font-weight:350;text-wrap:balance}.q span{display:block;font:400 9.5pt/1.35 Jost;margin-top:9pt;opacity:.85}
.q.md{font-size:19pt;line-height:1.28}.q.sm{font-size:15.5pt;line-height:1.32}
.shout{font:700 100pt/1 Jost;color:#e8471d;letter-spacing:-.035em;white-space:nowrap}
.said{font:500 13pt/1.3 Jost}.said i{font-style:normal;opacity:.65;font-weight:400;margin-left:6pt}
.c.w{font-weight:500}.s.w,.t.w{font-weight:440}
.names p{font:400 21pt/1.6 Jost}.folio{font:500 8.5pt/1 Jost;opacity:.7}.folio.r{text-align:right}
"""


def spreads():
    """Every spread of the book, in order: (left page number, page style, function)."""
    return [s for mod in sorted(f.stem for f in Path(__file__).parent.glob("pages_*.py")) for s in importlib.import_module(mod).SPREADS]


def draw(n, make):
    if n not in drawn:
        used.clear()
        page = make()
        drawn[n] = page, [list(u) for u in used]
    return drawn[n][0]


def build(only=None):
    OUT.mkdir(parents=True, exist_ok=True)
    made = [(n, bg, draw(n, make)) for n, bg, make in spreads() if not only or n <= only <= n + 1]
    (OUT / "book.html").write_text(
        f'<!DOCTYPE html><meta charset="utf-8"><title>History of Spaceflight</title><style>{CSS}</style>'
        + "".join(f'<section class="sp" style="{bg}">{h}</section>' for _, bg, h in made), encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        g = b.new_page(viewport={"width": 1584, "height": 1056})
        g.goto((OUT / "book.html").as_uri())
        g.evaluate("document.fonts.ready")
        if not only:
            g.pdf(path=str(OUT / "book.pdf"), prefer_css_page_size=True, print_background=True)
        for (n, _, _), s in zip(made, g.query_selector_all(".sp")):
            s.screenshot(path=str(OUT / f"p{n:03}-{n + 1:03}.jpg"), type="jpeg", quality=88)
        b.close()
    for dpi, name, w, h in sorted(report):
        print(f"{dpi:4} dpi  {w:.2f} x {h:.2f} in  {name}")


if __name__ == "__main__":
    sys.modules["build"] = sys.modules["__main__"]     # the page modules import these helpers
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", type=int, help="a page number")
    build(ap.parse_args().only)
