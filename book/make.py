#!/usr/bin/env python3
"""
Make a book from a recipe, on a computer with this repo: the same pages as /book/ on the site.

    python3 scripts/build_web.py --out build/site       # once, and again after changing the design or the data
    python3 book/make.py recipe.json my-book.pdf
    python3 book/make.py recipe.json my-book.pdf --look build/look     # and a picture of every page

The recipe's format is in docs/make-your-own-book.md. Needs playwright and Chrome or Chromium.
"""
import argparse, functools, http.server, json, os, shutil, threading
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recipe")
    ap.add_argument("pdf")
    ap.add_argument("--site", default=str(REPO / "build/site"), help="a folder build_web.py made")
    ap.add_argument("--look", help="a folder for a JPEG of every page")
    args = ap.parse_args()
    if not (Path(args.site) / "book/index.html").exists():
        raise SystemExit(f"No site in {args.site}. Run: python3 scripts/build_web.py --out build/site")
    recipe = json.loads(Path(args.recipe).read_text(encoding="utf-8"))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=args.site))
    threading.Thread(target=server.serve_forever, daemon=True).start()

    from playwright.sync_api import sync_playwright
    chrome = next((c for c in map(shutil.which, ("google-chrome", "chromium", "chromium-browser")) if c), None)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"] if hasattr(os, "geteuid") and os.geteuid() == 0 else [])
        page = b.new_page(viewport={"width": 1280, "height": 1100})
        page.set_default_timeout(600_000)
        page.goto(f"http://127.0.0.1:{server.server_port}/book/index.html?wait")
        page.wait_for_function("window.BookMaker")
        made = page.evaluate("r => BookMaker.load(r)", recipe)
        page.evaluate("""() => Promise.all([...document.querySelectorAll('#pages img[data-full]')].map(i => {
            i.loading = "eager"; i.src = i.dataset.full; return i.decode().catch(() => {}); }))""")
        print(f"{made['stories']} events, {made['pages']} pages")
        for note in page.locator("#problems p").all_inner_texts():
            print("-", note)
        page.pdf(path=args.pdf, prefer_css_page_size=True, print_background=True)
        if args.look:
            out = Path(args.look)
            out.mkdir(parents=True, exist_ok=True)
            page.add_style_tag(content=".bk-shelf{--z:1!important}")
            for i, s in enumerate(page.locator("#pages .bk-page").all(), 1):
                s.screenshot(path=str(out / f"p{i:03}.jpg"), type="jpeg", quality=85)
        b.close()
    from_size = Path(args.pdf).stat().st_size
    print(f"{args.pdf}: {from_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
