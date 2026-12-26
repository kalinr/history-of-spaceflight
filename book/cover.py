#!/usr/bin/env python3
"""
The print book's cover: back, spine and front as one sheet, for a KDP hardcover (case laminate).

    python3 book/cover.py       # build/book/cover.pdf for KDP, cover-look.jpg as it will look, and
                                # cover-guides.jpg with KDP's lines on it

Sizes are from KDP's cover calculator (https://kdp.amazon.com/cover-calculator), read on 2026-12-25 for a
hardcover, premium color, white paper, 8.25 x 11 in, 150 pages. If the page count changes, look them up again:
the spine changes with it.

No astronauts or NASA logos on the cover: NASA doesn't allow its current astronauts on commercial products,
and wants clearance for any of its people or logos on cover art, even in a helmet
(https://www.nasa.gov/nasa-brand-center/images-and-media/).

Words are in data/book.yaml, `cover`. Use full-size pictures: put them in media/originals first.
"""
import sys

import build
from build import OUT, REPO, box, curly, fill, load_yaml, pic, shade

sys.modules["build"] = build
from pages_001_008 import logo  # noqa: E402

W, H = 18.616, 12.417                    # the whole sheet
WRAP, PANEL, SPINE, HINGE = .591, 8.447, .541, .394
FOLD1, FOLD2 = WRAP + PANEL, WRAP + PANEL + SPINE     # the spine's two edges
WORDS = load_yaml(REPO / "data/book.yaml")["cover"]
BARCODE = (FOLD1 - HINGE - .25 - 2, H - WRAP - .125 - .375 - 1.2, 2, 1.2)   # Amazon prints it here


def rocket_up(x, y, w, h):
    """The logo's rocket pointing up the spine, with its exhaust trailing down."""
    ship = "M0-31C1.6-27 2.3-24 2.3-21.6L4.5-16.6 2.3-17.4V-10.5L6.2 2.2 2-.4H-2L-6.2 2.2-2.3-10.5V-17.4L-4.5-16.6-2.3-21.6C-2.3-24-1.6-27 0-31Z"
    half = "M0-31C1.6-27 2.3-24 2.3-21.6L4.5-16.6 2.3-17.4V-10.5L6.2 2.2 2-.4H0Z"
    return (f'<svg class="b" style="left:{x}in;top:{y}in;width:{w}in;height:{h}in" viewBox="-8 -33 16 {16 * h / w}">'
            '<defs><linearGradient id="up" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0c2"/><stop offset=".15" stop-color="#ffa03f"/>'
            '<stop offset=".4" stop-color="#ff5a2e"/><stop offset=".7" stop-color="#dc3d1a" stop-opacity=".9"/><stop offset="1" stop-color="#a8230f" stop-opacity=".4"/></linearGradient></defs>'
            f'<path fill="url(#up)" d="M-1.8 0H1.8L.25 {16 * h / w - 34}H-.25Z"/><path fill="#fff" d="{ship}"/><path fill="#8790a3" d="{half}"/></svg>')


def cover():
    # Front: Earthrise, its black sky and the Moon carried on around the spine. The edge between the two pictures
    # sits a hair onto the back, so a small shift in binding never shows blue on the spine.
    edge, side = FOLD1 - .05, 13.7
    left = FOLD2 + PANEL / 2 - .567 * side
    front = fill(edge, 0, W - edge, H, "#000")
    front += (f'<div class="b" style="left:{edge}in;top:0;width:{W - edge}in;height:{H}in;overflow:hidden">'
              + pic("1968-12-24-apollo-8-earthrise", "nasa-as08-14-2383", round(left - edge, 3), round(H - side, 3), side, side) + "</div>")
    front += logo(FOLD2 + 1.05, 1.75, 1.02) + box(FOLD2 + HINGE, H - WRAP - 1.0, PANEL - HINGE, curly(WORDS["author"]), "w", "font:500 17pt/1 Jost;text-align:center;text-shadow:0 0 .1in #000a")
    # Spine
    spine = rocket_up(FOLD1 + SPINE / 2 - .14, WRAP + .4, .28, 1.9)
    spine += (f'<div class="b w" style="left:{FOLD1}in;top:{WRAP + 2.55}in;width:{SPINE}in;height:5in;writing-mode:vertical-rl;line-height:{SPINE}in;'
              'font-family:Jost;font-size:19pt;white-space:nowrap"><span style="font-weight:400">History of</span> <b style="font-weight:600">Spaceflight</b></div>')
    # Back
    back = pic("2026-04-01-artemis-ii", "artemis2-families", 0, 0, edge, H, .5, .5) + shade(0, 0, 6, 7, "radial-gradient(ellipse 5.8in 6.8in at 0 0,#021a3ca8 35%,transparent)")
    back += box(WRAP + .7, WRAP + .75, 2.95, "".join(f'<p style="margin-bottom:11pt">{curly(t)}</p>' for t in WORDS["blurb"])
                + f'<p style="font:500 11pt/1 Jost;margin-top:20pt">{WORDS["site"]}</p>', "t w", "font-size:15pt;line-height:1.42")
    return back + front + spine


def guides():
    """KDP's lines: folds, the wrap, the safe edges and the barcode."""
    line = lambda x, y, w, h, c="#ff2d95": f'<div class="b" style="left:{x}in;top:{y}in;width:{w}in;height:{h}in;border:.02in dashed {c}"></div>'  # noqa: E731
    a = line(WRAP, WRAP, W - 2 * WRAP, H - 2 * WRAP) + line(FOLD1, 0, SPINE, H)
    safe = WRAP + .125
    a += line(safe, safe, FOLD1 - HINGE - safe, H - 2 * safe, "#7dff5a") + line(FOLD2 + HINGE, safe, FOLD1 - HINGE - safe, H - 2 * safe, "#7dff5a")
    return a


def main():
    build.DPI = 300
    OUT.mkdir(parents=True, exist_ok=True)
    sheet = cover()
    mark = box(*BARCODE[:3], "barcode", "", f"height:{BARCODE[3]}in;background:#fff;color:#999;font:500 11pt/{BARCODE[3]}in Jost;text-align:center")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        g = b.new_page(viewport={"width": round(W * 96), "height": round(H * 96)})
        for name, extra in (("cover", ""), ("cover-guides", mark + guides()), ("cover-look", mark)):
            css = build.CSS.replace("@page{size:16.5in 11in", f"@page{{size:{W}in {H}in").replace("width:16.5in;height:11in", f"width:{W}in;height:{H}in")
            (OUT / "cover.html").write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>History of Spaceflight, cover</title><style>{css}</style><section class="sp">{sheet}{extra}</section>', encoding="utf-8")
            g.goto((OUT / "cover.html").as_uri())
            g.evaluate("document.fonts.ready")
            if not extra:
                g.pdf(path=str(OUT / "cover.pdf"), prefer_css_page_size=True, print_background=True)
            g.screenshot(path=str(OUT / f"{name}.jpg"), type="jpeg", quality=92)
        b.close()
    # What the closed book shows, laid flat: the sheet without the part that wraps inside
    from PIL import Image
    im, k = Image.open(OUT / "cover-look.jpg"), 96 * WRAP
    im.crop((round(k), round(k), round(im.width - k), round(im.height - k))).save(OUT / "cover-look.jpg", quality=92)
    for dpi, name, w, h in build.report:
        print(f"{dpi:4} dpi  {w:.2f} x {h:.2f} in  {name}")


if __name__ == "__main__":
    main()
