// History of Spaceflight: small progressive enhancements. Every page works without this.
{
  // 1. Timeline: underline the decade you're reading in the sticky chart of decades.
  const links = new Map(
    [...document.querySelectorAll(".decades a[data-decade]")].map(a => [a.dataset.decade, a]));
  const sections = document.querySelectorAll(".timeline .decade");
  if (links.size && sections.length && "IntersectionObserver" in window) {
    const visible = new Set();
    let shown = null;
    const mark = () => {
      // the first decade (in page order) that has any part in the reading band
      const current = [...sections].find(s => visible.has(s));
      // Future sections (Coming up, Could happen, Someday, the far future) share one link.
      const a = current && links.get(current.dataset.nav || current.id.slice(1));
      if (!a || a === shown) return;          // only when the decade changes
      if (shown) shown.removeAttribute("aria-current");
      a.setAttribute("aria-current", "true");
      shown = a;
    };
    const watcher = new IntersectionObserver(entries => {
      for (const e of entries) (e.isIntersecting ? visible.add(e.target) : visible.delete(e.target));
      mark();
    }, { rootMargin: "-80px 0px -55% 0px" });
    sections.forEach(s => watcher.observe(s));
  }

  // 2. Opened straight from disk (file://), a link to a folder shows the folder listing
  //    instead of its index.html, because there's no web server to pick the index page.
  //    Point folder links at index.html explicitly, so a downloaded copy browses like
  //    the real site. On the web nothing changes, and URLs stay clean (/spaceflight/<id>/).
  if (location.protocol === "file:") {
    for (const a of document.querySelectorAll("a[href]")) {
      const href = a.getAttribute("href");
      if (/^[a-z][a-z0-9+.-]*:/i.test(href) || href.startsWith("#")) continue;
      const [, path, rest] = /^([^?#]*)(.*)$/.exec(href);      // rest: a search (?q=), a thread (?thread=), a place on the page (#)
      if (path.endsWith("/")) a.setAttribute("href", path + "index.html" + rest);
    }
  }

  // 3. Pictures that can't load here (an original host that blocks this page, or a
  //    private preview that can't reach other sites) get a plain note and a link.
  const missing = img => {
    const fig = img.closest(".pic");
    if (!fig || fig.classList.contains("missing")) return;
    fig.classList.add("missing");
    const frame = fig.querySelector(".frame");
    if (frame) frame.append("This picture can’t be shown here. Open the original.");
  };
  for (const img of document.querySelectorAll(".pic img")) {
    if (img.complete && img.naturalWidth === 0 && img.getAttribute("src")) missing(img);
    else img.addEventListener("error", () => missing(img), { once: true });
  }
}

{
  // 4. Videos: YouTube's and our own films (newsreels, NASA's and Commons' films), one row of
  //    the same cards (scripts/videos.py). Every card is a plain link to the video's own site,
  //    so the row works with no script, and nothing but the thumbnails loads until a reader
  //    clicks. With the script, a click plays the video on the page, starting (and stopping) at
  //    the moment picked for the event: YouTube's in its no-cookie player (data-yt), a film
  //    from its own files (data-files) or, failing that, in its host's player (data-embed). Two
  //    ways to show it: "popout", a player over the page, or "inline", a player that opens
  //    above the row. web/site.yaml (video_player) picks one; ?player=inline or ?player=popout
  //    tries the other. Opened straight from disk (file://), YouTube's player refuses to play
  //    (it wants to know which site it's on), so there the cards stay plain links. Ctrl/Cmd-click
  //    and middle-click also keep their usual meaning: open the video's site in a new tab.
  const band = document.querySelector(".watch-band");
  const cards = band ? [...band.querySelectorAll(".watch-card[data-play]")] : [];
  // A thumbnail that can't load (its site blocked here, say) leaves a plain tile with the
  // play button instead of a broken-image icon.
  for (const img of document.querySelectorAll(".watch-thumb img")) {
    const hide = () => img.parentElement.classList.add("no-thumb");
    if (img.complete && img.naturalWidth === 0 && img.getAttribute("src")) hide();
    else img.addEventListener("error", hide, { once: true });
  }
  if (cards.length && location.protocol !== "file:") {
    const asked = new URLSearchParams(location.search).get("player");
    const mode = asked === "inline" || asked === "popout" ? asked : (band.dataset.player || "popout");

    const el = (tag, cls, text) => {
      const e = document.createElement(tag);
      if (cls) e.className = cls;
      if (text) e.textContent = text;
      return e;
    };

    // One player, built once: the screen, then a bar with what's playing, the
    // previous/next buttons, a link out to the video's site and Close.
    const player = el("div", "watch-player");
    const screen = el("div", "watch-screen");
    const bar = el("div", "watch-bar");
    const now = el("p", "watch-now");
    const nowCaption = el("span", "c"), nowMeta = el("span", "m");
    now.append(nowCaption, nowMeta);
    const nav = el("div", "watch-nav");
    const prev = el("button", "", "\u2039"), next = el("button", "", "\u203a"), count = el("span");
    prev.type = next.type = "button";
    prev.setAttribute("aria-label", "Previous video");
    next.setAttribute("aria-label", "Next video");
    nav.append(prev, count, next);
    nav.hidden = cards.length < 2;
    const out = el("a");
    out.target = "_blank";
    out.rel = "noopener";
    const close = el("button", "", "Close");
    close.type = "button";
    bar.append(now, nav, out, close);
    // A big X in the player's top right corner, above the video (not over it, where
    // YouTube's own buttons are). It does the same as Close.
    const x = el("button", "watch-x");
    x.type = "button";
    x.setAttribute("aria-label", "Close video");
    x.innerHTML = '<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>';
    x.addEventListener("click", () => close.click());
    player.append(x, screen, bar);

    let dialog = null;
    if (mode === "popout") {
      dialog = el("dialog", "watch-dialog");
      dialog.setAttribute("aria-label", "Video player");
      dialog.append(player);
      document.body.append(dialog);
    } else {
      player.hidden = true;
      player.setAttribute("aria-label", "Video player");
      player.setAttribute("role", "region");
      band.querySelector(".watch-row").before(player);
    }

    let current = -1;
    const frame = (src, title) => {
      const f = el("iframe");
      f.src = src;
      f.title = title;
      f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      f.allowFullscreen = true;
      f.referrerPolicy = "strict-origin-when-cross-origin";   // YouTube needs to see the site
      return f;
    };
    const embed = card => {
      const { yt, files, embed: host, start, end, site } = card.dataset;
      const title = card.dataset.title || card.querySelector(".watch-caption").textContent;
      if (yt) {
        const q = new URLSearchParams({ autoplay: "1", rel: "0", playsinline: "1" });
        if (start) q.set("start", start);
        if (end) q.set("end", end);
        return frame(`https://www.youtube-nocookie.com/embed/${yt}?${q}`, title);
      }
      const hostFrame = () => {                               // the Internet Archive's player takes these; Commons' ignores them
        const u = new URL(host);
        u.searchParams.set("autoplay", "1");
        if (start) u.searchParams.set("start", start);
        if (end) u.searchParams.set("end", end);
        return frame(u.href, title);
      };
      if (!files) return hostFrame();
      const v = el("video");
      v.controls = v.autoplay = v.playsInline = true;
      v.setAttribute("aria-label", title);
      const part = start || end ? `#t=${start || 0}${end ? "," + end : ""}` : "";
      for (const file of JSON.parse(files)) {
        const s = el("source");
        s.src = file.src + part;
        s.type = file.type;
        if (file.media) s.media = file.media;
        v.append(s);
      }
      // The browser tries each file in turn. When the last one fails too, use the host's player.
      v.lastChild.addEventListener("error", () => {
        if (v.isConnected) v.replaceWith(host ? hostFrame() : el("p", "watch-failed", `This video won\u2019t play here. Play it on ${site} instead.`));
      });
      return v;
    };
    const clear = () => {
      const v = screen.querySelector("video");
      if (v) v.pause();                    // a video taken off the page can go on playing
      screen.replaceChildren();            // removing a frame stops its sound
    };

    const show = i => {
      current = (i + cards.length) % cards.length;
      const card = cards[current];
      clear();
      screen.append(embed(card));
      nowCaption.textContent = card.querySelector(".watch-caption").textContent;
      nowMeta.textContent = [card.dataset.title, card.querySelector(".watch-meta").textContent].filter(Boolean).join(" \u00b7 ");
      count.textContent = `${current + 1} of ${cards.length}`;
      out.href = card.href;
      out.textContent = `Play on ${card.dataset.site}`;
      cards.forEach((c, n) => (n === current ? c.setAttribute("aria-current", "true") : c.removeAttribute("aria-current")));
      if (dialog) {
        if (!dialog.open) dialog.showModal();
        close.focus();
      } else {
        player.hidden = false;
        player.scrollIntoView({ block: "nearest", behavior: "smooth" });
      }
    };

    const stop = () => {
      clear();
      cards.forEach(c => c.removeAttribute("aria-current"));
      const card = cards[current];
      current = -1;
      if (card) card.focus({ preventScroll: true });
    };

    cards.forEach((card, i) => card.addEventListener("click", e => {
      if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      show(i);
    }));
    prev.addEventListener("click", () => show(current - 1));
    next.addEventListener("click", () => show(current + 1));

    if (dialog) {
      close.addEventListener("click", () => dialog.close());
      dialog.addEventListener("close", stop);                 // Close, Esc, or a click outside
      dialog.addEventListener("click", e => { if (e.target === dialog) dialog.close(); });
      dialog.addEventListener("keydown", e => {
        if (e.target.tagName === "VIDEO") return;               // there the arrows skip through the film
        if (cards.length > 1 && (e.key === "ArrowLeft" || e.key === "ArrowRight")) {
          e.preventDefault();
          show(current + (e.key === "ArrowLeft" ? -1 : 1));
        }
      });
    } else {
      close.addEventListener("click", () => { player.hidden = true; stop(); });
    }
  }
}

// Pictures (Kalin, 2026-12-28). A click on a picture on an event page opens it over the page, as
// the videos do. The viewer itself is picture-viewer.js and .css, fetched only when a pointer or
// the keyboard reaches the first picture. Their addresses are on the page (event.html) because they
// carry a version. Each picture stays a plain link to its image file: without JavaScript, on
// Ctrl/Cmd-click or middle-click, and if the viewer can't load. While edit mode or "Suggest an
// edit" is on, a click on a picture belongs to them.
{
  const files = document.getElementById("viewer-files");
  const links = [...document.querySelectorAll(".pic a.frame")];
  if (files && links.length && window.HTMLDialogElement) {
    let ready = null;
    const load = () => ready || (ready = Promise.all(JSON.parse(files.textContent).map(url => new Promise((done, fail) => {
      const css = /\.css/.test(url), e = document.createElement(css ? "link" : "script");
      if (css) { e.rel = "stylesheet"; e.href = url; } else e.src = url;
      e.onload = done;
      e.onerror = fail;
      document.head.append(e);
    }))));
    const open = (i, clicked) => load().then(() => {
      if (!document.body.matches(".hsf-on, .sg-on")) window.HSF_PICTURES(i, clicked);
    }, () => { location.href = links[i].href; });
    links.forEach((a, i) => {
      for (const near of ["pointerenter", "focus"]) a.addEventListener(near, () => load().catch(() => {}), { once: true });
      a.addEventListener("click", e => {
        if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
        if (a.closest(".missing")) return;                    // its note says "Open the original"
        e.preventDefault();
        open(i);
      });
    });
    // The viewer's own history entry (it's what lets the Back button close it): going Forward to it,
    // reloading, or coming back from a Source link opens the same picture again.
    const again = () => {
      const { hsfPic: i, hsfFrom: clicked } = history.state || {};
      if (links[i]) open(i, clicked);
    };
    addEventListener("popstate", again);
    again();
  }
}

{
  // 5. Edit mode (Kalin, 2026-12-18): ?edit on any page's address turns it on in this
  //    browser, ?edit=off turns it off, and once it has been on here, E toggles it. Only
  //    then is edit.js loaded, so readers never download it. What it does is in edit.js.
  const script = document.currentScript;
  const KEY = "hsf-edit-on", UNLOCKED = "hsf-edit-unlocked";
  const read = k => { try { return localStorage.getItem(k); } catch { return null; } };
  const write = (k, v) => { try { localStorage.setItem(k, v); } catch { /* storage refused */ } };
  const params = new URLSearchParams(location.search);
  // The page of pictures still to find (/find-pictures/) is nothing but edit mode, so it's always on there.
  let on = read(KEY) === "1" || document.body.dataset.page === "find-pictures/";
  if (params.has("edit")) {
    on = params.get("edit") !== "off";
    write(KEY, on ? "1" : "0");
    if (on) write(UNLOCKED, "1");
    // Take ?edit off the address, so reloading or "Exit" doesn't turn it straight back on.
    params.delete("edit");
    const q = params.toString();
    try { history.replaceState(null, "", location.pathname + (q ? "?" + q : "") + location.hash); } catch { /* file:// in some browsers */ }
  }
  const load = () => {
    if (window.HSF_EDIT || !script) return;
    const s = document.createElement("script");
    // Never from the browser's cache: right after an update, an old edit.js wouldn't match the new pages.
    s.src = script.src.replace(/site\.js(\?.*)?$/, "edit.js?t=" + Date.now());
    document.body.append(s);
  };
  if (on) load();
  document.addEventListener("keydown", e => {
    if ((e.key !== "e" && e.key !== "E") || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.target.closest && e.target.closest("input, textarea, select, [contenteditable]")) return;
    if (read(UNLOCKED) !== "1") return;
    if (window.HSF_EDIT_TOGGLE) window.HSF_EDIT_TOGGLE();      // on: turn it off
    else { write(KEY, "1"); load(); }
  });
}

{
  // 6. "Suggest an edit" (Kalin, 2026-12-22): the button near the end of every event page, or
  //    ?suggest on the page's address (?suggest=fact and ?suggest=picture open that panel
  //    straight away). suggest.js and suggest.css are loaded only then. Without JavaScript the
  //    button is a plain link to the feedback form.
  const script = document.currentScript;
  const btn = document.querySelector("[data-suggest]");
  if (btn && script) {
    const start = what => {
      if (window.HSF_SUGGEST) { window.HSF_SUGGEST(what); return; }
      const s = document.createElement("script");
      s.src = script.src.replace(/site\.js(\?.*)?$/, "suggest.js");
      s.onload = () => window.HSF_SUGGEST(what);
      s.onerror = () => { location.href = btn.href; };      // couldn't load: go to the form instead
      document.body.append(s);
    };
    btn.setAttribute("role", "button");
    btn.addEventListener("click", e => {
      if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      start("");
    });
    const params = new URLSearchParams(location.search);
    if (params.has("suggest")) {
      const what = params.get("suggest");
      params.delete("suggest");
      const q = params.toString();
      try { history.replaceState(null, "", location.pathname + (q ? "?" + q : "") + location.hash); } catch { /* file:// in some browsers */ }
      start(what);
    }
  }
}

// "Cite this page" (Kalin, 2026-12-28), under an event's sources: add the day it was read, which
// only the reader's browser knows, and a button that copies the line. Without this script the line
// is still there to select, just without "Accessed".
{
  const line = document.getElementById("cite");
  if (line) {
    line.append(` Accessed ${new Date().toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" })}.`);
    const copy = Object.assign(document.createElement("button"), { type: "button", textContent: "Copy" });
    copy.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(line.textContent); copy.textContent = "Copied"; }
      catch { getSelection().selectAllChildren(line); copy.textContent = "Selected: now copy it"; }
      setTimeout(() => { copy.textContent = "Copy"; }, 2500);
    });
    line.after(" ", copy);
  }
}

// Live counters (Kalin, 2026-12-18). An event's `counter` (scripts/counters.py) carries the
// count as of the build day; bring it up to the reader's today. Same arithmetic as
// counters.py, keep them in step: calendar years, months and days, where a month from
// 31 January ends on the last of February ("49 years, 3 months and 28 days"; "54 years
// and 4 days"), and whole days for a note's {days}.
{
  const counters = document.querySelectorAll("[data-count-from]");
  if (counters.length) {
    const day = s => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); };
    const addMonths = (d, k) => {
      const y = d.getFullYear(), m = d.getMonth() + k;
      const last = new Date(y, m + 1, 0).getDate();      // day 0 of the next month: this one's last
      return new Date(y, m, Math.min(d.getDate(), last));
    };
    const days = (a, b) => Math.round((b - a) / 864e5);  // round: a clock change makes a 23- or 25-hour day
    const age = (a, b) => {
      let y = b.getFullYear() - a.getFullYear();
      if (addMonths(a, 12 * y) > b) y--;
      let m = 0;
      while (addMonths(a, 12 * y + m + 1) <= b) m++;
      return [y, m, days(addMonths(a, 12 * y + m), b)];
    };
    const num = v => v.toLocaleString("en-US");
    const plural = (v, unit) => `${num(v)}\u00a0${unit}${v === 1 ? "" : "s"}`;  // a number and its unit stay on one line
    const figure = parts => {
      if (!parts.length) return ["0", "days"];
      if (parts.length === 1) return [parts[0], ""];
      if (parts.length === 2) return [parts[0], "and " + parts[1]];
      return [parts[0] + ",", parts[1] + " and " + parts[2]];
    };
    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    for (const el of counters) {
      const from = day(el.dataset.countFrom);
      if (!(from <= today)) continue;
      const span = age(from, today);
      const [big, rest] = figure(span.map((v, i) => [v, ["year", "month", "day"][i]])
        .filter(([v]) => v).map(([v, unit]) => plural(v, unit)));
      el.querySelector(".counter-n").textContent = big;
      el.querySelector(".counter-rest").textContent = rest;
      const when = el.querySelector(".counter-when");
      if (when) when.textContent = "As of today";
      const note = el.querySelector(".counter-note[data-tpl]");
      if (note) note.textContent = note.dataset.tpl
        .replace("{days}", num(days(from, today))).replace("{years}", String(span[0]));
    }
  }
}

// On this day (Kalin, 2026-12-25). On an event's anniversary, by the reader's own calendar, its
// page and its row on the timeline say so: "5 years ago today". It's worked out here, not in the
// build, so it's right every day without one. Only events with an exact day count (a <time> with
// a full date), and future events don't. On an event page it tops the sidebar; on narrow screens,
// where the sidebar comes after the story, it sits under the date instead (style.css picks one).
{
  const now = new Date();
  const yearsAgo = time => {                             // null unless today is the day
    const [, y, m, d] = /^(\d{4})-(\d\d)-(\d\d)$/.exec(time.getAttribute("datetime") || "") || [];
    if (!y || +m !== now.getMonth() + 1 || +d !== now.getDate() || +y > now.getFullYear()) return null;
    return now.getFullYear() - y;
  };
  const span = (cls, text) => {
    const s = document.createElement("span");
    s.className = cls;
    s.textContent = text;
    return s;
  };
  const years = n => `${n}\u00a0year${n === 1 ? "" : "s"}`;
  const tag = n => span("today-tag no-print", n ? `${years(n)} ago today` : "Today");

  for (const time of document.querySelectorAll(".timeline .row:not(.future) > .when")) {
    const n = yearsAgo(time);
    if (n !== null) time.append(" ", tag(n));
  }

  const date = document.querySelector(".event-head .big-date");
  const n = date && !document.querySelector(".future-note") ? yearsAgo(date) : null;
  if (n !== null) {
    date.after(tag(n));
    const facts = document.querySelector(".facts");
    facts.classList.add("is-today");
    // A live counter from the same day (Apollo 17's) already shows these years, so it just says why.
    const same = facts.querySelector(`[data-count-from="${date.getAttribute("datetime")}"] .counter-when`);
    if (same && n) same.textContent = "On this day";
    else {
      const box = document.createElement("div");
      box.className = "counter today-count no-print";    // set like a live counter
      box.append(span("counter-n", n ? years(n) : "Today"));
      if (n) box.append(" ", span("counter-rest", "ago today"));
      facts.prepend(box);
    }
  }
}

// Following a thread (Kalin, 2026-12-28). A reader who comes to an event from a thread's page, with
// ?thread=<its id> in the address, gets that thread's previous and next at the end of the page
// instead of the dates. Both are in the page already (event.html), and so is the line at the top
// that says where they are, which a small script there has shown if the event is in that thread.
// "Go by date" swaps back on the spot; opened in a new tab, it's a plain link that does the same.
{
  const line = document.querySelector(".thread-line:not([hidden])");
  const along = line && [...document.querySelectorAll("div[data-thread]")].find(d => d.dataset.thread === line.dataset.thread);
  const dates = document.getElementById("by-date");
  if (along && dates) {
    along.hidden = false;
    dates.hidden = true;
    along.querySelector(".by-date").addEventListener("click", e => {
      if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      dates.hidden = false;
      line.hidden = along.hidden = true;
      dates.querySelector("a").focus({ preventScroll: true });   // the link that had it is gone
      const params = new URLSearchParams(location.search);
      params.delete("thread");
      const q = params.toString();
      try { history.replaceState(null, "", location.pathname + (q ? "?" + q : "")); } catch { /* file:// in some browsers */ }
    });
  }
}

// The header's Menu button (Kalin, 2026-12-21). At 900px and narrower, style.css folds the
// header links behind this button, but only once the "js" class is on <html> (set at the top
// of every page), so without JavaScript they stay out. Open, they drop down under the header
// as a list. Escape, a tap anywhere outside the header, or widening the window closes it.
{
  const head = document.querySelector(".masthead");
  const btn = head && head.querySelector(".menu-btn");
  if (btn) {
    const isOpen = () => head.classList.contains("is-open");
    const set = open => {
      head.classList.toggle("is-open", open);
      btn.setAttribute("aria-expanded", String(open));
    };
    btn.addEventListener("click", () => set(!isOpen()));
    document.addEventListener("keydown", e => {
      if (e.key !== "Escape" || !isOpen()) return;
      const inside = head.contains(document.activeElement);
      set(false);
      if (inside) btn.focus();
    });
    document.addEventListener("click", e => { if (isOpen() && !head.contains(e.target)) set(false); });
    matchMedia("(max-width: 900px)").addEventListener("change", e => { if (!e.matches) set(false); });
    // Coming back with the browser's Back button can restore the page as it was left, menu open.
    addEventListener("pageshow", e => { if (e.persisted) set(false); });
  }
}

// The header's menus, Events and Stuff (Kalin, 2026-12-25). On wide screens each
// button opens its list on a click or tap, never on hover, one at a time. Escape, a click
// anywhere else, or tabbing past the last link closes it. In the phone's Menu the buttons are
// hidden and the lists always show (style.css), so nothing here applies.
{
  const btns = [...document.querySelectorAll(".masthead .nav-btn")];
  const isOpen = b => b.getAttribute("aria-expanded") === "true";
  // Open one button's list and close the other; with no button, close both.
  const show = which => btns.forEach(b => b.setAttribute("aria-expanded", String(b === which)));
  btns.forEach(b => {
    const group = b.closest(".nav-group");
    b.addEventListener("click", () => show(isOpen(b) ? null : b));
    // Only when focus goes to something outside the group: a click on empty page has no
    // relatedTarget, and the click handler below deals with that.
    group.addEventListener("focusout", e => { if (isOpen(b) && e.relatedTarget && !group.contains(e.relatedTarget)) show(null); });
  });
  if (btns.length) {
    document.addEventListener("keydown", e => {
      const b = e.key === "Escape" && btns.find(isOpen);
      if (!b) return;
      const inside = b.closest(".nav-group").contains(document.activeElement);
      show(null);
      if (inside) b.focus();
    });
    document.addEventListener("click", e => { if (!e.target.closest(".nav-group")) show(null); });
    addEventListener("pageshow", e => { if (e.persisted) show(null); });   // the Back button, as above
  }
}

// Search (Kalin, 2026-12-28; docs/notes/search-2026-12-28.md). The header's magnifier, the "/" key
// and the linked names in an event's sidebar open a panel over the page, with results as you
// type. This part is the panel and the page's address; what matches, and the list, are in
// search.js, which is loaded with its index (scripts/search.py) the first time someone searches.
// The address carries the search (?q=krikalev) while the panel is open, on any page, so it can be
// linked (the home page's is the one to share), survives a reload, and comes back with the Back
// button after a result. Opening adds a step to the browser's history, so Back also closes it.
{
  const script = document.currentScript;
  const btn = document.querySelector(".search-btn");
  if (btn && script) {
    const home = document.body.dataset.root || "./";
    const index = location.protocol === "file:" || home.endsWith("index.html") ? "index.html" : "";    // as in part 2, and --explicit-index
    const href = path => home.replace(/index\.html$/, "") + path + index;

    // The two files, with the day in their address, so a browser's saved copy is a day old at most.
    const load = name => new Promise((done, failed) => {
      const s = document.createElement("script");
      s.src = script.src.replace(/site\.js(\?.*)?$/, `${name}?d=${new Date().toISOString().slice(0, 10)}`);
      s.onload = done;
      s.onerror = failed;
      document.body.append(s);
    });
    let engine = null;
    const start = () => engine ||= Promise.all([load("search-index.js"), load("search.js")])
      .then(() => window.HSF_SEARCH(window.HSF_SEARCH_INDEX, href));

    // The search in the address, "" for a panel just opened, null for none.
    const asked = () => new URLSearchParams(location.search).get("q") ?? (history.state?.search ? "" : null);
    const note = (how, state, q) => {
      const u = new URL(location.href);
      if (q) u.searchParams.set("q", q); else u.searchParams.delete("q");
      try { history[how](state, "", u.href); } catch { /* file:// in some browsers; Safari, past 100 in 30 seconds */ }
    };

    let panel = null, input, list, count, status, later;
    const say = line => {
      count.textContent = line;
      clearTimeout(later);                                    // screen readers hear it once the typing stops
      later = setTimeout(() => { status.textContent = line; }, 500);
    };
    const run = () => {
      const q = input.value;
      if (!q.trim()) { list.replaceChildren(); say(""); return; }
      start().then(search => {
        if (q === input.value) { say(search.show(q, list)); list.scrollTop = 0; }
      }, () => {
        engine = null;                                        // the next letter tries again
        say("Couldn\u2019t load the search. Try reloading the page.");
      });
    };
    const build = () => {
      panel = document.createElement("dialog");
      panel.className = "search no-print";
      panel.tabIndex = -1;
      panel.setAttribute("aria-label", "Search");
      panel.innerHTML = `<form class="search-bar" role="search">
        ${btn.innerHTML}
        <input type="text" name="q" inputmode="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"
          aria-label="Search events" placeholder="Name, craft, country or year">
        <button type="button" class="search-x" aria-label="Close search"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button>
      </form>
      <p class="search-count" aria-hidden="true"></p>
      <ul class="search-list" aria-label="Results"></ul>
      <p class="sr" role="status"></p>`;
      document.body.append(panel);
      [input, list, count, status] = ["input", ".search-list", ".search-count", ".sr"].map(s => panel.querySelector(s));
      const links = () => [...list.querySelectorAll("a")];

      input.addEventListener("input", () => { note("replaceState", history.state, input.value.trim()); run(); });
      // Enter goes to the first result (and puts a phone's keyboard away); Enter there opens it.
      panel.querySelector("form").addEventListener("submit", e => { e.preventDefault(); (links()[0] || input).focus(); });
      panel.addEventListener("keydown", e => {
        e.stopPropagation();                                  // the page's own keys (E, Escape, trivia's Y and N) stay out of it
        const step = { ArrowDown: 1, ArrowUp: -1 }[e.key];
        if (!step || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
        const all = links(), to = all.indexOf(document.activeElement) + step;
        e.preventDefault();
        if (to < 0) input.focus(); else if (to < all.length) all[to].focus();
      });
      panel.addEventListener("click", e => {
        const a = e.target.closest("a");
        if (e.target === panel || e.target.closest(".search-x")) panel.close();      // the panel itself: a click outside it
        else if (a && a.pathname === location.pathname && !(e.ctrlKey || e.metaKey || e.shiftKey)) { e.preventDefault(); panel.close(); }   // the page you're on
      });
      // Close, Escape or a click outside: take the search off the address too. (After the Back
      // button it's off already.)
      panel.addEventListener("close", () => {
        if (document.activeElement === document.body) btn.focus({ preventScroll: true });
        if (asked() === null) return;
        if (history.state?.search) history.back(); else note("replaceState", null, "");
      });
    };
    const open = q => {
      if (!panel) build();
      if (!panel.open) panel.showModal();
      if (input.value !== q || !q) input.value = q;
      // With a search already made, the results come first: no keyboard over them on a phone.
      if (q) panel.focus(); else input.focus();
      run();
    };
    const begin = q => {
      if (!panel?.open) note("pushState", { search: true }, q);
      open(q);
    };

    btn.addEventListener("click", () => begin(""));
    document.addEventListener("click", e => {
      const a = e.target.closest("a[data-search]");
      if (!a || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      begin(new URL(a.href).searchParams.get("q"));
    });
    // Not while typing, in edit mode or "Suggest an edit", or over a video or the slideshow.
    document.addEventListener("keydown", e => {
      if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented) return;
      if (e.target.closest && e.target.closest("input, textarea, select, [contenteditable]")) return;
      if (document.querySelector("dialog[open], body.hsf-on, body.sg-on, .is-full")) return;
      e.preventDefault();
      begin("");
    });
    const follow = () => { const q = asked(); if (q !== null) open(q); else if (panel?.open) panel.close(); };
    addEventListener("popstate", follow);
    follow();
  }
}
