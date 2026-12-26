"""Pages 42 to 63: Apollo 11 to NASA's first women astronauts. Positions are inches on a 16.5 x 11 in spread."""
from build import E, box, cap, curly, disc, fill, folio, pic, qr, quote, sents, shade, when

R = 8.25             # where the right-hand page starts
QUIET = "#e6e7e3"    # pages for lost crews
SMALL = "font-size:10.5pt;line-height:1.45"
CORNER = "radial-gradient(ellipse at 0 0,#000c 30%,transparent 72%)"


def deepen(im):
    """Take a scan's dark gray sky down to black."""
    return im.point(lambda v: max(0, min(255, round((v - 34) * 1.18))))


def p042():
    s = "1969-07-20-apollo-11-moon-landing"
    e = E[s]
    a = pic(s, "nasa-as11-40-5873", 0, 0, R, 11, .55, .5) + when(e, .6, cls="w") + qr(e, 15.32)
    a += shade(0, 9.6, R, 1.4, "linear-gradient(transparent,#000a 70%)") + box(.6, 10.25, 5, cap(s, "as11-40-5873"), "c w")
    a += box(R + .6, 1.4, 6.3, curly(e["title"]), "h big") + box(R + .6, 3.0, 4.2, curly(e["teaser"]), "t")
    a += box(R + 5.25, 3.03, 2.4, f'<p>{curly(e["moments"][0])}</p><p>{curly(e["moments"][1])}</p>', "s")
    a += quote(e["quotes"][0], R + .6, 5.6, 6.9)
    a += pic(s, "projectapolloarchive-48334860037", R, 7.4, 4.8, 3.6) + pic(s, "projectapolloarchive-48257592861", R + 4.8, 7.4, 3.45, 3.6, .5, .42)
    a += box(R + .6, 6.98, 3.9, cap(s, "48334860037"), "c") + box(R + 5.0, 6.98, 2.7, cap(s, "48257592861"), "c")
    return a + folio(42, 43, "w", "w")


def p044():
    n, s = "1969-07-03-n1-explodes-on-pad", "1969-11-19-apollo-12"
    e, f = E[n], E[s]
    a = pic(n, "n1-1m1", 4.0, 0, 4.25, 6.95, .5, .4) + when(e, .6) + qr(e, 7.03)
    a += box(.6, 1.45, 3.1, curly(e["title"]), "h md") + box(.6, 2.75, 3.05, curly(e["teaser"]), "s")
    a += pic(n, "kh-8", .6, 5.05, 3.0, 3.95) + box(.6, 9.12, 3.0, cap(n, "KH-8"), "c")
    a += box(4.0, 7.08, 3.6, cap(n, "1M1"), "c") + box(4.0, 7.85, 3.65, curly(e["moments"][0]), "s")
    # Apollo 12
    a += pic(s, "nasa-as12-46-6728", R, 0, R, 7.3, .5, .42) + shade(R, 0, 3.6, 2.2, CORNER) + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += box(R + .6, 7.6, 3.5, curly(f["title"]), "h md") + box(R + .6, 9.2, 3.3, curly(f["moments"][0]), "s")
    a += box(R + 4.5, 7.63, 3.15, curly(f["teaser"]), "s") + box(R + 4.5, 10.05, 3, cap(s, "as12-46-6728"), "c")
    return a + folio(44, 45)


def p046():
    s = "1970-04-13-apollo-13"
    e = E[s]
    a = fill(0, 0, R, 11, "#000") + pic(s, "nasa-7010516", 0, 3.3, R, 4.8, .5, .3, edit=deepen) + when(e, .6, cls="w")
    a += quote(e["quotes"][0], .6, 1.45, 6.6, "w", "full") + box(.6, 7.62, 3.3, cap(s, "7010516"), "c w")
    a += box(.6, 8.5, 3.3, curly(e["title"]), "h md w") + box(4.3, 8.5, 3.4, curly(e["teaser"]), "s w", SMALL)
    a += pic(s, "nasa-s70-35638", R, 0, R, 11, .5, .4) + shade(R, 8.4, R, 2.6, "linear-gradient(transparent,#0009 80%)") + qr(e, 15.32) + box(R + .6, .62, 3.2, cap(s, "S70-35638"), "c")
    a += box(R + .6, 8.8, 2.95, curly(e["moments"][0]), "t w") + pic(s, "crew-on-iwo", R + 4.15, 7.95, 3.5, 2.3, cls="k")
    a += box(R + 4.15, 10.33, 3.0, cap(s, "wanted:crew-on"), "c w")
    return a + folio(46, 47, "w", "w")


def p048():
    d, l, g, y = "1970-04-24-dong-fang-hong-1", "1970-11-17-lunokhod-1", "1971-02-05-apollo-14", "1971-04-19-salyut-1"
    e, f, h, k = E[d], E[l], E[g], E[y]
    a = fill(0, 0, R, 5.6, "#b0211a") + when(e, .6, cls="w") + qr(e, 7.03) + pic(d, "dongfanghong-1", 4.1, 1.4, 4.15, 2.68)
    a += box(.6, 1.4, 3.2, curly(e["title"]), "h sm w") + box(.6, 2.55, 3.15, curly(e["teaser"]), "s w", SMALL)
    a += box(4.1, 4.17, 3.6, cap(d, "Dongfanghong-1"), "c w") + box(4.1, 4.68, 3.55, curly(e["moments"][0]), "s w", SMALL)
    a += fill(0, 5.6, R, 5.4, "#cddbe2") + when(f, .6, 5.98) + qr(f, 7.03, 5.95)
    a += pic(l, "luna-and-lunokhod", 3.5, 6.6, 4.6, 3.66, style="mix-blend-mode:multiply")
    a += box(.6, 6.8, 2.8, curly(f["title"]), "h sm") + box(.6, 7.55, 2.8, curly(f["teaser"]), "s", SMALL) + box(3.9, 10.42, 3.8, cap(l, "Luna and Lunokhod"), "c")
    # Apollo 14 and Salyut 1
    a += pic(g, "shepard-golf", R + 3.6, 0, 4.65, 6.2, .55, .5) + when(h, R + .6) + qr(h, 15.32)
    a += box(R + 3.85, .5, 2.85, curly(h["moments"][0]), "s w", SMALL)
    a += box(R + .6, 1.4, 2.75, curly(h["title"]), "h", "font-size:15pt;font-weight:500;line-height:1.2") + box(R + .6, 2.5, 2.75, curly(h["teaser"]), "s", SMALL)
    a += box(R + .6, 5.5, 2.7, cap(g, "shepard-golf"), "c")
    a += fill(R, 6.2, R, 4.8, "#33306e") + when(k, R + .6, 6.55, "w") + qr(k, 15.32, 6.53)
    a += pic(y, "1972-cpa", R + 4.15, 7.4, 3.6, 2.57, style="transform:rotate(1.3deg);box-shadow:0 .04in .2in #0006")
    a += box(R + .6, 7.4, 3.1, curly(k["title"]), "h sm w") + box(R + .6, 8.1, 3.15, curly(k["teaser"]), "s w", SMALL)
    a += box(R + .6, 9.9, 3.1, curly(k["moments"][0]), "s w", SMALL) + box(R + 4.15, 10.15, 3.4, cap(y, "1972 CPA"), "c w")
    return a + folio(48, 49, "", "w")


def p050():
    s = "1971-07-30-apollo-15"
    e = E[s]
    # One picture across both pages; the fold falls on the empty hillside
    a = pic(s, "scott-irwin-rover", 0, 0, 16.5, 6.9, .5, .41) + shade(0, 0, 4, 2.4, CORNER) + when(e, .6, cls="w") + qr(e, 15.32)
    a += box(.6, 7.2, 6.8, curly(e["title"]), "h") + box(.6, 8.35, 4.0, curly(e["teaser"]), "t", "font-size:13pt") + box(5.05, 8.38, 2.6, curly(e["moments"][0]), "s")
    a += quote(e["quotes"][0], R + .6, 7.3, 3.1, "md") + box(R + .6, 9.7, 3.0, cap(s, "scott-irwin-rover"), "c")
    a += pic(s, "nasa-as15-88", R + 4.05, 7.25, 3.6, 2.75, .5, .49, 1.9) + box(R + 4.05, 10.08, 3.5, cap(s, "as15-88"), "c")
    return a + folio(50, 51)


def p052():
    s, l, g = "1971-06-30-soyuz-11", "1972-07-23-landsat-1", "1978-02-22-first-gps-satellite"
    e, f, h = E[s], E[l], E[g]
    a = fill(0, 0, R, 11, QUIET) + when(e, .6) + qr(e, 7.03) + pic(s, "crew", 1.55, 1.75, 5.2, 3.7) + box(1.55, 5.57, 4.6, cap(s, "wanted:crew"), "c")
    a += box(1.55, 6.5, 2.9, "".join(f"<p>{n}</p>" for n in ("Georgy Dobrovolsky", "Vladislav Volkov", "Viktor Patsayev")), "names", "white-space:nowrap")
    a += box(1.55, 8.25, 2.7, curly(e["moments"][0]), "s", SMALL)
    a += box(4.75, 6.57, 2.9, curly(e["title"]), "h", "font-size:14.5pt;font-weight:500;line-height:1.22") + box(4.75, 7.6, 2.9, curly(e["teaser"]), "s", SMALL)
    # Landsat and GPS
    a += pic(l, "nasa-pia02988", R + 3.75, 0, 4.5, 4.1, .5, .55, crop=(.06, .02, .945, .97)) + when(f, R + .6) + qr(f, 15.32)
    a += box(R + .6, 1.4, 2.9, curly(f["title"]), "h sm") + box(R + .6, 2.2, 2.9, curly(f["teaser"]), "s", SMALL)
    a += pic(l, "virginia-norwood", R + .6, 4.4, 1.45, 1.82) + box(R + 2.3, 4.36, 5.35, curly(" ".join(sents(f["moments"][0])[:2])), "s", SMALL)
    a += box(R + 2.3, 5.72, 5.35, f'<p>{cap(l, "wanted:virginia-norwood")}</p><p>{cap(l, "PIA02988")}</p>', "c")
    a += fill(R, 6.5, R, 4.5, "#1f4a42") + pic(g, "150710-f-0000u-001", R + 5.05, 6.5, 3.2, 4.5, .5, .5) + when(h, R + .6, 6.85, "w") + qr(h, 15.32, 6.83)
    a += box(R + .6, 7.65, 4.0, curly(h["title"]), "h sm w") + box(R + .6, 8.05, 4.0, curly(h["teaser"]), "s w", SMALL)
    a += box(R + .6, 8.95, 4.0, curly(h["moments"][0]), "s w", SMALL) + box(R + .6, 10.25, 3.9, cap(g, "0000U-001"), "c w")
    return a + folio(52, 53, "", "w")


def p054():
    s = "1972-12-07-blue-marble"
    e = E[s]
    earth = (s, "the-earth-seen")
    # Beside the picture everyone knows, the same Earth the way the crew saw it
    a = disc(*earth, R + .3, 1.55, 7.65, .5045, .4965, .4525) + when(e, .6, cls="w") + qr(e, 15.32)
    a += box(.6, 1.4, 6.4, curly(e["title"]), "h big w") + box(.6, 4.75, 2.9, curly(e["teaser"]), "t w")
    a += disc(*earth, 3.95, 4.0, 3.7, .5045, .4965, .4525, "transform:rotate(180deg)")
    a += box(.6, 8.75, 3.4, curly(e["moments"][0]), "s w") + box(R + .6, 9.85, 4.6, cap(s, "The Earth seen"), "c w")
    return a + folio(54, 55, "w", "w")


def p056():
    s = "1972-12-14-apollo-17-last-moonwalk"
    e = E[s]
    a = fill(0, 0, R, 11, "#000") + pic(s, "nasa-as17-134-20384", 0, 2.75, R, 8.25, crop=(.012, 0, 1, .988)) + when(e, .6, cls="w") + qr(e, 15.32)
    a += box(.6, 1.4, 5.2, curly(e["title"]), "h w") + box(.6, 2.6, 3.9, curly(e["teaser"]), "t w")
    a += box(5.05, 2.65, 2.6, cap(s, "AS17-134-20384"), "c w")
    a += quote(e["quotes"][0], R + .6, 1.4, 6.2) + pic(s, "cernan-last", R + .6, 3.95, 3.3, 2.23)
    a += box(R + 4.2, 3.9, 3.4, curly(e["moments"][0]), "s") + box(R + 4.2, 5.1, 3.4, f'<p>{cap(s, "wanted:cernan")}</p><p>{cap(s, "wanted:schmitt")}</p>', "c")
    a += pic(s, "schmitt-boulder", R, 6.5, R, 4.5, .5, .67)
    return a + folio(56, 57, "w", "w")


def p058():
    s, m = "1973-05-25-skylab-2-rescue", "1974-03-29-mariner-10-mercury"
    e, f = E[s], E[m]
    a = pic(s, "nasa-sl2-07-651", 0, 0, R, 5.4, .4, .6, 1.75) + shade(0, 0, 3.6, 2.2, CORNER) + when(e, .6, cls="w") + qr(e, 7.03)
    a += fill(0, 5.4, R, 5.6, "#bd4e17") + box(.6, 5.72, 4.0, curly(e["title"]), "h md w") + box(.6, 7.35, 3.95, curly(e["teaser"]), "s w")
    a += box(.6, 8.95, 3.95, curly(e["moments"][0]), "s w") + box(.6, 9.95, 3.9, cap(s, "sl2-07-651"), "c w")
    a += pic(s, "nasa-s73-26046", 4.95, 4.95, 2.7, 2.2, .5, .5, cls="k") + box(4.95, 7.24, 2.7, cap(s, "S73-26046"), "c w")
    a += pic(s, "nasa-7042918", 4.95, 7.95, 2.7, 1.88, .42, .4, 1.12, cls="k") + box(4.95, 9.92, 2.7, cap(s, "7042918"), "c w")
    # Mariner 10: Venus on the way to Mercury
    a += fill(R, 0, R, 11, "#000") + pic(m, "nasa-pia03101", R, 5.3, R, 5.7, .5, 0) + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += box(R + .6, 1.4, 4.5, curly(f["title"]), "h w") + box(R + .6, 2.6, 3.8, curly(f["teaser"]), "s w") + box(R + .6, 3.85, 3.75, curly(f["moments"][0]), "s w", SMALL)
    a += disc(m, "nasa-pia23791", R + 5.35, 1.55, 2.25, .2345, .2445, .2) + box(R + 5.35, 3.95, 2.3, cap(m, "PIA23791"), "c w")
    a += box(R + 5.35, 4.7, 2.2, cap(m, "PIA03101"), "c w")
    return a + folio(58, 59, "w", "w")


def p060():
    s, v = "1975-07-17-apollo-soyuz-handshake", "1975-10-22-venera-9"
    e, f = E[s], E[v]
    a = pic(s, "nasa-ast-01-056", 0, 0, R, 7.3, .5, .5) + when(e, .6) + qr(e, 7.03) + disc(s, "nasa-s74-17843", .6, 5.45, 1.5, .5, .5, .43)
    a += box(.6, 7.6, 3.45, curly(e["title"]), "h md") + box(.6, 8.75, 3.45, curly(e["teaser"]), "s", "font-size:10pt;line-height:1.42")
    a += pic(s, "handshake", 4.4, 7.0, 3.25, 2.4, .5, .5, cls="k") + box(4.4, 9.5, 3.2, f'<p>{cap(s, "wanted:handshake")}</p><p>{cap(s, "ast-01-056")}</p>', "c")
    # Venera 9: the first picture from another planet, edge to edge
    a += fill(R, 0, R, 11, "#d9a441") + when(f, R + .6) + qr(f, 15.32) + box(R + .6, 1.4, 6.0, curly(f["title"]), "h big")
    a += pic(v, "foto-de-venera-9", R, 3.75, R, 1.72) + box(R + .6, 5.57, 6.6, cap(v, "Foto de"), "c")
    a += box(R + .6, 6.3, 6.9, curly(f["teaser"]), "t") + pic(v, "lander", R + 3.75, 7.6, 4.5, 3.4, .5, .5)
    a += box(R + .6, 7.6, 2.85, curly(f["moments"][0]), "s") + box(R + .6, 9.95, 2.85, cap(v, "wanted:lander"), "c")
    return a + folio(60, 61, "", "w")


def p062():
    s, c = "1976-07-20-viking-1", "1978-01-astronaut-class-of-1978"
    e, f = E[s], E[c]
    a = fill(0, 0, R, 11, "#73311d") + when(e, .6, cls="w") + qr(e, 7.03) + box(.6, 1.4, 5.6, curly(e["title"]), "h w")
    a += box(.6, 2.5, 7.0, curly(e["teaser"]), "s w") + pic(s, "panorama-viking", 0, 4.3, R, 2.75) + box(.6, 4.0, 7.2, cap(s, "Panorama"), "c w")
    a += pic(s, "nasa-pia00563", .6, 7.45, 3.2, 2.91) + box(4.2, 7.4, 3.45, curly(e["moments"][1]), "s w", SMALL) + box(4.2, 10.15, 3.45, cap(s, "PIA00563"), "c w")
    # The class of 1978
    a += pic(c, "six-women", R, 0, R, 5.15, .5, .45) + shade(R, 0, 3.4, 2.0, CORNER) + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += box(R + .6, 5.45, 3.9, curly(f["title"]), "h md") + box(R + .6, 6.65, 3.85, curly(f["teaser"]), "s", SMALL)
    a += quote(f["quotes"][0], R + 4.9, 5.48, 2.8, "sm", "full") + box(R + 4.9, 7.3, 2.75, cap(c, "wanted:six-women"), "c")
    a += pic(c, "group-photo", R, 8.34, R, 2.66) + box(R + 4.9, 8.08, 2.75, cap(c, "wanted:group"), "c")
    return a + folio(62, 63, "w", "w")


SPREADS = [(42, "", p042), (44, "", p044), (46, "", p046), (48, "", p048), (50, "", p050), (52, "", p052),
           (54, "background:#000", p054), (56, "", p056), (58, "", p058), (60, "", p060), (62, "", p062)]
