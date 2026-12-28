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
      place: el.dataset.place.split(" "), kind: el.dataset.kind, hard: "hard" in el.dataset,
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
    && (!pick("kind") || x.kind === pick("kind")) && !(x.hard && filters.elements.hard.checked);
  const filtered = () => !!topic || filters.elements.hard.checked || all("select", filters).some(el => el.value);

  function filter() {
    for (const b of all("[data-topic]", filters)) {
      const n = questions.filter(x => fits(x, true) && (!b.dataset.topic || x.topic === b.dataset.topic)).length;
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
      if (!night.length) return makeNight();
      drawNight();
    }
  }

  function remember() {
    const q = new URLSearchParams();
    if (view !== "play") q.set("view", view);
    if (topic) q.set("topic", topic);
    for (const el of all("select", filters)) if (el.value) q.set(el.name, el.value);
    if (filters.elements.hard.checked) q.set("hard", 1);
    const hash = q.toString();
    history.replaceState(null, "", location.pathname + location.search + (hash ? "#" + hash : ""));
  }

  all("[data-view]", root).forEach(b => b.addEventListener("click", () => { show(b.dataset.view); remember(); }));
  const changed = () => { filter(); remember(); start(); view === "night" ? makeNight() : stale = true; };
  all("[data-topic]", filters).forEach(b => b.addEventListener("click", () => { topic = b.dataset.topic; changed(); }));
  filters.addEventListener("change", changed);
  filters.addEventListener("submit", ev => ev.preventDefault());

  // ---------------------------------------------------------------- Play
  let game;

  function start(ids) {
    const pool = ids ? ids.map(id => byId.get(id)) : questions.filter(x => fits(x));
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
  // they stay whatever the settings say. Every setting and filter takes effect at once (Kalin,
  // 2026-12-27: it looked broken when they waited for a button), keeping the questions that still fit.
  const clean = rounds => (rounds || []).map(r => ({ name: String(r.name), tie: !!r.tie, ids: (r.ids || []).filter(id => byId.has(id)) })).filter(r => r.ids.length);
  let night = clean(kept.night), edited = false, stale = false;
  // edited: a round is short because the reader took a question out. stale: the filters changed in
  // another view, while looking for a question to add, say; the rounds wait for a change here.
  const picks = new Set((kept.picks || []).filter(id => byId.has(id)));
  const inNight = x => night.some(r => r.ids.includes(x.id));
  const onlyPicks = () => night.length && night.every(r => r.ids.every(id => picks.has(id)));
  const say = text => { $("night-status").textContent = text; };
  const MIN_PICS = 4;
  const canPic = questions.filter(x => x.kind === "picture").length >= MIN_PICS;
  $("pics-row").hidden = !canPic;
  const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;

  const SETTINGS = ["rounds", "each", "style", "tie", "pics"];
  const setting = n => { const el = maker.elements[n]; return el.type === "checkbox" ? el.checked : el.value; };

  function saveNight() {
    kept.night = night;
    kept.picks = [...picks];
    kept.form = Object.fromEntries(SETTINGS.map(n => [n, setting(n)]));
    keep();
    markAdded();
  }
  function remove(x) {
    for (const r of night) r.ids = r.ids.filter(id => id !== x.id);
    night = night.filter(r => r.ids.length);
    picks.delete(x.id);
  }
  const byLevel = list => [...list].sort((a, b) => LEVEL[a.level] - LEVEL[b.level]);
  // Fill `have` up to n from the pool, or cut it down to n (picks last), aiming for about a quarter
  // easy, half medium and a quarter hard, then whatever is left if a level runs out.
  function fill(have, pool, n) {
    const mine = have.filter(x => picks.has(x.id)), out = [...mine];
    const want = { easy: Math.round(n / 4), hard: Math.round(n / 4) };
    want.medium = n - want.easy - want.hard;
    const bag = [...have.filter(x => !picks.has(x.id)), ...shuffle(pool)];
    for (const x of bag) if (out.length < n && out.filter(y => y.level === x.level).length < want[x.level]) out.push(x);
    for (const x of bag) if (out.length < n && !out.includes(x)) out.push(x);
    return out;
  }
  // What a round is, from what's in it. Rounds the reader renamed keep their names.
  const kindOf = r => {
    const xs = r.ids.map(id => byId.get(id));
    return r.tie ? "tie" : xs.length > 1 && xs.every(x => x.pic) ? "pics" : xs.length > 1 && new Set(xs.map(x => x.topic)).size === 1 ? "topic" : "mix";
  };
  const NAMES = new Set(["Picture round", "Tiebreaker", ...questions.map(x => x.topicName)]);
  const named = r => r && !NAMES.has(r.name) && !/^Round \d+$/.test(r.name) && r.name.trim() ? r.name : "";

  function makeNight(fresh) {
    edited = stale = false;
    const f = maker.elements, rounds = +f.rounds.value, each = +f.each.value, byTopic = f.style.value === "topic";
    const old = night.map(r => ({ ...r, kind: kindOf(r), xs: r.ids.map(id => byId.get(id)).filter(x => picks.has(x.id) || (!fresh && fits(x))) }));
    const ready = shuffle(questions.filter(x => fits(x)));
    const used = new Set(picks);
    const free = test => ready.filter(x => !used.has(x.id) && test(x));
    const claim = xs => { xs.forEach(x => used.add(x.id)); return xs; };

    let tie = null;
    const oldTie = old.find(r => r.tie);
    if (f.tie.checked) {
      tie = oldTie?.xs[0] || (() => {
        const close = free(x => x.kind === "closest");
        return close.find(x => !old.some(r => r.xs.includes(x))) || close[0];
      })();
      if (tie) { claim([tie]); for (const r of old) r.xs = r.xs.filter(x => x !== tie); }
    }

    const plan = Array.from({ length: rounds }, () => ({ xs: [] }));
    let open = plan;
    if (canPic && f.pics.checked) {
      const was = old.find(r => r.kind === "pics"), have = was?.xs || [], more = free(x => x.pic && !have.includes(x));
      if (have.length + more.length >= MIN_PICS) {
        const spot = plan[Math.min(rounds - 1, Math.floor(rounds / 2))];
        Object.assign(spot, { name: named(was) || "Picture round", xs: claim(fill(have, more, each)), done: true });
        open = plan.filter(r => r !== spot);
      }
    }

    // Each round starts from the one it was, if that was the same kind of round.
    const before = old.filter(r => r.kind === (byTopic ? "topic" : "mix") && r.xs.length);
    if (byTopic) {
      const count = new Map();
      for (const x of free(x => !x.pic)) count.set(x.topic, (count.get(x.topic) || 0) + 1);
      const topics = shuffle([...count].filter(([, n]) => n >= Math.min(5, each)).map(([t]) => t));
      const keepers = before.map(r => r.xs[0].topic).filter((t, i, a) => topics.includes(t) && a.indexOf(t) === i);
      const order = [...keepers, ...topics.filter(t => !keepers.includes(t))];
      open.forEach((r, i) => {
        if (!order[i]) return;
        const was = before.find(b => b.xs[0].topic === order[i]);
        Object.assign(r, { topic: order[i], xs: was?.xs || [], name: named(was) });
      });
    } else open.forEach((r, i) => { if (before[i]) Object.assign(r, { xs: before[i].xs, name: named(before[i]) }); });

    // Picks whose round is gone find a new one: their topic's, or the emptiest.
    const placed = new Set(plan.flatMap(r => r.xs));
    for (const id of picks) {
      const x = byId.get(id);
      if (placed.has(x) || x === tie || !plan.length) continue;
      const to = open.find(r => r.topic === x.topic) || [...(open.length ? open : plan)].sort((a, b) => a.xs.length - b.xs.length)[0];
      to.xs = [...to.xs, x];
    }

    const mixed = open.filter(r => !r.topic), taken = new Set(open.map(r => r.topic).filter(Boolean));
    for (const r of open.filter(r => r.topic)) r.xs = claim(fill(r.xs, free(x => !x.pic && x.topic === r.topic && !r.xs.includes(x)), each));
    // A host can't read a picture out loud, so mixed rounds have none, unless picked by hand.
    // Rounds left without a topic of their own mix the topics no other round is using.
    const mixPool = free(x => !x.pic && !taken.has(x.topic));
    const total = new Set([...mixPool, ...mixed.flatMap(r => r.xs)]).size;
    const share = mixed.length ? Math.min(each, Math.max(1, Math.floor(total / mixed.length))) : 0;
    for (const r of mixed) { r.xs = fill(r.xs.filter(x => !taken.has(x.topic) || picks.has(x.id)), [], share); claim(r.xs); }
    for (const r of mixed) r.xs = claim(fill(r.xs, free(x => !x.pic && !taken.has(x.topic)), share));

    night = plan.map((r, i) => ({ name: r.name || (r.topic ? r.xs[0]?.topicName : `Round ${i + 1}`), ids: byLevel(r.xs).map(x => x.id) })).filter(r => r.ids.length);
    if (tie) night.push({ name: named(oldTie) || "Tiebreaker", ids: [tie.id], tie: true });
    saveNight();
    drawNight();
  }

  // Set the form to the rounds it starts with, from last time or from a link, so changing one setting
  // doesn't change the others too.
  function matchForm(saved) {
    if (saved) {
      for (const n of SETTINGS) { const el = maker.elements[n]; if (n in saved) el[el.type === "checkbox" ? "checked" : "value"] = saved[n]; }
      return;
    }
    const f = maker.elements, main = night.filter(r => !r.tie), kinds = main.map(kindOf);
    const longest = Math.max(0, ...main.map(r => r.ids.length)), sizes = [...f.each.options].map(o => +o.value);
    if (main.length) f.rounds.value = Math.min(main.length, f.rounds.options.length);
    f.each.value = sizes.find(n => n >= longest) || sizes[sizes.length - 1];
    f.tie.checked = night.length > main.length;
    f.pics.checked = kinds.includes("pics");
    f.style.value = kinds.includes("topic") ? "topic" : "mix";
  }

  function tell() {
    const f = maker.elements, main = night.filter(r => !r.tie), n = main.reduce((t, r) => t + r.ids.length, 0);
    if (!night.length) return say("No questions fit. Try fewer filters.");
    if (onlyPicks()) return say(`${plural(n, "question")} you picked. “All new questions” fills in the rest around ${n === 1 ? "it" : "them"}.`);
    const short = main.length < +f.rounds.value || main.some(r => r.ids.length < +f.each.value);
    say(`${plural(main.length, "round")}, ${plural(n, "question")}${night.length > main.length ? " and a tiebreaker" : ""}.`
      + (short && !edited && !stale ? ` There aren’t enough to fill every round.${filtered() ? " Fewer filters would help." : ""}` : "") + (stale ? " Made before you changed the filters above." : ""));
  }

  function drawNight() {
    const link = (text, label, run) => make("button", { type: "button", className: "tv-link", textContent: text, ariaLabel: label, onclick: run });
    tell();
    $("rounds").replaceChildren(...night.map(r => {
      const name = make("input", { value: r.name, maxLength: 60, ariaLabel: "Name of this round" });
      name.addEventListener("input", () => { r.name = name.value; saveNight(); });
      return make("section", { className: "tv-round" }, name, make("ol", {}, ...r.ids.map(id => {
        const x = byId.get(id);
        return make("li", {}, x.pic && picture(x), make("p", { className: "q", textContent: x.q }),
          make("p", { className: "a" }, make("b", { textContent: x.a }), ` · ${x.level[0].toUpperCase()}${x.level.slice(1)}`),
          make("p", { className: "do" }, link("Swap", `Swap this question: ${x.q}`, () => swap(r, x)), link("Remove", `Remove this question: ${x.q}`, () => { remove(x); edited = true; saveNight(); drawNight(); })));
      })));
    }));
  }
  function swap(r, x) {
    const used = new Set(night.flatMap(y => y.ids));
    let pool = questions.filter(y => !used.has(y.id) && fits(y) && (r.tie ? y.kind === "closest" : !y.pic === !x.pic));
    const same = f => { const p = pool.filter(f); if (p.length) pool = p; };
    if (new Set(r.ids.map(id => byId.get(id).topic)).size === 1 && r.ids.length > 1) same(y => y.topic === x.topic);
    same(y => y.level === x.level);
    if (!pool.length) return say("There’s nothing left to swap it for.");
    r.ids[r.ids.indexOf(x.id)] = shuffle(pool)[0].id;
    picks.delete(x.id);
    saveNight();
    drawNight();
  }
  maker.addEventListener("submit", ev => { ev.preventDefault(); makeNight(true); });
  maker.addEventListener("change", () => makeNight());
  $("to-rounds").addEventListener("click", () => $("rounds").scrollIntoView());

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
  // Clean up at the next touch or key, not on afterprint: Android can still be laying out the sheet then.
  const printed = () => { document.body.classList.remove("printing"); document.title = pageTitle; };
  for (const type of ["pointerdown", "keydown"]) addEventListener(type, printed, true);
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
    filters.elements.hard.checked = q.get("hard") === "1";
    const sent = [...q].filter(([k]) => k === "r" || k === "tie").map(([k, v]) => { const [name, ...ids] = v.split("~"); return { name, ids, tie: k === "tie" }; });
    if (sent.length) { night = clean(sent); picks.clear(); stale = false; matchForm(); saveNight(); }
    start();
    show(one ? "list" : ["list", "night"].includes(q.get("view")) ? q.get("view") : "play");
    if (sent.length) remember();          // the rounds are kept now; the long address isn't needed
    if (one) { one.el.open = true; one.el.scrollIntoView(); }
  }
  all(".js-only", root).forEach(el => { el.hidden = false; });
  if (kept.form || night.length && !onlyPicks()) matchForm(kept.form);
  markAdded();
  recall();
  addEventListener("hashchange", recall);
}
