"""Pages 64 to 87: the Voyagers to Mae Jemison. Positions are inches on a 16.5 x 11 in spread."""
from build import E, box, cap, curly, disc, fill, folio, pic, qr, quote, shade, when

R = 8.25             # where the right-hand page starts
QUIET = "#e6e7e3"    # pages for lost crews
SMALL = "font-size:10.5pt;line-height:1.45"
IO = .6185, .4425, .283       # where each planet sits in its picture: center and radius, in widths
NEP = .4885, .4965, .201
DOT = .5944, .5193            # Earth in the Pale Blue Dot, as fractions; the picture is ASPECT times as tall as wide
DOT_FY, ASPECT = .5, 1583 / 1600
CORNER = "radial-gradient(ellipse at 0 0,#000c 30%,transparent 72%)"


def p064():
    s = "1977-08-20-voyager-golden-record"
    e = E[s]
    a = pic(s, "nasa-pia21741", 0, 0, R, 11, .5, .5) + shade(0, 0, 4, 2.6, CORNER) + when(e, .6, cls="w")
    a += shade(0, 9.6, R, 1.4, "linear-gradient(transparent,#000a 70%)") + box(.6, 10.25, 5, cap(s, "PIA21741"), "c w")
    a += fill(R, 0, R, 11, "#cf9f35") + qr(e, 15.32) + box(R + .6, 1.4, 6.2, curly(e["title"]), "h big") + box(R + .6, 3.2, 4.1, curly(e["teaser"]), "t")
    a += box(R + .6, 5.6, 4.2, curly(e["moments"][0]), "s", SMALL)
    a += pic(s, "nasa-pia21744", R + 5.2, 3.25, 2.45, 3.1, cls="k") + box(R + 5.2, 6.44, 2.45, cap(s, "PIA21744"), "c")
    a += pic(s, "voyager-golden-record-gold", R, 7.75, R, 3.25, .5, .5) + box(R + .6, 7.42, 4.5, cap(s, "gold-plating"), "c")
    return a + folio(64, 65, "w", "w")


def p066():
    s, c = "1979-03-09-io-volcanoes", "1980-09-28-cosmos-premieres"
    e, f = E[s], E[c]
    a = fill(0, 0, R, 11, "#43203a") + when(e, .6, cls="w") + qr(e, 7.03) + disc(s, "nasa-pia00023", 4.15, 1.3, 3.5, *IO)
    a += box(.6, 1.4, 3.4, curly(e["title"]), "h md w") + box(.6, 2.95, 3.25, curly(e["teaser"]), "s w")
    a += box(4.15, 4.95, 3.5, cap(s, "PIA00023"), "c w") + box(.6, 5.2, 3.3, curly(e["moments"][1]), "s w", SMALL)
    a += pic(s, "voyager-navigation-team", 0, 6.7, R, 4.3, .5, .52) + box(4.15, 6.22, 3.5, cap(s, "Voyager navigation team"), "c w")
    # Cosmos: the porter's line, large
    a += fill(R, 0, R, 11, "#17305a") + pic(c, "starter", R + 2.25, 0, 6.0, 3.98) + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += box(R + .6, 1.4, 1.5, cap(c, "wanted:starter"), "c w") + box(R + .6, 4.5, 6.9, curly(f["title"]), "h sm w")
    a += box(R + .6, 5.15, 6.9, f'<p>{curly(f["teaser"])}</p>', "q w", "font-style:normal;font-size:24pt")
    a += box(R + .6, 7.75, 3.4, curly(f["moments"][0]), "s w") + pic(c, "planetary-society", R + 4.6, 7.3, 3.05, 2.6, .5, .55, cls="k")
    a += box(R + 4.6, 9.98, 3.05, cap(c, "Planetary society"), "c w")
    return a + folio(66, 67, "w", "w")


def p068():
    s = "1981-04-12-sts-1"
    e = E[s]
    a = when(e, .6) + box(.6, 1.4, 6.8, curly(e["title"]), "h big") + box(.6, 3.0, 4.1, curly(e["teaser"]), "t")
    a += box(5.15, 3.03, 2.5, curly(e["moments"][0]), "s") + box(5.15, 5.05, 2.5, cap(s, "S81-30734"), "c")
    a += pic(s, "nasa-s81-30734", 0, 5.75, R, 5.25, .5, .44)
    a += pic(s, "nasa-s81-30498", R, 0, R, 11, .5, .5) + qr(e, 15.32) + shade(R, 9.6, R, 1.4, "linear-gradient(transparent,#000a 70%)")
    a += box(R + .6, 10.25, 5, cap(s, "S81-30498"), "c w")
    return a + folio(68, 69, "", "w")


def p070():
    c, p = "1982-09-10-cospas-sarsat-first-rescue", "1983-09-26-petrov-false-alarm"
    e, f = E[c], E[p]
    a = pic(c, "micro-personal", 0, 0, R, 6.0, 0, .45, 1.15) + when(e, .6, cls="w") + qr(e, 7.03)
    a += box(.6, 6.35, 3.5, curly(e["title"]), "h md") + box(.6, 8.35, 3.45, curly(e["moments"][0]), "s", SMALL)
    a += box(4.5, 6.38, 3.2, curly(e["teaser"]), "s") + box(4.5, 9.7, 3.15, cap(c, "Micro personal"), "c")
    # Petrov: his reasoning is the picture
    a += fill(R, 0, R, 11, "#33403a") + when(f, R + .6, cls="w") + qr(f, 15.32) + quote(f["quotes"][0], R + .6, 1.6, 6.8, "w").replace('style="', 'style="font-size:35pt;line-height:1.16;', 1)
    a += box(R + .6, 5.6, 3.9, curly(f["title"]), "h md w") + box(R + .6, 7.6, 3.75, curly(f["teaser"]), "s w")
    a += pic(p, "starter", R + 4.85, 5.65, 2.8, 3.06) + box(R + 4.85, 8.8, 2.8, cap(p, "wanted:starter"), "c w")
    a += box(R + 4.85, 9.4, 2.85, curly(f["moments"][1]), "s w", SMALL)
    return a + folio(70, 71, "", "w")


def p072():
    r, b = "1983-06-18-sally-ride", "1983-08-30-guion-bluford"
    e, f = E[r], E[b]
    a = when(e, .6) + pic(r, "nasa-s85-41007", 3.95, 0, 4.3, 11, .5, .5) + qr(e, 7.03)
    a += box(.6, 1.45, 3.0, curly(e["title"]), "h md") + box(.6, 3.0, 3.0, curly(e["teaser"]), "s")
    a += box(.6, 5.75, 3.0, curly(e["moments"][0]), "s") + box(.6, 7.3, 3.0, curly(e["moments"][2]), "s") + box(.6, 9.85, 3.0, cap(r, "S85-41007"), "c")
    # Bluford: the night launch fills the page
    a += pic(b, "nasa-s83-40811", R, 0, R, 11, .5, .5) + when(f, R + .6, cls="w") + qr(f, 15.32) + box(R + .6, 1.4, 6, curly(f["title"]), "h w")
    a += shade(R, 6.6, R, 4.4, "linear-gradient(transparent,#000d 35%)") + box(R + .6, 7.85, 4.4, curly(f["teaser"]), "s w")
    a += box(R + .6, 9.5, 4.4, curly(f["moments"][1]), "s w", SMALL) + pic(b, "nasa-s78-35290", R + 5.45, 7.4, 2.2, 2.8, .5, .45, cls="k")
    a += box(R + 5.45, 10.28, 2.0, cap(b, "s78-35290"), "c w") + box(R + .6, 2.5, 2.6, cap(b, "S83-40811"), "c w")
    return a + folio(72, 73, "", "w")


def p074():
    s = "1984-02-07-mccandless-mmu"
    e = E[s]
    # One picture across both pages, with him alone on the right
    a = pic(s, "nasa-s84-27031", 0, 0, 16.5, 11, .4, .36, 1.25) + when(e, .6, cls="w") + qr(e, 15.32)
    a += box(.6, 1.4, 6.6, curly(e["title"]), "h big w") + box(.6, 3.5, 4.1, curly(e["teaser"]), "t w") + box(5.1, 3.53, 2.6, curly(e["moments"][1]), "s w")
    a += box(12.6, 2.5, 2.7, cap(s, "S84-27031"), "c w")
    a += shade(0, 7.0, 16.5, 4.0, "linear-gradient(transparent,#000a 65%)") + box(.6, 8.75, 3.9, curly(e["moments"][0]), "s w")
    a += pic(s, "mccandless-close", R + 4.75, 7.2, 2.9, 2.9, .55, .4, 1.15, cls="k") + box(R + 4.75, 10.2, 2.6, cap(s, "wanted:mccandless-close"), "c w")
    return a + folio(74, 75, "w", "w")


def p076():
    i, v, k = "1984-04-03-rakesh-sharma", "1984-07-25-savitskaya-spacewalk", "1985-06-08-salyut-7-rescue"
    e, f, h = E[i], E[v], E[k]
    a = fill(0, 0, R, 5.3, "#ec9a3c") + when(e, .6) + qr(e, 7.03) + pic(i, "rakesh-sharma", 3.9, 1.4, 4.35, 2.18)
    a += box(.6, 1.4, 2.95, curly(e["title"]), "h sm") + box(.6, 2.35, 2.95, curly(e["teaser"]), "s", SMALL)
    a += box(3.9, 3.66, 3.7, cap(i, "wanted:rakesh"), "c") + box(3.9, 4.2, 3.7, curly(e["moments"][2]), "s", SMALL)
    a += fill(0, 5.3, R, 5.7, "#0f1029") + pic(v, "savitskaya-welding", 3.5, 5.3, 4.75, 5.7, .53, .5) + when(f, .6, 5.65, "w") + qr(f, 7.03, 5.63)
    a += box(.6, 6.5, 2.6, curly(f["title"]), "h sm w") + box(.6, 7.7, 2.6, curly(f["teaser"]), "s w", "font-size:10pt;line-height:1.42") + box(.6, 9.75, 2.6, cap(v, "Savitskaya welding"), "c w")
    # Salyut 7: cold
    a += fill(R, 0, R, 11, "#d3e2ea") + pic(k, "model-of-salyut-7", R, 0, R, 4.9, .5, .38, style="mix-blend-mode:multiply") + when(h, R + .6) + qr(h, 15.32)
    a += box(R + .6, 5.05, 4.6, cap(k, "Model of Salyut-7"), "c") + box(R + .6, 5.85, 4.4, curly(h["title"]), "h") + box(R + .6, 7.2, 4.0, curly(h["teaser"]), "s")
    a += box(R + .6, 9.4, 4.0, curly(h["moments"][1]), "s") + pic(k, "soyuz-t-13", R + 5.05, 5.9, 2.6, 2.4) + box(R + 5.05, 8.38, 2.6, cap(k, "Soyuz T-13"), "c")
    a += box(R + 5.05, 9.4, 2.6, curly(h["moments"][0]), "s", SMALL)
    return a + folio(76, 77, "w", "")


def p078():
    s = "1986-01-28-challenger"
    e = E[s]
    crew = "Dick Scobee|Michael Smith|Judith Resnik|Ellison Onizuka", "Ronald McNair|Gregory Jarvis|Christa McAuliffe"
    a = when(e, .6) + qr(e, 15.32) + pic(s, "crew-portrait", 1.55, 1.75, 6.1, 4.88) + box(1.55, 6.75, 6.0, cap(s, "wanted:crew-portrait"), "c")
    for x, names in zip((1.55, 4.75), crew):
        a += box(x, 7.6, 3.1, "".join(f"<p>{n}</p>" for n in names.split("|")), "names", "white-space:nowrap")
    a += box(R + .6, 1.75, 6.0, curly(e["title"]), "h") + box(R + .6, 2.95, 6.9, curly(e["teaser"]), "t")
    a += pic(s, "mcauliffe-training", R + 4.75, 5.75, 2.9, 4.0, .5, .3) + box(R + 4.75, 9.83, 2.9, cap(s, "wanted:mcauliffe"), "c")
    a += box(R + .6, 5.7, 3.6, "".join(f'<p style="margin-bottom:16pt">{curly(e["moments"][n])}</p>' for n in (1, 0, 3)), "s")
    return a + folio(78, 79)


def p080():
    o, m = "1986-02-11-feynman-o-ring", "1986-02-20-mir"
    e, f = E[o], E[m]
    a = pic(o, "icicles", 0, 0, 3.75, 11, .62, .5) + shade(0, 0, 3.75, 2.4, "linear-gradient(#000b,#0007 45%,transparent)") + when(e, .6, cls="w") + qr(e, 7.03)
    a += box(4.15, 1.45, 3.55, curly(e["title"]), "h md") + box(4.15, 3.5, 3.5, curly(e["teaser"]), "s")
    a += pic(o, "richard-feynman-1988", 4.15, 5.95, 1.75, 2.41) + box(6.05, 5.92, 1.6, f'<p>{cap(o, "Richard Feynman 1988")}</p><p>{cap(o, "Icicles", True)}</p>', "c")
    a += box(4.15, 8.65, 3.5, curly(e["moments"][1]), "s")
    # Mir in the sunlight
    a += pic(m, "nasa-sts063-708-057", R, 0, R, 11, .63, .5) + when(f, R + .6, cls="w") + qr(f, 15.32) + box(R + .6, 1.4, 5.6, curly(f["title"]), "h w")
    a += box(R + .6, 2.8, 4.6, curly(f["teaser"]), "s w") + shade(R, 7.6, R, 3.4, "linear-gradient(transparent,#000c 45%)")
    a += box(R + .6, 8.75, 6.9, curly(f["moments"][1]), "s w", SMALL) + box(R + 4.75, 7.5, 2.9, cap(m, "STS063-708-057"), "c w")
    return a + folio(80, 81, "w", "w")


def p082():
    o, n = "1987-09-16-ozone-montreal-protocol", "1989-08-25-voyager-2-neptune"
    e, f = E[o], E[n]
    a = when(e, .6) + qr(e, 7.03) + disc(o, "nasa-gsfc", 3.65, 1.4, 4.2, .5, .5, .497)
    a += box(.6, 1.4, 2.9, curly(e["title"]), "h sm") + box(.6, 3.3, 2.75, curly(e["teaser"]), "s", SMALL)
    a += box(3.9, 5.75, 3.75, cap(o, "GSFC"), "c") + box(3.9, 6.35, 3.75, curly(e["moments"][1]), "s", SMALL) + pic(o, "jonathan-shanklin", 0, 7.2, R, 3.8, .5, .5)
    a += box(.6, 6.6, 2.8, cap(o, "wanted:jonathan"), "c")
    # Neptune, and the party
    a += fill(R, 0, R, 11, "#0f2f73") + when(f, R + .6, cls="w") + qr(f, 15.32) + disc(n, "nasa-pia02210", R + 4.3, 1.4, 3.4, *NEP)
    a += box(R + .6, 1.4, 3.5, curly(f["title"]), "h w") + box(R + .6, 3.7, 3.4, curly(f["teaser"]), "s w") + box(R + 4.75, 4.95, 2.9, cap(n, "PIA02210"), "c w")
    a += pic(n, "chuck-berry", R + 3.2, 6.6, 5.05, 4.4, .45, .5) + box(R + .6, 6.6, 2.3, curly(f["moments"][0]), "s w") + box(R + .6, 9.85, 2.3, cap(n, "wanted:chuck"), "c w")
    return a + folio(82, 83, "w", "w")


def p084():
    s = "1990-02-14-pale-blue-dot"
    e = E[s]
    a = pic(s, "nasa-pia23645", 0, 0, 16.5, 11, .5, DOT_FY) + when(e, .6, cls="w") + qr(e, 15.32)
    a += box(.6, 1.4, 6.6, curly(e["title"]), "h w") + box(.6, 2.95, 4.1, curly(e["teaser"]), "t w")
    # A thin ring, so nobody misses it
    x, y = DOT[0] * 16.5, (DOT[1] - (DOT_FY - 5.5 / 16.5 / ASPECT)) * 16.5 * ASPECT
    a += f'<div class="b" style="left:{x - .19:.3f}in;top:{y - .19:.3f}in;width:.38in;height:.38in;border:.8pt solid #fffa;border-radius:50%"></div>'
    a += quote(e["quotes"][0], x + .7, y - .36, 5.4, "w")
    a += box(x + .7, 7.6, 3.3, "".join(f'<p style="margin-bottom:5pt">{curly(e["moments"][n])}</p>' for n in (0, 1)), "s w") + box(.6, 9.75, 3.9, cap(s, "PIA23645"), "c w")
    return a + folio(84, 85, "w", "w")


def p086():
    k, j = "1992-03-25-krikalev-returns", "1992-09-12-mae-jemison"
    e, f = E[k], E[j]
    a = fill(0, 0, R, 11, "#c9b79a") + when(e, .6) + qr(e, 7.03)
    a += pic(k, "su-fdc", 1.0, 1.4, 6.2, 4.72, .5, .5, style="transform:rotate(-1.6deg);box-shadow:0 .05in .22in #0005") + box(.6, 6.35, 6.9, cap(k, "SU-FDC"), "c")
    a += box(.6, 7.05, 3.5, curly(e["title"]), "h md") + box(.6, 9.0, 3.4, curly(e["moments"][3]), "s") + box(4.5, 7.08, 3.2, curly(e["teaser"]), "s") + box(4.5, 9.5, 3.15, curly(e["moments"][1]), "s", SMALL)
    # Jemison, and Uhura's line
    a += pic(j, "jemison-spacelab", R, 0, R, 5.43) + shade(R, 0, 3.6, 2.2, CORNER) + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += box(R + .55, 5.75, 7.4, "“Hailing frequencies open.”", "shout", "font-size:40pt;letter-spacing:-.02em")
    a += box(R + .6, 6.8, 3.9, curly(f["title"]), "h md") + box(R + .6, 8.0, 3.8, curly(f["teaser"]), "s")
    a += pic(j, "nasa-s92-40463", R + 5.35, 6.85, 2.3, 2.88) + box(R + 5.35, 9.82, 2.3, f'<p>{cap(j, "S92-40463")}</p><p>{cap(j, "wanted:jemison")}</p>', "c")
    a += box(R + .6, 9.55, 3.9, curly(f["moments"][0]), "s", SMALL)
    return a + folio(86, 87)


SPREADS = [(64, "", p064), (66, "", p066), (68, "", p068), (70, "", p070), (72, "", p072), (74, "background:#000", p074),
           (76, "", p076), (78, f"background:{QUIET}", p078), (80, "", p080), (82, "", p082), (84, "", p084), (86, "", p086)]
