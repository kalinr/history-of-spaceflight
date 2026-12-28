#!/usr/bin/env python3
"""
Search (Kalin, 2026-12-28), run by build_web.py: writes assets/search-index.js, the words that
web/static/search.js looks through, and picks the names to link in event pages' sidebars.

The index is one line of JSON in a script (window.HSF_SEARCH_INDEX = ...), not a .json file, so
search also works in a copy of the site opened from disk, where a page can't fetch files. It's
loaded the first time someone searches, never before.

- events: every web event in the timeline's order: id, d (date), t (title), v (teaser), c (craft),
  p (people), a (country code and organization), w (extra words). A person can carry other
  spellings after a "|": "Thomas Stafford|Tom Stafford".
- countries: the codes' names, with their other names after a "|".
- threads: id and name.

The other spellings and extra words come from web/search-words.yaml. What a search matches, and
in what order, is in search.js. How it all works: docs/notes/search-2026-12-28.md.
"""

import json
import re
import unicodedata
from pathlib import Path

from build_text import load_yaml, shown_actors

ROOT = Path(__file__).resolve().parent.parent
WORDS = ROOT / "web" / "search-words.yaml"


def load():
    return load_yaml(WORDS) or {}


def check(words, event_ids, actors):
    """Problems with web/search-words.yaml: an event or country that isn't in the data."""
    problems = [f"search-words.yaml: no event {i}" for i in words.get("events") or {} if i not in event_ids]
    problems += [f"search-words.yaml: no country {c}" for c in words.get("countries") or {} if c not in actors]
    return problems


def plain(text):
    """Lowercase words without accents or punctuation, with a space at both ends, so that
    `plain(a) in plain(b)` finds whole words only."""
    text = unicodedata.normalize("NFD", str(text))
    text = "".join(c for c in text if not unicodedata.combining(c)).casefold().replace("'", "").replace("\u2019", "")
    return f" {' '.join(re.findall(r'[^\W_]+', text))} "


class Search:
    """The people of the web's events under all their spellings; then the index."""

    def __init__(self, words, events, actors):
        self.words, self.events, self.actors = words, events, actors
        self.first = [set(group) for group in words.get("first_names") or []]
        self.same_people = [set(group) for group in words.get("people") or []]
        self.linked = {ev["id"]: self._linked(ev) for ev in events}

    def spellings(self, name):
        """A person's name and its other spellings: Tom for Thomas, no middle initial, and the
        ones listed under `people`."""
        out = [name]
        for group in self.same_people:
            if name in group:
                out += sorted(group - {name})
        for n in list(out):
            first, _, rest = n.partition(" ")
            out += [f"{other} {rest}" for group in self.first if rest and first in group for other in sorted(group - {first})]
        out += [re.sub(r"(?<=\w) [A-Z]\. ", " ", n) for n in out]
        return list(dict.fromkeys(out))

    def _linked(self, ev):
        """The people of this event whose name finds another event: they're in its people list,
        or its title or teaser has their full name. A single name (Ham, Able) counts only in the
        list, since the word means other things too."""
        out = set()
        for name in ev.get("people") or []:
            mine = set(self.spellings(name))
            full = [plain(n) for n in mine if " " in n]
            for other in self.events:
                if other is ev:
                    continue
                text = plain(f"{other['title']} {other['teaser']}")
                if any(mine & set(self.spellings(n)) for n in other.get("people") or []) or any(n in text for n in full):
                    out.add(name)
                    break
        return out

    def extra_words(self, ev):
        """The event's own words from search-words.yaml, and the other half of each `same` pair."""
        own = [w.strip() for w in str((self.words.get("events") or {}).get(ev["id"]) or "").split(",") if w.strip()]
        text = plain(" / ".join([ev["title"], ev.get("craft") or ""] + [a.get("org") or "" for a in shown_actors(ev)] + own))
        for group in self.words.get("same") or []:
            if any(plain(n) in text for n in group):
                own += [n for n in group if plain(n) not in text]
        return own

    def write(self, dest, views, threads):
        """assets/search-index.js. `views` are the timeline's, in order; `threads` are [id, name]."""
        by_id = {ev["id"]: ev for ev in self.events}
        events, codes = [], set()
        for v in views:
            ev = by_id[v["id"]]
            actors = [[a["country"], a["org"]] if a.get("org") else [a["country"]] for a in shown_actors(ev)]
            codes.update(a[0] for a in actors)
            row = {"id": v["id"], "d": v["date"], "t": v["title"], "v": v["teaser"], "c": v["craft"],
                   "p": ["|".join(self.spellings(p)) for p in v["people"]], "a": actors, "w": self.extra_words(ev)}
            events.append({k: x for k, x in row.items() if x})
        other = self.words.get("countries") or {}
        countries = {c: "|".join([self.actors[c]["name"]] + [n.strip() for n in str(other.get(c) or "").split(",") if n.strip()])
                     for c in sorted(codes)}
        text = json.dumps({"events": events, "countries": countries, "threads": threads}, ensure_ascii=False, separators=(",", ":"))
        (dest / "search-index.js").write_text(f"window.HSF_SEARCH_INDEX={text};\n", encoding="utf-8")
        return len(text.encode())
