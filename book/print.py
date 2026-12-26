#!/usr/bin/env python3
"""
The print file for KDP: single pages with bleed, in build/print/interior.pdf.

    python3 book/print.py              # all 150 pages, then what KDP would complain about
    python3 book/print.py --pages 114 121      # just some, for a quick look

KDP takes single pages, not spreads, and trims an eighth of an inch off the top, bottom and outer edge of each. So:
- Pages are 8.375 x 11.25 in. Pictures and colors that touch an edge are carried past it (`BLEED` in build.py).
- Everything is made 3 percent smaller, so words near the bottom stay KDP's 0.375 in away from the trim.
- Pictures go in at up to 300 dpi, from media/originals where the full-size file is there (see book/README.md).
"""
import argparse, sys

import build
from build import REPO, spreads

sys.modules["build"] = build
SIZE, WIDE, TALL, TRIM, SAFE = .97, 8.375, 11.25, .125, .375
FOLDER = REPO / "build" / "print"

# Words closer to the trim or the fold than KDP allows. Pages are measured as the browser lays them out.
CHECK = """()=>[...document.querySelectorAll('.pg')].flatMap(p=>{const o=p.getBoundingClientRect(),left=p.dataset.n%%2==0,out=[];
[...p.querySelectorAll('.b')].filter(d=>d.tagName=='DIV'&&d.innerText.trim()).forEach(d=>{const walk=document.createTreeWalker(d,4),R=[];
while(walk.nextNode()){const q=document.createRange();q.selectNodeContents(walk.currentNode);R.push(...q.getClientRects())}
R.filter(r=>r.width>1).forEach(r=>{const l=(r.left-o.left)/96,t=(r.top-o.top)/96,e=(r.right-o.left)/96,b=(r.bottom-o.top)/96;
if(e<=0||l>=%(w)s)return;const inL=left?%(t)s+%(s)s:%(s)s,inR=left?%(w)s-%(s)s:%(w)s-%(t)s-%(s)s;
if(l<inL-.005||e>inR+.005||t<%(t)s+%(s)s-.005||b>%(h)s-%(t)s-%(s)s+.005)out.push(p.dataset.n+': '+d.innerText.trim().slice(0,50))})});return [...new Set(out)]})"""


def exact_size():
    """Chrome rounds the page up by a hair; KDP wants the exact size. Also checks that the pages really fill it:
    Chrome shrinks a page to fit when anything sticks out of it, which leaves white at the right and bottom."""
    import pypdfium2
    from pypdf import PdfWriter
    from pypdf.generic import RectangleObject
    path = FOLDER / "interior.pdf"
    pdf = PdfWriter(clone_from=str(path))
    for page in pdf.pages:
        top = float(page.mediabox.top)
        page.mediabox = page.cropbox = RectangleObject((0, top - TALL * 72, WIDE * 72, top))
    pdf.write(str(path))
    for n, page in enumerate(pypdfium2.PdfDocument(str(path)), 1):
        im = page.render(scale=.5).to_pil().convert("RGB")
        if im.getpixel((im.width - 2, im.height - 2)) == (255, 255, 255) == im.getpixel((im.width - 2, im.height // 2)):
            sys.exit(f"page {n} of the PDF doesn't fill its sheet")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pages", type=int, nargs=2, metavar=("FIRST", "LAST"), default=(1, 150))
    first, last = ap.parse_args().pages
    build.OUT, build.DPI, build.BLEED = FOLDER, 300, .4
    FOLDER.mkdir(parents=True, exist_ok=True)
    pages, soft = [], {}
    for n, bg, make in spreads():
        if n + 1 < first or n > last:
            continue
        build.report.clear()
        page = build.draw(n, make)
        soft.update({name: (dpi, n) for dpi, name, _, _ in build.report if dpi < 200})
        for number in (n, n + 1):
            if max(first, 1) <= number <= min(last, 150):
                x = (WIDE if number % 2 == 0 else 0) - 8.25 * SIZE
                y = TALL / 2 - 5.5 * SIZE
                pages.append(f'<section class="pg" data-n="{number}" style="{bg}"><div class="sp" style="left:{x}in;top:{y}in;transform:scale({SIZE});transform-origin:0 0">{page}</div></section>')
    css = build.CSS.replace("@page{size:16.5in 11in", f"@page{{size:{WIDE}in {TALL}in").replace(".sp{position:relative;", ".sp{position:absolute;")
    css = css.replace("overflow:hidden;break-after:page;color:#141821;background:#f3f4f0;", "").replace(".sp:last-child{break-after:auto}", "")
    css += f".pg{{position:relative;width:{WIDE}in;height:{TALL}in;overflow:clip;contain:strict;break-after:page;color:#141821;background:#f3f4f0}}.pg:last-child{{break-after:auto}}"
    page = FOLDER / "interior.html"
    page.write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>History of Spaceflight</title><style>{css}</style>' + "".join(pages), encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        g = b.new_page(viewport={"width": 804, "height": 1080})
        g.set_default_timeout(600_000)
        g.goto(page.as_uri())
        g.evaluate("document.fonts.ready")
        for problem in g.evaluate(CHECK % {"w": WIDE, "h": TALL, "t": TRIM, "s": SAFE}):
            print("too near the edge, page", problem)
        g.pdf(path=str(FOLDER / "interior.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()
    exact_size()
    for name, (dpi, n) in sorted(soft.items(), key=lambda s: s[1]):
        print(f"{dpi:4} dpi, page {n} or {n + 1}: {name}")
    print(len(pages), "pages,", round((FOLDER / "interior.pdf").stat().st_size / 1e6), "MB")


if __name__ == "__main__":
    main()
