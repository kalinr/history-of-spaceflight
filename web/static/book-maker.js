// History of Spaceflight: the builder on /book/ (Kalin, 2026-12-26; scripts/book_maker.py).
// Everything ends up as a recipe: the form writes one, an AI's answer is one, and book-layout.js
// turns it into pages. The PDF is the browser's own "Save as PDF" of those pages.
{
  const $ = id => document.getElementById(id);
  const cfg = JSON.parse($("maker-config").textContent), P = cfg.prompt;
  const form = $("maker"), f = form.elements, shelf = $("pages"), bench = $("bench");
  const status = $("maker-status"), problems = $("problems"), save = $("save"), list = $("pick-list");
  const root = "../";
  let data = null, byId = null, recipe = null, run = 0, busy = false;
  document.querySelectorAll(".js-only").forEach(n => { n.hidden = false; });

  const fill = (t, v) => t.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : m));
  const say = t => { status.textContent = t; };

  // ---------------------------------------------------------------- choosing events

  // The biggest stories first, and an even spread through time among equals.
  const choose = (ids, n) => {
    let left = ids.map(i => byId.get(i)).filter(e => e && !(f.hard.checked && e.hard));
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
  const setOf = id => data.sets.find(s => s.id === id) || data.sets[0];
  const ticked = () => [...list.querySelectorAll("input:checked")].map(i => i.value);
  const tick = ids => {
    const on = new Set(ids);
    list.querySelectorAll("input").forEach(i => { i.checked = on.has(i.value); });
  };
  const fromSet = () => tick(choose(setOf(f.set.value).ids, +f.count.value || 9999));
  // A title goes with the set until someone writes their own
  let given = f.title.value;
  const name = title => { if (!f.title.value.trim() || f.title.value === given) f.title.value = given = title; };
  const setName = () => f.set.selectedOptions[0].textContent.replace(/ \(\d+\)$/, "");

  const setTitle = () => cfg.titles[f.set.value] || (f.set.value === "all" ? "History of Spaceflight" : setName().replace(/ \(.*\)$/, ""));

  const fromForm = () => ({
    title: f.title.value.trim() || setTitle(), subtitle: f.subtitle.value.trim(), dedication: f.dedication.value.trim(),
    paper: f.paper.value, words: f.words.value, sell: f.sell.checked, contents: f.contents.checked, codes: f.codes.checked, events: ticked(),
  });

  // ---------------------------------------------------------------- an AI's recipe

  // People paste the whole answer, code fences and all, and some apps curl the quotes.
  const parse = raw => {
    const a = raw.indexOf("{"), b = raw.lastIndexOf("}");
    if (a < 0 || b < a) throw new Error("There’s no recipe in that. It starts with { and ends with }.");
    const body = raw.slice(a, b + 1);
    for (const t of [body, body.replace(/,\s*([}\]])/g, "$1"), body.replace(/[“”]/g, '"').replace(/,\s*([}\]])/g, "$1")]) {
      try { return JSON.parse(t); } catch { /* try the next repair */ }
    }
    throw new Error("The recipe is cut off or has a mistake in it. Ask your AI to give you the whole recipe again.");
  };

  const str = (v, max) => (typeof v === "string" || typeof v === "number" ? String(v).slice(0, max) : undefined);
  const clean = r => {
    if (!Array.isArray(r.events)) throw new Error("The recipe has no list of events. Ask your AI to try again.");
    const lost = [], events = [];
    for (const i of r.events.slice(0, 500)) {
      const o = typeof i === "string" ? { id: i } : i && typeof i === "object" ? i : {};
      if (o.chapter) { events.push({ chapter: str(o.chapter, 120), text: str(o.text, 600) }); continue; }
      const id = str(o.id, 200)?.trim();
      // A near miss on an id is settled by its date, when only one event has it
      const near = id && !byId.has(id) ? data.events.filter(e => /^\d{4}-\d\d-\d\d/.test(id) && e.id.startsWith(id.slice(0, 10))) : [];
      const real = byId.has(id) ? id : near.length === 1 ? near[0].id : null;
      if (!real) { if (id) lost.push(id); continue; }
      events.push({ id: real, title: str(o.title, 200), text: str(o.text, 3000), note: str(o.note, 400), ...([1, 2].includes(o.pages) ? { pages: o.pages } : {}) });
    }
    if (!events.some(e => e.id)) throw new Error("None of the events in that recipe are on the timeline. Ask your AI to copy each id exactly from the list.");
    return { recipe: { title: str(r.title, 120) || "History of Spaceflight", subtitle: str(r.subtitle, 160), dedication: str(r.dedication, 500), cover: str(r.cover, 200),
      paper: r.paper in BookLayout.PAPERS ? r.paper : "letter", words: r.words === "short" ? "short" : "full", sell: r.sell === true, contents: r.contents !== false, codes: r.codes !== false, events }, lost };
  };

  const load = raw => {
    const { recipe: r, lost } = clean(typeof raw === "string" ? parse(raw) : raw);
    f.title.value = r.title; f.subtitle.value = r.subtitle || ""; f.dedication.value = r.dedication || "";
    f.paper.value = r.paper; f.words.value = r.words; f.sell.checked = r.sell; f.contents.checked = r.contents; f.codes.checked = r.codes;
    tick(r.events.map(e => e.id));
    return build(r, lost.length ? [`Not on the timeline, so left out: ${lost.join(", ")}`] : []);
  };

  // ---------------------------------------------------------------- making the pages

  const build = async (r, notes = []) => {
    const mine = ++run;
    recipe = r; busy = true; save.disabled = true;
    problems.replaceChildren();
    if (!r.events.length) { shelf.replaceChildren(); say("No events chosen yet."); busy = false; return null; }
    say("Laying out the pages…");
    await Promise.all(["600 20pt Jost", "400 12pt Jost", "12pt 'Source Serif 4'", "italic 12pt 'Source Serif 4'"].map(t => document.fonts.load(t)));
    if (mine !== run) return null;
    const made = await BookLayout.make(r, data.events, bench, { root, site: cfg.site, covers: cfg.covers, stopped: () => mine !== run,
      progress: (n, of) => mine === run && say(`Laying out the pages… ${n} of ${of}`) });
    if (!made || mine !== run) return null;
    const [w, h] = BookLayout.PAPERS[r.paper];
    shelf.style.setProperty("--bk-w", w + "in");
    shelf.style.setProperty("--bk-h", h + "in");
    shelf.replaceChildren(...bench.children);
    document.getElementById("page-size").textContent = `@media print { @page { size: ${[w, h].join("in ")}in; margin: 0; } }`;
    say(`${made.stories} event${made.stories === 1 ? "" : "s"}, ${made.pages} pages`);
    problems.replaceChildren(...[...notes, ...made.problems].map(t => Object.assign(document.createElement("p"), { textContent: t })));
    busy = false; save.disabled = false;
    return made;
  };

  // The preview uses small copies; the PDF gets the large ones.
  const sharpen = async () => {
    const pics = [...shelf.querySelectorAll("img[data-full]")];
    let n = 0;
    await Promise.all(pics.map(async i => {
      i.loading = "eager";
      i.src = i.dataset.full;
      delete i.dataset.full;
      await i.decode().catch(() => {});
      say(`Getting the pictures at full size… ${++n} of ${pics.length}`);
    }));
  };

  save.addEventListener("click", async () => {
    if (busy) return;
    const before = status.textContent, name = document.title;
    save.disabled = true;
    await sharpen();
    say(before); save.disabled = false;
    document.title = recipe.title;          // the PDF's file name
    window.addEventListener("afterprint", () => { document.title = name; }, { once: true });
    window.print();
  });

  $("view").addEventListener("click", e => {
    const large = shelf.dataset.view !== "large";
    shelf.dataset.view = large ? "large" : "";
    e.target.textContent = large ? "Smaller pages" : "Larger pages";
  });

  // ---------------------------------------------------------------- the prompt

  const prompt = () => {
    const on = new Set(ticked()), all = new Set(setOf(f.set.value).ids);
    // The whole set, for the AI to choose from, and anything added by hand
    const evs = data.events.filter(e => on.has(e.id) || (all.has(e.id) && !(f.hard.checked && e.hard)));
    const detail = evs.length <= 70;        // enough to reword from; a long list gets the short line only
    const v = { make_url: cfg.make_url, site: cfg.site, repo: cfg.repo, set: setName(), count: evs.length };
    const line = e => {
      const rows = [`${e.id} | ${[e.d, e.y].filter(Boolean).join(" ")} | ${e.title}`, `  ${e.teaser}`];
      if (detail && e.goal) rows.push(`  ${e.heads.goal}: ${e.goal}`);
      if (detail && e.moments) rows.push(`  Also: ${e.moments[0]}`);
      return rows.join("\n");
    };
    return [P.intro, "How I'd like you to work:\n" + P.steps.map((s, i) => `${i + 1}. ${fill(s, v)}`).join("\n"),
      P.recipe_heading + "\n" + P.recipe.trimEnd(), P.rules.map(r => "- " + r).join("\n"), fill(P.more, v),
      fill(P.list_heading, v), evs.map(line).join("\n\n")].join("\n\n") + "\n";
  };
  const showPrompt = () => {
    const box = $("prompt");
    box.value = prompt();
    $("prompt-meta").textContent = `About ${(Math.round(box.value.split(/\s+/).length / 100) * 100).toLocaleString()} words, from: ${setName()}`;
  };

  $("paste-go").addEventListener("click", async () => {
    const out = $("paste-status");
    try {
      out.textContent = "";
      const going = load($("paste").value);
      $("bar").scrollIntoView();
      await going;
    } catch (err) { out.textContent = err.message; }
  });

  // ---------------------------------------------------------------- start

  let wait = 0;
  const again = () => { clearTimeout(wait); wait = setTimeout(() => build(fromForm()), 250); };
  form.addEventListener("submit", e => e.preventDefault());
  form.addEventListener("change", e => {
    if (!data || e.target.type === "search") return;
    if (["set", "count", "hard"].includes(e.target.name)) {
      if (e.target.name === "set") name(setTitle());
      fromSet();
    }
    if (["set", "count", "hard"].includes(e.target.name) || list.contains(e.target)) showPrompt();
    // Words from an AI's recipe stay when only the look or the title changes
    if (recipe?.events.some(x => x.text != null || x.chapter || x.title || x.note) && ["title", "subtitle", "dedication", "paper", "words", "sell", "contents", "codes"].includes(e.target.name)) {
      const next = { ...fromForm(), cover: recipe.cover, events: recipe.events };
      clearTimeout(wait); wait = setTimeout(() => build(next), 250);
    } else again();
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

  fetch("events.json").then(r => (r.ok ? r.json() : Promise.reject(new Error(r.status)))).then(async j => {
    data = j;
    byId = new Map(j.events.map(e => [e.id, e]));
    list.replaceChildren(...j.events.map(e => {
      const l = document.createElement("label"), i = document.createElement("input"), s = document.createElement("span");
      l.className = "check"; i.type = "checkbox"; i.value = e.id; s.textContent = `${e.y}: ${e.title}`;
      l.append(i, s);
      return l;
    }), Object.assign(document.createElement("p"), { className: "pick-none", hidden: true, textContent: "No events match." }));
    const ask = new URLSearchParams(location.search), set = ask.get("set"), count = ask.get("count");
    if (set && [...f.set.options].some(o => o.value === set)) { f.set.value = set; name(setTitle()); }
    if (count && [...f.count.options].some(o => o.value === count)) f.count.value = count;
    fromSet();
    showPrompt();
    window.BookMaker = { load };            // for book/make.py
    if (!ask.has("wait")) await build(fromForm());
  }).catch(err => {
    console.error(err);
    say(location.protocol === "file:" ? "Opened from disk, the browser won't load the events. Open this page from the website instead." : "Couldn't load the events. Try reloading the page.");
  });
}
