#!/usr/bin/env python3
"""
The free version of the book, for reading on a screen (Kalin, 2026-12-26). The site's Downloads page offers it.

    python3 book/screen.py             # build/screen/history-of-spaceflight.pdf, to look at
    python3 book/screen.py --publish   # and copy it to web/book/ with its cover; the site build puts them at /book/

How it differs from the print file:
- Facing pages are one wide page, since many pictures cross the fold. The covers and page 1 are single pages.
- The blank last page is left out, and there is no bleed.
- The codes are links to their events' pages; web addresses and the index's page numbers are links too.
- It has bookmarks: every story, by decade.
- Pictures are at most 150 dpi, to keep the download reasonable.

Needs qpdf as well as what build.py needs. Run `python3 book/tools.py originals` first, or pictures come from the site's smaller copies.
Each published version stays in the repo's history at its full size, so publish when it's worth it, not on
every change. GitHub refuses files over 100 MB.
"""
import argparse, re, shutil, subprocess, sys

import build
from build import E, REPO, curly, load_yaml, spreads

sys.modules["build"] = build
FOLDER, PUBLIC = REPO / "build" / "screen", REPO / "web" / "book"
NAME = "history-of-spaceflight.pdf"
SITE = "https://www.kalinflash.com/spaceflight/"
BOOK = load_yaml(REPO / "data/book.yaml")


def linked_qr(e, x, y=.5, plain=build.qr):
    """The code, as a link to the page it stands for."""
    svg = plain(e, x, y)
    place = re.search(r'style="([^"]*)"', svg).group(1)
    return f'<a class="b" href="{SITE}{e["id"]}/" style="{place}">' + svg.replace(place, "left:0;top:0;width:100%;height:100%", 1) + "</a>"


build.qr = linked_qr         # before the pages_*.py modules take their copy of it


def links(page):
    """Web addresses in the text, as links."""
    for text, url in (("kalinflash.com/spaceflight", SITE), ("creativecommons.org/licenses", "https://creativecommons.org/licenses/"),
                      ("data.gov.in", "https://www.data.gov.in/")):
        page = re.sub(rf"(?<![\w./]){re.escape(text)}(?![\w/])", f'<a href="{url}">{text}</a>', page)
    return page


def index_links(page):
    """The index's page numbers, as links to those pages."""
    def numbers(m):
        return "<u>" + re.sub(r"(\d+)(\u2060–\u2060\d+)?", r'<a href="#p\1">\g<0></a>', m.group(1)) + "</u>"
    return re.sub(r"<u>(.*?)</u>", numbers, page)


def sheets():
    """Every page of the PDF: (label, width in inches, HTML)."""
    import cover
    k = 11 / (cover.H - 2 * cover.WRAP)            # what the closed book shows, made 11 in tall
    sheet, off = cover.cover(), (cover.PANEL * k - 8.25) / 2
    side = lambda left: (f'<div class="sp" style="width:{cover.W}in;height:{cover.H}in;left:{-left * k - off}in;top:{-cover.WRAP * k}in;'  # noqa: E731
                         f'transform:scale({k});transform-origin:0 0">{links(sheet)}</div>')
    yield "Front cover", 8.25, side(cover.FOLD2)
    for n, bg, make in spreads():
        if n >= 150:
            continue
        page = links(build.draw(n, make))
        if n == 8:
            print_note, note = curly(BOOK["opening"]["notes"][0]), curly(BOOK["opening"]["screen_note"])
            assert print_note in page
            page = page.replace(print_note, note)
        if n == 146:
            page = index_links(page)
        if n == 0:          # the left half is the inside of the cover
            yield "1", 8.25, f'<i id="p1"></i><div class="sp" style="left:-8.25in;top:0;{bg}">{page}</div>'
        else:
            marks = f'<i id="p{n}"></i><i id="p{n + 1}" style="left:8.25in"></i>'
            yield f"{n}–{n + 1}", 16.5, f'{marks}<div class="sp" style="left:0;top:0;{bg}">{page}</div>'
    yield "Back cover", 8.25, side(cover.WRAP - .045)      # the front's black starts just before the fold


def bookmarks(labels):
    """[(title, sheet number, [children])]: the opening, each decade with its stories, the credits and index."""
    where = {int(n): i for i, label in enumerate(labels) for n in re.findall(r"\d+", label)}
    top, page = [("Opening", where[1], [])], 9
    for p in BOOK["pages"]:
        for ev in p["events"]:
            e = E[ev]
            year = str(e.get("date", ""))[:4]
            name = "The future" if not year else "Before the 1940s" if year < "1940" else f"{year[:3]}0s"
            if name not in [t[0] for t in top]:
                top.append((name, where[page], []))
            group = next(t for t in top if t[0] == name)
            group[2].append((f"{year}: {e['title']}" if year else e["title"], where[page]))
        page += 2 if p["size"] == "spread" else 1
    return top + [("Picture credits", where[144], []), ("Index", where[146], [])]


def finish(path, labels):
    """Bookmarks, page labels and the title, and a check that every page came out whole."""
    from pypdf import PdfWriter
    from pypdf.generic import ArrayObject, DictionaryObject, NameObject, NumberObject, TextStringObject
    pdf = PdfWriter(clone_from=str(path))
    if len(pdf.pages) != len(labels):
        sys.exit(f"{len(pdf.pages)} pages in the PDF, not {len(labels)}")
    for title, at, children in bookmarks(labels):
        parent = pdf.add_outline_item(title, at, is_open=False)
        for name, sheet in children:
            pdf.add_outline_item(name, sheet, parent=parent)
    pdf.root_object[NameObject("/PageLabels")] = DictionaryObject({NameObject("/Nums"): ArrayObject(
        v for i, label in enumerate(labels) for v in (NumberObject(i), DictionaryObject({NameObject("/P"): TextStringObject(label)})))})
    pdf.root_object[NameObject("/Lang")] = TextStringObject("en-US")
    pdf.add_metadata({"/Title": "History of Spaceflight", "/Author": BOOK["cover"]["author"], "/Subject": SITE})
    loose = path.with_suffix(".tmp")
    pdf.write(str(loose))
    # Laid out so a browser can show the first pages before the rest has arrived
    subprocess.run(["qpdf", "--linearize", "--object-streams=generate", str(loose), str(path)], check=True)
    loose.unlink()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--publish", action="store_true", help="copy the PDF to web/book/")
    args = ap.parse_args()
    build.OUT, build.DPI, build.QUALITY = FOLDER, 150, 82
    FOLDER.mkdir(parents=True, exist_ok=True)
    made = list(sheets())
    css = build.CSS.replace("@page{size:16.5in 11in;margin:0}", "@page one{size:8.25in 11in;margin:0}@page two{size:16.5in 11in;margin:0}")
    css = css.replace(".sp{position:relative;", ".sp{position:absolute;").replace("break-after:page;", "").replace(".sp:last-child{break-after:auto}", "")
    css += ("a{color:inherit;text-decoration:none}.pg{position:relative;height:11in;overflow:clip;contain:strict;break-after:page}.pg:last-child{break-after:auto}"
            ".pg>i{position:absolute;left:0;top:0;width:1px;height:1px}.one{page:one;width:8.25in}.two{page:two;width:16.5in}")
    page = FOLDER / "screen.html"
    page.write_text(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>History of Spaceflight</title><style>{css}</style>'
                    + "".join(f'<section class="pg {"one" if w < 9 else "two"}">{h}</section>' for _, w, h in made), encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        g = b.new_page(viewport={"width": 1584, "height": 1056})
        g.set_default_timeout(600_000)
        g.goto(page.as_uri())
        g.evaluate("document.fonts.ready")
        g.pdf(path=str(FOLDER / NAME), prefer_css_page_size=True, print_background=True)
        b.close()
    finish(FOLDER / NAME, [label for label, _, _ in made])
    size = (FOLDER / NAME).stat().st_size
    print(len(made), "pages,", round(size / 1e6, 1), "MB")
    if args.publish:
        if size > 95e6:
            sys.exit("too big for GitHub; not published")
        PUBLIC.mkdir(parents=True, exist_ok=True)
        shutil.copy2(FOLDER / NAME, PUBLIC / NAME)
        # The front cover, for the Downloads page
        import pypdfium2
        cover_page = pypdfium2.PdfDocument(str(FOLDER / NAME))[0]
        cover_page.render(scale=600 / cover_page.get_width()).to_pil().convert("RGB").save(PUBLIC / "cover.jpg", quality=84)


if __name__ == "__main__":
    main()
