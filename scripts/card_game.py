#!/usr/bin/env python3
"""
The card game (Kalin, 2026-12-22): one deck of 100 events and four cooperative games.

Builds /card-game/ (the hub), /card-game/print/ (the cards to print, in two sizes, with
backs, pile markers, reference cards and picture credits), one rules page per game, and a page
to play a game on one shared screen for each that has a `screen` block, from:

    data/card-game/deck.yaml    which events are cards, their suits and short names
    data/card-game/games.yaml   the page text and the four games' rules and examples

The cards' dates, flags, teasers, moments and pictures come from data/events/, which this
script only reads. Cards are numbered 1-100 in timeline order (build_text.sort_key) and
1-20 inside each suit.

The rules' examples name cards by their `key`, never by number, and every figure checks
itself against the deck (a pile really climbs, a program's suit numbers really run in a
row), so a card swap that breaks an example fails the build with a line saying which.

Run by build_web.py (card_game.check and card_game.build).
    python3 scripts/card_game.py                      check the deck and the rules
    python3 scripts/card_game.py --list               print the deck in order
    python3 scripts/card_game.py --export-deck FILE   write the deck as JSON for the
                                                      playtest simulators (scripts/card_game_playtest/)
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from markupsafe import Markup, escape

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "card-game"
DECK_SIZE = 100
PER_SUIT = 20
SHEETS = {"poker": 9, "large": 4}       # cards per printed page
MARKS = ("person", "moon", "planet", "earth", "rocket")
NOT_ON_CARDS = ("unknown", "restricted")  # licenses that keep a picture off the cards


def load():
    import yaml
    return {"deck": yaml.safe_load((DATA / "deck.yaml").read_text(encoding="utf-8")),
            "games": yaml.safe_load((DATA / "games.yaml").read_text(encoding="utf-8"))}


# ------------------------------------------------------------ the deck

def build_cards(deck, events):
    """The deck in order: one dict per card with its number, suit number and event.
    Cards whose event doesn't exist are left out (check() reports them)."""
    from build_text import as_date, fmt_date, future_kind, sort_key
    by_id = {ev["id"]: ev for ev in events}
    memorial = set(deck.get("memorial") or [])
    chosen = [(c, by_id[c["id"]]) for c in deck.get("cards") or [] if c.get("id") in by_id]
    chosen.sort(key=lambda pair: sort_key(pair[1]))
    ranks, cards = {}, []
    for n, (c, ev) in enumerate(chosen, 1):
        ranks[c["suit"]] = ranks.get(c["suit"], 0) + 1
        kind = future_kind(ev)
        year = as_date(ev["date"]).year if ev.get("date") is not None and not kind else None
        cards.append({
            "n": n, "key": c.get("key"), "id": c["id"], "suit": c["suit"], "rank": ranks[c["suit"]],
            "name": c.get("name") or ev["title"], "memorial": c["id"] in memorial,
            "future": kind, "year": year,
            # the decade is what Telemetry's clues name; future cards share one "decade"
            "decade": year // 10 * 10 if year else None,
            "decade_label": f"{year // 10 * 10}s" if year else "Future",
            "date": "Someday" if kind == "someday" else "The far future" if kind == "far" else fmt_date(ev),
            "image_ref": c.get("image"), "ev": ev,
        })
    return cards


class Deck:
    """The cards plus lookups by key, for the checks and the figures."""

    def __init__(self, deck, events):
        self.data = deck
        self.suits = deck.get("suits") or {}
        self.cards = build_cards(deck, events)
        self.by_key = {c["key"]: c for c in self.cards}

    def get(self, key):
        return self.by_key.get(key)


def check_deck(deck, events, web_ids=None):
    problems = []
    where = "card-game/deck.yaml"
    suits = deck.get("suits") or {}
    for sid, s in suits.items():
        for field in ("name", "about", "mark", "color"):
            if not s.get(field):
                problems.append(f"{where}: suit {sid}: missing '{field}'")
        if s.get("mark") not in MARKS:
            problems.append(f"{where}: suit {sid}: mark must be one of {', '.join(MARKS)}")
    by_id = {ev["id"]: ev for ev in events}
    cards = deck.get("cards") or []
    seen_ids, seen_keys = set(), set()
    for c in cards:
        cid = c.get("id")
        if cid not in by_id:
            problems.append(f"{where}: no event with id {cid}")
            continue
        if cid in seen_ids:
            problems.append(f"{where}: {cid} is in the deck twice")
        seen_ids.add(cid)
        if c.get("suit") not in suits:
            problems.append(f"{where}: {cid}: unknown suit {c.get('suit')}")
        key = c.get("key")
        if not key or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(key)):
            problems.append(f"{where}: {cid}: needs a short `key` (lowercase letters, digits, hyphens)")
        elif key in seen_keys:
            problems.append(f"{where}: key '{key}' is used twice")
        seen_keys.add(key)
        if not c.get("name"):
            problems.append(f"{where}: {cid}: needs a short `name` for the card")
        elif len(c["name"]) > 40:
            problems.append(f"{where}: {cid}: name is {len(c['name'])} characters; 40 is the most that fits a card")
        ev = by_id[cid]
        if ev.get("tier", 0) < 1:
            problems.append(f"{where}: {cid} is cut from the timeline (tier 0); swap the card")
        if web_ids is not None and cid not in web_ids:
            problems.append(f"{where}: {cid} has no web page (each card links to its page); swap the card or raise its tier")
        from build_text import future_kind
        if future_kind(ev) in ("planned", "possible"):
            problems.append(f"{where}: {cid}: only Someday and far-future events can be cards; a target date goes stale in print")
    if len(cards) != DECK_SIZE:
        problems.append(f"{where}: the games need exactly {DECK_SIZE} cards; there are {len(cards)}")
    for sid in suits:
        count = sum(1 for c in cards if c.get("suit") == sid)
        if count != PER_SUIT:
            problems.append(f"{where}: suit {sid} has {count} cards; each suit needs {PER_SUIT}")
    for mid in deck.get("memorial") or []:
        if mid not in seen_ids:
            problems.append(f"{where}: memorial card {mid} isn't in the deck")
    if not isinstance(deck.get("version"), int):
        problems.append(f"{where}: needs a whole-number `version`")
    return problems


# ------------------------------------------------------------ figures and their checks

CARD_TOKEN = re.compile(r"^([a-z0-9][a-z0-9-]*?)([*~!]*)$")


def parse_token(token, deck):
    """One slot of a figure: 'apollo-11', 'apollo-11*' (the card in question), 'apollo-11~'
    (turned sideways: a stand-down), 'apollo-11!' (lost or discarded), '.' (an empty
    place), '.*' (the empty place in question), '?' (a card face down)."""
    token = str(token)
    if token in (".", ".*"):
        return {"empty": True, "hl": token.endswith("*")}
    if token in ("?", "?*"):
        return {"back": True, "hl": token.endswith("*")}
    m = CARD_TOKEN.match(token)
    card = deck.get(m.group(1)) if m else None
    if not card:
        return {"missing": token}
    flags = m.group(2)
    return {"card": card, "hl": "*" in flags, "side": "~" in flags, "gone": "!" in flags}


def zone_cards(zone, deck):
    if zone.get("kind") == "grid":
        return [[parse_token(t, deck) for t in row] for row in zone.get("rows") or []]
    return [parse_token(t, deck) for t in zone.get("cards") or []]


def check_zone(zone, deck, where):
    """A figure has to be true: piles climb or fall, programs run in a row, grids climb."""
    problems = []
    kind = zone.get("kind", "row")
    slots = zone_cards(zone, deck)
    flat = [s for row in slots for s in row] if kind == "grid" else slots
    for s in flat:
        if "missing" in s:
            problems.append(f"{where}: no card with key '{s['missing']}'")
    if problems:
        return problems
    held = [s["card"] for s in flat if "card" in s and not s.get("gone")]
    if kind in ("forward", "back"):
        sign = 1 if kind == "forward" else -1
        for a, b in zip(held, held[1:]):
            step = (b["n"] - a["n"]) * sign
            if not (step > 0 or step == -10):
                problems.append(f"{where}: {b['key']} ({b['n']}) can't go on {a['key']} ({a['n']}) in a "
                                f"{'Forward' if sign > 0 else 'Looking Back'} pile")
    elif kind in ("program", "trow"):
        for a, b in zip(held, held[1:]):
            if a["suit"] != b["suit"]:
                problems.append(f"{where}: {a['key']} and {b['key']} aren't the same suit")
            elif kind == "program" and b["rank"] != a["rank"] + 1:
                problems.append(f"{where}: {a['key']} ({a['suit']} {a['rank']}) and {b['key']} "
                                f"({b['suit']} {b['rank']}) aren't next to each other in their suit")
            elif kind == "trow" and b["n"] <= a["n"]:
                problems.append(f"{where}: {b['key']} ({b['n']}) isn't higher than {a['key']} ({a['n']})")
    elif kind == "grid" and not zone.get("broken"):
        rows = [[(s.get("card") or {}).get("n") for s in row] for row in slots]
        cols = [list(col) for col in zip(*rows)] if rows else []
        for label, lines in (("row", rows), ("column", cols)):
            for i, line in enumerate(lines, 1):
                nums = [n for n in line if n]
                if nums != sorted(nums) or len(set(nums)) != len(nums):
                    problems.append(f"{where}: {label} {i} doesn't climb: {nums}")
    return problems


def check_claim(claim, deck, where):
    """An example's stated facts: {higher: [a, b]}, {apart: [a, b, 10]}, {neighbours: [a, b]},
    {between: [x, lo, hi]}, {suit: [a, moon]}, {memorial: a}, {decade: [a, 1960]},
    {same_suit: [a, b]}, {rank: [a, 8]}, {number: [a, 29]}."""
    (kind, args), = claim.items()
    if kind == "stuck":
        # {stuck: {forward: [tops], back: [tops], hand: [cards]}}: nothing in the hand can be played
        keys = [k for part in ("forward", "back", "hand") for k in args.get(part) or []]
        missing = [k for k in keys if not deck.get(k)]
        if missing:
            return [f"{where}: stuck: no card with key {missing}"]
        ups = [deck.get(k)["n"] for k in args.get("forward") or []]
        downs = [deck.get(k)["n"] for k in args.get("back") or []]
        out = []
        for k in args.get("hand") or []:
            n = deck.get(k)["n"]
            if any(n > t or n == t - 10 for t in ups) or any(n < t or n == t + 10 for t in downs):
                out.append(f"{where}: no longer true after a deck change: {k} ({n}) can be played, so the hand isn't stuck")
        return out
    args = args if isinstance(args, list) else [args]
    cards = []
    for a in args:
        if isinstance(a, str) and deck.get(a):
            cards.append(deck.get(a))
    need = {"higher": 2, "apart": 2, "neighbours": 2, "between": 3, "only_between": 3, "suit": 1, "memorial": 1,
            "decade": 1, "same_suit": 2, "rank": 1, "number": 1, "not_memorial": 1}.get(kind)
    if need is None:
        return [f"{where}: unknown check '{kind}'"]
    if len(cards) < need:
        return [f"{where}: {kind} {args}: a card key isn't in the deck"]
    a = cards[0]
    b = cards[1] if len(cards) > 1 else None
    ok = {
        "higher": lambda: a["n"] > b["n"],
        "apart": lambda: abs(a["n"] - b["n"]) == args[2],
        "neighbours": lambda: a["suit"] == b["suit"] and abs(a["rank"] - b["rank"]) == 1,
        "between": lambda: cards[1]["n"] < a["n"] < cards[2]["n"],
        # the only card of its suit that lies between the other two
        "only_between": lambda: [c["key"] for c in deck.cards if c["suit"] == a["suit"]
                                 and cards[1]["n"] < c["n"] < cards[2]["n"]] == [a["key"]],
        "suit": lambda: a["suit"] == args[1],
        "memorial": lambda: a["memorial"],
        "not_memorial": lambda: not a["memorial"],
        "decade": lambda: a["decade"] == args[1],
        "same_suit": lambda: a["suit"] == b["suit"],
        "rank": lambda: a["rank"] == args[1],
        "number": lambda: a["n"] == args[1],
    }[kind]()
    if ok:
        return []
    detail = ", ".join(f"{c['key']} = {c['n']} ({c['suit']} {c['rank']})" for c in cards)
    return [f"{where}: no longer true after a deck change: {kind} {args}  [{detail}]"]


CHIP = re.compile(r"\{([a-z0-9][a-z0-9-]*)(?::(n|suit|name|full))?\}")


def text_keys(text):
    return [m.group(1) for m in CHIP.finditer(str(text or ""))]


def walk_text(node):
    """Every string in a nested structure (to find the {card} mentions)."""
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from walk_text(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk_text(v)


def figures_in(node):
    if isinstance(node, dict):
        if "zones" in node:
            yield node
        for v in node.values():
            yield from figures_in(v)
    elif isinstance(node, list):
        for v in node:
            yield from figures_in(v)


def check_games(games, deck):
    problems = []
    where = "card-game/games.yaml"
    for field in ("title", "lead", "games"):
        if not games.get(field):
            problems.append(f"{where}: missing '{field}'")
    for text in walk_text({k: v for k, v in games.items() if k != "checks"}):
        for key in text_keys(text):
            if not deck.get(key):
                problems.append(f"{where}: {{{key}}} names a card that isn't in the deck")
    for game in games.get("games") or []:
        gid = game.get("id", "?")
        for field in ("id", "name", "players", "time", "idea", "goal", "short", "cards", "setup", "turn", "end", "reference"):
            if not game.get(field):
                problems.append(f"{where}: game {gid}: missing '{field}'")
        for i, fig in enumerate(figures_in(game), 1):
            for zone in fig.get("zones") or []:
                problems += check_zone(zone, deck, f"{where}: {gid}, figure {i} ({zone.get('label', zone.get('kind'))})")
        for claim in game.get("checks") or []:
            problems += check_claim(claim, deck, f"{where}: {gid}")
    for claim in games.get("checks") or []:
        problems += check_claim(claim, deck, where)
    return problems


def check(data, events, web_ids=None):
    """Problems with the deck and the rules, as readable lines."""
    problems = check_deck(data["deck"], events, web_ids)
    if not problems:
        problems += check_games(data["games"], Deck(data["deck"], events))
    return problems


# ------------------------------------------------------------ text

def smart(text):
    """Curly quotes and apostrophes, like the rest of the site."""
    text = re.sub(r'(^|[\s(\[—-])"', "\\1\u201c", str(text))
    text = text.replace('"', "\u201d")
    text = re.sub(r"(^|[\s(\[—-])'", "\\1\u2018", text)
    return text.replace("'", "\u2019")


class Writer:
    """Turns the rules' text into HTML: **bold**, and {card-key} as a card's number and name."""

    def __init__(self, deck):
        self.deck = deck

    def chip(self, key, form=None):
        c = self.deck.get(key)
        if not c:
            return escape("{" + key + "}")
        suit = self.deck.suits[c["suit"]]["name"]
        if form == "n":
            return Markup(f'<b class="num">{c["n"]}</b>')
        if form == "suit":
            return Markup(f'<span class="chip-suit s-{c["suit"]}">{escape(suit)} {c["rank"]}</span>')
        if form == "name":
            return Markup(f'<span class="chip-name">{escape(smart(c["name"]))}</span>')
        extra = f' <span class="chip-suit s-{c["suit"]}">{escape(suit)} {c["rank"]}</span>' if form == "full" else ""
        return Markup(f'<span class="chip s-{c["suit"]}"><b>{c["n"]}</b> {escape(smart(c["name"]))}</span>{extra}')

    def __call__(self, text):
        if text is None:
            return ""
        out, pos = [], 0
        source = str(text).strip()
        for m in CHIP.finditer(source):
            out.append(self.plain(source[pos:m.start()]))
            out.append(self.chip(m.group(1), m.group(2)))
            pos = m.end()
        out.append(self.plain(source[pos:]))
        return Markup("").join(out)

    @staticmethod
    def plain(text):
        html = str(escape(smart(text)))
        html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html)
        html = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", html)
        return Markup(html)


# ------------------------------------------------------------ views

def first_sentence(text):
    m = re.match(r"(.+?[.!?][\u201d\"')]*)(\s|$)", text.strip())
    return m.group(1) if m else text.strip()


def card_view(card, view, suits):
    """What the templates need for one card. `view` is the site's event view at the page's depth."""
    ev = card["ev"]
    pictures = [m for m in [view.get("hero")] + list(view.get("gallery") or [])
                if m and m.get("kind") == "image" and m.get("cleared") and m.get("local")]
    picture = None
    if card.get("image_ref"):
        picture = next((m for m in pictures if m.get("ref") == card["image_ref"]), None)
    picture = picture or (pictures[0] if pictures else None)
    teaser = smart(" ".join(str(ev["teaser"]).split()))
    moments = [smart(" ".join(str(m).split())) for m in ev.get("moments") or []]
    return {
        **{k: card[k] for k in ("n", "key", "id", "suit", "rank", "memorial", "future", "decade_label", "date")},
        "name": smart(card["name"]),
        "suit_name": suits[card["suit"]]["name"],
        "mark": suits[card["suit"]]["mark"],
        "url": view["url"], "title": view["title"],
        "teaser": teaser,
        # the pocket-size card has room for about 260 characters; longer teasers lead with their first sentence
        "teaser_short": teaser if len(teaser) <= 260 else first_sentence(teaser),
        "teaser_len": len(teaser),
        "moment": next((m for m in moments if len(m) <= 240), None),
        "flags": [a for a in view["actors"]][:4],
        "picture": picture,
    }


def figure_view(fig, deck, cards_by_key, write):
    zones = []
    for z in fig.get("zones") or []:
        kind = z.get("kind", "row")

        def slot(token):
            s = parse_token(token, deck)
            if "card" in s:
                s = {**s, "card": cards_by_key[s["card"]["key"]]}
            return s
        zone = {"kind": kind, "label": smart(z["label"]) if z.get("label") else None,
                "note": write(z.get("note")) if z.get("note") else None,
                "count": z.get("count"), "wide": kind == "grid" or z.get("wide")}
        if kind == "grid":
            zone["rows"] = [[slot(t) for t in row] for row in z.get("rows") or []]
        else:
            zone["slots"] = [slot(t) for t in z.get("cards") or []]
        zones.append(zone)
    return {"caption": write(fig.get("caption")) if fig.get("caption") else None, "zones": zones,
            "alt": smart(fig.get("alt") or "")}


def rich(node, deck, cards_by_key, write):
    """The rules as the templates use them: every text through the writer, every figure as a view."""
    if isinstance(node, str):
        return write(node)
    if isinstance(node, list):
        return [rich(v, deck, cards_by_key, write) for v in node]
    if isinstance(node, dict):
        if "zones" in node:
            return figure_view(node, deck, cards_by_key, write)
        return {k: (v if k in ("id", "checks", "kind", "level", "testing", "values", "standard", "least") else rich(v, deck, cards_by_key, write))
                for k, v in node.items()}
    return node


def chunks(items, size):
    return [items[i:i + size] for i in range(0, len(items), size)]


def sheet_plan(cards, extras, per):
    """The printed sheets: the cards, `per` to a sheet, then the extras. The extras share the
    last sheet of cards when there is room (at nine to a sheet, card 100 and the eight
    extras make one sheet); otherwise they get sheets of their own."""
    sheets = [{"cards": chunk, "extras": []} for chunk in chunks(cards, per)]
    if sheets and per - len(sheets[-1]["cards"]) >= len(extras):
        sheets[-1]["extras"] = extras
    else:
        sheets += [{"cards": [], "extras": chunk} for chunk in chunks(extras, per)]
    return sheets


# ------------------------------------------------------------ the pages

def build(site, views1, views2):
    """Write the hub, the print page and the four rules pages. Returns their paths for the sitemap."""
    data = load()
    deck = Deck(data["deck"], site.all_events)
    games = data["games"]
    suits = deck.suits
    write = Writer(deck)

    def card_views(views):
        by_id = {v["id"]: v for v in views}
        return [card_view(c, by_id[c["id"]], suits) for c in deck.cards if c["id"] in by_id]

    cards1, cards2 = card_views(views1), card_views(views2)
    suit_list = [{"id": sid, **s, "count": sum(1 for c in deck.cards if c["suit"] == sid),
                  "first": next(c for c in cards1 if c["suit"] == sid),
                  "last": [c for c in cards1 if c["suit"] == sid][-1]} for sid, s in suits.items()]
    memorial = [c for c in cards1 if c["memorial"]]
    shared = {"suits": suit_list, "deck_version": data["deck"]["version"], "deck_size": len(deck.cards),
              "per_suit": PER_SUIT, "page_styles": ["card-game.css"], "page_scripts": ["card-game.js"]}

    def pages_common(depth, path, **extra):
        home = site.link(depth, "card-game/")
        return site.common(depth, path, card_game_home=home, print_url=site.link(depth, "card-game/print/"),
                           game_links=[{"id": g["id"], "name": g["name"], "url": site.link(depth, f"card-game/{g['id']}/"),
                                        "players": g["players"], "time": g["time"]} for g in games["games"]],
                           **shared, **extra)

    pages = ["card-game/"]
    by_key1 = {c["key"]: c for c in cards1}
    by_key2 = {c["key"]: c for c in cards2}
    hub = rich({k: v for k, v in games.items() if k not in ("games", "checks")}, deck, by_key1, write)
    game_cards = [rich({k: g[k] for k in ("id", "name", "players", "time", "idea", "feel", "needs", "based_on") if k in g},
                       deck, by_key1, write) for g in games["games"]]
    site.write("card-game", "card_game.html", **pages_common(
        1, "card-game/", page=hub, games=game_cards, sample=by_key1.get(games.get("sample_card")),
        memorial=memorial, page_title=games["title"]))

    # The print page: the same cards laid out as sheets of nine and sheets of four.
    extras = rich(games.get("extras") or {}, deck, by_key2, write)
    refs = [{"id": g["id"], "name": g["name"], "players": g["players"], "lines": [write(x) for x in g["reference"]]}
            for g in games["games"]]
    extra_cards = ([{"kind": "marker", "dir": "forward"}] * 2 + [{"kind": "marker", "dir": "back"}] * 2
                   + [{"kind": "ref", **r} for r in refs])
    plans = {size: sheet_plan(cards2, extra_cards, per) for size, per in SHEETS.items()}
    credits = [{"n": c["n"], "name": c["name"], "url": c["url"], "picture": c["picture"]} for c in cards2]
    site.write("card-game/print", "card_game_print.html", **pages_common(
        2, "card-game/print/", page=rich(games.get("print") or {}, deck, by_key2, write), cards=cards2,
        sheets=plans, per_sheet=SHEETS, extras=extras, credits=credits, memorial=[c for c in cards2 if c["memorial"]],
        page_title="Print the cards"))
    pages.append("card-game/print/")

    for g in games["games"]:
        view = rich(g, deck, by_key2, write)
        site.write(f"card-game/{g['id']}", "card_game_rules.html", **pages_common(
            2, f"card-game/{g['id']}/", game=view, memorial=[c for c in cards2 if c["memorial"]],
            tested=rich(games.get("tested") or {}, deck, by_key2, write), page_title=g["name"]))
        pages.append(f"card-game/{g['id']}/")
        if g.get("screen"):
            play_path = play_page(site, deck, g, view, pages_common)
            if not g["screen"].get("testing"):      # not in the sitemap until Kalin has tested it
                pages.append(play_path)
    return pages


def play_page(site, deck, game, view, pages_common):
    """A game to play on one shared screen (Kalin, 2026-12-29). The page holds the deck as JSON;
    web/static/card-game-<id>-rules.js knows the rules, card-game-table.js is the table all the
    games share, and card-game-<id>.js has what only this game needs.
    While `testing` is on, only the game's own rules page links here and search engines are
    kept off it. Returns the page's path."""
    path = f"card-game/{game['id']}/play/"
    cards = []
    for c in deck.cards:
        v = card_view(c, site.event_view(c["ev"], 3), deck.suits)
        pic = v["picture"]
        cards.append({
            **{k: v[k] for k in ("n", "suit", "rank", "name", "date", "teaser", "moment", "url")}, "mem": v["memorial"],
            "decade": v["decade_label"],
            "pic": pic and {"src": pic["src"], "credit": " ".join(str(pic.get("credit") or "").split()).rstrip("."),
                            "license": pic.get("license") or ""},
        })
    # A game saved in someone's browser is only good with the deck it was dealt from.
    mark = hashlib.sha256(" ".join(c["id"] for c in deck.cards).encode()).hexdigest()[:8]
    config = {"deck": mark, "cards": cards, "suits": [{"id": sid, "name": s["name"], "mark": s["mark"]} for sid, s in deck.suits.items()]}
    # The words the scripts need that belong to the rules page: what each score is called.
    if (game.get("end") or {}).get("scale"):
        config["scale"] = [[smart(a), smart(b)] for a, b in game["end"]["scale"]]
    context = pages_common(3, path, game=view, config=config, page_title=game["screen"]["title"],
                           rules_url=site.link(3, f"card-game/{game['id']}/"))
    context["page_styles"] = ["card-game.css", "card-game-play.css"]
    context["page_scripts"] = [f"card-game-{game['id']}-rules.js", "card-game-table.js", f"card-game-{game['id']}.js"]
    if game["screen"].get("testing"):
        context["noindex"] = True
    site.write(path.rstrip("/"), "card_game_play.html", **context)
    return path


# ------------------------------------------------------------ command line

def export_deck(deck, path):
    out = [{"n": c["n"], "key": c["key"], "id": c["id"], "suit": c["suit"], "rank": c["rank"],
            "mem": c["memorial"], "decade": c["decade"] if c["decade"] is not None else 9999} for c in deck.cards]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(out), encoding="utf-8")
    return len(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true", help="print the deck in order")
    parser.add_argument("--export-deck", metavar="FILE", help="write the deck as JSON for the playtest simulators")
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_text import load_events
    from selection import included, load_outputs
    events = load_events()
    outputs = load_outputs()
    data = load()
    web_ids = {ev["id"] for ev in events if included(ev, "web", outputs)}
    problems = check(data, events, web_ids)
    if problems:
        print("Problems:\n  " + "\n  ".join(problems))
        return 1
    deck = Deck(data["deck"], events)
    if args.list:
        for c in deck.cards:
            mark = " (memorial)" if c["memorial"] else ""
            print(f"{c['n']:3}  {c['suit']:6} {c['rank']:2}  {c['date']:18}  {c['key']:14} {c['name']}{mark}")
    if args.export_deck:
        print(f"{export_deck(deck, args.export_deck)} cards -> {args.export_deck}")
    figures = sum(1 for g in data["games"]["games"] for _ in figures_in(g))
    print(f"Card game: {len(deck.cards)} cards in {len(deck.suits)} suits, {sum(c['memorial'] for c in deck.cards)} memorial; "
          f"{len(data['games']['games'])} games, {figures} figures checked. OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
