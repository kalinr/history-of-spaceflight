"""The opening of an event page: its first screen, composed like a spread in the book.

The print book is laid out by hand, a spread at a time. This does the same job for every event
page by rule: it looks at the event's pictures (their shapes, sizes, faces, how dark they are and
where they're quiet), lists the layouts they allow, and picks the one that cuts least, shows most,
and differs from the pages on either side of it. Like the book, the pictures decide.

Positions are in "units": the opening is 70 units tall and 144 wide, set inside the site's own
margins (1,160 px at most, so a unit is about 8 px), and it scales as a whole on smaller screens
(opening.css), so what fits here fits there. Under 1100 px everything stacks, with no positions.

data/openings.yaml overrides any of it for one event. outputs/openings.json remembers what each page
got (GitHub's build keeps it, like page-dates.json), so a page keeps its look until its own pictures
or its entry in data/openings.yaml change; without that, one new event would reshuffle every page
after it. To have every page laid out afresh, raise EDITION.
"""
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FILE = "outputs/openings.json"
EDITION = 1
W, H = 144.0, 70.0
PAD = 5.0                       # around words and prints that sit on a picture
GUTTER = 4.5                    # between the words and the picture beside them
GAP = .45                       # between pictures in a block

# What a page's color can be. "picture" is a deep shade of its main picture's own main color (Kalin,
# 2026-12-28: a color should come from the picture or not be there; most used to take turns).
# data/openings.yaml can also name one of opening.css's fixed colors.
PLAIN = ("paper", "black", "photo", "quiet")


def deep(r, g, b):
    """A deep shade of a color, as hex, that white words read well on. Worked out in OKLCH, so every hue
    comes out about as dark. Oranges stay a little lighter, and yellows lean toward amber, because a
    dark yellow is olive; None for yellow-greens, which only make mud."""
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in (r / 255, g / 255, b / 255)]
    lms = [sum(k * c for k, c in zip(row, lin)) ** (1 / 3) for row in
           ((.4122214708, .5363325363, .0514459929), (.2119034982, .6806995451, .1073969566), (.0883024619, .2817188376, .6299787005))]
    a = 1.9779984951 * lms[0] - 2.428592205 * lms[1] + .4505937099 * lms[2]
    b = .0259040371 * lms[0] + .7827717662 * lms[1] - .808675766 * lms[2]
    hue, strength = math.atan2(b, a), math.hypot(a, b)
    turn = math.degrees(hue) % 360
    if 92 < turn < 128:
        return None
    if 70 < turn <= 92:
        turn = 70 + (turn - 70) * .35
        hue = math.radians(turn)
    warm = max(0, 1 - abs((turn - 55 + 180) % 360 - 180) / 50)      # 1 at orange
    light, strength = .37 + .09 * warm, min(max(strength, .07) * 1.25, .10 + .03 * warm)
    while True:                         # and back, with less color if a screen can't show that much
        a, b = strength * math.cos(hue), strength * math.sin(hue)
        x, y, z = ((light + p * a + q * b) ** 3 for p, q in ((.3963377774, .2158037573), (-.1055613458, -.0638541728), (-.0894841775, -1.291485548)))
        out = (4.0767416621 * x - 3.3077115913 * y + .2309699292 * z, -1.2684380046 * x + 2.6097574011 * y - .3413193965 * z,
               -.0041960863 * x - .7034186147 * y + 1.707614701 * z)
        if min(out) >= -.0005:
            break
        strength -= .005
    return "#" + "".join(f"{round(255 * (12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055)):02x}" for c in (min(max(v, 0), 1) for v in out))


class Pic:
    """One picture with what the layouts need to know about it."""

    def __init__(self, view, n, img_root, faces):
        self.v, self.n = view, n
        w, h = view.get("width") or 4, view.get("height") or 3
        self.a = w / h
        self.px = (view.get("share") or {}).get("width") or w     # the largest copy's width
        self.people = view.get("subject") == "people"
        key = str(view["src"]).split("img/")[-1]
        self.faces = faces.get(key, []) if self.people else [f for f in faces.get(key, []) if f[2] > .12]
        self.known = False
        path = img_root / key
        if view.get("local") and path.exists():
            self.look(path)
        else:
            self.mean, self.color, self.black = 120, None, 0
            self.grid = None

    def look(self, path):
        """Light, color and detail on a coarse grid. Pillow only, so the site's build needs nothing new."""
        n = 40
        im = Image.open(path).convert("RGB")
        im.draft("RGB", (n * 4, n * 4))
        im = im.resize((n, n), Image.BOX)
        rgb = list(im.getdata())
        hsv = list(im.convert("HSV").getdata())
        lum = [.3 * r + .59 * g + .11 * b for r, g, b in rgb]
        g = [lum[i * n:(i + 1) * n] for i in range(n)]
        # Detail: how much each cell differs from its neighbors
        d = [[(abs(g[y][x] - g[y][min(x + 1, n - 1)]) + abs(g[y][x] - g[min(y + 1, n - 1)][x])) for x in range(n)] for y in range(n)]
        self.grid, self.lum, self.n_, self.known = d, g, n, True
        self.rows = [sum(row) for row in d]
        self.cols = [sum(row[x] for row in d) for x in range(n)]
        self.total = sum(self.rows) or 1
        self.mean = sum(lum) / len(lum)
        edge = [g[y][x] for y in range(n) for x in range(n) if x < 2 or x >= n - 2 or y < 2 or y >= n - 2]
        self.black = sum(v < 22 for v in edge) / len(edge)
        self.white = sum(v > 238 for v in edge) / len(edge)
        # The main color: strongly colored cells vote by hue, and the winners' average is it. It has
        # to cover an eighth of the picture, so a flag or a label doesn't color the page. None for
        # black-and-white and nearly gray pictures.
        votes, cells = [0] * 24, [0] * 24
        for hh, s, v in hsv:
            if s > 60 and v > 50:
                votes[hh * 24 // 256] += s * v
                cells[hh * 24 // 256] += 1
        self.color = None
        top = votes.index(max(votes))
        if cells[top - 1] + cells[top] + cells[(top + 1) % 24] >= len(hsv) * .12:
            won = [c for c, (hh, s, v) in zip(rgb, hsv) if s > 60 and v > 50 and hh * 24 // 256 == top]
            self.color = deep(*(sum(c[i] for c in won) / len(won) for i in range(3)))

    def area(self, x0, x1, y0=0.0, y1=1.0):
        """(light, detail) of part of the picture; None if it couldn't be looked at."""
        if not self.known:
            return None
        n = self.n_
        xs, ys = range(int(x0 * n), max(int(x1 * n), int(x0 * n) + 1)), range(int(y0 * n), max(int(y1 * n), int(y0 * n) + 1))
        cells = [(self.lum[min(y, n - 1)][min(x, n - 1)], self.grid[min(y, n - 1)][min(x, n - 1)]) for y in ys for x in xs]
        return sum(c[0] for c in cells) / len(cells), sum(c[1] for c in cells) / len(cells)

    def crop(self, w, h):
        """Fill a box: how much is cut (0 to 1), where the cut falls, and whether it goes through a face."""
        box = w / h
        across = self.a > box
        seen = box / self.a if across else self.a / box
        if seen > .995:
            return 0, 50, 50, False
        span = [(f[0], f[0] + f[2]) if across else (f[1] - f[3] * .25, f[1] + f[3] * 1.15) for f in self.faces]
        best = None
        for i in range(21):
            at = i / 20 * (1 - seen)
            hurt = sum(1 for a, b in span if a < at or b > at + seen)
            if self.known:
                n = self.n_
                lo, hi = int(at * n), max(int((at + seen) * n), int(at * n) + 1)
                e = sum((self.cols if across else self.rows)[lo:min(hi, n)]) / self.total
            else:
                e = 0
            middle = .5 if across else (.32 if self.people else .45)
            score = e - .35 * abs(i / 20 - middle) - hurt * .8 / max(len(span), 1)
            if best is None or score > best[0]:
                best = (score, i / 20 * 100, hurt)
        px, py = (best[1], 50) if across else (50, best[1])
        return 1 - seen, round(px), round(py), best[2] > 0

    def soft(self, w):
        """0 when sharp at this width (in units, on a 1440 px screen); 1 when hopelessly enlarged."""
        return max(0, min(1, 1.15 - self.px / (w * 10)))


def lines(text, width, size, k):
    per = max(width * 10 / (size * k), 6)
    n, room = 1, per
    for word in text.split():
        if len(word) > room:
            n, room = n + 1, per
        room -= len(word) + 1
    return n


class Words:
    """What the words need: the largest type that fits a column of this width and height (units)."""

    def __init__(self, ev, wish=None):
        self.ev, self.wish = ev, wish or {}
        self.quote = next((q for q in ev["voices"] if len(q["text"]) <= 118), None)

    def head(self, w, title):
        ev = self.ev
        t = lines(ev["title"], w, title, .53)
        a = " ".join((x["name"] + " " + (x["org"] or "") + "      ") for x in ev["actors"])
        h = 6.6 + t * title * .108 + 2.2 + (lines(a, w, 16, .5) * 2.4 + 1 if a else 0) + (3 if ev["date_note"] else 0)
        if ev["future"]:
            h += 3
        if self.wish.get("shout"):
            h += lines(self.wish["shout"], w, 90, .56) * 8.4 + 2 + (3.4 if self.wish.get("note") else 0)
        if self.wish.get("names"):
            h += math.ceil(len(self.wish["names"]) / 2) * 3.7 + 1.6
        return h, t

    def lead(self, w, size=21):
        ev = self.ev
        h = lines(ev["teaser"], min(w, size * 3.4), size, .5) * size * .145 + 1.8
        if ev["future"]:
            h += 9
        return h

    def fit(self, w, room, small=False):
        """(title size, lead size, height), or None. `small` when a second picture needs the space."""
        for title, size in ((46, 21), (41, 20), (37, 20), (33, 19), (30, 19)) if small else ((58, 26), (52, 25), (46, 24), (41, 23), (37, 22), (33, 22), (30, 21), (30, 19)):
            h, t = self.head(w, title)
            total = h + self.lead(w, size)
            if total <= room and t <= (4 if title > 41 else 5 if title > 33 else 6) and not (title > 46 and len(self.ev["title"]) > 60):
                return title, size, total
        return None


def box(p, side, x, y, w, h, cls="", up=False):
    cut, px, py, face = p.crop(w, h)
    return {"p": p, "side": side, "x": x, "y": y, "w": w, "h": h, "up": up, "cls": cls, "cut": cut, "pos": (px, py), "face": face}


# ---------------------------------------------------------------- the layouts
# Each gives a list of candidates: dicts with `boxes`, `text` (the words' column) and a `cost`.
# `side` is where the pictures are; the words go on the other one.

def panel(words, wide, extra_pad=0):
    """The words' column beside a picture block `wide` units across."""
    w = W - wide - GUTTER - extra_pad
    return w


def side_pic(P, words, ev, asked=False):
    """One picture the full height of the page, words beside it, often a second one with them."""
    out = []
    for p in P[:3]:
        wide = words.wish.get("wide") or min(max(p.a * H, 50), 84 if asked else 92)
        b = box(p, "R", 0, 0, wide, H)
        w = panel(words, wide)
        # asked for a second picture: smaller words, so it gets a good share of the page
        fit = (asked in ("side2", "print") and next(filter(None, (words.fit(w, H - n) for n in (38, 34, 30, 27))), None)) or words.fit(w, H - 9)
        if not fit:
            continue
        cost = 2.2 * b["cut"] + 1.3 * p.soft(wide) + (.8 if b["face"] else 0) + p.n * .16
        out.append({"boxes": [b], "text": {"w": w, "fit": fit, "align": "center"}, "cost": cost + .34, "name": "side"})
        room = H - fit[2] - 10
        if room < 24 and (less := words.fit(w, H - 9, small=True)) and less[2] < fit[2]:
            fit, room = less, H - less[2] - 10
        for q in P:
            if q is p or q.n > 5:
                continue
            # under the words, running off the page's corner
            full = W - wide
            if room > 17:
                h = min(room, full / q.a)
                hh = min(room, max(h, 17))
                b2 = box(q, "L", 0, 0, full, hh, up=True)
                if asked or b2["cut"] < .3 and not b2["face"]:
                    out.append({"boxes": [b, b2], "text": {"w": w, "fit": fit, "align": "start"},
                                "cost": cost + 1.6 * b2["cut"] + q.soft(full) + q.n * .05 - .1 - .006 * (hh - 17), "name": "side2"})
            # a print laid across the seam
            if room > 15:
                h2 = min(room - 1, 27, 34 / q.a)
                w2 = h2 * q.a
                over = min(w2 * .42, 13)
                inner = p.area(*((0, .3)), .62, 1)
                clear = not any(f[0] * wide < over + 1 and (f[1] + f[3]) * H > H - h2 - 5 for f in p.faces)
                if w2 - over < w and h2 > 13 and clear:
                    b2 = box(q, "R", wide - over, 4, w2, h2, cls="print", up=True)
                    out.append({"boxes": [b, b2], "text": {"w": w, "fit": fit, "align": "start"},
                                "cost": cost + q.soft(w2) + q.n * .05 - .02 + (.1 if inner and inner[1] > 22 else 0), "name": "print"})
    return out


def sky(P, words, ev, asked=False):
    """A picture that is black at its edges: the page goes black with it, and it floats."""
    out = []
    for p in P[:3]:
        if p.black < .8 and not asked:
            continue
        h = H
        wide = p.a * h
        if wide > 92:
            wide, h = 92, 92 / p.a
        w = panel(words, wide) if wide > 50 else W - wide - 14
        w = min(w, 62)
        fit = (asked == "sky2" and words.fit(w, H - 33)) or words.fit(w, H - 9)
        if not fit:
            continue
        b = box(p, "R", 0 if wide > 60 else 6, (H - h) / 2, wide, h, cls="float")
        cost = 1.2 * p.soft(wide) + p.n * .16 - .12
        out.append({"boxes": [b], "text": {"w": w, "fit": fit, "align": "center"}, "cost": cost + .1, "name": "sky", "tone": "black"})
        room = H - fit[2] - 11
        if room < 24 and (less := words.fit(w, H - 9, small=True)) and less[2] < fit[2]:
            fit, room = less, H - less[2] - 11
        for q in P:
            if q is p or q.n > 5 or room < 17:
                continue
            h2 = min(room - 1, 24)
            w2 = h2 * q.a
            if w2 > w:
                w2, h2 = w, w / q.a
            if h2 > 14:
                b2 = box(q, "L", 0, 5, w2, h2, up=True, cls="print" if q.black < .5 else "")
                out.append({"boxes": [b, b2], "text": {"w": w, "fit": fit, "align": "start"}, "cost": cost + q.soft(w2) + q.n * .05 - .1,
                            "name": "sky2", "tone": "black"})
    return out


def full(P, words, ev, asked=False):
    """Edge to edge, the words in the picture's own quiet side."""
    out = []
    for p in P[:3]:
        if (p.a < 1.2 and not asked) or p.px < 1200 or not p.known:
            continue
        b = box(p, "F", 0, 0, W, H)
        if (b["face"] or b["cut"] > .46) and not asked:
            continue
        seen = 1 - b["cut"]
        across = p.a > W / H
        ox, oy = b["pos"][0] / 100 * (1 - seen), b["pos"][1] / 100 * (1 - seen)

        def part(x0, x1, y0=0, y1=1):
            return p.area(ox + x0 * seen, ox + x1 * seen, y0, y1) if across else p.area(x0, x1, oy + y0 * seen, oy + y1 * seen)

        for flip in (False, True):
            x0, x1 = (.58, 1) if flip else (0, .42)
            light, detail = part(x0, x1)
            hit = any((f[0] + f[2] > x0 and f[0] < x1) for f in p.faces)
            busy = max(part(x0 + i * (x1 - x0) / 3, x0 + (i + 1) * (x1 - x0) / 3, j / 4, (j + 1) / 4)[1] for i in range(3) for j in range(4))
            if (hit or detail > 17 or light > 165 or busy > 30) and not asked:
                continue
            w = 48
            fit = words.fit(w, H - 9)
            if not fit:
                continue
            cost = .6 * b["cut"] + 1.0 * p.soft(W) + p.n * .16 + detail * .015 + max(0, light - 90) * .003 - .3
            c = {"boxes": [b], "text": {"w": w, "fit": fit, "align": "center"}, "cost": cost - .1, "name": "full", "tone": "photo",
                 "flip": flip, "dark": p.mean < 95, "fixed": True}
            out.append(c)
            # a print in the far lower corner, if nothing much is there
            f0, f1 = (0, .24) if flip else (.76, 1)
            corner = part(f0, f1, .58, 1)
            if asked or corner[1] < 16 and not any(f[0] + f[2] > f0 - .02 and f[0] < f1 + .02 and f[1] + f[3] > .5 for f in p.faces):
                for q in P:
                    if q is p or q.n > (1 if asked else 5):
                        continue
                    h2 = min(25, 34 / q.a)
                    b2 = box(q, "R", PAD, 5, h2 * q.a, h2, cls="print", up=True)
                    out.append({**c, "boxes": [b, b2], "cost": c["cost"] - .12 + q.n * .05 + q.soft(b2["w"]) + corner[1] * .012, "name": "full2"})
    return out


def blocks(pics, tall):
    """Ways to fill a block `tall` high with these pictures, uncut: rows or columns. (width, boxes)"""
    out, k = [], len(pics)
    splits = {3: [(1, 2), (2, 1)], 4: [(1, 3), (2, 2), (1, 2, 1)], 5: [(2, 3), (3, 2), (1, 2, 2)]}[k]
    for s in splits:
        groups, i = [], 0
        for n in s:
            groups.append(pics[i:i + n])
            i += n
        # rows, all as wide as each other
        inv = [1 / sum(p.a for p in g) for g in groups]
        slack = [GAP * (len(g) - 1) * v for g, v in zip(groups, inv)]
        w = (tall - GAP * (len(groups) - 1) + sum(slack)) / sum(inv)
        boxes, y = [], 0
        for g, v in zip(groups, inv):
            h, x = (w - GAP * (len(g) - 1)) * v, 0
            for p in g:
                boxes.append((p, x, y, h * p.a, h))
                x += h * p.a + GAP
            y += h + GAP
        out.append(("rows", w, boxes))
        # columns, all as tall as each other
        boxes, x = [], 0
        for g in groups:
            cw = (tall - GAP * (len(g) - 1)) / sum(1 / p.a for p in g)
            y = 0
            for p in g:
                boxes.append((p, x, y, cw, cw / p.a))
                y += cw / p.a + GAP
            x += cw + GAP
        out.append(("cols", x - GAP, boxes))
    return out


def mosaic(P, words, ev):
    """A wall of three to five pictures, whole, filling the height of the page."""
    out = []
    pool = [p for p in P[:7]]
    picks = []
    for k in (3, 4, 5):
        if len(pool) >= k:
            picks.append(pool[:k])
            for i in range(k, len(pool)):
                picks.append(pool[:k - 1] + [pool[i]])
            if len(pool) > k:
                picks.append([pool[0]] + pool[2:k + 1])
    for chosen in picks:
        for order in (chosen, chosen[1:] + chosen[:1]):
            for kind, w0, boxes in blocks(order, H):
                if not 62 <= w0 <= 100:
                    continue
                wide = min(max(w0, 68), 92)
                k = wide / w0
                small = min(min(b[3] * k, b[4]) for b in boxes)
                if small < 17:
                    continue
                lead = next(b for b in boxes if b[0] is chosen[0])
                share = lead[3] * lead[4] / (w0 * H)
                bs = [box(p, "R", wide - (x + w) * k, y, w * k, h) for p, x, y, w, h in boxes]
                if any(b["face"] for b in bs):
                    continue
                tw = panel(words, wide)
                fit = words.fit(tw, H - 9)
                if not fit:
                    continue
                late = sum(p.n for p in chosen) / len(chosen) - (len(chosen) - 1) / 2
                cost = 3 * max(b["cut"] for b in bs) + .5 * max(b["p"].soft(b["w"]) for b in bs) + late * .05 + max(0, .4 - share) * .9 - .05 * len(bs) + .3
                out.append({"boxes": bs, "text": {"w": tw, "fit": fit, "align": "center"}, "cost": cost, "name": "wall"})
    return out


def strip(P, words, ev):
    """Pictures in a row across the whole page at their own shapes, like film; one row or two."""
    out = []

    def row(ps):
        return (W - GAP * (len(ps) - 1)) / sum(p.a for p in ps)

    def grow(ps, h, room):
        """Taller than the pictures' own shapes give, by up to a sixth, where the page has room."""
        k = max(1, min(1.18, room / h))
        while k > 1.01 and any(p.crop(p.a, k)[3] for p in ps):     # not through a face
            k -= .03
        return round(max(k, 1), 3)

    quote = words.quote
    cw, lw = (44, 44) if quote else (64, 62)
    head, t = words.head(cw, 37)
    lead = words.lead(lw, 19)
    need = max(head, lead) + 7
    if t > 5:
        return out

    def type_for(room):
        for title, size in ((58, 25), (52, 24), (46, 23), (41, 22), (37, 21)):
            h, n = words.head(cw, title)
            if max(h, words.lead(lw, size)) + 9 <= room and n <= 4:
                return title, size, need
        return 37, 19, need
    for k in (3, 4, 5):
        if len(P) < k:
            continue
        for ps in {tuple(P[:k]), tuple(P[:k - 1] + P[k:k + 1])} if len(P) > k else {tuple(P[:k])}:
            h = row(ps)
            if 21 <= h <= H - need and h <= 42:
                k_ = grow(ps, h, min(H - need, 40))
                h *= k_
                bs, x = [], 0
                for p in ps:
                    bs.append(box(p, "S", x, 0, p.a * h / k_, h))
                    x += p.a * h / k_ + GAP
                words_ = type_for(H - h * 1.04)
                tall = max(words.head(cw, words_[0])[0], words.lead(lw, words_[1])) + 7
                empty = max(0, H - h - tall - 5)
                cost = .4 + .3 * max(b["p"].soft(b["w"]) for b in bs) - .04 * k + (36 - min(h, 36)) * .02 + empty * .02 + ps[-1].n * .02
                out.append({"boxes": bs, "text": {"w": 38, "fit": words_, "align": "row", "quote": quote}, "cost": cost, "name": "strip", "grow": k_,
                            "total": sum(p.a for p in ps), "gaps": k - 1})
    if len(P) >= 7:
        top = P[:len(P) // 2] if len(P) == 7 else P[:4]
        low = P[len(top):len(top) + 4]
        h1, h2 = row(top), row(low)
        if h1 + h2 <= H - need + 2 and min(h1, h2) > 14:
            bs = []
            for ps, h, up in ((top, h1, False), (low, h2, True)):
                x = 0
                for p in ps:
                    bs.append(box(p, "S", x, 0, p.a * h, h, up=up))
                    x += p.a * h + GAP
            out.append({"boxes": bs, "text": {"w": 38, "fit": (37, 19, need), "align": "row", "quote": quote}, "cost": .0, "name": "film",
                        "total": sum(p.a for p in top), "gaps": len(top) - 1, "total2": sum(p.a for p in low), "gaps2": len(low) - 1})
    return out


def said(P, words, ev):
    """What someone said, set large on a colored page."""
    q = words.quote
    if not q or ev["loss"] or words.wish.get("shout"):
        return []
    out = []
    for p in P[:3]:
        wide = min(max(p.a * H, 46), 72)
        b = box(p, "R", 0, 0, wide, H)
        w = panel(words, wide)
        tw = (w - 3) / 2
        t = lines(ev["title"], tw, 25, .55) * 2.8 + 3
        for size in (96, 84, 74, 66, 58, 52, 46, 41):
            longest = max(len(x) for x in q["text"].split()) + 1
            h = 7 + (3 if ev["date_note"] else 0) + lines(q["text"], w, size, .46) * size * .118 + 6 + 4 + max(t, words.lead(tw, 19))
            if h <= H - 10 and longest * size * .05 < w and lines(q["text"], w, size, .46) <= 5:
                break
        else:
            continue
        cost = .2 + 2.2 * b["cut"] + 1.3 * p.soft(wide) + (.8 if b["face"] else 0) + p.n * .16
        out.append({"boxes": [b], "text": {"w": w, "fit": (25, 19, h), "align": "center", "big": q, "size": size}, "cost": cost, "name": "said", "color": True})
    return out


def framed(P, words, ev):
    """The whole picture as a print on a colored page: for small or awkward ones, and the quiet pages."""
    out = []
    calm = ev["loss"]
    for p in P[:2]:
        w = min(p.a * (H - 20), 70, max(p.px / 9, 24))
        h = w / p.a
        half = max(w + 20, 56)
        tw = min(W - half - 2, 66)
        fit = words.fit(tw, H - 9)
        if not fit:
            continue
        b = box(p, "R", (half - w) / 2, (H - h) / 2, w, h, cls="" if calm else "print")
        cost = .62 + max(0, 34 - w) * .015 + p.n * .16
        if calm:
            cost -= .9
        base = {"text": {"w": tw, "fit": fit, "align": "center"}, "name": "framed", "color": not calm}
        out.append({**base, "boxes": [b], "cost": cost})
        if not calm and h < 46:
            for q in P:
                if q is p or q.n > 4:
                    continue
                w2 = min(q.a * 26, 32, q.px / 11)
                h2 = w2 / q.a
                b1 = {**b, "y": 5}
                b2 = box(q, "R", 4, 5, w2, h2, cls="print", up=True)
                if h + h2 > H - 6 and h + h2 < H + 6 and not b1["p"].faces:
                    out.append({**base, "boxes": [b1, b2], "cost": cost - .1 + q.n * .05, "name": "framed2"})
    return out


LAYOUTS = {"side": side_pic, "sky": sky, "full": full, "mosaic": mosaic, "strip": strip, "said": said, "framed": framed}
KIN = {"side2": "side", "print": "side", "sky2": "sky", "full2": "full", "film": "strip", "framed2": "framed"}


def tone_for(c, ev, state):
    """The page's color. Gray is for the people who died, black for pictures that are black already."""
    if ev["loss"]:
        return "quiet"
    if c.get("tone"):
        return c["tone"]
    lead = c["boxes"][0]["p"]
    if lead.black > .8 and c["name"] in ("side", "side2", "print"):
        return "black"
    # Quotations and framed pictures get their picture's color, and so does a page after two plain ones
    return "picture" if lead.color and (c.get("color") or state["plain"] >= 2) else "paper"


def choose(ev, state, img_root, faces, wish, kept=None):
    pics = [m for m in [ev["hero"], *ev["gallery"]] if m]
    if not pics:
        return None
    P = [Pic(m, i, img_root, faces) for i, m in enumerate(pics)]
    if wish.get("pictures"):          # by a piece of the file name or link, best first
        def rank(p):
            hit = [i for i, w in enumerate(map(str, wish["pictures"])) if w in str(p.v["src"]) or w in str(p.v["ref"])]
            return hit[0] if hit else 99
        P = sorted(P, key=lambda p: (rank(p), p.n))
        for i, p in enumerate(P):
            p.n = i
        if wish.get("only"):
            P = P[:len(wish["pictures"])]
    words = Words(ev, wish)
    tries = []
    for name, make in LAYOUTS.items():
        if ev["loss"] and name not in ("framed", "side"):
            continue
        if wish.get("layout") and wish["layout"] not in (name, "side2", "print", "sky2", "full2", "film", "framed2", "wall"):
            continue
        asked = wish.get("layout") or False
        for c in (make(P, words, ev, asked) if asked and name in ("side", "full", "sky") else make(P, words, ev)):
            if asked and wish.get("pictures") and c["boxes"][0]["p"] is not P[0]:
                continue
            if c.get("fixed") and "flip" in wish and c["flip"] != wish["flip"]:
                continue
            if asked and asked != ("mosaic" if c["name"] == "wall" else c["name"]):
                continue
            kin = KIN.get(c["name"], c["name"])
            for back, extra in enumerate((.75, .4, .2, .1)):
                if len(state["last"]) > back:
                    was = state["last"][back]
                    c["cost"] += extra * (1 if was == c["name"] else .6 if KIN.get(was, was) == kin else 0)
            c["cost"] += sum(.25 for b in c["boxes"] if not b["p"].v["cleared"]) + sum(.4 for b in c["boxes"] if not b["p"].v.get("local"))
            tries.append(c)
    if not tries and wish.get("layout"):      # what was asked for doesn't fit: back to the rules
        print(f"  opening: {ev['id']} can't be set as {wish['layout']}")
        return choose(ev, state, img_root, faces, {k: v for k, v in wish.items() if k != "layout"})
    if not tries:
        return None
    same = [c for c in tries if kept and c["name"] == kept["layout"] and [b["p"].v["ref"] for b in c["boxes"]] == kept["pictures"]
            and (not c.get("fixed") or c["flip"] == kept["flip"])]
    if not same:
        kept = None
    c = min(same or tries, key=lambda c: c["cost"])
    tone = wish.get("tone") or (kept["tone"] if kept else tone_for(c, ev, state))
    if tone not in PLAIN and not wish.get("tone"):
        tone = "picture"          # layouts kept from before 2026-12-28 still name a color
    if tone == "picture" and not c["boxes"][0]["p"].color:
        tone = "paper"
    # Pictures right, then left, unless the picture itself decides
    flip = wish.get("flip", c["flip"] if c.get("fixed") else kept["flip"] if kept else state["flip"])
    if not c.get("fixed") and "flip" not in wish and c["name"] != "strip" and c["name"] != "film":
        state["flip"] = not flip
    state["last"].insert(0, c["name"])
    state["plain"] = state["plain"] + 1 if tone == "paper" else 0
    return dress(c, tone, flip, ev, wish)


def dress(c, tone, flip, ev, wish):
    """What the template needs."""
    pics = []

    def u(v):
        return f"calc(var(--u)*{v:.2f})"

    name = c["name"]
    for b in c["boxes"]:
        p, st = b["p"], []
        if b["side"] == "F":
            st = ["inset:0"]
        elif b["side"] == "S":
            total, gaps = (c["total2"], c["gaps2"]) if b["up"] else (c["total"], c["gaps"])
            row = f"(100cqw - {gaps * 3}px)/{total:.4f}"
            i = sum(1 for o in pics if o["up"] == b["up"])
            ahead = sum(o["p"].a for o in c["boxes"] if o["up"] == b["up"] and o["x"] < b["x"])
            st = [f"left:calc({row}*{ahead:.4f} + {i * 3}px)", f"width:calc({row}*{p.a:.4f})", f"height:calc({row}*{c.get('grow', 1)})",
                  "bottom:0" if b["up"] or (name == "strip" and flip) else "top:0"]
        else:
            right = (b["side"] == "R") != flip
            st = [f"{'right' if right else 'left'}:{u(b['x'])}", f"{'bottom' if b['up'] else 'top'}:{u(b['y'])}",
                  f"width:{u(b['w'])}", f"height:{u(b['h'])}"]
            if b["y"] == 0 and b["h"] >= H - .1:
                st[-1] = "height:100%"
            if name == "wall":          # rows and columns stretch with the page if the words need more room
                st[1], st[-1] = f"top:{b['y'] / H * 100:.3f}%", f"height:{b['h'] / H * 100:.3f}%"
            # the picture under the words runs to the picture block's edge, however wide the screen
            if name == "side2" and b["side"] == "L":
                st[2] = f"width:calc(100cqw - {u(c['boxes'][0]['w'])})"
        px, py = wish["focus"] if "focus" in wish and not pics else b["pos"]
        pics.append({"m": p.v, "style": ";".join(st), "pos": f"{px}% {py}%", "cls": b["cls"], "up": b["up"],
                     "o": round(b["y"] if not b["up"] else H - b["y"] - b["h"]) + round((W - b["x"] - b["w"] if b["side"] in "LR" and (b["side"] == "R") != flip else b["x"]) + 200) * 100 + (100000 if name == "film" and b["up"] else 0), "vw": 100 if b["side"] == "F" else round(b["w"] / W * 100), "a": round(p.a, 3), "px": 1160 if b["side"] == "F" else round(b["w"] / W * 1160), "main": p.v is ev["hero"]})
    # Captions go in reading order under the page; say which picture each one is about
    for pic, where in zip(pics, places(c, flip)):
        pic["where"] = where
    t = c["text"]
    wide = 0 if c["boxes"][0]["side"] in "FS" else max(b["x"] + b["w"] for b in c["boxes"] if b["side"] == "R" and "print" not in b["cls"] or name.startswith("framed"))
    shown = {p["m"]["ref"] for p in pics}
    title, size, _ = t["fit"]
    style = [f"--t:{wish.get('title', title)}", f"--l:{size}"]
    if tone == "picture":
        style.append(f"--bg:{c['boxes'][0]['p'].color}")
    if t["align"] == "row":
        def rowh(total, gaps):
            return f"calc((100cqw - {gaps * 3}px)/{total:.4f}*{c.get('grow', 1)})"
        style += [f"--top:{rowh(c['total'], c['gaps']) if name == 'film' or not flip else '0px'}",
                  f"--low:{rowh(c['total2'], c['gaps2']) if name == 'film' else rowh(c['total'], c['gaps']) if flip else '0px'}"]
    elif c["boxes"][0]["side"] == "F":
        style.append(f"--col:{u(t['w'])}")
    else:
        style.append(f"--col:calc(100cqw - {u(wide + GUTTER)})" if not name.startswith(("sky", "framed")) else f"--col:{u(t['w'])}")
    if t.get("size"):
        style.append(f"--q:{t['size']}")
    return {"layout": name, "tone": tone, "flip": flip, "pics": pics, "align": t["align"], "style": ";".join(style),
            "fades": tone not in ("paper", "black", "photo"), "quote": t.get("quote"), "big": t.get("big"), "shout": wish.get("shout"), "shout_note": wish.get("note"), "names": wish.get("names"),
            "limb": tone in ("black", "photo"), "cost": round(c["cost"], 2),
            "rest": [m for m in [ev["hero"], *ev["gallery"]] if m and m["ref"] not in shown],
            "kept": {"layout": name, "pictures": [b["p"].v["ref"] for b in c["boxes"]], "tone": tone, "flip": flip}}


def places(c, flip):
    """Left, Right, Top left...: a word for each picture when there's more than one."""
    bs = c["boxes"]
    if len(bs) == 1:
        return [""]
    if c["name"] in ("strip", "film"):          # the captions sit under their pictures
        return [""] * len(bs)
    if len(bs) == 2:
        return ["Large picture", "Small picture"] if c["name"] != "side2" else ["Tall picture" if bs[0]["w"] < H else "Large picture", "Under the title"]
    mids = [((-(b["x"] + b["w"] / 2) if not flip else b["x"] + b["w"] / 2), b["y"] + b["h"] / 2) for b in bs]
    x0, x1 = min(m[0] for m in mids), max(m[0] for m in mids)
    out = []
    for b, (x, y) in zip(bs, mids):
        v = "" if b["h"] > H * .9 else "Top" if b["y"] < 1 else "Bottom" if b["y"] + b["h"] > H - 1 else "Middle"
        f = (x - x0) / (x1 - x0) if x1 > x0 else .5
        block = max(o["x"] + o["w"] for o in bs)
        h = "" if b["w"] > block * .9 else "left" if f < .34 else "right" if f > .66 else "center"
        out.append(f"{v} {h}".strip().capitalize() or "Large picture")
    return out


def split_date(text):
    """("1961", "12 April"): the year large, as in the book. None when there's no plain year to lift out."""
    m = re.fullmatch(r"((?:\d{1,2} )?(?:January|February|March|April|May|June|July|August|September|October|November|December) |)(\d{4})", text)
    return (m[2], m[1].strip()) if m else None


def earlier():
    """What each page got in the last committed build. From Git, not the folder, as page_dates.py does."""
    r = subprocess.run(["git", "show", f"HEAD:{FILE}"], cwd=ROOT, capture_output=True)
    return json.loads(r.stdout.decode("utf-8")) if r.returncode == 0 and r.stdout.strip() else {}


def write(now, folder):
    lines = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(now.items()))
    (Path(folder) / Path(FILE).name).write_text("{\n" + lines + "\n}\n", encoding="utf-8")


def plan(views, img_root):
    """Give every event view its `opening`, in timeline order, so neighbors differ."""
    path = ROOT / "data" / "openings.yaml"
    wishes = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}) if path.exists() else {}
    fp = ROOT / "data" / "picture-faces.json"
    faces = json.loads(fp.read_text(encoding="utf-8")) if fp.exists() else {}     # scripts/picture_faces.py
    for gone in set(wishes) - {v["id"] for v in views}:
        print(f"  opening: data/openings.yaml has {gone}, which isn't on the web")
    state = {"last": [], "plain": 0, "flip": False}
    count, now = {}, {}
    before = earlier()
    for ev in views:
        wish = wishes.get(ev["id"], {})
        key = hashlib.sha256(json.dumps([EDITION, wish, [m["ref"] for m in [ev["hero"], *ev["gallery"]] if m]],
                                        ensure_ascii=False).encode()).hexdigest()[:12]
        last = before.get(ev["id"])
        ev["opening"] = None if wish.get("layout") == "none" else choose(
            ev, state, img_root, faces, wish, last if last and last["key"] == key else None)
        if ev["opening"]:
            now[ev["id"]] = {"key": key, **ev["opening"].pop("kept")}
        ev["when"] = split_date(ev["date"])
        n = ev["opening"]["layout"] if ev["opening"] else "plain"
        count[n] = count.get(n, 0) + 1
    return count, now
