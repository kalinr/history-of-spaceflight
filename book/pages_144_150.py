"""Pages 144 to 150, after the last event: picture credits, index, a closing picture and a page to write on.
The credits and the index are made from the pages before them, so this file draws last."""
import html, re, sys

import build
from build import E, REPO, box, cap, curly, fill, load_yaml, pic, shade

sys.path.insert(0, str(REPO / "scripts"))
from fetch_media import item_name  # noqa: E402

R, FIRST = 8.25, 144
WORDS = load_yaml(REPO / "data/book.yaml")["closing"]
BEACH = "2024-06-05-starliner-crew-flight-test"
LICENSES = {"CC0": "CC0", "GODL-India": "GODL-India", "no-known-restrictions": "no known restrictions"}


def before():
    """Every spread but the credits, the index and the last page: (left page number, HTML, pictures)."""
    for n, _, make in build.spreads():
        if n < FIRST or n == 148:
            build.draw(n, make)
            yield n, *build.drawn[n]


def pages(numbers):
    """[1, 2, 3, 7] as '1–3, 7'."""
    runs = []
    for n in sorted(numbers):
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}\u2060–\u2060{b}" for a, b in runs)


def columns(y, w, h, count, inner, style):
    return f'<div class="b cols" style="left:{y[0]}in;top:{y[1]}in;width:{w}in;height:{h}in;column-count:{count};{style}">{inner}</div>'


# ---------------------------------------------------------------- credits

def credit(ev, m):
    """(what the picture shows, or '', who made it, its license or '')"""
    note = WORDS["pictures"].get(f"{ev}/{m['ref']}") or WORDS["pictures"].get(m["ref"]) or ""
    label, by = note if isinstance(note, list) else (note, None)
    by = by or re.sub(r"\s*\((public domain)\)|/(UNKNOWN|N/A)$|^Photograph by ", "", m.get("credit") or "").strip().rstrip(".")
    by = WORDS["tidy"].get(by, by)
    if by.startswith(("Post of", "Ministry of the Posts")):
        by = "USSR Post"
    lic = m.get("license")
    if lic == "public-domain":
        return label, by, ""
    if not by or lic in (None, "unknown", "restricted") or "NC" in lic or "ND" in lic:
        raise SystemExit(f"{ev}: {m['ref']} can't be in a book for sale ({lic})")
    if lic.startswith("CC-BY") and not label:
        raise SystemExit(f"{ev}: {m['ref']} needs a line in data/book.yaml, closing, pictures")
    return label, by, LICENSES.get(lic) or re.sub(r"^CC-(.+?)-(\d.*)$", "CC\u00a0\\1\u00a0\\2", lic)


def credits():
    lines = {}
    for n, _, used in before():
        for ev, stem, x, w in used:
            name = build.source(ev, stem).stem
            found = [m for m in E[ev]["media"] if m["type"] == "image" and item_name(m, E[ev]) in (name, re.sub(r"-(800|1600)$", "", name))]
            if len(found) != 1:
                raise SystemExit(f"{ev}: {len(found)} entries for the picture {name}")
            where = (n, n + 1) if w > 12 else (n + (x + w / 2 > R),)
            label, by, lic = credit(ev, found[0])
            line = (f"{label}: " if label else "") + by + (f", {lic}" if lic else "")
            lines.setdefault(where, [])
            if line not in lines[where]:
                lines[where].append(line)
    made = []
    for where, found in sorted(lines.items()):
        text = curly("; ".join(found)).replace("/", "/\u200b")
        made.append(f"<p><b>{pages(where)}</b> {text[0].upper() + text[1:]}</p>")
    return "".join(made)


# ---------------------------------------------------------------- index

def words():
    """The words on each page, by page number."""
    found = {}
    for n, page, _ in before():
        for left, inner in re.findall(r'<div class="b (?!folio)[^"]*" style="left:([\d.]+)in[^"]*">(.*?)</div>', page, re.S):
            text = html.unescape(re.sub(r"<[^>]+>", " ", inner)).replace("\u00a0", " ")
            p = n + (float(left) >= R)
            found[p] = found.get(p, "") + " | " + re.sub(r"\s+", " ", text)
    return found


def event_pages():
    page, found = 9, {}
    for p in load_yaml(REPO / "data/book.yaml")["pages"]:
        for i in p["events"]:
            found[i] = {page, page + 1} if p["size"] == "spread" else {page}
        page += 2 if p["size"] == "spread" else 1
    return found


def index():
    text, events, made, missing, letter = words(), event_pages(), [], [], ""
    entries = load_yaml(REPO / "data/book-index.yaml")
    plain = str.maketrans("éöŽ", "eoZ")
    for name in sorted(entries, key=lambda s: re.sub(r"\d+", lambda m: m.group().zfill(4), s.translate(plain).casefold())):
        rule = entries[name]
        last, _, first = name.partition(", ")
        if isinstance(rule, dict):
            find = rule.get("find") and f"(?:{rule['find']})(?!\\d)"
        else:
            find = re.escape(f"{first} {last}" if rule == "full" else last) + r"(?!\w)"
        on = {p for i in (rule.get("events", []) if isinstance(rule, dict) else []) for p in events[i]}
        if find:
            on |= {p for p, t in text.items() if re.search(rf"(?<!\w){find}", t)}
        if not on:
            missing.append(name)
        start = name.translate(plain)[0].upper()
        gap = ' class="new"' if letter and start != letter else ""
        letter = start
        made.append(f"<p{gap}>{curly(name)} <u>{pages(on)}</u></p>")
    if missing:
        raise SystemExit("data/book-index.yaml: on no page: " + "; ".join(missing))
    return "".join(made)


# ---------------------------------------------------------------- the pages

STYLE = ("<style>.cols{column-gap:.3in;column-fill:auto;font-family:Jost}.cols p{break-inside:avoid;padding-left:.12in;text-indent:-.12in}"
         ".cols b{font-weight:600}.cols .new{margin-top:7pt}.cols u{text-decoration:none;opacity:.7}</style>")


def p144():
    a = STYLE + box(.6, .6, 4, "Picture credits", "h") + box(.6, 1.25, 7.0, curly(WORDS["credits_note"]), "c", "font-size:9.5pt;line-height:1.4")
    # One run of text over both pages: the same columns, the second time shifted left by a page
    text = credits()
    css = "font-size:8.8pt;line-height:1.36"
    a += two_pages(text, 2.25, 8.1, .6, 9.75, 2, css, 56)
    return a + build.folio(144, 145)


def two_pages(text, top, height, top2, height2, count, css, line):
    """Text in columns that carries on from the left page to the right one, split by how many
    lines each entry takes, at about `line` letters to a line."""
    parts = re.findall(r"<p.*?</p>", text)
    size = [-(-len(re.sub(r"<[^>]+>", "", p)) // line) + .5 * ('class="new"' in p) for p in parts]
    goal, cut, total = sum(size) * height / (height + height2), 0, 0
    while total < goal:
        total += size[cut]
        cut += 1
    return columns((.6, top), 7.05, height, count, "".join(parts[:cut]), css) + columns((R + .6, top2), 7.05, height2, count, "".join(parts[cut:]), css)


def p146():
    a = STYLE + box(.6, .6, 4, "Index", "h")
    return a + two_pages(index(), 1.35, 9.0, .6, 9.75, 3, "font-size:9.6pt;line-height:1.42", 34) + build.folio(146, 147)


def p148():
    q = WORDS["quote"]
    a = pic(BEACH, "nasa-nhq202406050021", 0, 0, 16.5, 11)
    a += box(.6, 5.6, 7.2, f"<p>“{curly(q['text'])}”</p><span>{curly(q['speaker'] + ', ' + q['context'])}</span>", "q w", "font-size:34pt;line-height:1.2")
    return a + box(R + .6, 10.45, 6.5, cap(BEACH, "NHQ202406050021"), "c w", "text-shadow:0 0 .08in #000,0 0 .08in #000")


def p150():
    # The right half is the inside of the back cover
    a = fill(R, 0, R, 11, "#d9d9d6") + box(.6, .9, 6, WORDS["next"], "h big")
    for k in range(12):
        y = 2.35 + .68 * k
        a += fill(.6, y, 1.15, .008, "#141821") + fill(2.0, y, 5.65, .008, "#141821")
    return a + build.folio(150, "")


SPREADS = [(144, "", p144), (146, "", p146), (148, "", p148), (150, "", p150)]
