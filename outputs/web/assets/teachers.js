// History of Spaceflight: the teacher pages (scripts/teachers.py).
// Card pictures load straight away, not lazily: a lazy image that hasn't scrolled into view can
// print as a blank box. Copy and download buttons,
// printing one part of a page, the lesson builder and the printable cards. Without this
// script the pages still work: the prompt boxes hold a ready prompt, and everything prints.
{
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  // Fill {name} placeholders from an object, leaving unknown ones alone (as teachers.py does).
  const fill = (t, v) => t.replace(/\{(\w+)\}/g, (m, k) => (k in v ? v[k] : m));
  const joinList = a => a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1];
  const words = t => (t.match(/\S+/g) || []).length;

  // ---------------------------------------------------------------- copy, download, print

  const say = (btn, text) => {
    const out = btn.closest(".actions")?.querySelector(".copied");
    if (!out) return;
    out.textContent = text;
    clearTimeout(out._t);
    out._t = setTimeout(() => { out.textContent = ""; }, 4000);
  };

  document.addEventListener("click", async e => {
    const copy = e.target.closest("[data-copy]");
    if (copy) {
      const box = document.getElementById(copy.dataset.copy);
      try {
        await navigator.clipboard.writeText(box.value);
      } catch {
        box.focus(); box.select(); document.execCommand("copy");   // older browsers
      }
      say(copy, "Copied. Now paste it into your AI app.");
      return;
    }
    const dl = e.target.closest("[data-download]");
    if (dl) {
      const box = document.getElementById(dl.dataset.download);
      const url = URL.createObjectURL(new Blob([box.value], { type: "text/plain;charset=utf-8" }));
      const a = Object.assign(document.createElement("a"), { href: url, download: dl.dataset.filename || "prompt.txt" });
      document.body.append(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      say(dl, `Saved as ${a.download}, usually in your Downloads folder.`);
      return;
    }
    const pr = e.target.closest("[data-print]");
    if (pr) {
      // Print one part of the page: mark it (and the printables inside it); CSS hides the rest.
      const target = document.getElementById(pr.dataset.print);
      if (!target) return;
      const marked = [target, ...$$(".printable", target)];
      marked.forEach(el => el.classList.add("print-target"));
      document.body.classList.add("print-one");
      document.body.dataset.printing = pr.dataset.print;
      const done = () => {
        marked.forEach(el => el.classList.remove("print-target"));
        document.body.classList.remove("print-one");
        delete document.body.dataset.printing;
        window.removeEventListener("afterprint", done);
      };
      window.addEventListener("afterprint", done);
      window.print();
    }
  });

  // ---------------------------------------------------------------- the lesson builder

  const cfgEl = document.getElementById("builder-config");
  const form = document.getElementById("builder");
  if (cfgEl && form) {
    const cfg = JSON.parse(cfgEl.textContent);
    const P = cfg.prompts;
    const f = form.elements;
    const out = document.getElementById("prompt");
    const meta = document.getElementById("prompt-meta");
    const note = document.getElementById("attach-note");
    const step = document.getElementById("attach-step");
    form.hidden = false;

    // The events' text, loaded once, when the builder first needs it (or comes into view).
    let events = null, loading = null;
    const load = () => loading ||= fetch(cfg.data)
      .then(r => (r.ok ? r.json() : Promise.reject(new Error(r.status))))
      .then(j => { events = j.events; })
      .catch(() => { events = false; });

    const matches = (setId, e) => {
      const [kind, value] = setId.split(":");
      if (kind === "decade") return e.decade === value;
      if (kind === "thread") return e.threads.includes(value);
      if (kind === "cause") return e.cause;
      if (kind === "book") return e.book;
      return true;
    };

    const applyIdea = id => {
      const idea = cfg.ideas.find(i => i.id === id);
      if (idea?.set) f.set.value = idea.set;
    };

    let turn = 0;
    const render = async () => {
      const mine = ++turn;
      const idea = cfg.ideas.find(i => i.id === f.idea.value);
      const setId = f.set.value;
      const set = cfg.sets.find(s => s.id === setId);
      const csv = idea?.attach === "events.csv";
      let all = !csv && setId === "all";
      let chosen = [];
      if (!csv && !all) {
        meta.textContent = "Loading the events…";
        await load();
        if (mine !== turn) return;            // a newer choice came in while loading
        if (events === false) {
          meta.textContent = "Couldn't load the events here, so this prompt uses the whole timeline as a file.";
          all = true;
        } else {
          chosen = events.filter(e => matches(setId, e));
          if (f.book.checked) chosen = chosen.filter(e => e.book);
          if (f.hard.checked) chosen = chosen.filter(e => !e.notes.length);
        }
      }
      const attach = csv || all;

      const about = [], missing = [];
      for (const k of ["grade", "subject", "time"]) {
        if (f[k].value) about.push(fill(P.class_lines[k], { value: f[k].value }));
        else missing.push(P.ask_missing_names[k]);
      }
      if (idea) about.push(fill(P.class_lines.idea, { name: idea.name, brief: idea.brief }));
      const values = {
        where: attach ? P.where_attached : P.where_below,
        ask_missing: missing.length ? fill(P.ask_missing, { list: joinList(missing) }) : "",
        hard_line: !attach && f.hard.checked ? P.hard_line : "",
      };
      const parts = [P.intro];
      if (csv) parts.push(P.attach_csv_line);
      else if (all) parts.push(P.attach_line);
      if (about.length) parts.push(P.class_heading + "\n" + about.map(l => "- " + l).join("\n"));
      parts.push(P.steps_heading + "\n" + P.steps.map((s, i) => `${i + 1}. ${fill(s, values)}`).join("\n"));
      if (!attach) {
        let name = set ? set.name : "a selection";
        if (f.book.checked && setId !== "book") name += ", biggest moments only";
        if (f.hard.checked) name += ", without content notes";
        const detail = f.detail.value === "short" ? "short" : "full";
        parts.push(fill(P.timeline_heading, { set: name, count: chosen.length, site: cfg.site }) + "\n\n" +
          chosen.map(e => e[detail]).join("\n\n"));
      }
      out.value = parts.join("\n\n") + "\n";

      // The note above the box: which file to attach, if any.
      const file = csv ? cfg.files.csv : all ? cfg.files.all : null;
      note.hidden = step.hidden = !file;
      if (file) {
        note.innerHTML = `This prompt goes with ${csv ? "a spreadsheet of the timeline" : "the whole timeline"}, as a file. ` +
          `First <a href="${esc(file.href)}" download>download it</a> (${esc(file.name)}), then attach it in your AI app along with the prompt.`;
      }
      const n = words(out.value);
      let m = `About ${n.toLocaleString()} words`;
      if (!attach) m += ` · ${chosen.length} event${chosen.length === 1 ? "" : "s"}`;
      if (!attach && !chosen.length) m = "No events match these choices. Choose another set, or untick a box.";
      else if (n > 25000) m += ". That's long: some free AI apps cut off messages this size. Try the short version or fewer events, or download it and attach the file.";
      if (events !== false || attach) meta.textContent = m;
    };

    form.addEventListener("change", e => {
      if (e.target.name === "idea") applyIdea(e.target.value);
      render();
    });
    // "Build it with AI" on each idea: choose it here instead of reloading the page.
    for (const a of $$("a[data-idea]")) {
      a.addEventListener("click", ev => {
        ev.preventDefault();
        f.idea.value = a.dataset.idea;
        applyIdea(a.dataset.idea);
        history.replaceState(null, "", `?idea=${encodeURIComponent(a.dataset.idea)}#build`);
        document.getElementById("build").scrollIntoView();
        render();
      });
    }
    const pre = new URLSearchParams(location.search).get("idea");
    if (pre && cfg.ideas.some(i => i.id === pre)) { f.idea.value = pre; applyIdea(pre); }
    // The builder starts on a decade, whose text has to be loaded, so build the first prompt
    // only when the builder comes near the screen: most visits never scroll that far.
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver(es => { if (es.some(x => x.isIntersecting)) { io.disconnect(); render(); } },
        { rootMargin: "400px" });
      io.observe(form);
    } else {
      render();
    }
  }

  // ---------------------------------------------------------------- printable cards

  const cardsEl = document.getElementById("cards");
  const cardForm = document.getElementById("card-form");
  if (cardsEl && cardForm) {
    const f = cardForm.elements;
    const status = document.getElementById("card-status");
    const root = cardsEl.dataset.root || "";
    let data = null;
    cardForm.hidden = false;

    const matches = (setId, e) => {
      const [kind, value] = setId.split(":");
      if (kind === "decade") return e.decade === value;
      if (kind === "thread") return e.threads.includes(value);
      if (kind === "cause") return Boolean(e.cause);
      if (kind === "book") return e.book;
      return true;
    };

    const card = (e, show, hideDate) => {
      const parts = [];
      if (show.has("picture") && e.image) {
        parts.push(`<figure class="card-pic"><img src="${esc(root + e.image.src)}" alt="${esc(e.image.caption)}"` +
          (e.image.width ? ` width="${e.image.width}" height="${e.image.height}"` : "") + ` decoding="async">` +
          `<figcaption>${esc((e.image.credit || "").replace(/\.$/, ""))}. ${esc(e.image.license)}.</figcaption></figure>`);
      }
      if (!hideDate) parts.push(`<p class="card-date">${esc(e.date_text)}</p>`);
      if (show.has("actors") && e.actors.length) {
        parts.push(`<span class="actors">` + e.actors.map(a =>
          `<span class="actor">${a.flag ? `<img class="flag" src="${esc(root + a.flag)}" alt="" height="18">` : ""}` +
          `<span class="nation">${esc(a.name)}</span>${a.org ? `<span class="org">${esc(a.org)}</span>` : ""}</span>`).join("") + `</span>`);
      }
      parts.push(`<h3>${esc(e.title)}</h3>`);
      if (show.has("teaser")) parts.push(`<p>${esc(e.teaser)}</p>`);
      if (show.has("goal") && e.goal) parts.push(`<p class="card-label">What they wanted</p><p>${esc(e.goal)}</p>`);
      if (show.has("cause") && e.cause) parts.push(`<p class="card-label">What went wrong</p><p>${esc(e.cause)}</p>`);
      if (show.has("moment") && e.moments.length) parts.push(`<p class="card-label">A moment</p><p>${esc(e.moments[0])}</p>`);
      if (show.has("voice") && e.quotes.length) {
        const q = e.quotes[0];
        parts.push(`<p class="card-label">A voice</p><p>“${esc(q.text)}” — ${esc(q.speaker)}${q.context ? `, ${esc(q.context)}` : ""}</p>`);
      }
      if (show.has("link")) parts.push(`<p class="card-link">${esc(e.url)}</p>`);
      return `<article class="card">${parts.join("")}</article>`;
    };

    const render = () => {
      if (!data) return;
      let list = data.events.filter(e => matches(f.set.value, e));
      if (f.book.checked) list = list.filter(e => e.book);
      if (f.hard.checked) list = list.filter(e => !e.content_notes.length);
      const show = new Set($$('input[name="show"]:checked', cardForm).map(i => i.value));
      const layout = f.layout.value;
      cardsEl.className = `cards ${layout} printable`;
      cardsEl.innerHTML = list.map(e => card(e, show, f.hide_date.checked)).join("");
      const per = { "cards-4": 4, "cards-1": 1 }[layout];
      status.textContent = `${list.length} event${list.length === 1 ? "" : "s"}` +
        (per ? `, about ${Math.ceil(list.length / per)} page${Math.ceil(list.length / per) === 1 ? "" : "s"}` : "") +
        (show.has("picture") ? ". Pictures are left off where the license isn't known." : ".");
    };

    cardForm.addEventListener("change", render);
    status.textContent = "Loading the events…";
    fetch(cardsEl.dataset.src)
      .then(r => (r.ok ? r.json() : Promise.reject(new Error(r.status))))
      .then(j => { data = j; render(); })
      .catch(() => {
        status.textContent = location.protocol === "file:"
          ? "Opened from disk, the browser won't load the events. Open this page from the website instead."
          : "Couldn't load the events. Try reloading the page.";
      });
  }
}
