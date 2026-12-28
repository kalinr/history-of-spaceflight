// History of Spaceflight: the slideshow on /slideshow/ (Kalin, 2026-12-26; scripts/slideshow.py).
// The form makes a deck (a list of slides), and the screen plays it: small on the page as a
// preview, or filling the display. The events are the book builder's, from ../book/events.json.
// The choices also live in the address after the #, so a show can be bookmarked or shared.
{
  const $ = id => document.getElementById(id);
  const cfg = JSON.parse($("show-config").textContent), root = "../";
  const form = $("maker"), f = form.elements, list = $("pick-list"), status = $("status");
  const stage = $("show"), slides = $("slides"), line = $("line"), place = $("place"), fill = $("fill"), play = $("play"), restart = $("restart"), link = $("link");
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let data = null, byId = null;
  document.querySelectorAll(".js-only").forEach(n => { n.hidden = false; });
  if (calm) f.drift.checked = f.drift.defaultChecked = false;

  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  };

  // ---------------------------------------------------------------- choosing events (as in book-maker.js)

  // The biggest stories first, and an even spread through time among equals.
  const choose = (ids, n) => {
    const left = ids.map(i => byId.get(i)).filter(e => e && e.pics && !(f.hard.checked && e.hard));
    if (n >= left.length) return left.map(e => e.id);
    const picked = new Set();
    for (const w of [4, 3, 2, 1]) {
      const pool = left.filter(e => (e.wt || 1) === w), room = n - picked.size;
      if (room <= 0) break;
      if (pool.length <= room) pool.forEach(e => picked.add(e.id));
      else for (let i = 0; i < room; i++) picked.add(pool[Math.floor((i + .5) * pool.length / room)].id);
    }
    return left.filter(e => picked.has(e.id)).map(e => e.id);
  };
  const setIds = () => (data.sets.find(s => s.id === f.set.value) || data.sets[0]).ids;
  const suggested = () => choose(setIds(), +f.count.value || 9999);
  const ticked = () => [...list.querySelectorAll("input:checked")].map(i => i.value);
  const tick = ids => {
    const on = new Set(ids);
    list.querySelectorAll("input").forEach(i => { i.checked = on.has(i.value); });
  };
  // The title goes with the set until someone writes (or clears) their own
  let given = f.title.value;
  const setTitle = () => cfg.titles[f.set.value] || (f.set.value === "all" ? cfg.name
    : f.set.selectedOptions[0].textContent.replace(/ \(\d+\)$/, "").replace(/ \(.*\)$/, ""));
  const retitle = () => { if (f.title.value === given) f.title.value = given = setTitle(); };

  // ---------------------------------------------------------------- the choices in the address

  const CHOICES = ["set", "count", "each", "pace", "words"], TICKS = ["shuffle", "drift", "loop", "codes", "hard"];
  const usual = {};
  // the page's own defaults, not what a browser may have put back in the form after a reload
  CHOICES.forEach(k => { usual[k] = ([...f[k].options].find(o => o.defaultSelected) || f[k].options[0]).value; });
  TICKS.forEach(k => { usual[k] = f[k].defaultChecked; });

  const remember = () => {
    const q = new URLSearchParams();
    CHOICES.forEach(k => { if (f[k].value !== usual[k]) q.set(k, f[k].value); });
    TICKS.forEach(k => { if (f[k].checked !== usual[k]) q.set(k, f[k].checked ? 1 : 0); });
    if (f.title.value !== setTitle()) q.set("title", f.title.value);
    const now = new Set(ticked()), was = new Set(suggested());
    const add = [...now].filter(i => !was.has(i)), cut = [...was].filter(i => !now.has(i));
    if (add.length) q.set("add", add.join(" "));
    if (cut.length) q.set("cut", cut.join(" "));
    const hash = q.toString();
    history.replaceState(null, "", location.pathname + location.search + (hash ? "#" + hash : ""));
  };
  const recall = () => {
    const q = new URLSearchParams(location.hash.slice(1));
    CHOICES.forEach(k => {
      const v = q.get(k);
      f[k].value = v != null && [...f[k].options].some(o => o.value === v) ? v : usual[k];
    });
    TICKS.forEach(k => { f[k].checked = q.has(k) ? q.get(k) === "1" : usual[k]; });
    given = setTitle();
    f.title.value = q.has("title") ? q.get("title").slice(0, 120) : given;
    const on = new Set(suggested());
    (q.get("add") || "").split(" ").forEach(i => byId.get(i)?.pics && on.add(i));
    (q.get("cut") || "").split(" ").forEach(i => on.delete(i));
    tick(on);
  };

  // ---------------------------------------------------------------- the deck

  const words = t => (t ? t.split(/\s+/).length : 0);
  const stay = text => 1000 * (f.pace.value === "read" ? Math.max(6, 3 + words(text) / 3) : +f.pace.value);

  const makeDeck = () => {
    let evs = ticked().map(i => byId.get(i));
    if (f.shuffle.checked) {
      evs = evs.map(e => [Math.random(), e]).sort((a, b) => a[0] - b[0]).map(x => x[1]);
    }
    const deck = [], mode = f.words.value;
    for (const ev of evs) {
      ev.pics.slice(0, +f.each.value).forEach((pic, n) => {
        const story = mode !== "full" ? "" : n ? pic.c : ev.teaser;
        deck.push({ ev, pic, n, story, ms: stay(mode === "none" ? "" : `${ev.title} ${story}`) });
      });
    }
    const title = f.title.value.trim();
    if (title && deck.length) {
      // Behind the title: Earthrise if it's in the show, or else its biggest event's wide picture
      const lead = cfg.covers.map(id => evs.find(e => e.id === id)).find(Boolean);
      const wide = p => p.w > p.h * 1.2 && p.fw >= 1200;
      const big = [...evs].sort((a, b) => (b.wt || 1) - (a.wt || 1)).find(e => wide(e.pics[0]));
      deck.unshift({ opening: title, sky: Boolean(lead), pic: (lead || big || evs[0]).pics[0], ms: 5000 });
    }
    if (!f.loop.checked && deck.length) deck.push({ ending: true });
    return { deck, events: evs.length, pictures: deck.filter(s => s.ev).length };
  };

  const howLong = ms => {
    const m = Math.round(ms / 60000);
    if (m < 2) return "about a minute";
    if (m < 90) return `about ${m} minutes`;
    const h = Math.round(m / 30) / 2;
    return `about ${Math.floor(h)}${h % 1 ? "½" : ""} hours`;
  };

  // ---------------------------------------------------------------- one slide

  const codeSvg = ([n, hex]) => {
    const bits = BigInt("0x" + hex).toString(2).padStart(n * n, "0");
    let d = "";
    for (let i = 0; i < bits.length; i++) if (bits[i] === "1") d += `M${i % n} ${Math.floor(i / n)}h1v1h-1z`;
    const box = el("div", "sl-qr");
    box.innerHTML = `<svg viewBox="0 0 ${n} ${n}" shape-rendering="crispEdges" role="img" aria-label="QR code"><path d="${d}"/></svg>`;
    return box;
  };

  const endSlide = () => {
    const sl = el("div", "sl ending"), row = el("div", "actions");
    sl.append(el("h2", "", `Every story is at ${cfg.site.replace(/^https?:\/\/(www\.)?|\/$/g, "")}`));
    for (const [t, act] of [["Play it again", again], ...(full ? [["Exit full screen", close]] : [])]) {
      const b = el("button", "btn", t);
      b.type = "button";
      b.addEventListener("click", act);
      row.append(b);
    }
    sl.append(row);
    return sl;
  };

  const picSlide = s => {
    const sl = el("div", "sl"), p = s.pic, box = el("div", "sl-pic"), img = el("img"), text = el("div", "sl-words");
    img.alt = p.c || "";
    img.src = root + (full ? p.f : p.s);
    box.append(img);
    if (s.opening) {
      sl.classList.add("opening");
      text.append(el("h2", "", s.opening));
      if (s.opening !== cfg.name) text.append(el("p", "sl-story", cfg.name));
    } else if (f.words.value !== "none") {
      const when = el("p", "sl-when"), h = el("h2"), a = el("a", "", s.ev.title);
      when.append(el("b", "", s.ev.y), s.ev.d || "");
      a.href = `${root}${s.ev.id}/`; a.target = "_blank"; a.rel = "noopener";
      h.append(a);
      text.append(when, h);
      if (s.story) text.append(el("p", "sl-story", s.story));
      if (s.n) sl.classList.add("more");
    } else sl.classList.add("bare");
    // Many of the licenses require the credit, so it's always there
    text.append(el("p", "sl-credit", [s.story === p.c || s.opening ? "" : p.c, [p.by, p.l].filter(Boolean).join(", ")].filter(Boolean).join(" ")));
    sl.append(box, text);
    if (s.ev?.qr && f.codes.checked) { sl.classList.add("has-qr"); sl.append(codeSvg(s.ev.qr)); }
    return sl;
  };

  // Where the picture and the words go. A picture close to the screen's shape fills it, and what
  // that crops is seen as the picture drifts. A tall one stands beside its words, a wide one (or
  // any picture, on a phone held upright) sits above them.
  const lay = (sl, s) => {
    if (s.ending) return;
    const W = stage.clientWidth, H = stage.clientHeight, p = s.pic, P = p.w / p.h, r = P / (W / H);
    const box = sl.querySelector(".sl-pic"), img = box.firstChild, text = sl.querySelector(".sl-words");
    const small = p.fw < 800, bare = sl.classList.contains("bare");
    const how = s.opening || (!small && r > .68 && r < 1.4) ? "fill" : bare ? "alone" : r < 1 && W > H ? "side" : "above";
    sl.dataset.lay = how;
    text.style.right = "";
    const sky = Boolean(s.sky) && W > H;      // the title goes in the black beside the Earth
    sl.classList.toggle("sky", sky);
    let x = 0, y = 0, w = W, h = H;
    // never blown up more than about double, even on a big screen
    const most = p.fw * 1.8 * (full ? 1 : W / 1920);
    if (how === "side") {
      w = Math.min(H * P, W * .62, most); h = w / P; x = W - w; y = (H - h) / 2;
      if (h < H * .98) x -= Math.min(y, W * .04);
      text.style.right = `${W - x}px`;
    }
    // Words that would run too tall get smaller
    const room = H * (how === "side" ? .94 : how === "above" ? .6 : H < 500 && full ? .82 : .66);
    for (let k = 1; k > .55; k -= .07) {
      sl.style.setProperty("--k", k);
      if (text.offsetHeight <= room) break;
    }
    if (how === "above" || how === "alone") {
      const free = H - (how === "above" ? text.offsetHeight + H * .03 : 0);
      w = Math.min(W, free * P, most); h = w / P; x = (W - w) / 2; y = (free - h) / 2;
    }
    Object.assign(box.style, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px` });
    const scale = Math.max(w / p.w, h / p.h), iw = p.w * scale, ih = p.h * scale, over = [iw - w, ih - h];
    Object.assign(img.style, { width: `${iw}px`, height: `${ih}px` });
    const at = (px, py, z = 1) => `translate(${-over[0] * px}px, ${-over[1] * py}px) scale(${z})`;
    img.style.transform = at(.5, sky ? 1 : .15);
    // The lost crews' pictures hold still
    if (!f.drift.checked || s.ev?.loss) { s.drift?.cancel(); s.drift = null; return; }
    const crops = Math.max(over[0] / w, over[1] / h) > .05;
    // A picture that stays only a few seconds moves less, so it never rushes
    const k = Math.min(1, (s.ms + 1500) / 12000);
    const [a, b] = sky ? [at(.5, 1 - .25 * k), at(.5, 1)]
      : crops ? [at(.5 - .25 * k, .04 + .46 * k), at(.5 + .25 * k, .04)]
      : [at(.5, .15, 1), at(.5, .15, 1 + .07 * k)];
    const was = s.drift?.currentTime ?? 0;
    s.drift?.cancel();
    s.drift = img.animate({ transform: [a, b] }, { duration: s.ms + 1500, fill: "both" });
    s.drift.currentTime = was;
    if (!running()) s.drift.pause();
  };

  // ---------------------------------------------------------------- playing

  let deck = [], at = 0, now = null, clock = null, turn = 0, full = false, paused = calm, asked = false, seen = true, ready = new Map();
  const running = () => !paused && (full || seen);

  // Ready to show, or not coming. decode() can fail, or never answer, for a picture that's fine
  const loaded = img => new Promise(done => {
    img.addEventListener("load", () => {
      img.decode().then(() => done(true), () => done(true));
      setTimeout(done, 1500, true);
    });
    img.addEventListener("error", () => done(false));
    setTimeout(done, 20000, false);
  });

  const prepare = i => {
    if (!ready.has(i)) {
      const s = deck[i], sl = s.ending ? endSlide() : picSlide(s), img = sl.querySelector("img");
      s.drift = null;
      ready.set(i, { sl, ok: img ? loaded(img) : Promise.resolve(true) });
    }
    return ready.get(i);
  };

  const wrap = i => (i + deck.length) % deck.length;
  const go = async (i, { step = 1, quick = false } = {}) => {
    const mine = ++turn;
    let next, tries = 0;
    for (i = wrap(i); ; i = wrap(i + step)) {
      next = prepare(i);
      const ok = await next.ok;
      if (mine !== turn) return;
      if (ok) break;
      if (++tries > 8 || tries >= deck.length) { say("The pictures aren’t loading. Check your connection and try again."); return; }
    }
    ready.delete(i);
    at = i;
    const s = deck[i], old = [...slides.children];
    clock?.cancel();
    slides.append(next.sl);
    lay(next.sl, s);
    now = { s, sl: next.sl };
    const fade = next.sl.animate({ opacity: [0, 1] }, { duration: calm ? 1 : quick ? 250 : 1200, easing: "ease-in-out" });
    fade.finished.then(() => old.forEach(o => o.remove()), () => {});
    // The clock is an animation of nothing, so pausing keeps its place
    clock = s.ending ? null : next.sl.animate(null, { duration: s.ms });
    if (clock) {
      clock.onfinish = () => go(at + 1);
      if (!running()) clock.pause();
    }
    line.style.width = `${100 * i / Math.max(1, deck.length - 1)}%`;
    const pics = deck.filter(x => x.ev), n = s.ev ? pics.indexOf(s) + 1 : 0;
    place.textContent = n ? `${n} of ${pics.length}` : "";
    for (const k of ready.keys()) if (k !== wrap(i + 1)) ready.delete(k);
    if (deck.length > 1) prepare(wrap(i + 1));
  };

  const PAUSE = "M8.5 5v14M15.5 5v14", PLAY = "M8 5l11 7-11 7z";
  const pauseBtn = stage.querySelector("[data-do=pause]");
  const showPause = () => {
    pauseBtn.setAttribute("aria-label", paused ? "Play" : "Pause");
    pauseBtn.querySelector("path").setAttribute("d", paused ? PLAY : PAUSE);
  };
  const settle = () => {
    for (const a of [clock, now?.s.drift]) if (a && a.playState !== "finished") running() ? a.play() : a.pause();
    showPause();
  };
  const toggle = () => { paused = !paused; asked = true; settle(); };
  const again = () => {                // from the top, in a new order if they're shuffled
    paused = false; showPause();
    if (f.shuffle.checked) { deck = makeDeck().deck; ready.clear(); }
    go(0, { quick: true });
  };
  const move = d => { if (deck.length) go(at + d, { step: d, quick: true }); };

  // ---------------------------------------------------------------- filling the display

  let lock = null, still = 0, opener = fill;
  const awake = async () => {          // keep the display from going to sleep
    try { lock = await navigator.wakeLock.request("screen"); } catch { lock = null; }
    if (!full) { lock?.release(); lock = null; }
  };
  const stir = () => {
    stage.classList.remove("idle");
    clearTimeout(still);
    if (full) still = setTimeout(() => stage.classList.add("idle"), 2500);
  };
  const GROW = "M3 8V3h5M16 3h5v5M21 16v5h-5M8 21H3v-5", SHRINK = "M8 3v5H3M21 8h-5V3M16 21v-5h5M3 16h5v5";
  const showFull = () => {
    fill.title = full ? "Exit full screen" : "Full screen";
    fill.setAttribute("aria-label", fill.title);
    fill.querySelector("path").setAttribute("d", full ? SHRINK : GROW);
  };
  const open = () => {
    full = true;
    if (!asked) paused = false;        // it may have started paused, for a device that asks for less motion
    stage.classList.add("is-full");
    document.documentElement.classList.add("sh-open");
    // iPhones can't make a page full screen; there it fills the browser's window instead
    if (stage.requestFullscreen) stage.requestFullscreen({ navigationUI: "hide" }).catch(() => {});
    stage.focus({ preventScroll: true });
    awake(); stir(); showPause(); showFull();
    ready.clear();                     // the same picture, in its full size
    go(now?.s.ending ? 0 : at, { quick: true });
  };
  const close = () => {
    if (!full) return;
    full = false;
    showFull();
    // The button that opened it can't take the focus until the page is back
    (document.fullscreenElement ? document.exitFullscreen() : Promise.resolve()).catch(() => {}).then(() => opener.focus({ preventScroll: true }));
    stage.classList.remove("is-full", "idle");
    document.documentElement.classList.remove("sh-open");
    clearTimeout(still);
    lock?.release(); lock = null;
    ready.clear();
    if (now?.s.ending) go(0, { quick: true });
    settle();
  };
  document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) close(); });
  document.addEventListener("visibilitychange", () => { if (!document.hidden && full) awake(); });
  restart.addEventListener("click", again);
  // "Play full screen" in words, since the corner's icon was easy to miss (Kalin, 2026-12-28). The
  // icon stays: it's the way out of full screen, where a video player has it. This one always plays.
  play.addEventListener("click", () => { opener = play; paused = false; open(); });

  // A tap that only wakes the hidden controls mustn't press the one under it
  let woke = false;
  stage.addEventListener("click", e => {
    if (woke) { woke = false; e.preventDefault(); return; }
    const b = e.target.closest("[data-do]");
    if (b) ({ back: () => move(-1), next: () => move(1), pause: toggle, full: () => { if (full) close(); else { opener = fill; open(); } } })[b.dataset.do]();
  });
  stage.addEventListener("pointermove", stir);
  let from = null;
  stage.addEventListener("pointerdown", e => { woke = stage.classList.contains("idle"); stir(); from = e.pointerType === "touch" ? e.clientX : null; });
  stage.addEventListener("pointerup", e => {
    if (from != null && Math.abs(e.clientX - from) > 50) move(e.clientX < from ? 1 : -1);
    from = null;
  });
  document.addEventListener("keydown", e => {
    if (!full || e.altKey || e.ctrlKey || e.metaKey) return;
    const act = { ArrowRight: () => move(1), ArrowLeft: () => move(-1), PageDown: () => move(1), PageUp: () => move(-1), // a presenter's clicker sends PageUp and PageDown
      Home: again, Escape: close, " ": toggle }[e.key];
    if (!act || (e.key === " " && e.target.closest("button, a"))) return;
    e.preventDefault();
    act();
  });
  new ResizeObserver(() => { if (now) lay(now.sl, now.s); }).observe(stage);
  new IntersectionObserver(([x]) => { seen = x.isIntersecting; settle(); }).observe(stage);

  // ---------------------------------------------------------------- the form

  const say = t => { status.textContent = slides.dataset.note = t; };
  const rebuild = keep => {
    const was = keep ? now?.s : null, made = makeDeck();
    deck = made.deck;
    turn++;
    ready.clear();
    fill.disabled = play.disabled = restart.disabled = link.disabled = !deck.length;
    if (!deck.length) { clock?.cancel(); slides.replaceChildren(); now = null; place.textContent = ""; say("No events chosen yet."); return; }
    say(`${made.events} event${made.events === 1 ? "" : "s"}, ${made.pictures} picture${made.pictures === 1 ? "" : "s"}, ${howLong(deck.reduce((t, s) => t + (s.ms || 0), 0))}`);
    // A change of look stays on the same picture
    const same = was ? deck.findIndex(s => s.pic === was.pic && s.ev === was.ev && !s.opening === !was.opening) : -1;
    go(Math.max(0, same), { quick: true });
  };

  form.addEventListener("submit", e => e.preventDefault());
  form.addEventListener("change", e => {
    if (!data || e.target.type === "search") return;
    const name = e.target.name;
    if (name === "set") retitle();
    if (["set", "count", "hard"].includes(name)) tick(suggested());
    remember();
    rebuild(["each", "pace", "words", "drift", "loop", "codes"].includes(name));
    // Show a change of words on a picture, not on the opening title
    if (["words", "codes"].includes(name) && deck[1]?.ev && now?.s.opening) go(1, { quick: true });
  });
  $("pick-find").addEventListener("input", e => {
    const q = e.target.value.trim().toLowerCase();
    let found = 0;
    list.querySelectorAll("label").forEach(l => {
      l.hidden = Boolean(q) && !l.textContent.toLowerCase().includes(q);
      found += !l.hidden;
    });
    list.querySelector(".pick-none").hidden = found > 0;
    list.scrollTop = 0;
  });
  link.addEventListener("click", async () => {
    remember();
    const url = location.origin + location.pathname + location.hash;
    const before = link.textContent;
    try { await navigator.clipboard.writeText(url); link.textContent = "Copied"; setTimeout(() => { link.textContent = before; }, 2000); }
    catch { prompt("Copy this link:", url); }
  });

  fetch(root + "book/events.json").then(r => (r.ok ? r.json() : Promise.reject(new Error(r.status)))).then(j => {
    data = j;
    byId = new Map(j.events.map(e => [e.id, e]));
    list.replaceChildren(...j.events.filter(e => e.pics).map(e => {
      const l = el("label", "check"), i = el("input");
      i.type = "checkbox"; i.value = e.id;
      l.append(i, el("span", "", `${e.y}: ${e.title}`));
      return l;
    }), Object.assign(el("p", "pick-none", "No events match."), { hidden: true }));
    recall();
    showPause();
    rebuild();
    window.addEventListener("hashchange", () => { recall(); rebuild(); });
  }).catch(err => {
    console.error(err);
    say(location.protocol === "file:" ? "Opened from disk, the browser won’t load the events. Open this page from the website instead." : "Couldn’t load the events. Try reloading the page.");
  });
}
