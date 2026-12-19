#!/usr/bin/env python3
"""
The "How far from Earth people have gone" page (Kalin, 2026-12-18): one chart of the
farthest any person got from Earth in each year since 1961, from data/farthest.yaml.

Run by build_web.py (farthest.build). `python3 scripts/farthest.py` just checks the data.

The chart is a plain inline SVG written at build time, so it shows with no script, prints,
and can be read by search engines; farthest.js adds the hover and focus tooltips. Its
x positions are percentages and its y positions pixels, so it stretches to any width
while the text stays the same size. Labels that need room carry the class `ann-wide`
and are hidden on narrow screens, where the list under the chart says the same thing.
Every value is also in the table under the chart (dataviz rule: tooltips never gate).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "farthest.yaml"
KM_PER_MILE = 1.609344

# Chart geometry (pixels down the page; across, everything is a percentage).
TOP, BASE, HEIGHT = 64, 300, 330      # plot top, baseline, whole chart
YMAX = 420_000                        # km at the top of the plot
GRID = (100_000, 200_000, 300_000)   # no 400K line: the Moon's dashed line sits just under it
LONG_GAP = 10                         # runs of Earth-orbit years at least this long get a label


def load():
    import yaml
    return yaml.safe_load(DATA_FILE.read_text())


def km_of(entry):
    return round(entry["km"]) if "km" in entry else round(entry["miles"] * KM_PER_MILE)


def miles_of(entry):
    return round(entry["miles"]) if "miles" in entry else round(entry["km"] / KM_PER_MILE)


def check(data, event_ids=None):
    """Problems with data/farthest.yaml, as readable lines."""
    problems = []
    for key in ("title", "lead", "first_year", "last_year", "moon", "years"):
        if key not in data:
            problems.append(f"farthest.yaml: missing '{key}'")
    if problems:
        return problems
    seen = set()
    for group in ("years", "earth_orbit"):
        for e in data.get(group) or []:
            where = f"farthest.yaml {group} {e.get('year')}"
            if ("km" in e) == ("miles" in e):
                problems.append(f"{where}: give exactly one of km or miles")
            if not (e.get("source") or {}).get("url"):
                problems.append(f"{where}: needs a source with a url")
            if not e.get("flight"):
                problems.append(f"{where}: needs 'flight'")
            if event_ids is not None and e.get("event") and e["event"] not in event_ids:
                problems.append(f"{where}: unknown event {e['event']!r}")
            if group == "years":
                if e.get("year") in seen:
                    problems.append(f"{where}: one entry per year")
                seen.add(e.get("year"))
                if not data["first_year"] <= e.get("year", 0) <= data["last_year"]:
                    problems.append(f"{where}: outside first_year..last_year")
    return problems


def fmt(n):
    return f"{n:,}"


def compact(n):
    return "0" if n == 0 else f"{n // 1000:,}K"


def y_of(km):
    return round(BASE - km / YMAX * (BASE - TOP), 1)


def pct(x):
    return f"{x:.3f}%".replace(".000%", "%")


def gap_runs(first, last, bar_years):
    """[(start, end)] runs of years with no bar."""
    runs, start = [], None
    for y in range(first, last + 2):
        if y <= last and y not in bar_years:
            start = y if start is None else start
        elif start is not None:
            runs.append((start, y - 1))
            start = None
    return runs


def svg(data, esc):
    """The chart as an inline SVG string. esc escapes text for HTML."""
    first, last = data["first_year"], data["last_year"]
    n = last - first + 1
    slot = 100 / n
    bars = {e["year"]: e for e in data["years"]}
    orbit_tops = {e["year"]: e for e in data.get("earth_orbit") or []}
    out = [f'<svg class="chart" width="100%" height="{HEIGHT}" role="group" '
           f'aria-labelledby="chart-title" aria-describedby="chart-desc">',
           '<defs><clipPath id="plot-clip" clipPathUnits="userSpaceOnUse">'
           f'<rect x="0" y="0" width="100%" height="{BASE}"/></clipPath></defs>']

    # Gridlines and their labels (recessive; the labels sit on the line at the left).
    out.append('<g class="grid" aria-hidden="true">')
    for v in GRID:
        y = y_of(v)
        out.append(f'<line x1="0" x2="100%" y1="{y}" y2="{y}"/>'
                   f'<text x="0" y="{y - 5}">{compact(v)}</text>')   # the unit is in the chart's title
    out.append(f'<line class="base" x1="0" x2="100%" y1="{BASE}" y2="{BASE}"/>')
    for year in range(first, last + 1):
        if year == first or year % 10 == 0:
            x = (year - first + .5) * slot
            anchor = ' text-anchor="start"' if year == first else ' text-anchor="middle"'
            tx = 0 if year == first else x
            out.append(f'<line class="tick" x1="{pct(x)}" x2="{pct(x)}" y1="{BASE}" y2="{BASE + 5}"/>'
                       f'<text class="year"{anchor} x="{pct(tx)}" y="{BASE + 21}">{year}</text>')
    out.append("</g>")

    # The Moon's average distance: a dashed reference line with its name and number.
    moon = data["moon"]
    my = y_of(moon["km"])
    out.append(f'<g class="ref" aria-hidden="true"><line x1="0" x2="100%" y1="{my}" y2="{my}"/>'
               f'<text x="50%" y="{my - 7}" text-anchor="middle">{esc(moon["label"])}: {fmt(moon["km"])} km</text></g>')

    # Runs of years in Earth orbit: a bracket just above the baseline, named.
    out.append('<g class="gap" aria-hidden="true">')
    for a, b in gap_runs(first, last, bars):
        x1, x2 = (a - first) * slot, (b - first + 1) * slot
        yb = BASE - 12
        cls = "" if b - a + 1 >= LONG_GAP else " ann-wide"
        out.append(f'<g class="bracket{cls}"><line x1="{pct(x1)}" x2="{pct(x2)}" y1="{yb}" y2="{yb}"/>'
                   f'<line x1="{pct(x1)}" x2="{pct(x1)}" y1="{yb}" y2="{yb + 5}"/>'
                   f'<line x1="{pct(x2)}" x2="{pct(x2)}" y1="{yb}" y2="{yb + 5}"/>')
        mid = pct((x1 + x2) / 2)
        if b - a + 1 >= LONG_GAP:
            top = max((e for y, e in orbit_tops.items() if a <= y <= b), key=km_of, default=None)
            out.append(f'<text x="{mid}" y="{yb - 22}" text-anchor="middle">{esc(data["gap_note"])}: {b - a + 1} years</text>')
            if top:
                out.append(f'<text class="ann-wide sub" x="{mid}" y="{yb - 7}" text-anchor="middle">The highest anyone went: '
                           f'{esc(top["flight"])}, {fmt(km_of(top))} km, in {top["year"]}</text>')
        else:
            out.append(f'<text class="ann-wide sub" x="{mid}" y="{yb - 7}" text-anchor="middle">Earth orbit</text>')
        out.append("</g>")
    out.append("</g>")

    # One group per year: the bar (if anyone left Earth orbit) and a hit area for the tooltip.
    out.append('<g class="years">')
    for year in range(first, last + 1):
        x = (year - first) * slot
        e = bars.get(year)
        if e:
            km = km_of(e)
            y = y_of(km)
            label = f"{year}: {fmt(km)} km, {e['flight']}, {e['when']}"
            out.append(f'<g class="yr has-bar" data-year="{year}" data-km="{fmt(km)} km" '
                       f'data-mi="{fmt(miles_of(e))} miles" data-what="{esc(e["flight"])}, {esc(e["when"])}">'
                       f'<rect class="bar" clip-path="url(#plot-clip)" x="{pct(x + slot * .2)}" y="{y}" '
                       f'width="{pct(slot * .6)}" height="{round(BASE - y + 4, 1)}" rx="3"/>'
                       f'<rect class="hit" x="{pct(x)}" y="{TOP - 40}" width="{pct(slot)}" height="{BASE - TOP + 40}" '
                       f'tabindex="0" role="img" aria-label="{esc(label)}"/></g>')
        else:
            t = orbit_tops.get(year)
            what = (f"Highest: {t['flight']}, {fmt(km_of(t))} km" if t else "No one left Earth orbit")
            out.append(f'<g class="yr" data-year="{year}" data-km="Earth orbit" data-what="{esc(what)}">'
                       f'<rect class="hit" x="{pct(x)}" y="{TOP - 40}" width="{pct(slot)}" height="{BASE - TOP + 40}"/></g>')
    out.append("</g>")

    # Direct labels, selectively: the records only. Each sits above its bar; the first
    # record's starts at the left edge of its run of bars, the last's ends at the right edge.
    out.append('<g class="labels" aria-hidden="true">')
    records = [e for e in data["years"] if e.get("record")]
    for e in records:
        km, year = km_of(e), e["year"]
        y = y_of(km)
        run_start = year
        while run_start - 1 in bars:
            run_start -= 1
        if year == last:
            x, anchor = 100, "end"
        else:
            x, anchor = (run_start - first + .2) * slot, "start"
        out.append(f'<text class="rec ann-wide" x="{pct(x)}" y="{y - 24}" text-anchor="{anchor}">'
                   f'<tspan class="strong">{esc(e["flight"])}</tspan> {year}: {fmt(km)} km</text>')
        # On a phone the two records' labels would run into each other: names only there
        # (the list under the chart gives the numbers).
        out.append(f'<text class="rec ann-narrow strong" x="{pct(x)}" y="{y - 9}" text-anchor="{anchor}">{esc(e["flight"])}</text>')
        if e.get("line"):
            out.append(f'<text class="rec ann-wide" x="{pct(x)}" y="{y - 9}" text-anchor="{anchor}">{esc(e["line"])}</text>')
    out.append("</g></svg>")
    return "\n".join(out)


def build(site, views0):
    """Write /farthest/. Returns the page paths for the sitemap."""
    from markupsafe import Markup, escape
    data = load()
    by_id = {v["id"]: v for v in views0}

    def row(e, kind):
        v = by_id.get(e.get("event"))
        return {"year": e["year"], "flight": e["flight"], "when": e["when"], "kind": kind,
                "km": fmt(km_of(e)), "miles": fmt(miles_of(e)), "note": e.get("note"),
                "url": site.link(1, v["id"] + "/") if v else None,
                "sources": [e["source"]] + (e.get("also") or []), "line": e.get("line")}

    rows = sorted([row(e, "beyond") for e in data["years"]] +
                  [row(e, "orbit") for e in data.get("earth_orbit") or []], key=lambda r: r["year"])
    keys = [r for r in rows if r["line"]]
    chart = Markup(svg(data, lambda s: str(escape(s))))
    site.write("farthest", "farthest.html", **site.common(
        1, "farthest/", page_title=data["title"], data=data, chart=chart, rows=rows, keys=keys,
        page_scripts=["farthest.js"]))
    return ["farthest/"]


def linked_events(data=None):
    """Event ids whose pages link to the chart (their facts box gets a 'Chart' line)."""
    data = data or load()
    return {e["event"] for group in ("years", "earth_orbit") for e in data.get(group) or [] if e.get("event")}


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    from build_text import load_events
    problems = check(load(), {ev["id"] for ev in load_events()})
    print("\n".join(problems) or "farthest.yaml: ok")
    sys.exit(1 if problems else 0)
