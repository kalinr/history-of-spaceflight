// The trivia page (Kalin, 2026-12-27; scripts/trivia.py): plays the questions one at a time, filters
// the list, and makes rounds for a trivia night to print or save. The questions come from the list
// in the page itself (.tq); there's no other copy. The address after the # holds the view, the
// filters and the rounds, so a link opens the same thing on another computer.
{
  const $ = id => document.getElementById(id);
  const all = (sel, el = document) => [...el.querySelectorAll(sel)];
  const root = $("trivia"), list = $("list"), filters = $("filters"), card = $("card"), maker = $("maker"), print = $("print");
  const config = JSON.parse($("trivia-config").textContent);
  const make = (tag, props = {}, ...kids) => {
    const el = Object.assign(document.createElement(tag), props);
    el.append(...kids.filter(k => k != null && k !== false));
    return el;
  };
  const LEVEL = { easy: 0, medium: 1, hard: 2 };

  // ---------------------------------------------------------------- the questions
  const questions = all(".tq", list).map(el => {
    const text = sel => el.querySelector(sel)?.textContent.trim() || "";
    return { el, id: el.dataset.id, topic: el.dataset.topic, level: el.dataset.level, era: el.dataset.era,
      place: el.dataset.place.split(" "), kind: el.dataset.kind, loss: "loss" in el.dataset,
      q: text(".tq-q"), a: text(".tq-a"), ok: text(".tq-ok"), s: text(".tq-s"), credit: text(".tq-c"),
      pic: el.querySelector(".tq-pic"), topicName: text(".tq-m").split(" · ")[1] };
  });
  const byId = new Map(questions.map(x => [x.id, x]));
  const shuffle = a => {
    a = [...a];
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  };
  const picture = x => {
    const el = x.pic.cloneNode(true);
    el.querySelector("img").loading = "eager";
    return el;
  };

  // Kept in this browser only: the rounds, and which questions have been played.
  const KEY = "spaceflight-trivia";
  let kept = {};
  try { kept = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { /* private window, or blocked */ }
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(kept)); } catch { /* fine without */ } };
  const seen = new Set(kept.seen || []);

  // ---------------------------------------------------------------- filters and views
  let view = "play", topic = "";
  const pick = name => filters.elements[name]?.value || "";
  const fits = (x, anyTopic) => (anyTopic || !topic || x.topic === topic) && (!pick("level") || x.level === pick("level"))
    && (!pick("era") || x.era === pick("era")) && (!pick("place") || x.place.includes(pick("place")))
    && (!pick("kind") || x.kind === pick("kind"));
  // Questions about a death are in the list, but never come up by chance.
  const usable = x => view === "list" || !x.loss;

  function filter() {
    for (const b of all("[data-topic]", filters)) {
      const n = questions.filter(x => usable(x) && fits(x, true) && (!b.dataset.topic || x.topic === b.dataset.topic)).length;
      b.querySelector("span").textContent = n;
      b.setAttribute("aria-pressed", b.dataset.topic === topic);
      b.disabled = !n && b.dataset.topic !== topic;
    }
    let shown = 0;
    for (const x of questions) {
      const yes = fits(x);
      x.el.hidden = !yes;
      shown += yes;
    }
    $("list-count").textContent = shown ? `${shown} question${shown === 1 ? "" : "s"}` : "No questions fit. Try fewer filters.";
  }

  function show(next) {
    view = next;
    for (const b of all("[data-view]", root)) b.setAttribute("aria-pressed", b.dataset.view === view);
    // the question comes first in Play; elsewhere the filters do
    $("play").hidden = view !== "play";
    view === "play" ? $("play").after(filters) : root.querySelector(".tv-tabs").after(filters);
    $("night").hidden = view !== "night";
    $("listbar").hidden = list.hidden = view !== "list";
    filter();
    if (view === "night") {
      if (!night.length) return newNight();
      drawNight();
      const few = night.every(r => r.ids.every(id => picks.has(id)));
      say(few ? "These are the ones you picked. “Make new rounds” fills in the rest around them." : "");
    }
  }

  function remember() {
    const q = new URLSearchParams();
    if (view !== "play") q.set("view", view);
    if (topic) q.set("topic", topic);
    for (const el of all("select", filters)) if (el.value) q.set(el.name, el.value);
    const hash = q.toString();
    history.replaceState(null, "", location.pathname + location.search + (hash ? "#" + hash : ""));
  }

  all("[data-view]", root).forEach(b => b.addEventListener("click", () => { show(b.dataset.view); remember(); }));
  const changed = () => { filter(); remember(); start(); };
  all("[data-topic]", filters).forEach(b => b.addEventListener("click", () => { topic = b.dataset.topic; changed(); }));
  filters.addEventListener("change", changed);
  filters.addEventListener("submit", ev => ev.preventDefault());

  // ---------------------------------------------------------------- Play
  let game;

  function start(ids) {
    const pool = ids ? ids.map(id => byId.get(id)) : questions.filter(x => !x.loss && fits(x));
    // ones this browser hasn't played yet come first
    const order = ids ? shuffle(pool) : [...shuffle(pool.filter(x => !seen.has(x.id))), ...shuffle(pool.filter(x => seen.has(x.id)))];
    game = { order, i: 0, right: 0, missed: [], open: false };
    draw();
  }

  function draw(focus) {
    const x = game.order[game.i], done = game.right + game.missed.length;
    card.classList.toggle("tv-end", !x);
    $("again").hidden = !done || !x;
    $("score").textContent = !x ? "" : `Question ${game.i + 1} of ${game.order.length}` + (done ? ` · ${game.right} right, ${game.missed.length} missed` : "");
    const btn = (text, run, main) => make("button", { type: "button", className: "btn" + (main ? " primary" : ""), textContent: text, onclick: run });
    if (!x) {
      card.replaceChildren(...(game.order.length ? [
        make("h2", { textContent: done ? `${game.right} out of ${done}` : "That’s all of them" }),
        make("p", { textContent: done && !game.missed.length ? "A perfect flight." : "That’s every question that fits. Pick another topic, or go again." }),
        make("p", { className: "actions" }, game.missed.length ? btn("Try the ones I missed", () => start([...game.missed]), true) : null,
          btn("Start over", () => start(), !game.missed.length)),
      ] : [make("p", { textContent: "No questions fit. Try fewer filters." })]));
    } else {
      const answer = game.open && make("div", { className: "tq-ans" }, make("p", { className: "tq-a", textContent: x.a }),
        x.ok && make("p", { className: "tq-ok", textContent: x.ok }), make("p", { className: "tq-s", textContent: x.s }), x.el.querySelector(".tq-e").cloneNode(true));
      card.replaceChildren(...[
        make("p", { className: "tq-m", textContent: x.el.querySelector(".tq-m").textContent }),
        x.pic && picture(x),
        make("p", { className: "tq-q", textContent: x.q }),
        answer,
        make("p", { className: "actions" }, ...(game.open
          ? [btn("I got it", () => score(true), true), btn("I missed it", () => score(false))]
          : [btn("Show the answer", reveal, true), btn("Skip", () => next())])),
      ].filter(Boolean));
      if (game.open) answer.setAttribute("role", "status");
    }
    if (focus) card.querySelector(".actions .btn")?.focus({ preventScroll: true });
  }
  function reveal() {
    game.open = true;
    seen.add(game.order[game.i].id);
    kept.seen = [...seen];
    keep();
    draw(true);
    // on a phone the answer can open below the screen
    card.querySelector(".actions").scrollIntoView({ block: "nearest" });
  }
  function next() {
    game.i++;
    game.open = false;
    draw(true);
    if (card.getBoundingClientRect().top < 0) card.scrollIntoView({ block: "start" });
  }
  function score(yes) {
    yes ? game.right++ : game.missed.push(game.order[game.i].id);
    next();
  }
  $("again").addEventListener("click", () => start());
  document.addEventListener("keydown", ev => {
    if (view !== "play" || ev.ctrlKey || ev.metaKey || ev.altKey || !game?.order[game.i]) return;
    if (ev.target.closest("input, select, textarea, a, summary, .masthead, .tv-tabs, .tv-topics")) return;
    const key = ev.key.toLowerCase();
    if (!game.open && key === " " && !ev.target.closest("button")) { ev.preventDefault(); reveal(); }
    else if (game.open && (key === "y" || key === "n")) { ev.preventDefault(); score(key === "y"); }
  });

  // ---------------------------------------------------------------- the list
  const showAll = $("show-all");
  showAll.addEventListener("click", () => {
    const open = showAll.getAttribute("aria-pressed") !== "true";
    showAll.setAttribute("aria-pressed", open);
    showAll.textContent = open ? "Hide all answers" : "Show all answers";
    for (const x of questions) x.el.open = open;
  });
  for (const x of questions) {
    x.add = make("button", { type: "button", className: "btn tq-add", onclick: () => {
      if (inNight(x)) remove(x);
      else {
        if (!night.length) night.push({ name: "Round 1", ids: [] });
        night[night.length - 1].ids.push(x.id);
        picks.add(x.id);
      }
      saveNight();
    } });
    x.el.querySelector(".tq-ans").append(x.add);
  }
  const markAdded = () => {
    for (const x of questions) {
      const yes = inNight(x);
      x.add.textContent = yes ? "In your trivia night. Take it out" : "Add to my trivia night";
      x.add.setAttribute("aria-pressed", !!yes);
    }
  };

  // ---------------------------------------------------------------- Trivia night
  // night: [{ name, ids }]; the tiebreaker is a round with tie: true. picks: chosen by hand, so
  // "Make new rounds" keeps them.
  const clean = rounds => (rounds || []).map(r => ({ name: String(r.name), tie: !!r.tie, ids: (r.ids || []).filter(id => byId.has(id)) })).filter(r => r.ids.length);
  let night = clean(kept.night);
  const picks = new Set((kept.picks || []).filter(id => byId.has(id)));
  const inNight = x => night.some(r => r.ids.includes(x.id));
  const say = text => { $("night-status").textContent = text; };
  const MIN_PICS = 4;
  const canPic = questions.filter(x => x.kind === "picture" && !x.loss).length >= MIN_PICS;
  $("pics-row").hidden = !canPic;

  function saveNight() {
    kept.night = night;
    kept.picks = [...picks];
    keep();
    markAdded();
  }
  function remove(x) {
    for (const r of night) r.ids = r.ids.filter(id => id !== x.id);
    night = night.filter(r => r.ids.length);
    picks.delete(x.id);
  }
  const byLevel = ids => [...ids].sort((a, b) => LEVEL[byId.get(a).level] - LEVEL[byId.get(b).level]);
  // n questions with a spread of difficulty: about a quarter easy, half medium, a quarter hard,
  // then whatever is left if a level runs out.
  function take(pool, n) {
    const bag = shuffle(pool), out = [];
    const want = { easy: Math.round(n / 4), hard: Math.round(n / 4) };
    want.medium = n - want.easy - want.hard;
    for (const level of ["easy", "hard", "medium"]) out.push(...bag.filter(x => x.level === level).slice(0, want[level]));
    for (const x of bag) if (out.length < n && !out.includes(x)) out.push(x);
    return out.slice(0, n).map(x => x.id);
  }

  function newNight() {
    const f = maker.elements, rounds = +f.rounds.value, each = +f.each.value;
    const chosen = shuffle([...picks]).map(id => byId.get(id));
    const fit = questions.filter(x => !x.loss && fits(x) && !picks.has(x.id));
    let pool = fit.filter(x => x.kind !== "picture");      // a host can't read a picture out loud
    night = [];
    let tie = null;
    if (f.tie.checked) {
      tie = shuffle(pool.filter(x => x.kind === "closest"))[0];
      pool = pool.filter(x => x !== tie);
    }
    const plan = Array.from({ length: rounds }, (_, i) => ({ name: `Round ${i + 1}`, ids: [], from: null }));
    if (canPic && f.pics.checked) {
      const pics = shuffle(fit.filter(x => x.kind === "picture"));
      if (pics.length >= MIN_PICS) {
        const r = plan[Math.min(rounds - 1, Math.floor(rounds / 2))];
        Object.assign(r, { name: "Picture round", ids: pics.slice(0, each).map(x => x.id), full: true });
      }
    }
    if (f.style.value === "topic") {
      const groups = new Map();
      for (const x of pool) groups.set(x.topic, [...(groups.get(x.topic) || []), x]);
      const big = shuffle([...groups.values()].filter(g => g.length >= Math.min(5, each)));
      for (const r of plan) if (!r.full && big.length) { r.from = big.pop(); r.name = r.from[0].topicName; }
      // rounds without a topic of their own mix the topics no other round is using
      const taken = new Set(plan.filter(r => r.from).map(r => r.from[0].topic));
      pool = pool.filter(x => !taken.has(x.topic));
    }
    const open = plan.filter(r => !r.full);
    chosen.forEach((x, i) => { if (open.length) open[i % open.length].ids.push(x.id); });
    const mixed = open.filter(r => !r.from);
    const share = mixed.length ? Math.floor((pool.length + mixed.reduce((n, r) => n + r.ids.length, 0)) / mixed.length) : 0;
    for (const r of open) {
      const need = (r.from ? each : Math.min(each, Math.max(share, 1))) - r.ids.length;
      if (need > 0) r.ids.push(...take(r.from || pool, need));
      if (!r.from) pool = pool.filter(x => !r.ids.includes(x.id));
    }
    for (const r of plan) r.ids = byLevel(r.ids);
    night = plan.filter(r => r.ids.length).map(({ name, ids }) => ({ name, ids }));
    if (tie) night.push({ name: "Tiebreaker", ids: [tie.id], tie: true });
    const real = night.filter(r => !r.tie);
    const short = real.length < rounds || real.some(r => r.ids.length < each);
    say(!real.length ? "No questions fit. Try fewer filters." : short ? "There aren’t enough questions for all of that, so some rounds are short." + (topic || all("select", filters).some(s => s.value) ? " Fewer filters would help." : "") : "");
    saveNight();
    drawNight();
  }

  function drawNight() {
    const link = (text, label, run) => make("button", { type: "button", className: "tv-link", textContent: text, ariaLabel: label, onclick: run });
    $("rounds").replaceChildren(...night.map(r => {
      const name = make("input", { value: r.name, maxLength: 60, ariaLabel: "Name of this round" });
      name.addEventListener("input", () => { r.name = name.value; saveNight(); });
      return make("section", { className: "tv-round" }, name, make("ol", {}, ...r.ids.map(id => {
        const x = byId.get(id);
        return make("li", {}, x.pic && picture(x), make("p", { className: "q", textContent: x.q }),
          make("p", { className: "a" }, make("b", { textContent: x.a }), ` · ${x.level[0].toUpperCase()}${x.level.slice(1)}`),
          make("p", { className: "do" }, link("Swap", `Swap this question: ${x.q}`, () => swap(r, x)), link("Remove", `Remove this question: ${x.q}`, () => { remove(x); saveNight(); drawNight(); })));
      })));
    }));
  }
  function swap(r, x) {
    const used = new Set(night.flatMap(y => y.ids));
    let pool = questions.filter(y => !y.loss && !used.has(y.id) && fits(y) && (r.tie ? y.kind === "closest" : (y.kind === "picture") === (x.kind === "picture")));
    const same = f => { const p = pool.filter(f); if (p.length) pool = p; };
    if (new Set(r.ids.map(id => byId.get(id).topic)).size === 1 && r.ids.length > 1) same(y => y.topic === x.topic);
    same(y => y.level === x.level);
    if (!pool.length) return say("There’s nothing left to swap it for.");
    r.ids[r.ids.indexOf(x.id)] = shuffle(pool)[0].id;
    picks.delete(x.id);
    say("");
    saveNight();
    drawNight();
  }
  maker.addEventListener("submit", ev => { ev.preventDefault(); newNight(); });

  // ---------------------------------------------------------------- paper and text
  const listed = () => [{ name: "", ids: questions.filter(x => fits(x)).map(x => x.id) }];
  const count = rounds => rounds.reduce((n, r) => n + r.ids.length, 0);

  function sheet(rounds, kind) {
    const isNight = !!rounds[0]?.name, host = kind === "host";
    const title = !isNight ? "Space trivia" : host ? "Space trivia: host’s sheet" : kind === "blank" ? "Space trivia: answers" : "Space trivia: questions";
    print.className = `tv-print ${kind}${isNight ? " rounds" : ""}`;
    const head = [make("h1", { textContent: title }), make("p", { className: "sub", textContent: `From ${config.name}, ${config.site.replace(/^https?:\/\//, "").replace(/\/$/, "")}` })];
    const pics = r => r.ids.length > 2 && r.ids.every(id => byId.get(id).pic);
    const body = rounds.map(r => make("section", { className: r.tie ? "tie" : pics(r) ? "pics" : "" },
      kind === "blank" && make("p", { className: "team" }, make("span", { textContent: "Team" }), make("span", { textContent: "Score" })),
      r.name && make("h2", { textContent: r.name }),
      make("ol", {}, ...r.ids.map(id => {
        const x = byId.get(id);
        if (kind === "blank") return make("li");
        return make("li", {}, x.pic && picture(x), make("p", { className: "q", textContent: x.q }),
          host && make("p", { className: "a", textContent: x.a }), host && x.ok && make("p", { className: "ok", textContent: x.ok }),
          host && make("p", { className: "s", textContent: x.s }), host && x.credit && make("p", { className: "c", textContent: x.credit }));
      }))));
    print.replaceChildren(...(kind === "blank" ? [] : head), ...body);
    return title;
  }
  const pageTitle = document.title;
  addEventListener("afterprint", () => { document.body.classList.remove("printing"); document.title = pageTitle; });
  async function paper(rounds, kind) {
    if (!count(rounds)) return;
    document.title = sheet(rounds, kind).replace(":", "");      // browsers suggest it as the PDF's name
    document.body.classList.add("printing");
    await Promise.all(all("img", print).map(i => i.decode().catch(() => {})));
    window.print();
  }
  function save(rounds, name) {
    if (!count(rounds)) return;
    const lines = ["SPACE TRIVIA", `From ${config.name}, ${config.site}`, ""];
    for (const r of rounds) {
      if (r.name) lines.push("", r.name.toUpperCase(), "");
      r.ids.forEach((id, i) => {
        const x = byId.get(id);
        lines.push(`${i + 1}. ${x.q}`);
        if (x.pic) lines.push(`   Picture: ${x.pic.querySelector("img").src}`);
        lines.push(`   Answer: ${x.a}`);
        if (x.ok) lines.push(`   (${x.ok})`);
        lines.push(`   ${x.s}`, "");
      });
    }
    // the mark at the start tells Windows it's UTF-8, or the accents come out wrong
    const url = URL.createObjectURL(new Blob(["\ufeff" + lines.join("\r\n")], { type: "text/plain;charset=utf-8" }));
    make("a", { href: url, download: name }).click();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
  }
  all("[data-print]", root).forEach(b => b.addEventListener("click", () => paper(night, b.dataset.print)));
  all("[data-list]", root).forEach(b => b.addEventListener("click", () => paper(listed(), b.dataset.list)));
  $("night-text").addEventListener("click", () => save(night, "space-trivia-night.txt"));
  $("list-text").addEventListener("click", () => save(listed(), "space-trivia.txt"));
  $("night-link").addEventListener("click", async ev => {
    const q = new URLSearchParams({ view: "night" }), b = ev.currentTarget, before = "Copy a link to these rounds";
    for (const r of night) q.append(r.tie ? "tie" : "r", [r.name.replace(/~/g, "-"), ...r.ids].join("~"));
    const url = location.origin + location.pathname + "#" + q;
    try { await navigator.clipboard.writeText(url); b.textContent = "Copied"; setTimeout(() => { b.textContent = before; }, 2000); }
    catch { prompt("Copy this link:", url); }
  });

  // ---------------------------------------------------------------- start
  function recall() {
    const q = new URLSearchParams(location.hash.slice(1));
    const one = location.hash.startsWith("#q-") && byId.get(location.hash.slice(3));   // a link to one question
    topic = all("[data-topic]", filters).some(b => b.dataset.topic === q.get("topic")) ? q.get("topic") : "";
    for (const el of all("select", filters)) { el.value = q.get(el.name) || ""; if (el.selectedIndex < 0) el.value = ""; }
    const sent = [...q].filter(([k]) => k === "r" || k === "tie").map(([k, v]) => { const [name, ...ids] = v.split("~"); return { name, ids, tie: k === "tie" }; });
    if (sent.length) { night = clean(sent); picks.clear(); saveNight(); }
    start();
    show(one ? "list" : ["list", "night"].includes(q.get("view")) ? q.get("view") : "play");
    if (sent.length) remember();          // the rounds are kept now; the long address isn't needed
    if (one) { one.el.open = true; one.el.scrollIntoView(); }
  }
  all(".js-only", root).forEach(el => { el.hidden = false; });
  markAdded();
  recall();
  addEventListener("hashchange", recall);
}
