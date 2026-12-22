#!/usr/bin/env python3
"""
Live counters (Kalin, 2026-12-18): a running count in an event page's sidebar, such as
"54 years and 4 days since anyone walked on the Moon", and on the "Right now" page.

An event opts in with a `counter` (SCHEMA, "Counters"):

    counter:
      from: 1972-12-14              # the day it counts from
      label: since anyone walked on the Moon
      note: Anyone younger than {years} ...   # optional; {days} and {years} are filled in
      right_now: 2                  # optional: its place on the "Right now" page
      until: 2027-06-01             # optional: the day it stopped; then the count is fixed

Every count reads in calendar years, months and days ("49 years, 3 months and 28 days"),
the same everywhere (Kalin, 2026-12-18: one format, not days on some and years on others).

The page carries the count as of the build, so it reads fine with no script and in
search results; site.js then brings it up to the reader's today. Both do the same
arithmetic (keep them in step): an age in calendar years, months and days, where a month
from 31 January is the last of February, and whole days for a note's {days}.
"""

import re
from datetime import date

KEYS = {"from", "label", "note", "right_now", "until"}


def as_day(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def add_months(d, n):
    """d plus n calendar months, clamped to the month's last day (31 Jan + 1 = 28/29 Feb)."""
    y, m = divmod(d.month - 1 + n, 12)
    y += d.year
    m += 1
    last = (date(y + (m == 12), m % 12 + 1, 1) - date(y, m, 1)).days
    return date(y, m, min(d.day, last))


def age(start, end):
    """(years, months, days) from start to end, by the calendar."""
    years = end.year - start.year
    if add_months(start, 12 * years) > end:
        years -= 1
    months = 0
    while add_months(start, 12 * years + months + 1) <= end:
        months += 1
    days = (end - add_months(start, 12 * years + months)).days
    return years, months, days


def plural(n, unit):
    return f"{n:,} {unit}{'' if n == 1 else 's'}"


def figure(c, today):
    """The count as (big part, rest): ("49 years,", "3 months and 28 days"), ("54 years", "and 4 days")
    or ("3 months", ""). Parts that are zero are left out."""
    start, end = as_day(c["from"]), as_day(c.get("until") or today)
    y, m, d = age(start, end)
    parts = [plural(v, u) for v, u in ((y, "year"), (m, "month"), (d, "day")) if v]
    if not parts:
        return "0", "days"
    if len(parts) == 1:
        return parts[0], ""
    if len(parts) == 2:
        return parts[0], "and " + parts[1]
    return parts[0] + ",", parts[1] + " and " + parts[2]


def note_text(c, today):
    note = c.get("note")
    if not note:
        return ""
    start, end = as_day(c["from"]), as_day(c.get("until") or today)
    return note.replace("{days}", f"{(end - start).days:,}").replace("{years}", str(age(start, end)[0]))


def keep(s):
    """A number and its unit stay on one line ("4 months"). site.js does the same."""
    return re.sub(r"(\d) ", "\\1\u00a0", s)


def view(c, today, fmt_day):
    """What the templates need. fmt_day turns a date into the site's style ("18 December 2026")."""
    big, rest = figure(c, today)
    return {
        "from": as_day(c["from"]).isoformat(),
        "until": as_day(c["until"]).isoformat() if c.get("until") else None,
        "big": keep(big), "rest": keep(rest), "label": c["label"],
        "note": note_text(c, today), "note_tpl": c.get("note") or "",
        "asof": fmt_day(today), "right_now": c.get("right_now"),
    }


def validate(ev, where, today=None):
    """Problems with an event's `counter`, as readable lines."""
    c = ev.get("counter")
    if c is None:
        return []
    if not isinstance(c, dict):
        return [f"{where}: counter must be a mapping (see SCHEMA.md, Counters)"]
    problems = []
    extra = set(c) - KEYS
    if extra:
        problems.append(f"{where}: counter has unknown keys {sorted(extra)}")
    try:
        start = as_day(c.get("from"))
        if start > (today or date.today()):
            problems.append(f"{where}: counter 'from' is in the future")
    except (TypeError, ValueError):
        problems.append(f"{where}: counter needs a 'from' date (YYYY-MM-DD)")
        start = None
    if not (isinstance(c.get("label"), str) and c["label"].strip()):
        problems.append(f"{where}: counter needs a 'label' (the words after the number)")
    if c.get("until") is not None:
        try:
            if start and as_day(c["until"]) < start:
                problems.append(f"{where}: counter 'until' is before 'from'")
        except (TypeError, ValueError):
            problems.append(f"{where}: counter 'until' must be a date")
    if c.get("right_now") is not None and not isinstance(c["right_now"], int):
        problems.append(f"{where}: counter 'right_now' must be a number (its place on the page)")
    return problems


if __name__ == "__main__":
    # Quick self-check of the calendar arithmetic (the same cases site.js must agree on).
    assert add_months(date(2025, 1, 31), 1) == date(2025, 2, 28)
    assert add_months(date(2024, 1, 31), 1) == date(2024, 2, 29)
    assert age(date(1977, 8, 20), date(2026, 12, 18)) == (49, 3, 28)
    assert age(date(2000, 11, 2), date(2026, 11, 1)) == (25, 11, 30)
    assert age(date(2000, 11, 2), date(2026, 11, 2)) == (26, 0, 0)
    assert figure({"from": "1972-12-14"}, date(2026, 12, 18)) == ("54 years", "and 4 days")
    assert figure({"from": "1977-08-20"}, date(2026, 12, 18)) == ("49 years,", "3 months and 28 days")
    assert figure({"from": "2026-09-18"}, date(2026, 12, 18)) == ("3 months", "")
    print("counters: ok")
