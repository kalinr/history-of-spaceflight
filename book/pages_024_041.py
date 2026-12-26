"""Pages 24 to 41: Alan Shepard to Apollo 8. Positions are inches on a 16.5 x 11 in spread."""
from build import E, box, cap, curly, disc, fill, folio, pic, qr, quote, shade, when

R = 8.25             # where the right-hand page starts
QUIET = "#e6e7e3"    # the two pages for the lost crews


def p024():
    s, k, g = "1961-05-05-shepard-freedom-7", "1961-05-25-kennedy-moon-goal", "1962-02-20-glenn-friendship-7"
    e, f, h = E[s], E[k], E[g]
    # Shepard: the rocket as a strip the full height of the page
    a = pic(s, "nasa-s61-01928", 0, 0, 3.4, 11, .46, .5) + shade(0, 9.2, 3.4, 1.8, "linear-gradient(transparent,#000a 60%)") + box(.6, 9.95, 2.4, cap(s, "S61-01928"), "c w")
    a += when(e, 3.8) + qr(e, 7.03) + box(3.8, 1.4, 3.7, curly(e["title"]), "h sm")
    a += box(3.8, 2.2, 3.8, curly(e["teaser"]), "s", "font-size:11pt") + quote(e["quotes"][0], 3.8, 3.75, 3.8, "sm")
    a += when(f, 3.8, 5.42) + qr(f, 7.03, 5.4) + box(3.8, 6.17, 3.85, curly(f["title"]), "h", "font-size:14.5pt;font-weight:500;line-height:1.2")
    a += box(3.8, 7.08, 3.8, curly(f["teaser"]), "s", "font-size:10.5pt")
    a += pic(k, "nasa-9260665", 3.4, 8.4, 4.85, 2.6, .5, .42) + box(3.8, 8.12, 3.9, cap(k, "9260665"), "c")
    # Glenn: words above, his face below
    a += when(h, R + .6) + qr(h, 15.32) + box(R + .6, 1.45, 3.5, curly(h["title"]), "h")
    a += box(R + .6, 2.85, 3.55, curly(h["teaser"]), "t") + quote(h["quotes"][0], R + 4.75, 1.5, 2.9, "md", "full")
    a += pic(g, "nasa-s62-00302", R, 5.2, R, 5.8, .45, .4) + box(R + 4.75, 4.8, 2.9, cap(g, "s62-00302"), "c")
    return a + folio(24, 25, "w", "w")


def p026():
    t, l, m = "1962-07-10-telstar", "1966-02-03-luna-9", "1962-07-17-mercury-13-hearing"
    e, f, h = E[t], E[l], E[m]
    a = fill(0, 0, R, 5.5, "#eab54a") + when(e, .6) + qr(e, 7.03)
    a += disc(t, "telstar-1", 4.35, 1.35, 3.6, .5, .585, .452)
    a += box(.6, 1.45, 3.5, curly(e["title"]), "h md") + box(.6, 2.4, 3.4, curly(e["teaser"]), "s")
    a += box(.6, 4.3, 2.15, f'<p>{cap(t, "Telstar 1 replica")}</p><p>{cap(t, "AT&T")}</p>', "c")
    a += pic(l, "fp2a3148", 3.65, 5.5, 4.6, 5.5, .47, .5) + pic(t, "at-t", 3.0, 4.25, 1.95, 1.58, crop=(.04, .06, .95, .95), cls="k")
    a += when(f, .6, 5.95) + qr(f, 7.03, 5.92) + box(.6, 6.75, 2.75, curly(f["title"]), "h", "font-size:15pt;font-weight:500;line-height:1.2")
    a += box(.6, 7.5, 2.75, curly(f["teaser"]), "s", "font-size:10pt;line-height:1.45")
    a += shade(3.65, 9.4, 4.6, 1.6, "linear-gradient(transparent,#000c 60%)") + box(3.85, 10.25, 3.6, cap(l, "FP2A3148"), "c w")
    # The Mercury 13: testimony, and 33 years later
    a += when(h, R + .6) + qr(h, 15.32) + box(R + .6, 1.4, 6.4, curly(h["title"]), "h", "font-size:22pt")
    a += quote(h["quotes"][1], R + .6, 2.95, 3.5, "md", "full") + box(R + 4.55, 2.98, 3.1, curly(h["teaser"]), "s")
    a += pic(m, "sts63-1995", R, 5.35, R, 5.65, .5, .5)
    a += box(R + 4.55, 4.72, 3.1, cap(m, "sts63"), "c")
    return a + folio(26, 27, "", "w")


def p028():
    r, v = "1962-09-12-kennedy-rice-speech", "1963-06-16-tereshkova-vostok-6"
    e, f = E[r], E[v]
    red = "#a8281d"
    a = pic(r, "nasa-s62-05616", 0, 0, R, 5.75, .42, .5) + shade(0, 0, 3.6, 2.4, "radial-gradient(ellipse at 0 0,#000b 35%,transparent 72%)")
    a += when(e, .6, cls="w") + qr(e, 7.03)
    a += quote(e["quotes"][0], .6, 6.1, 7.0) + box(.6, 8.75, 3.1, curly(e["title"]), "h sm")
    a += box(4.1, 8.75, 3.5, curly(e["teaser"]), "s") + box(.6, 10.05, 3.2, cap(r, "s62-05616"), "c")
    # Tereshkova: her call sign
    a += fill(R, 0, R, 11, red) + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += box(R + .5, 1.32, 7, "Seagull", "shout", "font-size:92pt;color:#fff") + box(R + .6, 2.95, 6, "Her call sign", "said w")
    a += pic(v, "rian-archive-16350", R, 3.55, 4.2, 4.65, .5, .45) + pic(v, "rian-archive-17060", R + 3.75, 6.3, 3.9, 3.13, .55, .5, cls="k")
    a += box(R + 4.6, 3.5, 3.1, curly(f["title"]), "h md w") + box(R + .6, 8.55, 2.85, curly(f["teaser"]), "s w", "font-size:10.5pt")
    a += quote(f["quotes"][0], R + 4.6, 4.62, 3.05, "sm w")
    a += box(R + 3.8, 9.55, 3.8, f'<p>{cap(v, "17060")}</p><p>{cap(v, "16350")}</p>', "c w")
    return a + folio(28, 29, "", "w")


def p030():
    s = "1965-03-18-leonov-first-spacewalk"
    e = E[s]
    q = e["quotes"][0]
    # The left page is left nearly empty: silence
    a = fill(0, 0, R, 11, "#0b1a33") + when(e, .6, cls="w")
    a += box(.6, 4.1, 6.9, f'<p>“{curly(q["text"])}”</p><span>{curly(q["speaker"])}, {curly(q["context"])}</span>', "q w", "font-size:41pt;line-height:1.16")
    a += pic(s, "soviet-union-1965", R + .6, .6, 5.9, 2.17, crop=(.008, .035, .992, .985), style="transform:rotate(-1.2deg);box-shadow:0 .04in .2in #0005")
    a += qr(e, 15.32) + box(R + .6, 3.0, 5.2, cap(s, "Soviet Union-1965"), "c")
    a += box(R + .6, 3.6, 5.4, curly(e["title"]), "h big") + box(R + .6, 4.95, 4.35, curly(e["teaser"]), "t")
    a += box(R + 5.35, 5.0, 2.3, curly(e["moments"][0]), "s")
    a += pic(s, "pavel-belyayev", R, 7.25, R, 3.75, .5, .32) + box(R + 5.35, 6.7, 2.4, cap(s, "Pavel Belyayev"), "c")
    return a + folio(30, 31, "w", "w")


def p032():
    s = "1965-06-03-ed-white-first-american-spacewalk"
    e = E[s]
    a = pic(s, "nasa-s65-34635", 0, 0, R, 11, .5, .5) + when(e, .6, cls="w") + box(5.3, .62, 2.35, cap(s, "S65-34635"), "c w")
    a += pic(s, "nasa-s65-30429", R, 0, R, 5.35, .5, .62) + qr(e, 15.32)
    a += box(R + .6, 5.65, 3.6, curly(e["title"]), "h") + box(R + .6, 7.15, 3.65, curly(e["teaser"]), "s")
    a += quote(e["quotes"][0], R + .6, 8.95, 3.6, "md", "full")
    a += pic(s, "nasa-s65-30411", R + 4.7, 5.12, 3.1, 2.65, .42, .5, cls="k", style="transform:rotate(1.5deg)")
    a += box(R + 4.75, 7.95, 2.95, "<p>" + cap(s, "s65-30411", True) + "</p><p>" + cap(s, "s65-30429") + "</p>", "c")
    a += box(R + 4.75, 9.05, 2.9, curly(e["moments"][1]), "s")
    return a + folio(32, 33, "w", "")


def p034():
    m, k = "1965-07-14-mariner-4-mars", "1966-01-14-korolev-dies"
    e, f = E[m], E[k]
    a = fill(0, 0, R, 11, "#9c4526") + fill(0, 0, R, 5.6, "#000") + pic(m, "nasa-grc-1964", 1.15, .15, 7.1, 5.33, .5, .5) + when(e, .6, cls="w") + qr(e, 7.03)
    a += pic(m, "nasa-pia02980", 5.0, 4.55, 2.65, 2.49, cls="k") + box(5.0, 7.18, 2.65, cap(m, "PIA02980"), "c w")
    a += box(.6, 5.95, 4.1, curly(e["title"]).replace("close-up", '<span style="white-space:nowrap">close-up</span>'), "h w") + box(.6, 7.45, 3.95, curly(e["teaser"]), "t w")
    a += box(5.0, 7.95, 2.6, curly(e["moments"][0]), "s w") + box(5.0, 9.6, 2.6, cap(m, "GRC-1964"), "c w")
    # Korolev: the man, and what he kept from prison
    a += when(f, R + .6) + qr(f, 15.32) + pic(k, "korolev", R + 5.4, 1.5, 2.25, 3.13) + box(R + 5.4, 4.73, 2.3, cap(k, "wanted:korolev", True), "c")
    a += box(R + .6, 1.45, 4.3, curly(f["title"]), "h") + box(R + .6, 3.0, 4.3, curly(f["teaser"]), "t")
    a += pic(k, "sergei-korolyov-personal-items-2021-05-11-01", R, 5.6, R, 5.4, .48, .12)
    a += shade(R, 9.6, R, 1.4, "linear-gradient(transparent,#000b 75%)") + box(R + .6, 10.2, 5.4, cap(k, "(2021-05-11) 01"), "c w")
    return a + folio(34, 35, "w", "w")


def p036():
    g, l, t = "1966-03-16-gemini-8-first-docking", "1966-08-23-lunar-orbiter-1-earth-from-moon", "1966-09-08-star-trek-premieres"
    e, f, h = E[g], E[l], E[t]
    a = pic(g, "nasa-s66-25779", 0, 0, R, 11, .42, .5) + when(e, .6, cls="w") + qr(e, 7.03)
    a += box(.6, 1.45, 5.2, curly(e["title"]), "h w") + box(.6, 2.95, 3.5, curly(e["teaser"]), "s w")
    a += quote(e["quotes"][0], 4.6, 2.9, 3.05, "md w", "full")
    a += shade(0, 8.6, R, 2.4, "linear-gradient(transparent,#000a 65%)") + pic(g, "crew", 4.75, 7.15, 2.9, 2.65, .5, .45, cls="k") + box(4.75, 9.92, 2.95, cap(g, "wanted:crew"), "c w")
    a += box(.6, 9.92, 2.7, cap(g, "s66-25779"), "c w")
    # The real view from the Moon, and the imagined one, two weeks apart
    a += pic(l, "nasa-lrc-1966", R, 0, R, 5.6, .5, 0) + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += box(R + .6, 1.4, 3.3, curly(f["title"]), "h sm w") + box(R + .6, 2.2, 2.95, curly(f["teaser"]), "s w", "font-size:10.5pt")
    a += fill(R, 5.6, R, 5.4, "#1c4a78") + pic(t, "nasa-201105250013hq", R + 4.45, 5.6, 3.8, 5.4, .4, .4)
    a += when(h, R + .6, 6.0, "w") + qr(h, R + 3.35, 5.98) + box(R + .6, 6.85, 3.4, curly(h["title"]), "h w")
    a += box(R + .6, 7.4, 3.45, curly(h["teaser"]), "s w") + box(R + .6, 9.6, 3.3, cap(t, "0013HQ"), "c w")
    return a + folio(36, "", "w") + box(R + .6, 10.62, 1, "37", "folio w")


def p038():
    s, k = "1967-01-27-apollo-1-fire", "1967-04-24-soyuz-1-komarov"
    e, f = E[s], E[k]
    a = when(e, .6) + qr(e, 7.03) + pic(s, "nasa-s66-30236", 1.55, 1.75, 6.1, 4.88, .5, .5) + box(1.55, 6.75, 4.4, cap(s, "S66-30236"), "c")
    a += box(1.55, 7.45, 2.6, "".join(f"<p>{curly(n)}</p>" for n in ("Gus Grissom", "Ed White", "Roger Chaffee")), "names")
    a += box(4.55, 7.5, 3.1, curly(e["title"]), "h", "font-size:14.5pt;font-weight:500;line-height:1.22")
    a += box(4.55, 8.45, 3.1, curly(e["teaser"]), "s", "font-size:10.5pt")
    a += when(f, R + .6) + qr(f, 15.32) + pic(k, "vladimir-komarov", R + 1.55, 1.75, 3.56, 4.88)
    a += box(R + 1.55, 7.45, 2.8, "<p>Vladimir</p><p>Komarov</p>", "names")
    a += box(R + 4.55, 7.5, 3.1, curly(f["title"]), "h", "font-size:14.5pt;font-weight:500;line-height:1.22")
    a += box(R + 4.55, 8.45, 3.1, curly(f["teaser"]), "s", "font-size:10.5pt")
    return a + folio(38, 39)


def p040():
    """The sample Kalin approved on 2026-12-23, unchanged."""
    s = "1968-12-24-apollo-8-earthrise"
    e = E[s]
    return (pic(s, "nasa-as08-14-2383", 0, 0, 11, 11) + when(e, .6, cls="w") + qr(e, 15.32)
            + quote(e["quotes"][0], .6, 1.75, 5.2, "w", "full") + box(.6, 7.35, 3, cap(s, "as08-14-2383"), "c w")
            + box(12.05, 1.55, 3.9, curly(e["title"]), "h w") + box(12.05, 3.05, 3.85, curly(e["teaser"]), "t w")
            + pic(s, "nasa-s69-16402", 10.3, 6.95, 6.2, 4.05) + pic(s, "nasa-s68-56050", 8.7, 3.5, 2.95, 4.35, cls="k")
            + box(8.7, 3.06, 2.9, cap(s, "S68-56050"), "c w") + box(12.05, 6.45, 3.9, cap(s, "S69-16402"), "c w")
            + folio(40, 41, "w", "w"))


SPREADS = [(24, "", p024), (26, "", p026), (28, "", p028), (30, "", p030), (32, "", p032), (34, "", p034),
           (36, "", p036), (38, f"background:{QUIET}", p038), (40, "background:#000", p040)]
