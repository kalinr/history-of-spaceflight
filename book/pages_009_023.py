"""Pages 9 to 23: Jules Verne to Yuri Gagarin. Positions are inches on a 16.5 x 11 in spread."""
from PIL import ImageOps

from build import E, box, cap, curly, cutout, disc, fill, folio, paras, pic, qr, quote, sents, when

R = 8.25             # where the right-hand page starts
BLACK, PAPER = "background:#000;color:#fff", ""


def shade(x, y, w, h, css):
    """A soft dark (or page-colored) gradient, so words stay readable over a picture."""
    return f'<div class="b" style="left:{x}in;top:{y}in;width:{w}in;height:{h}in;background:{css}"></div>'


def p008():
    v, t = "1865-verne-from-the-earth-to-the-moon", "1903-tsiolkovsky-rocket-equation"
    e, f = E[v], E[t]
    night = "#0d1b3a"
    return (box(.6, 10.62, 5, "8 &nbsp; The last of the opening pages goes here.", "folio")
            # Verne: the title page, with the finished shell overlapping it
            + when(e, R + .6) + qr(e, 15.32)
            + pic(v, "arrivee", R + 3.1, 1.45, 2.55, 3.72, crop=(.03, .02, .97, .93), style="mix-blend-mode:multiply")
            + pic(v, "verne-de", R + 5.35, 2.25, 2.3, 3.98, style="box-shadow:0 .03in .16in #0003")
            + box(R + .6, 1.5, 2.45, curly("From the Earth to the Moon"), "h")
            + box(R + .6, 2.55, 2.3, curly(e["teaser"]), "s")
            + box(R + 3.2, 5.27, 2.0, cap(v, "Arrivee", True), "c")
            # Tsiolkovsky: his drawings as white lines on night blue
            + fill(R, 6.35, R, 4.65, night)
            + pic(t, "nasa-9138034", R + .45, 6.55, 2.7, 3.62, crop=(.1, .02, .9, .87),
                  edit=lambda im: ImageOps.colorize(ImageOps.invert(im.convert("L")), night, "#fff"))
            + box(R + .6, 10.3, 2.9, cap(t, "9138034", True), "c w")
            + when(f, R + 3.75, 6.75, "w") + qr(f, 15.32, 6.72)
            + quote(f["quotes"][0], R + 3.75, 7.55, 3.95, "md w")
            + box(R + 3.75, 9.42, 3.75, curly(f["teaser"]), "s w")
            + folio("", 9, rc="w"))


def p010():
    g, l, v = "1926-03-16-goddard-first-liquid-rocket", "1929-10-15-frau-im-mond-countdown", "1944-06-20-mw-18014-first-object-in-space"
    e, f, k = E[g], E[l], E[v]
    a = pic(g, "goddard-with-rocket", 0, 0, 4.55, 5.95, .5, .5)
    a += when(e, 4.95) + qr(e, 7.03)
    a += box(4.95, 1.5, 2.95, curly(e["title"]), "h md") + box(4.95, 2.7, 2.85, curly(e["teaser"]), "s")
    a += box(4.95, 4.95, 2.7, cap(g, "goddard-with-rocket"), "c")
    # Woman in the Moon: the countdown itself
    a += fill(0, 5.95, R, 5.05, "#000") + pic(l, "frau-im-mond", 3.75, 5.95, 4.5, 5.05, .43, .5)
    a += when(f, .6, 6.35, "w") + qr(f, 7.03, 6.33)
    a += box(.55, 7.05, 3.2, "3 2 1 0", "shout", "font-size:54pt;word-spacing:-.08em")
    a += box(.6, 7.95, 2.95, curly(f["title"]), "h", "font-size:14.5pt;font-weight:500;line-height:1.2")
    a += box(.6, 8.95, 2.9, curly(f["teaser"]), "s w", "font-size:10.5pt") + box(.6, 10.02, 2.9, cap(l, "Frau im Mond.jpg", True), "c w")
    # The V-2
    a += pic(v, "mittelbau-dora-triebwerk", R, 0, R, 6.35, .5, .55)
    a += shade(R, 0, R, 1.8, "linear-gradient(#000b,transparent)") + shade(R, 4.1, R, 2.27, "linear-gradient(transparent,#000 97%)")
    a += when(k, R + .6, cls="w") + qr(k, 15.32)
    a += box(R + .6, 5.05, 5.2, curly(k["title"]), "h w", "text-shadow:0 0 .2in #000")
    a += box(R + .6, 6.75, 3.95, curly(k["teaser"]), "t w")
    a += pic(v, "bundesarchiv-rh8ii-bild-b0269", R + 4.95, 5.95, 2.7, 1.82, crop=(0, 0, 1, .95), cls="k")
    a += box(R + 4.95, 7.9, 2.7, f'<p>{cap(v, "B0269")}</p>', "c w")
    a += box(R + 4.95, 8.75, 2.7, curly(k["moments"][1]), "s w")
    a += box(R + .6, 9.95, 3.6, cap(v, "Triebwerksteil", True), "c w")
    return a + folio(10, 11, "w", "w")


def p012():
    a_, d = "1946-10-24-first-photo-of-earth-from-space", "1955-03-09-disney-man-in-space"
    e, f = E[a_], E[d]
    teal = "#17636b"
    a = pic(a_, "first-photo", 0, 4.48, R, 6.52)
    a += '<div class="b" style="left:0;top:4.4in;width:8.25in;height:1.6in;background:linear-gradient(#000 8%,transparent)"></div>'
    a += when(e, .6, cls="w") + qr(e, 7.03) + box(.6, 1.45, 5.5, curly(e["title"]), "h big w")
    a += box(.6, 2.95, 4.1, curly(e["teaser"]), "t w") + box(5.2, 3.0, 2.45, curly(e["moments"][0]), "s w")
    a += box(.6, 5.35, 2.75, cap(a_, "First photo from space.jpg"), "c w")
    # Disney: a television set
    a += fill(R, 0, R, 11, teal) + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += fill(R + .6, 1.5, 7.05, 5.15, "#0b0f16;border-radius:.62in/.55in")
    a += pic(d, "nasa-9131097", R + .82, 1.72, 6.61, 4.71, .5, .4, style="border-radius:1.1in/.62in")
    a += box(R + .6, 7.0, 4.15, curly(f["title"]), "h w") + box(R + .6, 8.8, 4.0, curly(f["teaser"]), "t w")
    a += pic(d, "nasa-9132000", R + 5.15, 6.15, 2.5, 3.05, cls="k", style="transform:rotate(2deg)")
    a += box(R + 5.15, 9.4, 2.5, f'<p>{cap(d, "9132000")}</p><p>{cap(d, "9131097")}</p>', "c w")
    return a + folio(12, 13, "w", "w")


def p014():
    s = "1957-10-04-sputnik-1"
    e = E[s]
    a = pic(s, "russische", 0, 0, R, 11)
    a += shade(0, 0, 3.4, 2.4, "radial-gradient(ellipse at 0 0,#000c 40%,transparent 72%)") + when(e, .6, cls="w") + qr(e, 15.32)
    a += pic(s, "sputnik-asm", R, 0, R, 6.76)
    a += shade(R, 5.3, R, 1.5, "linear-gradient(transparent,#000 92%)") + box(5.45, .55, 2.35, cap(s, "Russische"), "c w")
    a += box(R + .6, 6.35, 3.5, curly(e["title"]), "h w") + box(R + .6, 7.95, 3.75, curly(e["teaser"]), "s w")
    a += quote(e["quotes"][0], R + 4.8, 6.95, 2.9, "md w", "full")
    a += box(R + 4.8, 9.55, 2.9, curly(e["moments"][1]), "s w")
    return a + folio(14, 15, "", "w")


def p016():
    l, x, t = "1957-11-03-sputnik-2-laika", "1958-01-31-explorer-1", "1960-04-01-tiros-1"
    e, f, g = E[l], E[x], E[t]
    # Laika: the page takes the pale gray of the photo's background
    a = fill(0, 0, R, 11, "#dfe6e2") + pic(l, "laika-in-1957", 0, 0, R, 5.7, .46, .55, 1.04)
    a += '<div class="b" style="left:0;top:4.9in;width:8.25in;height:.82in;background:linear-gradient(transparent,#dfe6e2)"></div>'
    a += when(e, .6) + qr(e, 7.03) + box(.6, 5.95, 4.2, curly(e["title"]), "h")
    a += box(.6, 7.5, 4.0, curly(e["teaser"]), "t") + box(5.2, 6.02, 2.5, curly(e["moments"][1]), "s")
    a += pic(l, "posta", 5.2, 8.8, 1.85, 1.15) + box(5.2, 10.03, 2.4, cap(l, "Posta"), "c")
    # Explorer 1, then TIROS-1
    a += pic(x, "explorer-1-conference", R, 0, R, 4.75, .5, .32) + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += box(R + .6, 5.0, 3.3, curly(f["title"]), "h md") + box(R + 4.15, 5.05, 3.45, curly(f["teaser"]), "s")
    a += box(R + 4.15, 6.03, 3.4, cap(x, "conference"), "c")
    a += pic(t, "436437main", R + 4.15, 6.85, 4.1, 4.15, .5, .35)
    a += when(g, R + .6, 7.0) + qr(g, R + 3.1, 6.98)
    a += box(R + .6, 7.8, 3.2, curly(g["title"]), "h sm") + box(R + .6, 8.85, 3.2, curly(g["teaser"]), "s")
    a += box(R + .6, 10.1, 3.2, cap(t, "436437main", True), "c")
    return a + folio(16, "", rc="w") + box(R + .6, 10.62, 1, "17", "folio")


def p018():
    m, l2, l3 = "1959-04-09-mercury-seven", "1959-09-13-luna-2-impacts-moon", "1959-10-07-luna-3-far-side"
    e, f, g = E[m], E[l2], E[l3]
    a = fill(0, 0, R, 11, "#000") + pic(m, "nasa-6413212", 0, 3.75, R, 7.25, .5, 0)
    a += '<div class="b" style="left:0;top:3.7in;width:8.25in;height:.7in;background:linear-gradient(#000 8%,transparent)"></div>'
    a += when(e, .6, cls="w") + qr(e, 7.03) + box(.6, 1.45, 3.4, curly(e["title"]), "h w")
    a += box(4.35, 1.5, 2.5, curly(e["teaser"]), "t w")
    # Luna 2 on its own dark panel, Luna 3 below
    a += fill(R, 0, 3.4, 5.44, "#13141d") + pic(l2, "luna-1-2", R, 0, 3.4, 5.44)
    a += when(f, R + 3.8) + qr(f, 15.32) + box(R + 3.8, 1.5, 3.8, curly(f["title"]), "h md")
    a += box(R + 3.8, 2.75, 3.8, curly(f["teaser"]), "s") + box(R + 3.8, 4.45, 3.4, cap(l2, "Luna 1 - 2"), "c")
    a += pic(l3, "luna-3-memorial", R + 3.4, 5.44, 4.85, 5.56, .42, .5)
    a += when(g, R + .6, 5.85) + box(R + .6, 6.6, 2.55, curly(g["title"]), "h sm")
    a += box(R + .6, 7.95, 2.55, curly(g["teaser"]), "s", "font-size:10.5pt") + qr(g, 15.32, 5.8)
    a += box(R + .6, 9.65, 2.55, curly(g["moments"][0]), "s", "font-size:10.5pt")
    a += shade(R + 3.4, 9.6, 4.85, 1.4, "linear-gradient(transparent,#000c 70%)")
    a += box(R + 3.6, 10.35, 3.2, cap(l3, "Luna-3 (Memorial"), "c w", "text-shadow:0 0 .1in #000,0 0 .1in #000")
    return a + folio(18, 19, "w", "w")


def p020():
    n, b, h, c = "1960-10-24-nedelin-disaster", "1961-03-23-valentin-bondarenko", "1961-01-31-ham", "1963-10-18-felicette"
    e, f, g, k = E[n], E[b], E[h], E[c]
    # Two hidden deaths, on a quiet black page
    a = fill(0, 0, R, 11, "#000") + when(e, .6, cls="w") + qr(e, 7.03)
    a += pic(n, "pamyatnik", 4.85, 1.45, 2.8, 3.73) + box(4.85, 5.27, 2.8, cap(n, "Памятник"), "c w")
    a += box(.6, 1.5, 3.85, curly(e["title"]), "h sm w") + box(.6, 3.05, 3.85, curly(e["teaser"]), "s w")
    a += pic(b, "bondarenko", .6, 6.25, 2.65, 4.0, .5, .4)
    a += when(f, 3.65, 6.2, "w") + qr(f, 7.03, 6.2) + box(3.65, 7.05, 3.9, curly(f["title"]), "h sm w")
    a += box(3.65, 8.1, 3.9, curly(f["teaser"]), "s w") + box(3.65, 9.5, 3.4, cap(b, "wanted:bondarenko"), "c w")
    # Ham and Félicette
    a += pic(h, "nasa-s63-18198", R, 0, R, 5.5, .5, .35) + shade(R, 0, 4.2, 2.6, "radial-gradient(ellipse at 0 0,#000d 35%,transparent 72%)")
    a += when(g, R + .6, cls="w") + qr(g, 15.32)
    a += box(R + .6, 5.75, 2.9, curly(g["title"]), "h sm") + box(R + 3.75, 5.75, 3.9, curly(g["teaser"]), "s")
    a += box(R + .6, 6.95, 2.8, cap(h, "S63-18198"), "c")
    a += pic(c, "felicette", R + .75, 7.6, 2.05, 2.9, crop=(.297, 0, .7, 1),
             style="transform:rotate(-4deg);box-shadow:0 .03in .16in #0004")
    a += when(k, R + 3.75, 7.75) + qr(k, 15.32, 7.72) + box(R + 3.75, 8.5, 3.9, curly(k["title"]), "h sm")
    a += box(R + 3.75, 9.2, 3.9, curly(k["teaser"]), "s", "font-size:11pt")
    a += box(R + 3.75, 10.2, 3.9, cap(c, "Felicette"), "c")
    return a + folio(20, "", "w") + box(14.9, 10.72, 1, "21", "folio r")


PANEL = [(150, 36), (243, 38), (250, 24), (290, 13), (350, 9), (415, 14), (456, 26), (463, 40), (612, 37), (785, 39),
         (800, 48), (824, 128), (842, 124), (853, 140), (853, 192), (842, 206), (880, 425), (931, 628), (926, 650),
         (905, 662), (715, 663), (690, 650), (628, 578), (598, 561), (345, 561), (315, 574), (228, 655), (205, 666),
         (30, 658), (8, 645), (5, 625), (40, 490), (92, 212), (74, 200), (69, 175), (69, 124), (82, 118), (118, 122),
         (134, 48)]


def p022():
    """The sample Kalin approved on 2026-12-23, unchanged."""
    g = "1961-04-12-gagarin-vostok-1"
    e = E[g]
    say, mean = e["quotes"][0]["text"].rstrip(")").split(" (")
    return (pic(g, "yuri-gagarin-1961", 0, 0, R, 11, .47, .45) + when(e, .6, cls="w") + qr(e, 15.32)
            + box(8.8, 1.12, 7.4, curly(say), "shout")
            + box(8.95, 2.72, 6, f'{curly(mean)} <i>{curly(e["quotes"][0]["speaker"])}</i>', "said")
            + box(8.95, 3.3, 6.6, curly(e["title"]), "h", "max-width:4.4in")
            + box(8.95, 4.3, 3.3, curly(e["teaser"]), "t") + box(12.6, 4.33, 3.3, curly(e["moments"][1]), "s")
            + cutout(g, "vostokpanel", 9.75, 6.5, 7.3, PANEL, 945, "transform:rotate(-4deg)")
            + box(8.95, 6.85, 1.15, cap(g, "Vostokpanel"), "c") + box(.6, 10.38, 3.6, cap(g, "Restoration"), "c w")
            + folio(22, "", "w"))


SPREADS = [(8, PAPER, p008), (10, BLACK, p010), (12, BLACK, p012), (14, BLACK, p014),
           (16, PAPER, p016), (18, PAPER, p018), (20, PAPER, p020), (22, PAPER, p022)]
