// Edit mode for the History of Spaceflight pages (Kalin, 2026-12-18; PLAN, Phase 3, "Edit mode").
//
// Turn it on with ?edit on any page's address (after that, E toggles it on and off; ?edit=off
// turns it off). site.js loads this file only then, so readers never download it.
//
// Every editable piece of a page carries data-f (what it is: teaser, moments, image ...),
// data-fp (a fingerprint of its text as the data holds it) and, for pictures and videos,
// data-ref / data-yt. The event it belongs to is the nearest data-ev. Clicking a piece
// opens a panel with "Your wording" (applied word for word) and "Ask Claude" (an
// instruction), plus buttons for pictures, videos and moments. Edits collect in a tray kept
// in localStorage, previewed on the page; "Copy" puts them on the clipboard as JSON for a
// chat with Claude, who runs scripts/apply_edits.py on them. Nothing here writes to the
// site or the repo.
//
// "What changed" highlights the pieces the data changed since the current edit round began
// (assets/edit-changes.js, written by the build from scripts/edit_mode.py), with the old
// text in the panel, so a round can be reviewed where it was asked for.
(() => {
  "use strict";
  if (window.HSF_EDIT) return;
  window.HSF_EDIT = true;

  const ASSETS = ((document.currentScript && document.currentScript.src) || "").replace(/edit\.js(\?.*)?$/, "");
  const K = { edits: "hsf-edits-v1", last: "hsf-edits-last", on: "hsf-edit-on", changes: "hsf-show-changes", outlines: "hsf-outlines" };
  const EMPTY_FP = "da39a3ee";
  const FORMAT = "hsf-edits/1";
  const TIERS = [[6, "6 Book"], [5, "5 Video"], [4, "4 PDF"], [3, "3 Web"], [2, "2 Text (leaves the web)"], [1, "1 Tweets (leaves the web)"], [0, "0 Not used (leaves the web)"]];
  const LABELS = {
    title: "Title", teaser: "Teaser", goal: "What they wanted", cause: "What went wrong", meaning: "Why it mattered",
    summary: "Summary", craft: "Craft", people: "People", date: "Date", moments: "Moment", quote: "Quote",
    "quote-credit": "Quote credit", image: "Picture", film: "Film", doc: "Read more link", video: "Video",
    source: "Source", section: "Section", event: "Whole event", gallery: "Picture order",
    "moments-order": "Moment order", "add-moment": "New moment", note: "Note", page: "Page note", tier: "Tier",
  };
  // Pieces scripts/apply_edits.py writes itself; other wording goes to Claude to apply by hand.
  const AUTO_WORDING = new Set(["title", "teaser", "goal", "cause", "meaning", "craft", "moments", "quote", "image", "film", "doc", "video"]);
  const TEXT_KINDS = new Set(["title", "teaser", "goal", "cause", "meaning", "summary", "craft", "people", "date", "moments", "quote", "quote-credit"]);
  const CHIPS = {
    text: ["Too long", "Punchier", "Simpler words", "Check this fact", "Cut it"],
    image: ["Find a better picture", "Find a people shot", "Fix the caption", "Check the license"],
    video: ["Find a better video", "Check the start time", "Fix the caption"],
    section: ["Add more", "Reorder these"],
    source: ["Find a better source", "Broken link"],
    event: ["Check this event", "Merge with another event", "Needs pictures"],
    note: ["Too big", "Too small", "Hard to read", "Wrong", "Move this"],
  };

  // ------------------------------------------------------------ storage
  // localStorage, with an in-memory fallback (some browsers refuse it on pages opened from disk).
  const memory = {};
  let storageOK = true;
  const get = (k, d) => {
    try { const v = localStorage.getItem(k); return v === null ? (k in memory ? memory[k] : d) : JSON.parse(v); }
    catch { storageOK = false; return k in memory ? memory[k] : d; }
  };
  const set = (k, v) => {
    memory[k] = v;
    try { localStorage.setItem(k, JSON.stringify(v)); } catch { storageOK = false; }
  };
  let data = get(K.edits, { edits: [] });
  if (!data || !Array.isArray(data.edits)) data = { edits: [] };
  const persist = () => { data.updated = new Date().toISOString(); set(K.edits, data); refreshTray(); };
  const find = key => data.edits.find(e => e.key === key);
  const drop = key => { data.edits = data.edits.filter(e => e.key !== key); };
  const hasAction = e => e.text != null || e.ask || e.remove || e.hero || e.order || e.start != null ||
    e.end != null || e.tier != null || e.add || e.rule;
  const put = e => {
    drop(e.key);
    if (hasAction(e)) { e.at = new Date().toISOString(); data.edits.push(e); }
    persist();
  };

  // ------------------------------------------------------------ page facts
  const body = document.body;
  const PAGE = body.dataset.page || "";
  const ROOT = body.dataset.root || "./";
  const FILE = location.protocol === "file:";
  const pageHref = p => ROOT + p + (FILE && (p === "" || p.endsWith("/")) ? "index.html" : "");
  const pageName = p => p === "" ? "Timeline" : p.replace(/\/$/, "");

  // ------------------------------------------------------------ helpers
  const h = (tag, attrs = {}, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === "class") n.className = v;
      else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
      else if (k === "text") n.textContent = v;
      else n.setAttribute(k, v === true ? "" : v);
    }
    for (const kid of kids.flat()) if (kid != null && kid !== false) n.append(kid);
    return n;
  };
  const straight = s => String(s || "").replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"');
  const norm = s => straight(s).replace(/\s+/g, " ").trim();
  const short = (s, n = 90) => { s = String(s || "").replace(/\s+/g, " ").trim(); return s.length > n ? s.slice(0, n - 1) + "…" : s; };
  const evOf = n => { const a = n.closest("[data-ev]"); return a ? a.dataset.ev : null; };
  const keyOf = n => `${evOf(n)}|${n.dataset.f}|${n.dataset.ref ?? n.dataset.yt ?? n.dataset.s ?? n.dataset.fp ?? ""}`;
  const eventTitle = ev => {
    if (!ev) return "";
    const t = document.querySelector(`[data-ev="${CSS.escape(ev)}"] [data-f="title"]`);
    return t ? (t.dataset.hsfOrig || t.textContent).trim() : ev;
  };
  // Where a piece's visible text lives (a caption inside a figure, a link inside a heading).
  const holder = n => {
    switch (n.dataset.f) {
      case "image": case "film": return n.querySelector(".caption");
      case "video": return n.querySelector(".watch-caption");
      case "doc": case "source": return n.querySelector("a");
      case "title": return n.querySelector("a") || n;
      default: return n;
    }
  };
  const textOf = n => {
    if (n.hasAttribute("data-nocap")) return "";
    const t = holder(n);
    if (!t) return "";
    const c = t.cloneNode(true);
    c.querySelectorAll(".hsf-ui").forEach(x => x.remove());
    return c.textContent.replace(/\s+/g, " ").trim();
  };
  const targets = () => [...document.querySelectorAll("[data-f]")].filter(n => !n.closest(".hsf-ui"));
  const cssPath = n => {
    const parts = [];
    while (n && n.nodeType === 1 && n !== body) {
      if (n.id) { parts.unshift("#" + CSS.escape(n.id)); return parts.join(" > "); }
      let i = 1, s = n;
      while ((s = s.previousElementSibling)) if (s.tagName === n.tagName) i++;
      parts.unshift(`${n.tagName.toLowerCase()}:nth-of-type(${i})`);
      n = n.parentElement;
    }
    return "body > " + parts.join(" > ");
  };
  const toClock = v => {
    if (v == null || v === "") return "";
    const s = Number(v);
    if (!Number.isFinite(s)) return String(v);
    const hh = Math.floor(s / 3600), mm = Math.floor(s % 3600 / 60), ss = s % 60;
    return (hh ? `${hh}:${String(mm).padStart(2, "0")}` : `${mm}`) + `:${String(ss).padStart(2, "0")}`;
  };

  // ------------------------------------------------------------ remember the page as built
  const origHTML = new WeakMap();
  for (const n of targets()) {
    n.dataset.hsfOrig = textOf(n);
    const t = holder(n);
    if (t) origHTML.set(t, t.innerHTML);
  }
  const listOrder = list => list.dataset.list === "gallery"
    ? [...list.querySelectorAll(":scope > [data-ref]")].map(n => n.dataset.ref)
    : [...list.querySelectorAll(":scope > [data-f='moments']")].map(n => n.dataset.fp);
  const origOrder = new Map([...document.querySelectorAll("[data-list]")].map(l => [l, listOrder(l)]));

  // ------------------------------------------------------------ what changed this round
  let CHANGES = [];
  let showChanges = get(K.changes, true);
  const changesFor = n => {
    const ev = evOf(n), f = n.dataset.f;
    return CHANGES.filter(c => c.ev === ev && (
      (c.ref && c.ref === n.dataset.ref) || (c.yt && c.yt === n.dataset.yt) ||
      (!c.ref && !c.yt && c.f === f && c.fp && c.fp === n.dataset.fp)));
  };
  const loadChanges = () => {
    const s = h("script", { src: ASSETS + "edit-changes.js" });
    s.onload = () => {
      const c = window.HSF_CHANGES;
      CHANGES = (c && c.items) || [];
      renderAll();
    };
    document.head.append(s);
  };

  // ------------------------------------------------------------ painting edits on the page
  const tag = (n, text, cls = "") => {
    const t = h("span", { class: `hsf-ui hsf-tag ${cls}`, text });
    const at = n.dataset.f === "image" || n.dataset.f === "film" ? (n.querySelector("figcaption") || n) : n;
    at.prepend(t);
  };
  const clean = n => {
    n.classList.remove("hsf-pending", "hsf-asked", "hsf-removed", "hsf-hero", "hsf-changed", "hsf-rule");
    if (n.dataset.hsfTitled) { n.removeAttribute("title"); delete n.dataset.hsfTitled; }
    n.querySelectorAll(":scope > .hsf-tag, :scope > figcaption > .hsf-tag").forEach(x => x.remove());
    const t = holder(n);
    if (t && origHTML.has(t) && t.dataset.hsfPainted) { t.innerHTML = origHTML.get(t); delete t.dataset.hsfPainted; }
    n.querySelectorAll(".hsf-made").forEach(x => x.remove());
  };
  const paint = n => {
    clean(n);
    const e = find(keyOf(n));
    if (e) {
      if (e.text != null) {
        let t = holder(n);
        if (!t && (n.dataset.f === "image" || n.dataset.f === "film")) {
          const cap = n.querySelector("figcaption") || n.appendChild(h("figcaption", { class: "hsf-made" }));
          t = h("span", { class: "caption hsf-made" });
          cap.prepend(t);
        }
        if (t) { t.textContent = e.text; t.dataset.hsfPainted = "1"; }
        n.classList.add("hsf-pending");
        tag(n, AUTO_WORDING.has(n.dataset.f) ? "your wording" : "your wording · Claude applies", "w");
      }
      if (e.ask) { n.classList.add("hsf-asked"); tag(n, "note for Claude", "a"); n.title = "Ask Claude: " + e.ask; n.dataset.hsfTitled = "1"; }
      if (e.remove) { n.classList.add("hsf-removed"); tag(n, "remove", "r"); }
      if (e.hero) { n.classList.add("hsf-hero"); tag(n, "main picture", "w"); }
      if (e.start != null || e.end != null) { n.classList.add("hsf-pending"); tag(n, `times ${e.start || "start"}–${e.end || "end"}`, "w"); }
      if (e.rule) { n.classList.add("hsf-rule"); tag(n, "rule", "a"); }
    }
    if (showChanges) {
      const cs = changesFor(n);
      if (cs.length) {
        n.classList.add("hsf-changed");
        const by = cs.some(c => c.by === "claude") ? "Claude" : "your edit";
        tag(n, `changed · ${by}`, "c");
      }
    }
  };
  // Lists put back in the order the tray asks for (pictures, moments), then new moments.
  const renderLists = () => {
    for (const [list, orig] of origOrder) {
      const ev = evOf(list);
      const e = find(`${ev}|${list.dataset.list === "gallery" ? "gallery" : "moments-order"}|`);
      const want = e ? e.order : orig;
      const attr = list.dataset.list === "gallery" ? "ref" : "fp";
      const kids = [...list.children];
      for (const id of want) {
        const k = kids.find(c => c.dataset[attr] === id);
        if (k) list.append(k);
      }
      list.querySelectorAll(":scope > [data-hsf-add]").forEach(x => x.remove());
      if (list.dataset.list === "moments") {
        for (const a of data.edits.filter(x => x.f === "add-moment" && x.ev === ev)) {
          list.append(h("li", { class: "hsf-added hsf-pending", "data-hsf-add": a.key, title: "New moment (click to edit)" },
            h("span", { class: "hsf-ui hsf-tag w", text: "new moment" }), a.add));
        }
      }
    }
  };
  // A field the event doesn't have yet (What they wanted ...) shown where it would go.
  const renderMissing = () => {
    document.querySelectorAll(".hsf-missing").forEach(x => x.remove());
    for (const e of data.edits) {
      if (!["goal", "cause", "meaning"].includes(e.f) || e.fp !== EMPTY_FP) continue;
      const art = document.querySelector(`article[data-ev="${CSS.escape(e.ev)}"][data-tier]`);
      if (!art || art.querySelector(`[data-f="${e.f}"]`)) continue;
      const after = art.querySelector(".story .teaser");
      if (!after) continue;
      const p = h("p", { "data-f": e.f, "data-fp": EMPTY_FP, "data-hsf-orig": "" });
      const sec = h("section", { class: "story-part hsf-missing" }, h("h2", { text: LABELS[e.f] }), p);
      const prior = [...art.querySelectorAll(".story-part")].pop();
      (prior || after).after(sec);
    }
  };
  const renderAll = () => {
    renderMissing();
    for (const n of targets()) paint(n);
    renderLists();
    for (const e of data.edits.filter(x => x.f === "note" && x.page === PAGE)) {
      let n = null;
      try { n = document.querySelector(e.selector); } catch { /* the page changed */ }
      if (n && !n.closest(".hsf-ui")) {
        n.classList.add("hsf-asked");
        if (!n.querySelector(":scope > .hsf-tag")) tag(n, "note", "a");
      }
    }
    renderEventBar();
    refreshTray();
  };

  // ------------------------------------------------------------ the editing panel
  let panel = null, editing = null;
  const closePanel = () => {
    if (panel) panel.remove();
    panel = null;
    if (editing) editing.classList.remove("hsf-editing");
    editing = null;
  };
  const field = (label, input, hint) => h("label", { class: "hsf-field" }, h("span", { class: "hsf-l", text: label }), input,
    hint ? h("span", { class: "hsf-hint", text: hint }) : null);
  const area = (value, rows, placeholder) => {
    const t = h("textarea", { rows: String(rows), placeholder });
    t.value = value || "";
    return t;
  };
  const rowsFor = s => Math.min(12, Math.max(2, Math.ceil(String(s || "").length / 52) + 1));
  const chipsFor = kind => CHIPS[kind] || CHIPS.text;

  // The panel for one piece. `n` is a page element with data-f, or a pseudo-target for notes.
  function openEditor(n, opts = {}) {
    closePanel();
    const f = opts.f || n.dataset.f;
    const key = opts.key || keyOf(n);
    const ev = opts.ev !== undefined ? opts.ev : evOf(n);
    const e = find(key) || {};
    const orig = opts.orig !== undefined ? opts.orig : (n.dataset.hsfOrig || "");
    if (n && n.classList) { editing = n; n.classList.add("hsf-editing"); }

    const kind = TEXT_KINDS.has(f) ? "text" : ["image", "film", "doc"].includes(f) ? "image" : f;
    const parts = [];
    const head = h("div", { class: "hsf-head" },
      h("strong", { text: opts.label || (f === "section" ? `Section: ${n.textContent.trim()}` : LABELS[f] || f) }),
      ev ? h("span", { class: "hsf-ev", text: eventTitle(ev) }) : null);
    parts.push(head);

    // What this round changed here, with the old text.
    if (n && n.dataset && n.dataset.f) {
      for (const c of changesFor(n)) {
        parts.push(h("div", { class: "hsf-was" },
          h("span", { class: "hsf-l", text: `Changed this round by ${c.by === "kalin" ? "your edit" : "Claude"}${c.what ? ` (${c.what})` : ""}. Before:` }),
          h("p", { text: c.old == null ? "(not there)" : String(c.old) })));
      }
    }
    if (ev && f === "title" && PAGE !== `${ev}/`) {
      parts.push(h("p", {}, h("a", { href: pageHref(`${ev}/`), text: "Open this event's page →" })));
    }

    let wording = null, caption = null, remove = null, hero = null, start = null, end = null, add = null, source = null;
    if (kind === "text") {
      wording = area(e.text != null ? e.text : straight(orig), rowsFor(orig), "");
      parts.push(field("Your wording", wording, AUTO_WORDING.has(f) ? "Applied word for word." : "Claude applies this one by hand."));
      if (f === "moments" || f === "quote") {
        remove = h("input", { type: "checkbox" });
        remove.checked = !!e.remove;
        parts.push(h("label", { class: "hsf-check" }, remove, ` Remove this ${f === "quote" ? "quote" : "moment"}`));
      }
      if (f === "moments") parts.push(moveButtons(n, "moments"));
    } else if (kind === "image") {
      caption = area(e.text != null ? e.text : straight(orig), rowsFor(orig), "No caption yet");
      parts.push(field(f === "doc" ? "Link text" : "Caption", caption, "Applied word for word."));
      remove = h("input", { type: "checkbox" });
      remove.checked = !!e.remove;
      parts.push(h("label", { class: "hsf-check" }, remove, f === "doc" ? " Remove this link" : f === "film" ? " Remove this film" : " Remove this picture"));
      if (f === "image" && !n.hasAttribute("data-main") && !n.hasAttribute("data-hero")) {
        hero = h("input", { type: "checkbox" });
        hero.checked = !!e.hero;
        parts.push(h("label", { class: "hsf-check" }, hero, " Make it the main picture (top of the page, the timeline thumbnail)"));
      }
      if (n.parentElement && n.parentElement.dataset.list === "gallery") parts.push(moveButtons(n, "gallery"));
    } else if (kind === "video") {
      const card = n.querySelector(".watch-card");
      caption = area(e.text != null ? e.text : straight(orig), rowsFor(orig), "No caption yet");
      parts.push(field("Caption", caption, "Applied word for word."));
      const was = { start: toClock(card && card.dataset.start), end: toClock(card && card.dataset.end) };
      start = h("input", { type: "text", placeholder: "m:ss", size: "7", "data-orig": was.start });
      start.value = e.start != null ? e.start : was.start;
      end = h("input", { type: "text", placeholder: "m:ss", size: "7", "data-orig": was.end });
      end.value = e.end != null ? e.end : was.end;
      parts.push(h("div", { class: "hsf-row" }, field("Start at", start), field("Stop at", end)),
        h("p", { class: "hsf-hint", text: "Blank start plays from the beginning; blank stop plays to the end." }));
      remove = h("input", { type: "checkbox" });
      remove.checked = !!e.remove;
      parts.push(h("label", { class: "hsf-check" }, remove, " Remove this video"));
    } else if (f === "section" && n.dataset.s === "moments") {
      add = area("", 3, "A new moment, in your words");
      source = h("input", { type: "url", placeholder: "https://… (optional: where it's from)" });
      parts.push(field("Add a moment", add, "Added to the end of the list; Claude checks it and adds the source."), field("Source link", source));
    } else if (f === "event") {
      parts.push(tierPicker(ev, e));
    }

    const ask = area(e.ask || "", 3, f === "note" || f === "page" ? "What should change here?" : "An instruction for Claude (optional)");
    const chips = h("div", { class: "hsf-chips" }, chipsFor(kind === "image" ? "image" : kind === "text" ? "text" : f === "note" || f === "page" ? "note" : f)
      .map(c => h("button", { type: "button", text: c, onclick: () => { ask.value = (ask.value.trim() ? ask.value.trim() + " " : "") + c + "."; ask.focus(); } })));
    if (f === "note" || f === "page") {
      wording = area(e.text != null ? e.text : "", 2, "Optional: new wording, if this is text");
      parts.push(field("Ask Claude", ask), chips, field("Your wording", wording, "Claude applies notes by hand."));
    } else {
      parts.push(field("Ask Claude", ask), chips);
    }
    const rule = h("input", { type: "checkbox" });
    rule.checked = !!e.rule;
    parts.push(h("label", { class: "hsf-check" }, rule, " Make it a rule: Claude adds it to the voice rules and goes through the whole timeline"));

    const save = () => {
      const entry = {
        key, ev, f, page: PAGE, label: LABELS[f] || f, event: eventTitle(ev),
        ref: n.dataset.ref, yt: n.dataset.yt, s: n.dataset.s, fp: "fp" in opts ? opts.fp : n.dataset.fp,
        was: orig || undefined,
      };
      Object.assign(entry, opts.extra || {});
      const box = wording || caption;
      if (box) {
        const v = box.value.trim();
        if ((f === "note" || f === "page") ? v : norm(v) !== norm(orig)) entry.text = v;
      }
      if (ask.value.trim()) entry.ask = ask.value.trim();
      if (rule.checked) entry.rule = true;
      if (remove && remove.checked) entry.remove = true;
      if (hero && hero.checked) entry.hero = true;
      if (start && start.value.trim() !== (start.dataset.orig || "")) entry.start = start.value.trim();
      if (end && end.value.trim() !== (end.dataset.orig || "")) entry.end = end.value.trim();
      if (f === "event") {
        const sel = panel.querySelector("select.hsf-tier");
        if (sel && sel.value !== "" && Number(sel.value) !== Number(sel.dataset.orig)) entry.tier = Number(sel.value);
      }
      if (add && add.value.trim()) {
        // Each new moment is its own entry.
        put({ key: `${ev}|add-moment|${Date.now()}`, ev, f: "add-moment", page: PAGE, label: LABELS["add-moment"],
              event: eventTitle(ev), add: add.value.trim(), source: source.value.trim() || undefined });
      }
      if (f === "section" && !entry.ask && !entry.rule) { closePanel(); renderAll(); return; }
      put(entry);
      closePanel();
      renderAll();
    };

    const buttons = h("div", { class: "hsf-buttons" },
      h("button", { type: "submit", class: "hsf-primary", text: "Save" }),
      h("button", { type: "button", text: "Cancel", onclick: () => { closePanel(); } }),
      find(key) ? h("button", { type: "button", class: "hsf-danger", text: "Undo my edit here", onclick: () => { drop(key); persist(); closePanel(); renderAll(); } }) : null);
    parts.push(buttons, h("p", { class: "hsf-hint", text: "Ctrl+Enter saves · Esc closes" }));

    panel = h("form", { class: "hsf-ui hsf-panel", onsubmit: ev2 => { ev2.preventDefault(); save(); } }, ...parts);
    panel.addEventListener("keydown", k => {
      if (k.key === "Enter" && (k.ctrlKey || k.metaKey)) { k.preventDefault(); save(); }
      if (k.key === "Escape") { k.preventDefault(); closePanel(); }
    });
    body.append(panel);
    // On a phone the panel covers the bottom of the screen: keep the piece in view above it.
    if (window.innerWidth <= 700 && n && n.getBoundingClientRect && n !== body) {
      const r = n.getBoundingClientRect();
      if (r.top < 0 || r.top > window.innerHeight * 0.2) window.scrollBy({ top: r.top - 8 });
    }
    const first = panel.querySelector("textarea, select, input");
    if (first) first.focus({ preventScroll: true });
  }

  // Move a picture or a moment one place: changes the page now and records the new order.
  function moveButtons(n, list) {
    const go = dir => {
      const parent = n.parentElement;
      const sel = list === "gallery" ? "[data-ref]" : "[data-f='moments']";
      const sibs = [...parent.querySelectorAll(`:scope > ${sel}`)];
      const i = sibs.indexOf(n), j = i + dir;
      if (j < 0 || j >= sibs.length) return;
      if (dir < 0) sibs[j].before(n); else sibs[j].after(n);
      const ev = evOf(n);
      const order = listOrder(parent), orig = origOrder.get(parent) || [];
      const key = `${ev}|${list === "gallery" ? "gallery" : "moments-order"}|`;
      if (order.join("\n") === orig.join("\n")) { drop(key); persist(); }
      else put({ key, ev, f: list === "gallery" ? "gallery" : "moments-order", page: PAGE, label: LABELS[list === "gallery" ? "gallery" : "moments-order"],
                 event: eventTitle(ev), order, was_order: orig });
      n.scrollIntoView({ block: "nearest" });
    };
    const back = list === "gallery" ? "◀ Move left" : "▲ Move up", fwd = list === "gallery" ? "Move right ▶" : "Move down ▼";
    return h("div", { class: "hsf-row" },
      h("button", { type: "button", text: back, onclick: () => go(-1) }),
      h("button", { type: "button", text: fwd, onclick: () => go(1) }),
      h("span", { class: "hsf-hint", text: "Moves now; saved in the tray." }));
  }

  function tierPicker(ev, e) {
    const art = document.querySelector(`article[data-ev="${CSS.escape(ev)}"][data-tier]`);
    const now = art ? Number(art.dataset.tier) : null;
    const sel = h("select", { class: "hsf-tier" }, TIERS.map(([v, l]) => h("option", { value: String(v), text: l + (v === now ? " (now)" : "") })));
    sel.value = String(e.tier != null ? e.tier : now);
    sel.dataset.orig = String(now);
    return field("Tier: where this event appears", sel, "Below 3 takes it off the web at the next build. Nothing is deleted.");
  }

  // ------------------------------------------------------------ event bar
  function renderEventBar() {
    const art = document.querySelector("article[data-ev][data-tier]");
    if (!art) return;
    let bar = art.querySelector(".hsf-evbar");
    if (!bar) {
      bar = h("div", { class: "hsf-ui hsf-evbar wrap" });
      const grid = art.querySelector(".event-grid");
      (grid || art.firstElementChild).before(bar);
    }
    const ev = art.dataset.ev;
    const e = find(`${ev}|event|`);
    const missing = ["goal", "cause", "meaning"].filter(f => !art.querySelector(`[data-f="${f}"]`));
    const notes = [];
    if (e && e.tier != null) notes.push(`tier ${art.dataset.tier} → ${e.tier} (pending)`);
    if (e && e.ask) notes.push("note for Claude");
    for (const c of showChanges ? CHANGES.filter(c => c.ev === ev && ["tier", "gallery", "video-order", "event"].includes(c.f)) : []) {
      notes.push(`${c.label} ${c.kind} this round (${c.by === "kalin" ? "you" : "Claude"}): ${short(c.old, 40)} → ${short(c.new, 40)}`);
    }
    bar.replaceChildren(
      h("strong", { text: "Edit · whole event" }),
      h("button", { type: "button", text: `Tier ${art.dataset.tier} / note for Claude…`, onclick: () => openEditor(bar, { f: "event", key: `${ev}|event|`, ev, orig: "", fp: undefined }) }),
      missing.length ? h("span", { class: "hsf-l", text: "Add:" }) : null,
      ...missing.map(f => h("button", { type: "button", text: LABELS[f], onclick: () => {
        // Show the empty section where it would go, then edit it there.
        put({ key: `${ev}|${f}|${EMPTY_FP}`, ev, f, page: PAGE, label: LABELS[f], event: eventTitle(ev), fp: EMPTY_FP, text: "" });
        renderAll();
        const p = art.querySelector(`[data-f="${f}"]`);
        if (p) { p.scrollIntoView({ block: "center" }); openEditor(p); }
      } })),
      notes.length ? h("span", { class: "hsf-evnotes", text: notes.join(" · ") }) : null);
  }

  // ------------------------------------------------------------ notes on anything
  let picking = false;
  const openNote = target => {
    const sel = cssPath(target);
    const snippet = short(target.textContent, 140);
    const key = `note|${PAGE}|${sel}`;
    const pseudo = target;
    openEditor(pseudo, { f: "note", key, ev: evOf(target), orig: "", label: `Note on: ${target.tagName.toLowerCase()} “${short(snippet, 50)}”`,
                         fp: undefined, extra: { selector: sel, snippet, element: target.tagName.toLowerCase(), ref: undefined } });
  };
  const openPageNote = () => openEditor(body, { f: "page", key: `page|${PAGE}|`, ev: null, orig: "", label: `Note on this page (${pageName(PAGE)})`, fp: undefined });

  // ------------------------------------------------------------ clicks
  document.addEventListener("click", e => {
    if (!body.classList.contains("hsf-on")) return;
    if (e.target.closest(".hsf-ui")) return;
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;              // links work as usual
    const added = e.target.closest("[data-hsf-add]");
    if (added) {
      e.preventDefault(); e.stopPropagation();
      const a = find(added.dataset.hsfAdd);
      if (!a) return;
      const text = prompt("Edit the new moment (empty removes it):", a.add);
      if (text === null) return;
      if (text.trim()) { a.add = text.trim(); persist(); } else { drop(a.key); persist(); }
      renderAll();
      return;
    }
    const n = e.target.closest("[data-f]");
    if (picking || e.altKey) {
      e.preventDefault(); e.stopPropagation();
      setPicking(false);
      if (n && !e.altKey) openEditor(n); else openNote(e.target);
      return;
    }
    if (!n) return;
    e.preventDefault(); e.stopPropagation();
    openEditor(n);
  }, true);
  document.addEventListener("mouseover", e => {
    if (!picking || e.target.closest(".hsf-ui")) return;
    document.querySelectorAll(".hsf-pickhover").forEach(x => x.classList.remove("hsf-pickhover"));
    e.target.classList.add("hsf-pickhover");
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") { if (picking) setPicking(false); else if (panel) closePanel(); }
  });
  const setPicking = v => {
    picking = v;
    body.classList.toggle("hsf-picking", v);
    if (!v) document.querySelectorAll(".hsf-pickhover").forEach(x => x.classList.remove("hsf-pickhover"));
    refreshTray();
  };

  // ------------------------------------------------------------ export
  const stamp = () => {
    const d = new Date(), p = x => String(x).padStart(2, "0");
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}`;
  };
  const KEEP = ["key", "ev", "event", "page", "f", "label", "ref", "yt", "s", "fp", "was", "text", "ask", "rule", "remove", "hero",
                "order", "was_order", "start", "end", "tier", "add", "source", "selector", "snippet", "element", "at"];
  const tidy = e => Object.fromEntries(KEEP.filter(k => e[k] !== undefined && e[k] !== null && e[k] !== "").map(k => [k, e[k]])
    .concat(e.text === "" ? [["text", ""]] : []));
  const batchJSON = () => {
    const head = { format: FORMAT, made: new Date().toISOString(), from: "pages", where: FILE ? "file" : location.origin + location.pathname.replace(/[^/]*$/, "") };
    const lines = data.edits.map(e => JSON.stringify(tidy(e)));
    return JSON.stringify(head).replace(/}$/, `,"edits":[\n${lines.join(",\n")}\n]}`);
  };
  const exportText = () => {
    const pages = new Set(data.edits.map(e => e.page));
    return `History of Spaceflight edits: ${data.edits.length} from ${pages.size} page${pages.size === 1 ? "" : "s"}, ${stamp()}. ` +
      `Claude: save this as a file and run scripts/apply_edits.py on it.\n${batchJSON()}\n`;
  };
  const copyText = async text => {
    try { await navigator.clipboard.writeText(text); return true; } catch { /* try the old way */ }
    const t = h("textarea", { class: "hsf-ui", style: "position:fixed;left:-9999px" });
    t.value = text;
    body.append(t);
    t.select();
    let ok = false;
    try { ok = document.execCommand("copy"); } catch { ok = false; }
    t.remove();
    return ok;
  };
  const afterSend = what => {
    if (!data.edits.length) return;
    if (confirm(`${what} ${data.edits.length} edit${data.edits.length === 1 ? "" : "s"}.\n\nClear the tray now? (Restore brings them back if you need them.)`)) {
      set(K.last, data);
      data = { edits: [] };
      persist();
      renderAll();
    }
  };
  const copyAll = async () => {
    if (!data.edits.length) { alert("The tray is empty."); return; }
    if (await copyText(exportText())) afterSend("Copied");
    else showList(true);
  };
  const saveFile = () => {
    if (!data.edits.length) { alert("The tray is empty."); return; }
    const blob = new Blob([batchJSON() + "\n"], { type: "application/json" });
    const a = h("a", { href: URL.createObjectURL(blob), download: `edits-${stamp()}.json` });
    body.append(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    afterSend("Saved");
  };

  // ------------------------------------------------------------ the list of edits
  const describe = e => {
    const bits = [];
    if (e.tier != null) bits.push(`tier → ${e.tier}`);
    if (e.remove) bits.push("remove");
    if (e.hero) bits.push("make main picture");
    if (e.order) bits.push("new order");
    if (e.start != null || e.end != null) bits.push(`times ${e.start || "–"} to ${e.end || "–"}`);
    if (e.add) bits.push(`add: “${short(e.add, 70)}”`);
    if (e.text != null) bits.push(`wording: “${short(e.text, 70)}”`);
    if (e.ask) bits.push(`ask: ${short(e.ask, 70)}`);
    if (e.rule) bits.push("make it a rule");
    return bits.join(" · ");
  };
  function showList(withText = false) {
    closePanel();
    const byPage = new Map();
    for (const e of data.edits) {
      if (!byPage.has(e.page)) byPage.set(e.page, []);
      byPage.get(e.page).push(e);
    }
    const last = get(K.last, null);
    const groups = [...byPage].map(([p, list]) => h("section", {},
      h("h4", {}, p === PAGE ? `${pageName(p)} (this page)` : h("a", { href: pageHref(p), text: pageName(p) })),
      h("ul", {}, list.map(e => h("li", {},
        h("strong", { text: e.label || e.f }), " ", e.f === "note" ? `“${short(e.snippet, 40)}” ` : "",
        h("span", { text: describe(e) }), " ",
        h("button", { type: "button", class: "hsf-x", title: "Remove from the tray", text: "×", onclick: () => { drop(e.key); persist(); renderAll(); showList(); } }))))));
    const text = withText ? area(exportText(), 10, "") : null;
    panel = h("div", { class: "hsf-ui hsf-panel hsf-list" },
      h("div", { class: "hsf-head" }, h("strong", { text: `Your edits (${data.edits.length})` })),
      storageOK ? null : h("p", { class: "hsf-warn", text: "This browser isn't keeping edits between pages here (it does on the live site, or from a local web server). Copy before you leave this page." }),
      withText ? h("p", { class: "hsf-warn", text: "Couldn't copy automatically: select all of this, copy it and paste it into the chat." }) : null,
      text,
      data.edits.length ? groups : h("p", { text: "Nothing yet. Click anything outlined on a page to edit it." }),
      h("div", { class: "hsf-buttons" },
        h("button", { type: "button", class: "hsf-primary", text: "Copy for Claude", onclick: copyAll }),
        h("button", { type: "button", text: "Save as file", onclick: saveFile }),
        h("button", { type: "button", text: "Show as text", onclick: () => showList(true) }),
        data.edits.length ? h("button", { type: "button", class: "hsf-danger", text: "Clear all", onclick: () => {
          if (confirm("Clear every edit from the tray? (Restore brings them back.)")) { set(K.last, data); data = { edits: [] }; persist(); renderAll(); showList(); }
        } }) : null,
        last && last.edits && last.edits.length ? h("button", { type: "button", text: `Restore last batch (${last.edits.length})`, onclick: () => {
          const keys = new Set(data.edits.map(e => e.key));
          data.edits = data.edits.concat(last.edits.filter(e => !keys.has(e.key)));
          persist(); renderAll(); showList();
        } }) : null,
        h("button", { type: "button", text: "Close", onclick: closePanel })));
    body.append(panel);
    if (text) { text.focus(); text.select(); }
  }

  function showChangesList() {
    closePanel();
    const meta = window.HSF_CHANGES;
    const byPage = new Map();
    for (const c of CHANGES) {
      const p = c.page == null ? "(not on the web)" : c.page;
      if (!byPage.has(p)) byPage.set(p, []);
      byPage.get(p).push(c);
    }
    const mine = CHANGES.filter(c => c.by === "kalin").length;
    panel = h("div", { class: "hsf-ui hsf-panel hsf-list" },
      h("div", { class: "hsf-head" }, h("strong", { text: `What changed this round (${CHANGES.length})` })),
      meta ? h("p", { class: "hsf-hint", text: `Round ${meta.round}, since commit ${meta.base}: ${mine} from your edits, ${CHANGES.length - mine} by Claude. Changed pieces are outlined in green; click one to see the old text.` }) : null,
      h("label", { class: "hsf-check" }, (() => { const c = h("input", { type: "checkbox" }); c.checked = showChanges; c.onchange = () => { showChanges = c.checked; set(K.changes, showChanges); renderAll(); }; return c; })(), " Highlight changes on the pages"),
      [...byPage].map(([p, list]) => h("section", {},
        h("h4", {}, p === PAGE ? `${pageName(p)} (this page)` : p.startsWith("(") ? p : h("a", { href: pageHref(p), text: `${short(list[0].event, 60)}` })),
        h("ul", {}, list.map(c => h("li", {},
          h("strong", { text: `${c.label}${c.what ? ` (${c.what})` : ""} ${c.kind}` }), ` · ${c.by === "kalin" ? "you" : "Claude"} · `,
          c.kind === "added" ? `“${short(c.new, 80)}”` : c.kind === "removed" ? `was “${short(c.old, 80)}”` : `“${short(c.old, 50)}” → “${short(c.new, 50)}”`))))),
      h("div", { class: "hsf-buttons" }, h("button", { type: "button", text: "Close", onclick: closePanel })));
    body.append(panel);
  }

  function showHelp() {
    closePanel();
    const li = t => h("li", { text: t });
    panel = h("div", { class: "hsf-ui hsf-panel hsf-list" },
      h("div", { class: "hsf-head" }, h("strong", { text: "Edit mode" })),
      h("ul", {},
        li("Click anything outlined to edit it: type your own wording, ask Claude for a change, or both."),
        li("Pictures: caption, remove, make main picture, move left or right. Videos: caption, start and stop times, remove. Moments: remove, move, and add new ones from the Moments heading."),
        li("The bar under the event's title sets its tier, takes a note about the whole event, and adds a missing section."),
        li("Note on… then click anything else (or Alt+click it) for a note on any part of any page, design included. Page note is for the page as a whole."),
        li("Yellow = your wording, blue = a note for Claude, red = to remove, green = changed in the current round."),
        li("Edits stay in this browser until you Copy them into a chat with Claude (or Save as file and push it to edits/ in the repo)."),
        li("Ctrl/Cmd-click follows a link as usual. E turns edit mode off and on; ?edit=off on the address turns it off.")),
      h("div", { class: "hsf-buttons" }, h("button", { type: "button", text: "Close", onclick: closePanel })));
    body.append(panel);
  }

  // ------------------------------------------------------------ the tray
  let tray = null;
  function refreshTray() {
    if (!tray) return;
    const keys = new Set(targets().map(keyOf));
    const here = data.edits.filter(e => e.page === PAGE || keys.has(e.key)).length;
    tray.querySelector(".hsf-count").textContent =
      `${data.edits.length} edit${data.edits.length === 1 ? "" : "s"}${data.edits.length ? ` (${here} here)` : ""}`;
    const ch = tray.querySelector("[data-a=changes]");
    ch.hidden = !CHANGES.length;
    ch.textContent = `What changed (${CHANGES.length})`;
    tray.querySelector("[data-a=note]").classList.toggle("hsf-active", picking);
    tray.querySelector("[data-a=note]").textContent = picking ? "Click something… (Esc)" : "Note on…";
  }
  function buildTray() {
    const b = (a, text, fn, title) => h("button", { type: "button", "data-a": a, text, title, onclick: fn });
    tray = h("div", { class: "hsf-ui hsf-tray", role: "region", "aria-label": "Edit mode" },
      h("strong", { text: "✎ Edit mode" }), h("span", { class: "hsf-count" }),
      b("list", "Edits", () => showList()),
      b("copy", "Copy for Claude", copyAll),
      b("note", "Note on…", () => setPicking(!picking), "Then click anything on the page"),
      b("page", "Page note", openPageNote),
      b("changes", "What changed", showChangesList),
      b("outlines", "Outlines", () => { const v = !body.classList.contains("hsf-outlines"); body.classList.toggle("hsf-outlines", v); set(K.outlines, v); }),
      b("help", "?", showHelp, "How edit mode works"),
      b("exit", "Exit", () => window.HSF_EDIT_TOGGLE()));
    body.append(tray);
  }

  // ------------------------------------------------------------ start
  const css = h("link", { rel: "stylesheet", href: ASSETS + "edit.css" });
  document.head.append(css);
  body.classList.add("hsf-on");
  if (get(K.outlines, true)) body.classList.add("hsf-outlines");
  buildTray();
  renderAll();
  loadChanges();
  // site.js calls this when E is pressed while edit mode is on.
  window.HSF_EDIT_TOGGLE = () => { try { localStorage.setItem(K.on, "0"); } catch { /* */ } location.reload(); };
})();
