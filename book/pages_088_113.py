"""Pages 88 to 113: the Hubble repair to the day the Earth smiled. Positions are inches on a 16.5 x 11 in spread."""
from build import E, box, cap, curly, fill, folio, pic, qr, quote, sents, shade, when

R = 8.25             # where the right-hand page starts
QUIET = "#e6e7e3"    # pages for lost crews
SMALL = "font-size:10.5pt;line-height:1.45"
CORNER = "radial-gradient(ellipse at 0 0,#000c 30%,transparent 72%)"
GLOW = "text-shadow:0 0 .08in #000,0 0 .08in #000"


def p088():
    s = "1993-12-02-hubble-repaired"
    e = E[s]
    a = pic(s, "nasa-9401028", 0, 0, R, 11, .6, .5) + shade(0, 0, 4, 2.4, CORNER) + when(e, .6, cls="w") + shade(0, 9.4, R, 1.6, "linear-gradient(transparent,#000b 65%)")
    a += box(.6, 10.1, 5, cap(s, "9401028"), "c w") + qr(e, 15.32) + box(R + .6, 1.4, 6.2, curly(e["title"]), "h big") + box(R + .6, 3.0, 4.2, curly(e["teaser"]), "t")
    a += box(R + 5.25, 3.03, 2.4, "".join(f"<p>{curly(e['moments'][n])}</p>" for n in (1, 0)), "s") + quote(e["quotes"][0], R + .6, 5.05, 6.8, "md")
    # The same galaxy before and after the repair, side by side
    a += pic(s, "nasa-9408670", R, 6.85, 4.1, 4.15, crop=(.018, .328, .489, .938)) + pic(s, "nasa-9408670", R + 4.15, 6.85, 4.1, 4.15, crop=(.513, .328, .982, .938))
    a += box(R + .6, 6.38, 6.8, cap(s, "9408670"), "c")
    return a + folio(88, 89, "w", "w")


def p090():
    s, p = "1994-07-16-shoemaker-levy-9", "1995-10-06-51-pegasi-b"
    e, f = E[s], E[p]
    a = fill(0, 0, R, 11, "#000") + pic(s, "nasa-pia17007", 0, 0, R, 11) + when(e, .6, cls="w") + qr(e, 7.03)
    a += box(.6, 5.6, 2.85, curly(e["title"]), "h md w") + box(.6, 7.2, 3.3, curly(e["teaser"]), "s w", SMALL) + box(.6, 9.55, 3.5, cap(s, "PIA17007"), "c w")
    a += box(5.0, 5.63, 2.65, curly(e["moments"][0]), "s w")
    # The first planet around a star like the Sun
    a += fill(R, 0, R, 11, "#174a56") + when(f, R + .6, cls="w") + qr(f, 15.32) + pic(p, "first-exo", R + 4.35, 1.4, 3.3, 4.77, .5, .5)
    a += box(R + .6, 1.4, 3.4, curly(f["title"]), "h md w") + box(R + .6, 3.0, 3.35, curly(f["teaser"]), "s w") + box(R + .6, 5.15, 3.35, curly(f["moments"][0]), "s w", SMALL)
    a += box(R + 4.35, 6.25, 3.3, cap(p, "First exo"), "c w") + pic(p, "mayor-queloz", R, 7.0, R, 4.0, .5, .3) + box(R + .6, 6.5, 3.4, cap(p, "wanted:mayor-queloz"), "c w")
    return a + folio(90, 91, "w", "w")


def p092():
    s = "1996-01-15-hubble-deep-field"
    e = E[s]
    # The picture's own black corner blends into the page
    a = pic(s, "hubbledeepfield", 5.75, .22, 10.75, 10.53) + shade(5.7, 0, 1.2, 11, "linear-gradient(90deg,#000,transparent)") + when(e, .6, cls="w") + qr(e, 15.32)
    a += box(.6, 1.4, 4.9, curly(e["title"]), "h w") + box(.6, 3.5, 4.6, curly(sents(e["teaser"])[0]), "t w")
    a += box(.55, 6.15, 5.4, "There is no<br>empty sky.", "shout", "font-size:45pt;line-height:1.05;color:#fff;letter-spacing:-.02em")
    a += box(.6, 8.35, 4.2, curly(e["moments"][0]), "s w") + box(.6, 9.6, 4.3, cap(s, "HubbleDeepField"), "c w")
    return a + folio(92, 93, "w", "w")


def p094():
    m, c, n = "1997-07-04-mars-pathfinder", "1999-09-23-mars-climate-orbiter", "2001-02-12-near-shoemaker-eros"
    e, f, h = E[m], E[c], E[n]
    a = pic(m, "nasa-pia01120", 0, 0, R, 11, .5, .5) + when(e, .6) + qr(e, 7.03) + box(.6, 1.35, 6.2, curly(e["title"]), "h") + box(.6, 2.35, 6.9, curly(e["teaser"]), "s")
    a += shade(0, 7.0, R, 4.0, "linear-gradient(transparent,#000c 45%)") + pic(m, "nasa-pia01122", 4.75, 7.3, 2.9, 2.67, cls="k") + box(4.75, 10.06, 2.9, cap(m, "PIA01122"), "c w")
    a += box(.6, 8.3, 3.7, curly(e["moments"][0]), "s w") + box(.6, 10.05, 3.6, cap(m, "PIA01120"), "c w")
    # The metric mix-up
    a += fill(R, 0, R, 5.5, "#dcd6c6") + pic(c, "mars-climate-orbiter-2", R + 4.75, 0, 3.5, 5.5, .5, .5) + when(f, R + .6) + qr(f, 15.32)
    a += box(R + .6, 1.4, 3.8, curly(f["title"]), "h sm") + box(R + .6, 2.55, 3.8, curly(f["teaser"]), "s", SMALL) + box(R + .6, 4.25, 3.8, curly(f["moments"][0]), "s", SMALL) + box(R + .6, 4.95, 3.8, cap(c, "Mars Climate Orbiter 2"), "c")
    a += fill(R, 5.5, R, 5.5, "#000") + pic(n, "nasa-pia02923", R + 3.6, 6.1, 4.45, 4.9, .5, .5) + when(h, R + .6, 5.88, "w") + qr(h, 15.32, 5.86)
    a += box(R + .6, 6.75, 3.3, curly(h["title"]), "h sm w") + box(R + .6, 7.9, 3.1, curly(h["teaser"]), "s w", SMALL) + pic(n, "nasa-pia03148", R + .6, 9.3, 1.3, 1.036)
    a += box(R + 2.05, 9.28, 1.9, cap(n, "PIA03148"), "c w")
    return a + folio(94, "", "w") + folio("", 95, "", "w")


def p096():
    s = "2000-11-02-expedition-1"
    e = E[s]
    a = when(e, .6) + box(.6, 1.4, 6.9, curly(e["title"]), "h") + box(.6, 3.0, 4.2, curly(e["teaser"]), "t") + box(5.2, 3.03, 2.45, curly(e["moments"][3]), "s")
    a += box(5.2, 4.75, 2.45, cap(s, "0202506"), "c") + pic(s, "nasa-0202506", 0, 5.6, R, 5.4, .5, .5)
    a += pic(s, "expedition1-crew", R, 0, R, 5.48) + qr(e, 15.32) + box(R + .6, 5.6, 5.4, cap(s, "wanted:expedition1-crew"), "c")
    a += box(R + .6, 6.4, 6.9, f'<p>{curly(e["moments"][2])}</p>', "q", "font-style:normal;font-size:19pt;line-height:1.3")
    a += box(R + .6, 8.2, 3.3, curly(e["moments"][0]), "s") + pic(s, "nasa-s97e5112", R + 4.4, 7.9, 3.25, 2.1, crop=(.06, .03, .98, .95)) + box(R + 4.4, 10.08, 3.2, cap(s, "s97e5112"), "c")
    return a + folio(96, 97, "", "")


def p098():
    s = "2003-02-01-columbia"
    e = E[s]
    crew = "Rick Husband|William McCool|Michael Anderson|Kalpana Chawla", "David Brown|Laurel Clark|Ilan Ramon"
    a = when(e, .6) + qr(e, 15.32) + box(.6, 1.75, 6.0, curly(e["title"]), "h") + box(.6, 2.95, 6.9, curly(e["teaser"]), "t")
    a += pic(s, "nasa-0301002", .6, 5.75, 3.7, 3.7, .72, .5, crop=(0, 0, 1, .955)) + box(.6, 9.53, 3.7, cap(s, "0301002"), "c")
    a += box(4.7, 5.7, 2.95, "".join(f'<p style="margin-bottom:14pt">{curly(e["moments"][n])}</p>' for n in (1, 2, 3)), "s")
    a += pic(s, "columbia-crew", R + .6, 1.75, 6.1, 4.88) + box(R + .6, 6.75, 6.0, cap(s, "wanted:columbia-crew"), "c")
    for x, names in zip((R + .6, R + 3.9), crew):
        a += box(x, 7.6, 3.1, "".join(f"<p>{n}</p>" for n in names.split("|")), "names", "white-space:nowrap")
    return a + folio(98, 99)


def p100():
    s = "2004-01-24-opportunity-lands"
    e = E[s]
    a = pic(s, "nasa-pia06739", 0, 0, R, 7.1, .5, .35) + shade(0, 0, 4, 2.4, CORNER) + when(e, .6, cls="w")
    a += box(.6, 7.4, 3.6, curly(e["title"]), "h md") + box(.6, 9.15, 3.4, cap(s, "PIA06739"), "c") + box(4.55, 7.43, 3.15, curly(e["teaser"]), "s")
    # The goodbye
    a += qr(e, 15.32) + box(R + .6, 1.4, 6.0, f'<p>{curly(e["moments"][1])}</p>', "q", "font-style:normal;font-size:21pt;line-height:1.28")
    a += box(R + .6, 3.55, 3.55, curly(e["moments"][0]), "s", SMALL) + box(R + 4.5, 3.55, 3.15, curly(e["moments"][2]), "s", SMALL)
    a += pic(s, "nasa-pia13147", R, 5.65, R, 5.35, .5, .42) + box(R + .6, 5.18, 6.6, cap(s, "PIA13147"), "c")
    return a + folio(100, 101, "", "w")


def p102():
    y, x = "2003-10-15-yang-liwei", "2004-10-04-spaceshipone"
    e, f = E[y], E[x]
    a = pic(y, "yang-in-orbit", 0, 0, R, 4.64) + shade(0, 0, 4, 2.4, CORNER) + when(e, .6, cls="w") + qr(e, 7.03, 4.72) + box(.6, 4.76, 5.5, cap(y, "wanted:yang-in-orbit"), "c")
    a += box(.6, 5.4, 4.1, curly(e["title"]), "h md") + box(.6, 7.15, 3.9, curly(e["teaser"]), "t", "font-size:13pt") + box(.6, 9.45, 3.8, curly(e["moments"][2]), "s", SMALL)
    a += pic(y, "shenzhou-5-return", 5.0, 5.45, 2.65, 3.53) + box(5.0, 9.07, 2.65, cap(y, "capsule at NMC.jpg"), "c")
    # SpaceShipOne at sunrise
    a += fill(R, 0, R, 11, "#1b1022") + pic(x, "spaceshipone-takeoff", R, 0, R, 5.3, .5, .4) + when(f, R + .6) + qr(f, 15.32) + shade(R, 4.4, R, .91, "linear-gradient(transparent,#1b1022)")
    a += box(R + .6, 5.35, 4.6, cap(x, "SpaceShipOne Takeoff"), "c w") + box(R + .6, 5.95, 3.7, curly(f["title"]), "h md w") + box(R + .6, 7.35, 3.7, curly(f["teaser"]), "s w")
    a += box(R + .6, 9.25, 3.7, curly(f["moments"][0]), "s w", SMALL) + pic(x, "family-of-brian", R + 4.65, 6.0, 3.0, 2.3, .55, .5, cls="k") + box(R + 4.65, 8.4, 3.0, cap(x, "Family of Brian"), "c w")
    a += box(R + 4.65, 9.25, 3.0, curly(f["moments"][1]), "s w", SMALL)
    return a + folio(102, 103, "", "w")


def p104():
    t, b, k = "2005-01-14-huygens-titan", "2007-08-08-barbara-morgan", "2007-10-10-muszaphar-shukor"
    e, f, h = E[t], E[b], E[k]
    a = pic(t, "nasa-pia08113", 0, 0, R, 11, .63, .5) + shade(0, 0, 4, 2.4, CORNER) + when(e, .6, cls="w") + qr(e, 7.03) + shade(0, 4.6, R, 6.4, "linear-gradient(transparent,#1c0d02d0 40%)")
    a += box(.6, 6.3, 4.2, curly(e["title"]), "h w") + box(.6, 7.85, 4.1, curly(e["teaser"]), "s w") + box(.6, 9.6, 4.1, curly(e["moments"][2]), "s w", SMALL)
    a += pic(t, "nasa-pia07232", 5.4, 5.5, 2.2, 4.15, crop=(.215, .05, .775, .95), cls="k") + box(5.4, 9.75, 2.25, cap(t, "PIA07232", True), "c w") + box(.6, 10.25, 3.9, cap(t, "PIA08113"), "c w")
    # Two flights of 2007
    a += pic(b, "nasa-s118e09271", R + 3.55, 0, 4.7, 5.3, .47, .5) + when(f, R + .6) + qr(f, 15.32)
    a += box(R + .6, 1.4, 2.7, curly(f["title"]), "h", "font-size:15pt;font-weight:500;line-height:1.2") + box(R + .6, 2.75, 2.7, curly(f["teaser"]), "s", SMALL) + box(R + .6, 4.75, 2.7, cap(b, "s118e09271"), "c")
    a += pic(k, "nasa-200710080002hq", R, 5.3, R, 5.7, .5, .5) + shade(R, 5.3, R, 5.7, "linear-gradient(90deg,#1a0a00d8,#1a0a0099 60%,#1a0a0033)") + when(h, R + .6, 5.68, "w") + qr(h, 15.32, 5.66)
    a += box(R + .6, 6.55, 3.6, curly(h["title"]), "h sm w") + box(R + .6, 7.75, 3.6, curly(h["teaser"]), "s w", SMALL) + box(R + .6, 9.45, 3.6, curly(h["moments"][0]), "s w", SMALL)
    a += pic(k, "shukor", R + 4.65, 6.65, 3.0, 2.2, .5, .5, cls="k") + box(R + 4.65, 8.95, 3.0, f'<p>{cap(k, "wanted:shukor")}</p><p>{cap(k, "200710080002HQ")}</p>', "c w")
    return a + folio(104, 105, "w", "w")


def p106():
    s, w, y = "2008-09-28-falcon-1-orbit", "2009-09-24-water-on-the-moon", "2010-06-13-hayabusa-returns"
    e, f, h = E[s], E[w], E[y]
    a = pic(s, "falcon-1-flight-4", 0, 0, R, 6.6, .5, .5) + shade(0, 0, 4, 2.4, "radial-gradient(ellipse at 0 0,#0a2350aa 30%,transparent 72%)") + when(e, .6, cls="w") + qr(e, 7.03)
    a += box(.6, 6.95, 3.7, curly(e["title"]), "h md") + box(.6, 8.95, 3.6, curly(e["moments"][1]), "s", SMALL) + box(4.6, 6.98, 3.1, curly(e["teaser"]), "s") + box(4.6, 9.5, 3.0, cap(s, "Falcon 1 Flight 4"), "c")
    # Water on the Moon, and an asteroid sample comes home
    a += fill(R, 0, R, 5.5, "#000") + pic(w, "nasa-pia12158", R, .35, R, 3.23) + when(f, R + .6, cls="w") + qr(f, 15.32) + box(R + .6, 1.4, 3.2, curly(f["title"]), "h sm w")
    a += box(R + .6, 3.75, 3.7, curly(f["teaser"]), "s w", SMALL) + box(R + 4.65, 3.75, 3.0, curly(f["moments"][1]), "s w", SMALL) + box(R + 4.65, 4.95, 3.0, cap(w, "PIA12158"), "c w")
    a += pic(y, "hayabusa-reentry", R, 5.5, R, 5.5, .5, .5) + when(h, R + .6, 5.88, "w") + qr(h, 15.32, 5.86) + box(R + 4.2, 6.65, 3.45, curly(h["title"]), "h sm w", GLOW)
    a += box(R + 4.2, 7.75, 3.45, curly(h["teaser"]), "s w", SMALL + ";" + GLOW) + box(R + .6, 9.55, 2.8, cap(y, "Hayabusa Reentry"), "c w", GLOW)
    return a + folio(106, 107, "", "w")


def p108():
    s = "2012-08-05-curiosity-lands"
    e = E[s]
    # The rover's portrait of itself across both pages, all of it on the right
    a = pic(s, "nasa-pia19808", 0, 0, 16.5, 11, 0, .5) + when(e, .6) + qr(e, 15.32) + box(.6, 1.4, 6.9, curly(e["title"]), "h") + box(.6, 3.0, 4.3, curly(e["teaser"]), "t")
    a += box(5.35, 3.03, 2.35, curly(e["moments"][1]), "s") + shade(0, 5, 16.5, 6, "radial-gradient(ellipse 12in 5.2in at 0 100%,#1a0c06e0 48%,transparent)")
    a += pic(s, "nasa-pia14839", .6, 7.75, 3.7, 2.08, cls="k") + box(.6, 9.93, 3.7, cap(s, "PIA14839"), "c w") + box(4.75, 7.75, 2.9, curly(e["moments"][0]), "s w")
    a += box(4.75, 9.93, 2.9, cap(s, "PIA19808", True), "c w")
    return a + folio(108, 109, "w", "w")


def p110():
    s, v, c = "2011-07-21-last-shuttle-flight", "2012-08-25-voyager-1-interstellar", "2013-05-12-hadfield-space-oddity"
    e, f, h = E[s], E[v], E[c]
    a = fill(0, 0, R, 11, "#15181d") + pic(s, "nasa-sts135-s-251", 0, 0, R, 5.5) + shade(0, 4.7, R, .81, "linear-gradient(transparent,#15181d)") + when(e, .6, cls="w") + qr(e, 7.03)
    a += box(.6, 5.65, 3.9, curly(e["title"]), "h md w") + box(.6, 7.1, 3.8, curly(e["teaser"]), "s w") + box(.6, 9.55, 3.8, cap(s, "sts135-s-251"), "c w")
    a += pic(s, "sts135-flag", 4.85, 5.75, 2.8, 2.1, .45, .4, cls="k") + box(4.85, 7.95, 2.8, cap(s, "wanted:sts135-flag"), "c w") + box(4.85, 8.65, 2.8, curly(e["moments"][0]), "s w", SMALL)
    # Out of the Sun's bubble
    a += pic(v, "nasa-pia17462", R, 0, R, 5.4, .7, .5) + shade(R, 0, R, 5.4, "linear-gradient(90deg,#000b 25%,transparent 60%)") + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += box(R + .6, 1.4, 3.7, curly(f["title"]), "h sm w") + box(R + .6, 2.85, 3.4, curly(f["teaser"]), "s w", SMALL) + quote(f["quotes"][0], R + .6, 4.35, 3.6, "sm w") + box(R + 4.75, 4.95, 2.9, cap(v, "PIA17462"), "c w")
    a += pic(c, "nasa-iss034e009801", R + 4.35, 5.4, 3.9, 5.6, .45, .4) + when(h, R + .6, 5.78) + qr(h, R + 3.4, 5.76) + box(R + .6, 6.65, 3.4, curly(h["title"]), "h sm")
    a += box(R + .6, 7.85, 3.4, curly(h["teaser"]), "s", SMALL) + box(R + .6, 9.85, 3.3, cap(c, "iss034e009801"), "c")
    return a + folio(110, 111, "w", "w")


def p112():
    s = "2013-07-19-day-the-earth-smiled"
    e = E[s]
    # Saturn sits on the right-hand page, clear of the fold
    a = pic(s, "nasa-pia17172", 4.1, 2.6, 16.5, 6.41) + shade(4.0, 2.4, 2.6, 6.8, "linear-gradient(90deg,#000,transparent)") + shade(4, 2.55, 12.5, .8, "linear-gradient(#000,transparent)") + shade(4, 8.25, 12.5, .8, "linear-gradient(transparent,#000)") + when(e, .6, cls="w") + qr(e, 15.32)
    a += box(.6, 1.4, 6.3, curly(e["title"]), "h w") + box(.6, 2.95, 4.3, curly(e["teaser"]), "t w") + box(.6, 5.25, 3.4, curly(e["moments"][0]), "s w")
    a += pic(s, "nasa-pia17171", .6, 6.6, 3.1, 3.54) + box(3.95, 9.1, 2.8, cap(s, "PIA17171"), "c w") + box(R + .6, 9.75, 4.6, cap(s, "PIA17172"), "c w")
    return a + folio(112, 113, "w", "w")


SPREADS = [(88, "", p088), (90, "", p090), (92, "background:#000", p092), (94, "", p094), (96, "", p096), (98, f"background:{QUIET}", p098),
           (100, "", p100), (102, "", p102), (104, "", p104), (106, "", p106), (108, "", p108), (110, "", p110), (112, "background:#000", p112)]
