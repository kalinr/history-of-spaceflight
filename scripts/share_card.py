#!/usr/bin/env python3
"""
Make web/static/share.jpg, the picture chat apps and social sites show under a link to the site
(Kalin, 2026-12-27, for Discord): the logo over Earthrise, 1200 x 630, the shape they all use.
The home page has it, and so does every page without a picture of its own; event pages show
their lead picture instead.

It's a committed file, so the site build needs no browser. Run this again only after the logo,
the site's title or web/share-card.html changes:

    pip install playwright && playwright install chromium
    python3 scripts/share_card.py
"""
import tempfile
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
PICTURE = ROOT / "outputs/web/img/1968-12-24-apollo-8-earthrise/nasa-as08-14-2383-1600.jpg"
OUT = WEB / "static" / "share.jpg"
SIZE = (1200, 630)


def main():
    site = yaml.safe_load((WEB / "site.yaml").read_text())
    env = Environment(loader=FileSystemLoader([WEB, WEB / "templates"]), autoescape=select_autoescape(["html"]))
    html = env.get_template("share-card.html").render(
        title=site["title"], css=(WEB / "static/style.css").as_uri(), picture=PICTURE.as_uri())
    with tempfile.TemporaryDirectory() as tmp:
        page_file, shot = Path(tmp) / "card.html", Path(tmp) / "card.png"
        page_file.write_text(html)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            # Drawn at twice the size, then halved, for smoother edges.
            page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]}, device_scale_factor=2)
            page.goto(page_file.as_uri())
            page.evaluate("document.fonts.ready")
            page.screenshot(path=str(shot))
            browser.close()
        Image.open(shot).convert("RGB").resize(SIZE, Image.LANCZOS).save(
            OUT, quality=88, optimize=True, subsampling=0)
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size / 1000:.0f} KB")


if __name__ == "__main__":
    main()
