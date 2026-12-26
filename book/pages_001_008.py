"""Pages 1 to 8, before the first event: the title, three pictures with a quote each, and how to use the book.
Positions are inches on a 16.5 x 11 in spread. The words are in data/book.yaml, `opening`."""
from jinja2 import Environment, FileSystemLoader

from build import REPO, box, cap, curly, fill, load_yaml, pic, shade

R = 8.25             # where the right-hand page starts
WORDS = load_yaml(REPO / "data/book.yaml")["opening"]
KELLY, EXPLORERS = "2016-03-01-scott-kelly-year-in-space", "2026-12-22-starship-double-catch"
SUN, DAWN = "2026-08-30-roman-telescope", "1981-03-19-columbia-technicians"


def logo(x, y, size):
    """The site's logo, `size` inches to the em (it's 6.4 em wide)."""
    made = Environment(loader=FileSystemLoader(REPO / "web/templates")).get_template("_logo.html").module.logo("History of Spaceflight")
    css = (".logo{position:relative;display:block;width:6.4em;height:2.143em;white-space:nowrap;font:600 1em/1 Jost}.logo-top,.logo-name{display:block}"
           ".logo-top{font-size:.58em;font-weight:400;line-height:1.1;letter-spacing:.04em}.logo svg{position:absolute;left:0;top:0;width:6.143em;height:2.143em;overflow:visible}")
    return f"<style>{css}</style>" + box(x, y, 7, str(made), "w", f"font-size:{size}in")


def words(who, x, y, w, size=34):
    q = WORDS["quotes"][who]
    return box(x, y, w, f"<p>“{curly(q['text'])}”</p><span>{curly(q['speaker'] + ', ' + q['context'])}</span>", "q w", f"font-size:{size}pt;line-height:1.2")


def p000():
    # The left half is the inside of the cover. The sky is carried on above the picture, to give the title room.
    a = fill(0, 0, R, 11, "#d9d9d6") + shade(R, 0, R, 11, "linear-gradient(90deg,#94662d,#a17337 50%,#845d28)")
    a += pic(SUN, "nasa-nhq20260830-admin-0002", R, 2.75, R, 8.25, .505, .5, style="-webkit-mask-image:linear-gradient(transparent,#000 14%)")
    return a + logo(R + .85, .72, 1.02)


def p002():
    a = pic(KELLY, "nasa-201503280004hq", 0, 0, 16.5, 11, 1, .5)
    return a + words("kepler", R + .6, 1.7, 7.0) + box(.6, 10.45, 6, cap(KELLY, "201503280004HQ"), "c w")


def p004():
    a = pic(KELLY, "nasa-iss044e022804", 0, 0, 16.5, 11) + shade(0, 0, 16.5, 2.6, "linear-gradient(#0008,transparent)")
    return a + words("coleman", .6, .6, 7.2) + box(.6, 10.45, 6, cap(KELLY, "iss044e022804"), "c w", "text-shadow:0 0 .08in #000,0 0 .08in #000")


def p006():
    # Cropped so the fold runs between "We are" and "explorers"
    a = pic(EXPLORERS, "spacex-starship", 0, 0, 16.5, 11, crop=(0, .05, .9, .95))
    return a + words("collins", .6, 1.3, 7.2) + box(.6, 10.3, 5, cap(EXPLORERS, "before IFT-5"), "c w")


def page8():
    """The left half of the spread that starts the events (pages_009_023.py)."""
    a = pic(DAWN, "nasa-s81-28974", 0, 0, R, 6.54) + shade(0, 0, R, 2.6, "linear-gradient(#0a1c3a90,transparent)") + words("wells", .6, .65, 6.6, 25)
    a += box(.6, 6.64, 6, curly(WORDS["dawn_caption"]), "c")
    notes = WORDS["notes"]
    a += box(.6, 7.5, 3.3, f"<p>{curly(notes[0])}</p>", "s") + box(4.35, 7.5, 3.3, f"<p>{curly(notes[1])}</p>", "s")
    return a + box(.6, 9.55, 5.2, f"<p>{curly(notes[2])}</p><p>{notes[3]}</p>", "c", "font-size:9.5pt") + box(.6, 10.62, 1, "8", "folio")


SPREADS = [(0, "", p000), (2, "background:#000", p002), (4, "background:#000", p004), (6, "background:#000", p006)]
