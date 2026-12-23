// "Suggest an edit" for readers (Kalin, 2026-12-22; scripts/take_part.py).
//
// site.js loads this when a reader presses "Suggest an edit" on an event page, or opens one with
// ?suggest on its address. Every piece of the page's text gets an Edit button. Editing one opens a
// panel with the words to change, why, and a source; Continue opens the Google Form (site.yaml,
// feedback_form) in a new tab with all of it filled in, and the reader presses Submit there.
// Nothing here changes the site, sends anything by itself, or is stored.
//
// This isn't edit.js, Kalin's own edit mode (?edit). They share the data-f marks on the pages.
// The message ends with a [ref: ...] line naming the piece and its fingerprint (data-fp), so the
// weekly feedback check (docs/automation/feedback.md) can find exactly what was meant.
(() => {
  "use strict";
  const holder = document.getElementById("suggest-config");
  const article = document.querySelector("article[data-ev]");
  if (!holder || !article) { window.HSF_SUGGEST = () => {}; return; }
  const CONFIG = JSON.parse(holder.textContent);

  // The pieces a reader can edit: [name, is it text to reword?]. The rest get "What should change?".
  const PIECES = {
    title: ["Title", true], teaser: ["Opening", true], summary: ["Summary", true], goal: ["What they wanted", true],
    cause: ["What went wrong", true], meaning: ["Why it mattered", true], craft: ["Craft", true], people: ["People", true],
    date: ["Date", true], moments: ["Moment", true], quote: ["Quote", false], image: ["Picture", false],
    film: ["Film", false], video: ["Video", false], doc: ["Link", false], source: ["Source", false],
  };
  // Browsers and Google both cope with addresses this long. Past it, the message is copied instead.
  const LONGEST = 7000;

  const h = (tag, attrs = {}, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
      else if (k === "text") n.textContent = v;
      else n.setAttribute(k, v === true ? "" : v);
    }
    n.append(...kids.flat().filter(k => k != null && k !== false));
    return n;
  };
  const tidy = s => String(s || "").replace(/\s+/g, " ").trim();
  // "It's" typed on a keyboard is the same word as the page's curly "It’s".
  const same = (a, b) => [a, b].map(s => tidy(s).replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"')).reduce((x, y) => x === y);
  const labelled = (text, hint, input) => h("label", {}, text, hint ? h("span", { text: ` ${hint}` }) : null, input);

  let on = false, bar = null, panel = null, now = null, back = null;
  const pieces = new Map();       // element -> { f, name, words, text }

  // The words of a piece: a caption for a picture, film or video, otherwise its text.
  const wordsOf = (n, f) => {
    const t = f === "image" || f === "film" ? n.querySelector(".caption") : f === "video" ? n.querySelector(".watch-caption") : n;
    return t ? tidy(t.textContent) : "";
  };

  // ------------------------------------------------------------ the panel
  const closePanel = () => {
    if (!panel) return;
    panel.remove();
    panel = null;
    if (now) now.classList.remove("sg-now");
    now = null;
    if (back && back.isConnected) back.focus({ preventScroll: true });
    back = null;
  };
  const openPanel = (title, ...body) => {
    const from = document.activeElement;
    closePanel();
    back = from && from !== document.body ? from : null;
    panel = h("div", { class: "sg-panel", role: "dialog", "aria-labelledby": "sg-title" },
      h("h2", { id: "sg-title", tabindex: "-1", text: title }),
      h("button", { class: "sg-close", type: "button", "aria-label": "Close", onclick: closePanel }), ...body);
    panel.querySelector(".sg-close").innerHTML =
      '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>';
    document.body.append(panel);
  };

  const formURL = (kind, text, source) => {
    const q = new URLSearchParams({ usp: "pp_url" });
    const add = (name, value) => { if (CONFIG.entries[name] && value) q.set(CONFIG.entries[name], value); };
    add("page", CONFIG.page);
    add("kind", CONFIG.kinds[kind]);
    add("text", text);
    add("source", source);
    return `${CONFIG.form}?${q}`;
  };

  // Open the filled-in form, then say what's left to do: only Submit, in the form, sends it.
  const send = async (form, kind, text, source) => {
    let url = formURL(kind, text, source);
    const long = url.length > LONGEST;
    if (long) url = formURL(kind, "", source.length < 1000 ? source : "");
    const link = h("a", { class: "btn", href: url, target: "_blank", rel: "noopener", text: long ? "Open the form" : "Open the form again" });
    const done = h("div", { class: "sg-done" });
    let copied = false;
    if (long) { try { await navigator.clipboard.writeText(text); copied = true; } catch { /* shown below to copy by hand */ } }
    else link.click();
    done.append(
      h("p", { text: long
        ? `Your suggestion is too long to fill in for you. ${copied ? "We’ve copied it" : "Copy it from the box below"}: open the form, paste it under “Tell us more”, and press Submit.`
        : "The form is open in a new tab with your suggestion in it. Look it over there and press Submit. It isn’t sent until you do." }));
    if (long && !copied) { const t = h("textarea", { rows: "8", readonly: true, "aria-label": "Your suggestion" }); t.value = text; done.append(t); }
    done.append(h("div", { class: "sg-actions" }, link,
      h("button", { class: "btn", type: "button", text: "Change it", onclick: () => { done.remove(); form.hidden = false; title.textContent = was; form.querySelector("textarea, input").focus(); } }),
      h("button", { class: "btn", type: "button", text: "Done", onclick: closePanel })));
    if (!form.isConnected) return;             // the panel was closed meanwhile
    form.hidden = true;
    const title = panel.querySelector("#sg-title"), was = title.textContent;
    title.textContent = "One more step";
    form.after(done);
    title.focus({ preventScroll: true });
  };

  // `fields` are [key, label, hint, "area" | "url" | "line", starting value]; `compose` turns the
  // answers into { kind, text, source }, or { problem } when something is still missing.
  const openForm = (title, intro, fields, compose) => {
    const inputs = {};
    const problem = h("p", { class: "sg-problem", role: "alert", hidden: true });
    const form = h("form", { novalidate: true },
      intro ? h("p", { text: intro }) : null,
      fields.map(([key, label, hint, kind, value]) => {
        const input = kind === "area" ? h("textarea", { rows: String(Math.min(9, Math.max(3, Math.ceil((value || "").length / 40) + 1))) })
          : h("input", { type: "text", inputmode: kind === "url" ? "url" : null, autocomplete: "off" });
        input.value = value || "";
        inputs[key] = input;
        return labelled(label, hint, input);
      }),
      problem,
      h("div", { class: "sg-actions" },
        h("button", { class: "btn primary", type: "submit", text: "Continue" }),
        h("button", { class: "btn", type: "button", text: "Cancel", onclick: closePanel })),
      h("p", { class: "sg-small", text: "Continue opens our form with this filled in. Please use your own words. What you write joins the site’s text in the public domain (CC0), free for anyone to use." }));
    form.addEventListener("input", () => { problem.hidden = true; });
    form.addEventListener("submit", e => {
      e.preventDefault();
      const answers = Object.fromEntries(Object.entries(inputs).map(([k, i]) => [k, i.value.trim()]));
      const out = compose(answers);
      problem.hidden = !out.problem;
      if (out.problem) { problem.textContent = out.problem; return; }
      send(form, out.kind, out.text, out.source || "");
    });
    openPanel(title, form);
    Object.values(inputs)[0].focus({ preventScroll: true });
  };

  // ------------------------------------------------------------ what can be suggested
  const SOURCE = ["source", "Where can we check it?", "A link, if you have one", "url"];
  const join = parts => parts.filter(Boolean).join("\n\n");

  const editPiece = n => {
    const { f, name, words, text } = pieces.get(n);
    const ref = `[ref: ${[f, n.dataset.ref || n.dataset.yt, n.dataset.fp].filter(Boolean).join(" ")}]`;
    const said = words ? `Now: “${words}”` : "";
    if (text) {
      openForm(name, "Change the words below however you like.", [
        ["wording", "Your wording", "", "area", words],
        ["why", "Why?", "Optional", "area", ""],
        SOURCE,
      ], a => {
        const changed = !same(a.wording, words);
        if (!changed && !a.why) return { problem: "Change the wording, or tell us what’s wrong with it." };
        return { kind: "wording", source: a.source, text: join([`Suggested edit: ${name}`, said,
          changed && (a.wording ? `Suggested: “${tidy(a.wording)}”` : "Suggested: take this out"), a.why && `Why: ${a.why}`, ref]) };
      });
    } else {
      openForm(name, words ? `“${words}”` : "", [
        ["change", "What should change?", "", "area", ""],
        SOURCE,
      ], a => a.change
        ? { kind: f === "source" || f === "quote" ? "wrong" : "picture", source: a.source, text: join([`Suggested edit: ${name}`, said, a.change, ref]) }
        : { problem: "Tell us what should change." });
    }
    now = n;
    n.classList.add("sg-now");
    // On a phone the panel covers the lower part of the screen: keep the piece in view above it.
    if (matchMedia("(max-width: 760px)").matches) {
      scrollBy({ top: n.getBoundingClientRect().top - 12, behavior: "instant" });
    }
  };
  const addFact = () => openForm("Add a fact or a story",
    "What should this page say that it doesn’t? Small human details are welcome: what someone said, a mistake, who noticed first.", [
      ["add", "Your fact or story", "", "area", ""],
      ["source", "Where can we check it?", "A link, a book, or “I was there”", "line"],
    ], a => a.add ? { kind: "fact", source: a.source, text: join(["New fact or story", a.add]) } : { problem: "Write your fact or story first." });
  const addPicture = () => openForm("Suggest a picture",
    "We’re especially short of pictures of people: crews, engineers, families, crowds.", [
      ["link", "Link to the picture", "The page it’s on is best", "url"],
      ["shows", "Who or what does it show?", "", "area", ""],
      ["credit", "Who took it, and is it free to use?", "If you know", "line"],
    ], a => a.link
      ? { kind: "picture", source: a.link, text: join(["Suggested picture", `Link: ${a.link}`, a.shows && `Shows: ${a.shows}`, a.credit && `Credit and license: ${a.credit}`]) }
      : { problem: "Paste a link to the picture. If it isn’t online, use “Add a fact or story” to tell us about it." });

  // ------------------------------------------------------------ on and off
  const onClick = e => {
    if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || !e.target.closest) return;
    const n = e.target.closest("[data-sg]");
    if (!n) return;
    e.preventDefault();                          // a picture's or a source's own link waits until this is over
    e.stopPropagation();
    if (String(getSelection()) && !e.target.closest(".sg-edit")) return;     // selecting text to copy
    editPiece(n);
  };
  const onKey = e => {
    if (e.key !== "Escape") return;
    if (panel) closePanel(); else stop();
  };
  const stop = () => {
    closePanel();
    on = false;
    for (const n of pieces.keys()) { n.removeAttribute("data-sg"); n.querySelectorAll(".sg-edit").forEach(b => b.remove()); }
    pieces.clear();
    document.body.classList.remove("sg-on");
    document.removeEventListener("click", onClick, true);
    document.removeEventListener("keydown", onKey);
    bar.remove();
    const btn = document.querySelector("[data-suggest]");
    if (btn) btn.focus({ preventScroll: true });
  };
  const begin = () => {
    on = true;
    for (const n of article.querySelectorAll("[data-f]")) {
      const known = PIECES[n.dataset.f];
      if (!known) continue;
      pieces.set(n, { f: n.dataset.f, name: known[0], text: known[1], words: wordsOf(n, n.dataset.f) });
      n.dataset.sg = "";
      const edit = h("button", { class: "sg-edit", type: "button", "aria-label": `Edit: ${known[0]}`, text: "Edit" });
      (n.querySelector("figcaption") || n).append(edit);
    }
    document.body.classList.add("sg-on");
    document.addEventListener("click", onClick, true);
    document.addEventListener("keydown", onKey);
    bar = h("div", { class: "sg-bar", role: "region", "aria-label": "Suggest an edit" },
      h("p", { role: "status", text: "Pick anything on the page to suggest a change." }),
      h("button", { class: "btn", type: "button", text: "Add a fact or story", onclick: addFact }),
      h("button", { class: "btn", type: "button", text: "Add a picture", onclick: addPicture }),
      h("button", { class: "btn", type: "button", text: "Stop editing", onclick: stop }));
    document.body.append(bar);
  };

  let styled = null;
  const styles = () => styled || (styled = new Promise(done => {
    const link = h("link", { rel: "stylesheet", href: document.querySelector('script[src*="suggest.js"]').src.replace(/suggest\.js/, "suggest.css"), onload: done, onerror: done });
    document.head.append(link);
  }));

  window.HSF_SUGGEST = async what => {
    // Kalin's edit mode makes the same pieces clickable; one at a time.
    if (window.HSF_EDIT && document.body.classList.contains("hsf-on")) { alert("Edit mode is on. Press E to leave it first."); return; }
    await styles();
    if (!on) begin();
    if (what === "picture") addPicture();
    else if (what === "fact") addFact();
    else if (article.getBoundingClientRect().bottom < innerHeight * 1.5) article.scrollIntoView({ block: "start" });
  };
})();
