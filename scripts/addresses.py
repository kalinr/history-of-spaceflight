#!/usr/bin/env python3
"""
Addresses that don't lead to a page (Kalin, 2026-12-28), run by build_web.py after every page
is written:

- 404.html, our own "page not found". The server shows it at whatever address was asked for, so
  its links can't be relative like every other page's: they start with the site's folder
  (/spaceflight/...). GitHub Pages picks the same file up by itself; pages.yml changes the
  folder in its copy.
- Redirects from old addresses, listed in web/redirects.yaml. Each one is made twice: as a rule
  in .htaccess, for the real site, and as a tiny page at the old address that sends the browser
  on, for GitHub Pages and anywhere else that ignores .htaccess. On the real site the rule
  answers before the folder is looked at, so the tiny page is only seen there if .htaccess goes.
  They aren't in the sitemap or in the count of pages.
- not-found.php, which sends 404.html with the "404" that search engines look for. The real site
  needs it because GoDaddy ignores .htaccess's own setting for an error page (ErrorDocument) and
  shows its own instead, but leaves alone a "not found" that comes from PHP (2026-12-28).
- A rule in .htaccess that sends www addresses to the same page without www, when base_url in
  web/site.yaml has none (Kalin, 2026-12-29). Calendar files are left out: they answer at both.
- .htaccess itself, from web/templates/htaccess.txt. A mistake in it can take the whole section
  down, so the addresses that go into it may hold only letters, digits and hyphens.
  upload_site.py sends it last, once the pages it names are there.

How it was tested: docs/notes/quick-fixes-2026-12-28.md and docs/notes/no-www-2026-12-29.md.
"""

import re
import sys

from pathlib import Path
from urllib.parse import urlparse

from build_text import load_yaml

WEBSRC = Path(__file__).resolve().parent.parent / "web"

NOT_FOUND_PHP = """<?php
// Sends our "page not found" page (404.html) with the right status. Why it's PHP: scripts/addresses.py.
http_response_code(404);
header("Content-Type: text/html; charset=utf-8");
readfile(__DIR__ . "/404.html");
"""

OLD = re.compile(r"[\w-]+(/[\w-]+)*", re.ASCII)
TARGET = re.compile(r"(?:(?P<page>[\w-]+(?:/[\w-]+)*)/)?(?:#(?P<part>[\w-]+))?", re.ASCII)


def check(site, redirects):
    """Problems with web/redirects.yaml, as readable lines. Looks at the pages just built."""
    problems = []
    for old, to in redirects.items():
        old, to = str(old), str(to or "")
        found = TARGET.fullmatch(to)
        if not OLD.fullmatch(old):
            problems.append(f"{old}: an old address is letters, digits and hyphens, with no slash at the end")
        elif (site.out / old).exists():
            problems.append(f"{old}: it's a page again, so take its line out")
        elif not to or not found:
            problems.append(f"{old}: can't read where it goes ({to or 'nothing given'}); it should look like \"#d1980s\" or some-event/")
        else:
            page = site.out / (found["page"] or "") / "index.html"
            if not page.exists():
                problems.append(f"{old}: goes to {to}, which isn't a page on the site")
            elif found["part"] and f'id="{found["part"]}"' not in page.read_text(encoding="utf-8"):
                problems.append(f"{old}: goes to {to}, but that page has no part called {found['part']}")
    return problems


def build(site):
    redirects = load_yaml(WEBSRC / "redirects.yaml") or {}
    if site.args.with_images:      # a build of only some events: skip what leads to the others
        redirects = {old: to for old, to in redirects.items() if not check(site, {old: to})}
    problems = check(site, redirects)
    if problems:
        sys.exit("Problems in web/redirects.yaml:\n  " + "\n  ".join(problems))

    render = lambda name, **context: site.env.get_template(name).render(**context)
    # No "Send us a note about this page" in its footer: there's no page.
    (site.out / "404.html").write_text(render("not_found.html", **{**site.common(
        None, "404.html", page_title="Page not found", noindex=True), "report_url": None}), encoding="utf-8")
    (site.out / "not-found.php").write_text(NOT_FOUND_PHP, encoding="utf-8")
    for old, to in redirects.items():
        folder = site.out / old
        folder.mkdir(parents=True)
        to_here = "../" * (old.count("/") + 1) + to
        (folder / "index.html").write_text(render("moved.html", site=site.config, to=to_here), encoding="utf-8")
    host = urlparse(site.config["base_url"]).hostname or ""
    www = "" if not host or host.startswith("www.") else re.escape("www." + host)
    (site.out / ".htaccess").write_text(
        render("htaccess.txt", www=www, base_url=site.absolute(""), not_found=site.link(None, "404.html"),
               not_found_php=site.link(None, "not-found.php"),
               redirects=[(old, site.absolute(to)) for old, to in redirects.items()]) + "\n", encoding="utf-8")
