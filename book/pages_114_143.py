"""Pages 114 to 143: Mangalyaan to the Milky Way. Positions are inches on a 16.5 x 11 in spread."""
from build import E, box, cap, curly, cutout, disc, fill, folio, pic, qr, quote, sents, shade, when
from PIL import Image, ImageDraw, ImageFilter

R = 8.25             # where the right-hand page starts
SMALL = "font-size:10.5pt;line-height:1.45"
CORNER = "radial-gradient(ellipse at 0 0,#000c 30%,transparent 72%)"
GLOW = "text-shadow:0 0 .08in #000,0 0 .08in #000"


def someday(e, x, y=.52, cls=""):
    """The date line of an event that hasn't happened, in the site's words."""
    f = e["future"]
    big, small = ("The far future", f["when"]) if f["kind"] == "far" else ("Someday", f"An idea since {f['since']}" if f.get("since") else "")
    return box(x, y, 4.5, f"<b>{big}</b>" + (f"<span>{small}</span>" if small else ""), "when " + cls)


def p114():
    m, p, f = "2014-09-24-mangalyaan", "2014-11-12-philae-comet-landing", "2015-12-21-falcon-9-lands"
    e, g, h = E[m], E[p], E[f]
    cake = [(118, 128), (145, 108), (300, 106), (380, 115), (500, 117), (700, 125), (748, 133), (770, 200), (780, 270), (800, 340), (815, 420), (835, 480),
            (840, 545), (830, 570), (830, 600), (700, 615), (500, 635), (350, 655), (200, 672), (100, 680), (92, 660), (103, 500), (108, 300), (112, 180)]
    a = fill(0, 0, R, 5.5, "#c4562a") + when(e, .6, cls="w") + qr(e, 7.03) + box(.6, 1.4, 5.6, curly(e["title"]), "h sm w")
    a += box(.6, 2.35, 2.95, curly(e["teaser"]), "s w", SMALL) + box(.6, 4.45, 2.95, curly(e["moments"][1]), "s w", SMALL)
    a += cutout(m, "successful", 4.0, 2.1, 3.65, cake, 960, "filter:drop-shadow(0 .06in .1in #0006)") + box(4.05, 5.0, 3.6, cap(m, "koorachundu"), "c w")
    # The comet, and the lander on its way down to it
    a += fill(0, 5.5, R, 5.5, "#000") + pic(p, "nasa-pia21068", 3.65, 6.4, 4.6, 4.6, crop=(0, .02, .98, 1)) + when(g, .6, 5.88, "w") + qr(g, 7.03, 5.86)
    a += box(.6, 6.75, 3.3, curly(g["title"]), "h sm w") + box(.6, 7.85, 3.0, curly(g["teaser"]), "s w", SMALL)
    a += box(.6, 9.75, 3.0, cap(p, "PIA21068"), "c w")
    # Back from space, at sunrise
    a += pic(f, "falcon-9-first-stage", R, 0, R, 11, .47, .5) + shade(R, 0, R, 8, "radial-gradient(ellipse 6.2in 7.4in at 0 0,#1a1238e0 40%,transparent)") + when(h, R + .6, cls="w") + qr(h, 15.32)
    a += box(R + .6, 1.4, 4.3, curly(h["title"]), "h md w") + box(R + .6, 3.0, 3.9, curly(h["teaser"]), "s w")
    a += pic(f, "orbcomm-2-first-stage-landing-23604", R + .6, 5.55, 3.45, 2.3, cls="k") + box(R + .6, 7.95, 3.4, cap(f, "23604164970"), "c", "font-weight:500;opacity:1")
    a += box(R + 3.6, 10.12, 3.6, cap(f, "23827554109"), "c w", GLOW)
    return a + folio(114, 115, "w", "w")


def p116():
    s = "2015-07-14-new-horizons-pluto"
    e = E[s]
    # Pluto leans over the fold; its heart is whole on the right-hand page
    a = pic(s, "nasa-pia19952", 5.35, -.35, 11.7, 11.7) + shade(5.3, 0, .8, 11, "linear-gradient(90deg,#000,transparent)") + when(e, .6, cls="w") + qr(e, 15.32)
    a += box(.6, 1.4, 5.6, curly(e["title"]), "h big w") + box(.6, 3.2, 4.6, curly(e["teaser"]), "t w")
    a += pic(s, "nh-phone-home", 0, 6.35, 5.2, 2.77) + box(.6, 9.22, 4.4, cap(s, "wanted:nh-phone-home"), "c w") + box(.6, 9.68, 4.5, curly(e["moments"][0]), "s w", SMALL)
    a += box(14.0, 9.95, 1.9, cap(s, "PIA19952", True), "c w", "text-align:right")
    return a + folio(116, 117, "w", "w")


def p118():
    s = "2017-09-15-cassini-grand-finale"
    e = E[s]
    a = fill(0, 0, R, 11, "#000") + when(e, .6, cls="w") + box(.6, 1.4, 6.6, curly(e["title"]), "h w") + box(.6, 2.75, 5.0, curly(e["teaser"]), "t w")
    # Its goodbye to Saturn, then the last picture it ever took
    a += pic(s, "nasa-pia17218", 0, 4.95, R, 3.44) + box(.6, 8.2, 3.6, cap(s, "PIA17218"), "c w") + pic(s, "nasa-pia21895", 5.5, 8.05, 2.15, 2.15, cls="k")
    a += box(.6, 9.6, 4.6, cap(s, "PIA21895"), "c w", "text-align:right")
    # The people it left behind
    a += fill(R, 0, R, 11, "#cfc3a3") + pic(s, "nasa-pia21439", R, 0, R, 3.48) + qr(e, 15.32, 3.72) + box(R + .6, 3.6, 5.6, cap(s, "PIA21439"), "c")
    said = curly(e["moments"][0])
    a += box(R + .6, 4.35, 6.3, f"<p>{said}</p>", "q", "font-style:normal;font-size:20pt;line-height:1.28")
    a += box(R + .6, 5.75, 3.4, curly(e["moments"][1]), "s", SMALL) + box(R + 4.35, 5.75, 3.3, curly(e["moments"][2]), "s", SMALL)
    a += pic(s, "nasa-nhq201709150014", R, 7.1, R, 3.9, .5, 1) + box(R + .6, 6.69, 7.0, cap(s, "NHQ201709150014"), "c")
    return a + folio(118, 119, "w", "w")


def p120():
    s = "2018-02-06-falcon-heavy"
    e = E[s]
    a = pic(s, "nasa-ksc-20180206-ph-kls02-0253", 0, 0, R, 11, .5, .36) + when(e, .6, cls="w") + box(.6, 1.4, 6.4, curly(e["title"]), "h w")
    a += box(.6, 6.95, 4.5, curly(e["teaser"]), "s w") + box(.6, 9.1, 3.6, curly(e["moments"][1]), "s w", SMALL) + box(5.35, 9.1, 2.3, cap(s, "KLS02_0253"), "c w")
    # Starman, straight ahead
    a += pic(s, "starman", R, 0, R, 11, .545, .5) + shade(R, 7, R, 4, "linear-gradient(transparent,#000c 60%)") + qr(e, 15.32)
    a += box(R + .55, 1.55, 7.2, "Don’t<br>Panic", "shout", "font-size:92pt;line-height:.92;color:#fff")
    a += box(R + .6, 8.85, 4.3, curly(e["moments"][0]), "s w") + box(R + 5.3, 8.9, 2.35, cap(s, "wanted:starman"), "c w")
    return a + folio(120, 121, "w", "w")


def p122():
    p, c, d = "2018-08-12-parker-solar-probe", "2019-01-03-change-4-far-side", "2020-05-30-crew-dragon-demo-2"
    e, f, g = E[p], E[c], E[d]
    a = fill(0, 0, R, 5.0, "#0d0301") + pic(p, "nasa-nhq201808120009", 3.6, 0, 4.65, 5.0, .5, .55) + shade(3.55, 0, .8, 5.0, "linear-gradient(90deg,#0d0301,transparent)")
    a += when(e, .6, cls="w") + qr(e, 7.03) + box(.6, 1.4, 3.6, curly(e["title"]), "h sm w") + box(.6, 2.6, 3.3, curly(e["teaser"]), "s w", SMALL)
    a += box(.6, 3.75, 3.3, curly(e["moments"][0]), "s w", SMALL) + box(.6, 4.6, 3.5, cap(p, "NHQ201808120009"), "c w")
    # The far side, and the first plant on the Moon
    a += fill(0, 5.0, R, 6.0, "#55565a") + pic(c, "starter", 3.75, 5.0, 4.5, 6.0, .53, .5) + when(f, .6, 5.38, "w") + qr(f, 7.03, 5.36)
    a += box(.6, 6.25, 3.0, curly(f["title"]), "h sm w") + box(.6, 7.35, 2.9, curly(f["teaser"]), "s w", SMALL) + box(.6, 9.15, 2.9, curly(sents(f["moments"][0])[1]), "s w", SMALL)
    a += box(.6, 10.05, 2.9, cap(c, "wanted:starter"), "c w")
    # Home from the station, scorched
    a += pic(d, "nasa-nhq202008020036", R + 3.4, 0, 4.85, 6.25, .7, .5) + when(g, R + .6) + box(R + .6, 1.4, 2.6, curly(g["title"]), "h sm") + box(R + .6, 2.95, 2.5, curly(g["teaser"]), "s", SMALL)
    a += pic(d, "behnken-hurley", R, 6.5, 5.1, 3.42, .5, .5) + box(R + .6, 10.02, 4.4, cap(d, "wanted:behnken-hurley"), "c") + box(R + 5.4, 6.33, 2.3, cap(d, "NHQ202008020036"), "c")
    a += box(R + 5.4, 6.95, 2.25, curly(g["moments"][3]), "s", SMALL) + qr(g, 15.32)
    return a + folio(122, 123, "w", "")


def p124():
    i, t, z = "2021-04-19-ingenuity-first-flight", "2021-04-29-tiangong-tianhe", "2021-05-14-zhurong-mars"
    e, f, g = E[i], E[t], E[z]
    a = fill(0, 0, R, 11, "#3b2616") + pic(i, "nasa-pia24542", 0, 0, R, 5.75, .5, .3) + when(e, .6) + qr(e, 7.03)
    a += box(.6, 5.3, 4, cap(i, "PIA24542"), "c w", GLOW) + box(.6, 6.1, 4.0, curly(e["title"]), "h md w") + box(.6, 7.6, 3.75, curly(e["teaser"]), "s w") + box(.6, 9.45, 3.75, curly(sents(e["moments"][1])[0]), "s w", SMALL)
    a += disc(i, "nasa-pia24584", 5.0, 5.45, 2.5, .487, .344, .325) + box(5.0, 8.03, 2.65, cap(i, "PIA24584"), "c w")
    a += pic(i, "nasa-pia24499", 4.75, 8.6, 2.9, 1.5, .5, .45, cls="k") + box(4.75, 10.18, 2.4, cap(i, "PIA24499"), "c w")
    # Two crews aboard Tiangong
    a += fill(R, 0, R, 5.5, "#a01c1f") + when(f, R + .6, cls="w") + qr(f, 15.32) + box(R + .6, 1.4, 2.85, curly(f["title"]), "h sm w")
    a += box(R + .6, 2.6, 2.85, curly(f["teaser"]), "s w", SMALL) + pic(t, "first-gathering", R + 3.75, 1.4, 4.5, 3.42, .5, .5)
    a += box(R + 3.75, 4.9, 3.7, cap(t, "First gathering"), "c w") + box(R + .6, 4.4, 2.85, curly(f["moments"][0]), "s w", SMALL)
    # Zhurong's family photo
    a += fill(R, 5.5, R, 5.5, "#dba678") + pic(z, "zhurong-selfie", R, 6.43, R, 4.57) + shade(R, 6.42, R, .9, "linear-gradient(#dba678,transparent)") + when(g, R + .6, 5.88) + qr(g, 15.32, 5.86)
    a += box(R + .6, 6.75, 2.6, curly(g["title"]), "h sm") + box(R + 4.35, 6.75, 3.3, curly(g["teaser"]), "s", SMALL) + shade(R, 9.3, R, 1.7, "linear-gradient(transparent,#2a0f05c0 45%)")
    a += box(R + .6, 9.75, 4.2, curly(g["moments"][0]), "s w", SMALL) + box(R + 5.1, 9.77, 2.55, cap(z, "wanted:zhurong-selfie"), "c w")
    return a + folio(124, 125, "w", "w")


def p126():
    w, i, k = "2021-07-20-wally-funk", "2021-09-15-inspiration4", "2021-10-13-shatner"
    e, f, g = E[w], E[i], E[k]
    a = fill(0, 0, R, 11, "#c4202e") + pic(w, "nasa-grc-2019-c-00756", 0, 0, R, 6.0, .5, 0) + shade(0, 0, 3, 2, "radial-gradient(ellipse 2.9in 1.8in at 0 0,#1a100cd8 45%,transparent)") + when(e, .6, cls="w") + qr(e, 7.03)
    a += box(.6, 6.25, 7.2, f'<p>“{curly(e["quotes"][0]["text"])}”</p><span>{curly(e["quotes"][0]["speaker"])}</span>', "q w", "font-size:39pt;line-height:1.1;font-weight:450")
    a += box(.6, 7.5, 4.6, curly(e["title"]), "h sm w") + box(.6, 8.55, 4.7, curly(e["teaser"]), "s w", SMALL) + box(.6, 9.95, 4.0, cap(w, "GRC-2019"), "c w")
    a += pic(w, "seven-members", 5.7, 7.35, 1.95, 2.7, .5, .3, cls="k") + box(5.7, 10.12, 1.95, cap(w, "Seven Members", True), "c w")
    # Looking out
    a += pic(i, "inspiration4-crew-visits", R, 0, R, 5.5) + shade(R, 0, 3.6, 2.2, CORNER) + shade(R, 2.6, R, 2.9, "linear-gradient(transparent,#0b0c0ff2 30%,#0b0c0f 65%)") + when(f, R + .6, cls="w") + qr(f, 15.32)
    a += box(R + .6, 3.4, 3.5, curly(f["title"]), "h sm w") + box(R + .6, 4.85, 3.4, cap(i, "51988517689"), "c w") + box(R + 4.4, 3.42, 3.25, curly(f["teaser"]), "s w", SMALL)
    # From the blue into the black
    a += shade(R, 5.5, R, 5.5, "linear-gradient(#05070f,#123a7c 55%,#2f74bd)") + pic(k, "shatner", R + 4.55, 5.5, 3.7, 5.5, .36, .5) + shade(R + 4.55, 9.6, 3.7, 1.4, "linear-gradient(transparent,#000b)")
    a += when(g, R + .6, 5.88, "w") + qr(g, R + 3.6, 5.86) + box(R + .6, 6.7, 3.6, curly(g["title"]), "h sm w") + quote(g["quotes"][0], R + .6, 7.95, 3.7, "sm w")
    a += box(R + .6, 9.35, 3.65, curly(g["teaser"]), "s w", SMALL) + box(R + 4.75, 10.15, 2.4, cap(k, "wanted:shatner"), "c w")
    return a + folio(126, 127, "w", "w")


def p128():
    s = "2022-07-12-jwst-first-images"
    e = E[s]
    t = sents(e["teaser"])
    a = pic(s, "nasa-webb-first-deep-field", 0, 0, R, 11, .5, .5) + shade(0, 0, 4, 2.4, CORNER) + when(e, .6, cls="w") + shade(0, 7.6, R, 3.4, "linear-gradient(transparent,#000e 55%)")
    a += box(.6, 9.0, 6.6, f"<p>{curly(t[1])}</p>", "q w", "font-style:normal;font-size:20pt;line-height:1.28") + box(.6, 9.95, 5.4, cap(s, "webb_first_deep_field"), "c w")
    a += fill(R, 0, R, 11, "#4a1d14") + pic(s, "nasa-carina-nebula", R, 0, R, 4.78) + shade(R, 4.0, R, .79, "linear-gradient(transparent,#4a1d14)") + qr(e, 15.32)
    a += box(R + .6, 4.95, 5.2, curly(e["title"]), "h w") + box(R + .6, 6.35, 4.0, curly(t[0]), "s w") + box(R + 5.0, 6.38, 2.65, cap(s, "carina_nebula"), "c w")
    a += quote(e["quotes"][0], R + .6, 8.0, 3.9, "w") + pic(s, "nasa-nhq202207120010", R + 4.75, 7.7, 3.5, 2.33) + box(R + 4.75, 10.12, 2.5, cap(s, "NHQ202207120010"), "c w")
    a += box(R + .6, 9.85, 3.9, curly(e["moments"][0]), "s w", SMALL)
    return a + folio(128, 129, "w", "w")


def no_logo(im):
    """Take the agency's logo off the sky: India's open license covers the photo, not logos."""
    w, h = im.size
    where = tuple(round(v) for v in (.76 * w, 0, w, .23 * h))
    sky = im.crop((round(.45 * w), 0, round(.69 * w), round(.23 * h))).resize((where[2] - where[0], where[3]))
    mask = Image.new("L", sky.size, 0)
    ImageDraw.Draw(mask).rectangle((14, 0, sky.width, sky.height - 14), fill=255)
    im.paste(sky, where[:2], mask.filter(ImageFilter.GaussianBlur(6)))
    return im


def p130():
    d, c = "2022-09-26-dart", "2023-08-23-chandrayaan-3"
    e, f = E[d], E[c]
    a = pic(d, "nasa-pia25329", 0, 0, R, 4.75) + shade(0, 0, 3.4, 2.0, CORNER) + when(e, .6, cls="w") + qr(e, 7.03) + box(.6, 4.85, 5, cap(d, "PIA25329"), "c")
    a += box(.5, 5.3, 7.4, "“We have impact!”", "shout", "font-size:61pt;letter-spacing:-.04em") + box(.6, 6.55, 3.6, curly(e["title"]), "h md") + box(.6, 8.45, 3.55, curly(e["teaser"]), "s", SMALL)
    a += pic(d, "nasa-lrc-2022-0926-h1-p-dart-000401", 4.55, 6.5, 3.7, 2.1) + box(4.55, 8.68, 3.1, cap(d, "000401"), "c") + box(4.55, 9.1, 3.15, curly(sents(e["moments"][1])[-1]), "s", SMALL)
    # Vikram on the Moon
    a += fill(R, 0, R, 11, "#1c1c1c") + pic(c, "chandrayaan3-surface", R, 2.75, R, 8.25, edit=no_logo) + shade(R, 2.74, R, .7, "linear-gradient(#1c1c1c,transparent)")
    a += when(f, R + .6, cls="w") + qr(f, 15.32) + box(R + .6, 1.4, 6.0, curly(f["title"]), "h w") + box(R + 4.6, 2.9, 3.05, curly(f["teaser"]), "s w")
    a += shade(R, 6.2, R, 4.8, "linear-gradient(transparent,#000d 40%)") + box(R + .55, 6.75, 7.4, "“India is on the Moon.”", "shout", "font-size:45pt;color:#fff;letter-spacing:-.03em")
    a += box(R + .6, 7.75, 3.6, curly(f["moments"][0]), "s w", SMALL) + pic(c, "people-observing", R + 4.6, 7.8, 3.05, 2.0, .5, .75, cls="k") + box(R + 4.6, 9.88, 3.05, cap(c, "People Observing"), "c w")
    a += box(R + .6, 9.88, 3.4, cap(c, "wanted:chandrayaan3-surface"), "c w")
    return a + folio(130, 131, "", "w")


def p132():
    d, p, s = "2024-05-19-ed-dwight", "2024-09-12-polaris-dawn", "2024-10-13-starship-booster-catch"
    e, f, g = E[d], E[p], E[s]
    a = fill(0, 0, R, 5.5, "#e3a72f") + pic(d, "ed-dwight", 4.58, 0, 3.67, 5.5) + when(e, .6) + qr(e, 3.7) + box(.6, 1.35, 3.7, curly(e["title"]), "h sm")
    a += box(.6, 2.4, 3.65, curly(e["teaser"]), "s", SMALL) + quote(e["quotes"][0], .6, 3.95, 3.7, "sm") + box(.6, 4.98, 3.6, cap(d, "wanted:ed-dwight"), "c")
    # Polaris Dawn lights up the swamp
    a += pic(p, "falcon-9-polaris-dawn-launch-8634899", 0, 5.5, R, 5.5) + when(f, .6, 5.88, "w") + qr(f, 7.03, 5.86) + box(.6, 6.7, 3.1, curly(f["title"]), "h sm w")
    a += box(.6, 8.15, 2.9, curly(sents(f["teaser"])[0]), "s w", SMALL + ";" + GLOW) + pic(p, "polaris-eva", 4.85, 6.75, 2.8, 1.87, cls="k") + box(4.85, 8.7, 2.8, cap(p, "wanted:polaris-eva"), "c w", GLOW)
    a += quote(f["quotes"][0], 4.85, 9.4, 3.1, "sm w") + box(.6, 10.15, 3.0, cap(p, "8634899"), "c w")
    # Caught
    a += pic(s, "starship-booster-landing", R, 0, R, 11, 0, .5) + when(g, R + .6, cls="w") + qr(g, 15.32) + box(R + 4.35, 1.4, 3.3, curly(g["title"]), "h md w", "text-shadow:0 0 .15in #6b3a3a") + shade(R, 7.3, R, 3.7, "linear-gradient(transparent,#1a0d0ecc 45%)")
    a += box(R + .6, 7.75, 7.0, f'<p>{curly(g["moments"][0])}</p>', "q w", "font-style:normal;font-size:21pt;line-height:1.25") + box(R + .6, 9.15, 4.3, curly(g["teaser"]), "s w", SMALL) + box(R + 5.2, 9.17, 2.45, cap(s, "54064036815"), "c w")
    return a + folio(132, 133, "w", "w")


def p134():
    s = "2026-04-01-artemis-ii"
    e = E[s]
    # Earth sets on the left-hand page, clear of the fold
    a = pic(s, "nasa-art002e021278", 0, 0, 16.5, 11, crop=(.22, .15, 1, .93)) + when(e, .6, cls="w") + qr(e, 15.32) + box(.6, 1.4, 6.3, curly(e["title"]), "h w")
    a += box(.6, 2.75, 5.0, curly(e["teaser"]), "s w") + box(R + .6, 1.4, 5.6, f'<p>“{curly(e["quotes"][0]["text"])}”</p><span>{curly(e["quotes"][0]["speaker"])}</span>', "q w", "font-size:30pt;line-height:1.2")
    a += box(R + .6, 3.35, 5.1, curly(e["moments"][0]), "s w") + shade(0, 7.2, 16.5, 3.8, "linear-gradient(transparent,#0009 50%)")
    a += box(.6, 9.0, 3.6, curly(e["moments"][2]), "s w") + box(4.7, 9.05, 2.9, cap(s, "art002e021278"), "c w")
    a += pic(s, "artemis2-crew", R + 2.55, 6.6, 5.1, 3.4, cls="k") + box(R + .6, 6.62, 1.75, curly(e["moments"][1]), "s w", SMALL) + box(R + 2.55, 10.1, 4.3, cap(s, "wanted:artemis2-crew"), "c w")
    return a + folio(134, 135, "w", "w")


def p136():
    i, m, g, c = "future-lunar-ice-fuel", "future-asteroid-mining", "future-spin-gravity", "future-oneill-cylinders"
    e, f, h, k = E[i], E[m], E[g], E[c]
    rock = [(245, 110), (330, 70), (420, 45), (460, 45), (540, 55), (620, 55), (680, 75), (715, 100), (740, 150), (775, 200), (800, 255), (830, 300), (838, 350), (852, 385),
            (850, 420), (835, 450), (815, 500), (780, 550), (740, 600), (680, 650), (620, 675), (560, 695), (500, 705), (460, 700), (400, 675), (340, 640), (290, 600), (235, 550),
            (200, 490), (185, 455), (165, 420), (145, 375), (117, 340), (118, 300), (122, 240), (145, 200), (170, 160), (205, 130)]
    a = fill(0, 0, R, 5.5, "#b9d5e3") + disc(i, "nasa-pia00001", 4.05, 1.3, 4.0, .5, .5, .46) + someday(e, .6) + qr(e, 7.03, .5) + box(.6, 1.4, 3.4, curly(e["title"]), "h md")
    a += box(.6, 2.3, 3.3, curly(e["teaser"]), "s", SMALL) + box(.6, 3.75, 3.3, curly(e["moments"][0]), "s", SMALL) + box(.6, 4.95, 3.5, cap(i, "PIA00001"), "c")
    # A world of metal on a gold page
    a += fill(0, 5.5, R, 5.5, "#d9992b") + cutout(m, "nasa-pia23876", 3.85, 6.55, 4.25, rock, 960) + someday(f, .6, 5.88) + qr(f, 7.03, 5.86) + box(.6, 6.75, 3.3, curly(f["title"]), "h md")
    a += box(.6, 7.95, 3.05, curly(f["teaser"]), "s", SMALL) + box(.6, 9.35, 3.0, curly(f["moments"][0]), "s", SMALL) + box(.6, 10.2, 3.1, cap(m, "PIA23876"), "c")
    # Two ways to make gravity
    a += pic(g, "nasa-s66-54571", R + 4.2, 0, 4.05, 5.0, .45, .5) + someday(h, R + .6) + qr(h, 15.32) + box(R + .6, 1.4, 3.4, curly(h["title"]), "h sm")
    a += box(R + .6, 2.35, 3.35, curly(h["moments"][0]), "s", SMALL) + box(R + .6, 4.3, 3.35, cap(g, "s66-54571"), "c")
    a += pic(c, "nasa-ac76-0628", R, 5.0, R, 6.0) + shade(R, 5.0, 6.2, 6.0, "linear-gradient(90deg,#0a1206e8 45%,transparent)") + someday(k, R + .6, 5.38, "w") + qr(k, 15.32, 5.36)
    a += shade(R + 5, 10.3, 3.25, .7, "linear-gradient(transparent,#000c)")
    a += box(R + .6, 6.3, 3.0, curly(k["title"]), "h md w") + box(R + .6, 7.6, 3.0, curly(k["teaser"]), "s w", SMALL) + box(R + .6, 9.75, 3.0, cap(c, "AC76-0628"), "c w")
    return a + folio(136, 137, "", "w")


def p138():
    b, m, v = "future-first-child-born-off-earth", "future-mars-city", "future-space-elevator"
    e, f, g = E[b], E[m], E[v]
    a = someday(e, .6) + qr(e, 7.03) + box(.6, 1.4, 3.2, curly(e["title"]), "h md") + box(.6, 2.3, 3.3, cap(b, "Stanford Torus"), "c")
    a += box(4.35, 1.4, 3.3, curly(e["teaser"]), "s", SMALL) + pic(b, "stanford-torus", 0, 2.95, R, 2.55, .5, .62)
    # Von Braun's Mars
    a += fill(0, 5.5, R, 5.5, "#6e2c14") + pic(m, "nasa-9249472", 4.15, 5.5, 4.1, 5.5, .5, .5) + someday(f, .6, 5.88, "w") + qr(f, 7.03, 5.86) + box(.6, 6.75, 3.3, curly(f["title"]), "h md w")
    a += box(.6, 7.25, 3.2, curly(f["teaser"]), "s w", SMALL) + box(.6, 9.1, 3.2, curly(f["moments"][0]), "s w") + box(.6, 10.3, 3.2, cap(m, "9249472"), "c w")
    # Straight up
    a += fill(R, 0, R, 11, "#f0cf4a") + pic(v, "nasa-0302060", R + 3.9, 0, 4.35, 11, .6, .5) + someday(g, R + .6) + qr(g, 15.32) + box(R + .6, 1.4, 3.0, curly(g["title"]), "h md")
    a += box(R + .55, 3.45, 3.3, "To the<br>Cosmos<br>by<br>Electric<br>Train", "shout", "font-size:50pt;line-height:.94;color:#141821")
    a += box(R + .6, 7.2, 2.95, curly(g["moments"][0]), "s", SMALL) + box(R + .6, 8.55, 2.95, curly(g["teaser"]), "s", SMALL) + box(R + .6, 10.45, 2.9, cap(v, "0302060"), "c")
    return a + folio(138, 139, "w", "w")


def p140():
    p, s, u = "future-interstellar-probe", "future-generation-ship", "future-life-outlives-the-sun"
    e, f, g = E[p], E[s], E[u]
    a = fill(0, 0, R, 5.5, "#050507") + pic(p, "nasa-9906265", 1.38, 0, 6.87, 5.5) + shade(1.3, 0, 2.2, 5.5, "linear-gradient(90deg,#050507 20%,transparent)") + someday(e, .6, cls="w") + qr(e, 7.03, 4.45)
    a += box(.6, 1.6, 3.6, curly(e["title"]), "h md w") + box(.6, 2.3, 3.45, curly(e["teaser"]), "s w", SMALL) + box(.6, 4.6, 3.4, cap(p, "9906265"), "c w")
    # The nearest star, which a crew would never live to see
    a += pic(s, "the-sky-around", 0, 5.5, R, 5.5, .5, 0) + shade(0, 5.5, R, 5.5, "linear-gradient(90deg,transparent 45%,#000b 62%),linear-gradient(transparent 60%,#000a 75%)") + someday(f, .6, 5.88, "w") + qr(f, 7.03, 5.86) + box(4.35, 6.75, 3.3, curly(f["title"]), "h md w")
    a += box(4.35, 7.8, 3.3, curly(f["teaser"]), "s w") + box(.6, 9.35, 3.3, curly(f["moments"][0]), "s w", SMALL) + box(4.35, 10.0, 3.0, cap(s, "sky around"), "c w")
    # A brightening Sun, and Earth in front of it
    a += shade(R, 0, R, 11, "radial-gradient(circle 9.5in at 62% 34%,#fffbe6,#ffe27a 38%,#f8a93a 72%,#e8772a)") + disc(u, "nasa-gsfc-20171208-archive-e000678", R + 3.35, 1.65, 4.3, .5, .5, .391)
    a += someday(g, R + .6) + qr(g, 15.32) + box(R + .6, 1.6, 2.7, curly(g["title"]), "h md") + box(R + 3.6, 6.05, 3.9, cap(u, "e000678"), "c")
    a += quote(g["quotes"][0], R + .6, 6.75, 6.6, "", "full") + box(R + .6, 8.75, 3.7, curly(g["teaser"]), "s", SMALL) + box(R + 4.65, 8.75, 3.0, curly(g["moments"][0]), "s", SMALL)
    return a + folio(140, 141, "w", "")


def p142():
    s = "future-settling-the-galaxy"
    e = E[s]
    # The middle of the galaxy sits on the right-hand page
    a = pic(s, "nasa-pia10748", 4.6, -1.6, 14.2, 14.2) + shade(4.5, 0, 1.6, 11, "linear-gradient(90deg,#000,transparent)") + someday(e, .6, cls="w") + qr(e, 15.32)
    a += box(.6, 1.4, 5.6, curly(e["title"]), "h big w") + box(.6, 2.95, 4.5, curly(e["teaser"]), "t w")
    a += box(.55, 6.35, 5.6, "“Where is<br>everybody?”", "shout", "font-size:56pt;line-height:1;color:#fff") + box(.6, 8.35, 4.3, curly(e["moments"][0]), "s w") + box(.6, 10.05, 4.3, cap(s, "PIA10748"), "c w")
    return a + folio(142, 143, "w", "w")


SPREADS = [(114, "", p114), (116, "background:#000", p116), (118, "", p118), (120, "", p120), (122, "", p122), (124, "", p124), (126, "", p126), (128, "", p128),
           (130, "", p130), (132, "", p132), (134, "background:#000", p134), (136, "", p136), (138, "", p138), (140, "", p140), (142, "background:#000", p142)]
