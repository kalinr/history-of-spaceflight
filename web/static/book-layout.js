// History of Spaceflight: lays out a picture book from any list of events (Kalin, 2026-12-26).
// Used by /book/ (book-maker.js) and book/make.py. How it works: docs/make-your-own-book.md.
//
// BookLayout.make(recipe, events, host, options) fills `host` with finished pages. For each event it
// lists the layouts its pictures allow, puts the ones that crop least and differ from the last page
// first, and takes the first where the words fit. Then it adds more of the event's words until the
// page is full, and sets everything a little larger if there's still room. Text is measured in the
// page itself, so nothing spills whatever the event. All measures are in inches.
window.BookLayout = (() => {
  const PAPERS = { letter: [8.5, 11], a4: [8.27, 11.69] };
  const M = .6;              // margin
  const FOOT = .78;          // kept clear at the bottom for the page number
  const BANDS = ["blue", "gold", "night", "brick"];   // colored pages take turns

  const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  // Straight quotes from a recipe become curly ones; the site's own words already are.
  const curly = s => String(s ?? "")
    .replace(/(^|[\s(\[—“])'/g, "$1‘").replace(/'/g, "’")
    .replace(/(^|[\s(\[—‘])"/g, "$1“").replace(/"/g, "”");
  const text = s => esc(curly(s));
  const clamp = (v, lo, hi) => Math.min(Math.max(v, lo), hi);
  const first = s => (String(s).match(/^.*?[.!?][”’)]*(?=\s+[A-Z“"]|$)/s) || [s])[0];
  const shape = p => p.w / p.h;
  // How much of a picture a box of this shape cuts away, 0 to 1.
  const cut = (p, w, h) => { const a = shape(p), b = w / h; return 1 - Math.min(a / b, b / a); };

  // ---------------------------------------------------------------- the layouts
  // Each returns { pics: [{ p, x, y, w, h, over }], cols: { main, side }, tone, band, caps, cost } or null.
  // `cols` are boxes for words. `grow` makes the main picture taller, when the words left space over.

  const under = (W, H, y, split = .6) => {
    const w = W - 2 * M - .4;
    return { main: { x: M, y, w: w * split, h: H - FOOT - y }, side: { x: M + w * split + .4, y, w: w * (1 - split), h: H - FOOT - y } };
  };

  const LAYOUTS = {
    // One wide picture across the top, with a second one overlapping its edge
    top(P, W, H, grow = 0) {
      const p = P[0], a = shape(p);
      if (a < 1.12) return null;
      const h = clamp(W / a + grow, 4.1, H * .6), cols = under(W, H, h + .38), pics = [{ p, x: 0, y: 0, w: W, h }];
      const q = P[1];
      if (q && shape(q) > .6 && shape(q) < 2.2) {
        const w = cols.side.w, tall = Math.min(w / shape(q), 2.7);
        pics.push({ p: q, x: cols.side.x, y: h - .4, w, h: tall, over: true });
        cols.side.y = h - .4 + tall + .16;
        cols.side.h = H - FOOT - cols.side.y;
      }
      return { pics, cols, caps: q && pics[1] ? ["Top", "Inset"] : [], cost: 0 };
    },
    // Words first, the picture along the bottom
    bottom(P, W, H, grow = 0) {
      const p = P[0], a = shape(p);
      if (a < 1.12) return null;
      const h = clamp(W / a + grow, 4.1, H * .58), cols = under(W, H, .62);
      cols.main.h = cols.side.h = H - h - .62 - .3;
      return { pics: [{ p, x: 0, y: H - h, w: W, h }], cols, caps: [], onPicture: true, cost: .12 };
    },
    // An upright picture in the top corner; words run down beside it and under it
    corner(P, W, H, grow = 0, flip = false) {
      const p = P[0], a = shape(p);
      if (a > 1.05) return null;
      const w = W * .56, h = clamp(w / a + grow, 4.6, H * .68), left = W - w - M - .36;
      const x = flip ? 0 : W - w;
      return {
        pics: [{ p, x, y: 0, w, h }],
        cols: { main: { x: flip ? w + .36 : M, y: .62, w: left, h: H - FOOT - .62 },
                side: { x: flip ? M : W - w, y: h + .2, w: w - M, h: H - FOOT - h - .2 } },
        caps: [], narrow: true, cost: 0,
      };
    },
    // One strong picture over most of the page, few words
    tall(P, W, H) {
      const p = P[0], a = shape(p);
      if (a > 1.2 || a < .6 || p.fw < 1000) return null;
      const h = clamp(W / a, H * .55, H * .67);
      return { pics: [{ p, x: 0, y: 0, w: W, h }], cols: under(W, H, h + .32, .5), caps: [], few: true, cost: .1 };
    },
    // Two pictures side by side at their own shapes, nothing cut
    pair(P, W, H) {
      if (P.length < 2) return null;
      const [p, q] = P, g = .06, h = (W - g) / (shape(p) + shape(q));
      if (h < 2.7 || h > H * .52) return null;
      const w = h * shape(p);
      return { pics: [{ p, x: 0, y: 0, w, h }, { p: q, x: w + g, y: 0, w: W - w - g, h }],
               cols: under(W, H, h + .36), caps: ["Left", "Right"], cost: 0 };
    },
    // One large and two stacked beside it, nothing cut
    trio(P, W, H) {
      if (P.length < 3) return null;
      const g = .06, [a, b, c] = P.map(shape), k = 1 / b + 1 / c;
      // Same height on both sides: l / a = r * k + g, and l + r + g = W
      const r = ((W - g) / a - g) / (k + 1 / a), l = W - g - r, h = l / a, top = r / b;
      if (h < 3.4 || h > H * .56 || r < W * .22 || r > W * .56) return null;
      return { pics: [{ p: P[0], x: 0, y: 0, w: l, h }, { p: P[1], x: l + g, y: 0, w: r, h: top }, { p: P[2], x: l + g, y: top + g, w: r, h: h - top - g }],
               cols: under(W, H, h + .36), caps: ["Left", "Top right", "Bottom right"], cost: -.08 };
    },
    // The whole picture, framed on a colored page: for small, very wide or awkward ones
    framed(P, W, H, grow = 0, flip = false, calm = false) {
      const p = P[0], a = shape(p);
      const w = Math.min(W - 2 * M, H * .46 * a, p.fw / 95), h = w / a;
      let cols = under(W, H, .62);
      if (w < W * .56) {
        const x = W - M - w;
        cols = { main: { x: M, y: .62, w: x - M - .36, h: H - FOOT - .62 }, side: { x, y: .62, w, h: H - FOOT - h - .62 - .25 } };
        if (cols.main.w < 2.6) return null;
      } else cols.main.h = cols.side.h = H - FOOT - h - .62 - .3;
      return { pics: [{ p, x: W - M - w, y: H - FOOT - h, w, h, over: !calm }], cols, caps: [], band: !calm, cost: calm ? .3 : .42 };
    },
    // A quotation set large on a colored page
    quote(P, W, H, grow, flip, calm, ev) {
      const p = P[0], a = shape(p), q = ev.quotes?.[0];
      if (calm || !q || q.t.length > 125 || a < 1.2) return null;
      const h = clamp(W / a, 3.8, H * .47), cols = under(W, H, h + 2.75, .5);
      return { pics: [{ p, x: 0, y: 0, w: W, h }], cols, big: { x: M, y: h + .42, w: W - 2 * M, h: 2.1 }, caps: [], band: true, few: true, cost: .22 };
    },
  };

  // A page of nothing but pictures, for the biggest stories: stacked rows that fill the sheet.
  const wall = (P, W, H) => {
    const g = .07;
    let best = null;
    const rows = list => {        // each row is a list of pictures at one height
      const hs = list.map(r => (W - g * (r.length - 1)) / r.reduce((s, p) => s + shape(p), 0));
      const total = hs.reduce((s, h) => s + h, 0) + g * (list.length - 1), k = H / total;
      const shown = list.flat();
      // An event's pictures are listed best first, so later ones have to fit much better to be chosen
      const late = shown.reduce((s, p) => s + P.indexOf(p), 0) / shown.length;
      const off = Math.abs(1 - k) + (Math.min(...hs) < 2.2 ? 1 : 0) + late * .04;
      if (Math.abs(1 - k) < .2 && off < .5 && (!best || off < best.off)) best = { off, list, hs: hs.map(h => (h * (H - g * (list.length - 1))) / (total - g * (list.length - 1))) };
    };
    const n = P.length;
    for (let i = 0; i < n; i++) {
      rows([[P[i]]]);
      for (let j = 0; j < n; j++) {
        if (j === i) continue;
        rows([[P[i]], [P[j]]]);
        for (let k = j + 1; k < n; k++) if (k !== i) rows([[P[i]], [P[j], P[k]]]);
      }
    }
    if (!best) return null;
    const pics = [];
    let y = 0;
    best.list.forEach((r, i) => {
      const h = best.hs[i], sum = r.reduce((s, p) => s + shape(p), 0), room = W - g * (r.length - 1);
      let x = 0;
      r.forEach(p => { const w = room * shape(p) / sum; pics.push({ p, x, y, w, h }); x += w + g; });
      y += h + g;
    });
    return pics;
  };

  // ---------------------------------------------------------------- pieces of a page

  const place = b => `left:${b.x.toFixed(3)}in;top:${b.y.toFixed(3)}in;width:${b.w.toFixed(3)}in;height:${b.h.toFixed(3)}in`;

  const image = (b, root) => {
    const p = b.p;
    // Faces are usually above the middle
    return `<img loading="lazy" class="bk-pic${b.over ? " over" : ""}" src="${esc(root + p.s)}" data-full="${esc(root + p.f)}" alt="${esc(p.c)}" ` +
      `style="${place(b)};object-position:50% ${p.p ? 30 : 50}%">`;
  };

  const qr = ([n, hex], url) => {
    const bits = [...hex].map(c => parseInt(c, 16).toString(2).padStart(4, "0")).join("").slice(-n * n);
    let d = "";
    for (let i = 0; i < bits.length; i++) if (bits[i] === "1") d += `M${i % n + 2} ${Math.floor(i / n) + 2}h1v1h-1z`;
    return `<a class="bk-qr" href="${esc(url)}" aria-label="This event's page"><svg viewBox="0 0 ${n + 4} ${n + 4}"><path fill="#fff" d="M0 0h${n + 4}v${n + 4}H0z"/><path fill="#141821" d="${d}"/></svg></a>`;
  };

  const captions = (pics, names) => `<div class="bk-cap">` + pics.map((b, i) => b.p.c
    ? `<p>${pics.length > 1 && names[i] ? `<b>${names[i]}:</b> ` : ""}${esc(first(b.p.c))}</p>` : "").join("") + `</div>`;

  const said = q => `<div class="bk-said"><p>“${esc(q.t)}”</p><span>${esc(q.s)}${q.c ? `, ${esc(q.c)}` : ""}</span></div>`;

  // The event's words: what must be on the page, then what's added while it fits, best first.
  // `at` keeps them in reading order however they were added.
  const blocks = (item, ev, set, L, { words, site, codes }) => {
    const own = item.text != null, H = ev.heads || {};
    const must = [
      { col: "main", at: 0, html: `<div class="bk-when"><div><b${/\d/.test(ev.y || "") ? "" : ' class="word"'}>${esc(ev.y)}</b>${ev.d ? `<span>${esc(ev.d)}</span>` : ""}${ev.who ? `<span class="who">${esc(ev.who)}</span>` : ""}</div>${codes ? qr(ev.qr, site + ev.id + "/") : ""}</div>` },
      { col: "main", at: 1, html: `<h2>${item.title ? text(item.title) : esc(ev.title)}</h2>` },
      { col: L.few && !L.narrow ? "side" : "main", at: 2, html: own
        ? `<div class="bk-lead">${String(item.text).split(/\n\s*\n/).map(p => `<p>${text(p)}</p>`).join("")}</div>`
        : `<div class="bk-lead"><p>${esc(ev.teaser)}</p></div>` },
      { col: "side", at: L.few && !L.narrow ? 6 : 0, html: captions(set.pics, L.caps) + (set.facing ? `<div class="bk-cap"><p><b>${set.facing.where}:</b> ${esc(set.facing.pics.map(b => first(b.p.c)).filter(Boolean).join(" "))}</p></div>` : "") },
    ];
    if (item.note) must.push({ col: "side", at: 3, html: `<p class="bk-note">${text(item.note)}</p>` });
    if (L.big) must.push({ col: "big", at: 0, html: said(ev.quotes[0]) });
    const more = [];
    const part = (key, col, at) => ev[key] && more.push({ col, at, html: `<div class="bk-part"><h3>${esc(H[key] || "")}</h3><p>${esc(ev[key])}</p></div>` });
    const quotes = (ev.quotes || []).slice(L.big ? 1 : 0).filter(q => q.t.length < 260);
    if (quotes[0]) more.push({ col: "side", at: 4, html: said(quotes[0]) });
    if (!own && words !== "short") {
      if (ev.loss) part("cause", "main", 3);
      part("goal", "main", 4);
      (ev.moments || []).slice(0, 1).forEach(m => more.push({ col: "side", at: 5, html: `<p class="bk-moment">${esc(m)}</p>` }));
      if (!ev.loss) part("cause", "main", 5);
      part("meaning", "main", 6);
      (ev.moments || []).slice(1).forEach((m, i) => more.push({ col: "main", at: 7 + i, html: `<p class="bk-moment">${esc(m)}</p>` }));
    }
    return { must, more };
  };

  // ---------------------------------------------------------------- filling a page

  const el = html => { const t = document.createElement("template"); t.innerHTML = html.trim(); return t.content.firstChild; };

  const sheet = (W, H, tone, inner) =>
    el(`<section class="bk-page tone-${tone}" style="width:${W}in;height:${H}in">${inner}</section>`);

  const put = (page, b) => {
    const col = page.querySelector(`[data-col="${b.col}"]`), node = el(`<div class="bk-b" data-at="${b.at}">${b.html}</div>`);
    const next = [...col.children].find(c => +c.dataset.at > b.at);
    col.insertBefore(node, next || null);
    return node;
  };
  const fits = page => [...page.querySelectorAll("[data-col]")].every(c => !c.children.length ||
    c.lastElementChild.offsetTop + c.lastElementChild.offsetHeight <= c.clientHeight + 1);
  const scale = (page, k) => page.style.setProperty("--k", k);
  const spare = page => {       // inches left under the longer of the two columns
    const px = Math.min(...[...page.querySelectorAll('[data-col="main"],[data-col="side"]')].map(c =>
      c.clientHeight - (c.lastElementChild ? c.lastElementChild.offsetTop + c.lastElementChild.offsetHeight : 0)));
    return px / 96;
  };

  // A column that ends early gets another of the event's pictures under its words.
  const plug = (page, spares, root) => {
    const added = [];
    for (const name of ["side", "main"]) {
      const col = page.querySelector(`[data-col="${name}"]`), end = col?.lastElementChild;
      if (!col) continue;
      const w = col.clientWidth / 96, room = (col.clientHeight - (end ? end.offsetTop + end.offsetHeight : 0)) / 96 - .5;
      const fit = spares.filter(p => !added.includes(p)).map(p => ({ p, h: Math.min(room, w / shape(p)) }))
        .filter(c => c.h > 1.25 && cut(c.p, w, c.h) < .2).sort((a, b) => b.h - a.h)[0];
      if (!fit) continue;
      const node = put(page, { col: name, at: 99, html: `<div class="bk-plug"><img loading="lazy" class="bk-pic" src="${esc(root + fit.p.s)}" data-full="${esc(root + fit.p.f)}" alt="${esc(fit.p.c)}" style="height:${fit.h.toFixed(3)}in;object-position:50% ${fit.p.p ? 30 : 50}%">${captions([fit], [])}</div>` });
      if (fits(page)) added.push(fit.p); else node.remove();
    }
    return added;
  };

  const compose = (host, item, ev, L, name, opts, facing) => {
    const cols = { ...L.cols, ...(L.big ? { big: L.big } : {}) };
    if (Object.values(cols).some(c => c.h < .9)) return null;
    const page = sheet(opts.W, opts.H, L.tone, L.pics.map(b => image(b, opts.root)).join("") +
      Object.entries(cols).map(([k, c]) => `<div class="bk-col" data-col="${k}" style="${place(c)}"></div>`).join("") +
      `<span class="bk-folio${L.onPicture ? " on" : ""}"></span>`);
    page.classList.add("lay-" + name);
    page.dataset.event = ev.id;
    if (L.narrow) page.classList.add("narrow");
    host.append(page);
    const { must, more } = blocks(item, ev, { pics: L.pics, facing }, L, opts);
    must.forEach(b => put(page, b));
    let k = 1;
    while (!fits(page) && k > .84) scale(page, k = +(k - .04).toFixed(2));
    if (!fits(page)) { page.remove(); return null; }
    let kept = 0;
    for (const b of more) {
      let done = false;
      for (const col of b.col === "main" ? ["main", "side"] : ["side", "main"]) {
        const node = put(page, { ...b, col });
        if (fits(page)) { done = true; break; }
        node.remove();
      }
      kept += done;
    }
    return { page, k, left: spare(page) };
  };

  const fillPage = (host, item, ev, pics, state, opts, facing) => {
    const calm = Boolean(ev.loss), { W, H } = opts, flip = state.flips % 2 === 1;
    const tries = [];
    // Which pictures lead: the main one, or another when it suits a layout better
    const leads = [pics, ...(pics.length > 1 ? [[pics[1], pics[0], ...pics.slice(2)]] : []), ...(pics.length > 2 ? [[pics[0], pics[2], pics[1], ...pics.slice(3)]] : [])];
    leads.forEach((P, li) => {
      for (const [name, make] of Object.entries(LAYOUTS)) {
        const L = P.length ? make(P, W, H, 0, flip, calm, ev) : null;
        if (!L) continue;
        const small = Math.max(0, 1 - Math.min(...L.pics.map(b => b.p.fw / b.w)) / 110);
        const cost = L.cost + li * .25 + 3 * Math.max(...L.pics.map(b => cut(b.p, b.w, b.h))) + 1.5 * small +
          (state.last[0] === name ? 1.1 : 0) + (state.last[1] === name ? .35 : 0) + (state.last[2] === name ? .12 : 0) +
          (L.band && !calm ? (state.banded < 4 ? .6 : state.banded > 5 ? -.45 : 0) : 0);
        tries.push({ name, make, P, L, cost });
      }
    });
    tries.sort((a, b) => a.cost - b.cost);
    let made = null, used = null, extra = [];
    for (const t of tries) {
      t.L.tone = calm ? "quiet" : t.L.band ? ev.future ? "night" : BANDS[state.bands % BANDS.length] : ev.future ? "sky" : state.count % 3 === 2 ? "white" : "paper";
      made = compose(host, item, ev, t.L, t.name, opts, facing);
      if (!made) continue;
      used = t;
      // Space left over: a taller picture first, as far as it can go without losing much
      if (made.left > .9 && ["top", "bottom", "corner"].includes(t.name)) {
        const b = t.L.pics[0];
        for (const grow of [Math.min(made.left - .25, 1.6), .5]) {
          const G = t.make(t.P, W, H, grow, flip, calm, ev);
          if (cut(b.p, G.pics[0].w, G.pics[0].h) > .24) continue;
          G.tone = t.L.tone;
          const again = compose(host, item, ev, G, t.name, opts, facing);
          if (again && again.k >= made.k) { made.page.remove(); made = again; break; }
          again?.page.remove();
        }
      }
      // then another picture where a column ends early
      extra = plug(made.page, pics.filter(p => !t.L.pics.some(b => b.p === p)), opts.root);
      // then larger words
      let k = made.k;
      while (k < 1.24 && made.k === 1) { scale(made.page, +(k + .04).toFixed(2)); if (!fits(made.page)) break; k = +(k + .04).toFixed(2); }
      scale(made.page, k);
      break;
    }
    if (!made) {        // no picture at all, or far too many words: a plain page
      const L = { pics: [], cols: { main: { x: M, y: .62, w: W * .6, h: H - FOOT - .62 }, side: { x: M + W * .6 + .4, y: .62, w: W * .4 - 2 * M - .4, h: H - FOOT - .62 } }, caps: [], tone: calm ? "quiet" : "paper" };
      made = compose(host, item, ev, L, "plain", opts, facing);
      if (!made) {
        const page = sheet(W, H, "paper", `<div class="bk-col" style="${place({ x: M, y: .62, w: W - 2 * M, h: H - FOOT - .62 })}"><h2>${item.title ? text(item.title) : esc(ev.title)}</h2><div class="bk-lead small"><p>${text(item.text ?? ev.teaser)}</p></div></div><span class="bk-folio"></span>`);
        host.append(page);
        page.dataset.event = ev.id;
        opts.problems.push(`The words for “${ev.title}” are too long for one page.`);
        made = { page };
      }
    }
    state.last.unshift(used?.name || "plain");
    state.count++;
    if (used?.name === "corner") state.flips++;
    state.banded = used?.L.band && !calm ? 0 : state.banded + 1;
    if (used?.L.band && !calm) state.bands++;
    return { page: made.page, pics: used ? [...used.L.pics.map(b => b.p), ...extra] : [] };
  };

  // ---------------------------------------------------------------- the book

  const usable = (ev, o) => (ev.pics || []).filter(p => !(o.sell && p.nc));

  // The recipe's choice, else the first of the site's favorites that's in the book, else the biggest
  // story whose main picture suits the space.
  const pickCover = (list, wanted, o, aspect) => {
    wanted ||= (o.covers || []).find(id => list.some(i => i.ev.id === id));
    const pool = list.filter(i => !i.ev.loss).flatMap(i => usable(i.ev, o).map((p, n) => ({ p, n, ev: i.ev })));
    const mine = wanted ? pool.filter(c => c.ev.id === wanted) : [];
    return (mine.length ? mine : pool)
      .map(c => ({ ...c, score: (c.ev.wt || 1) - 3 * Math.min(c.n, 2) - 9 * cut(c.p, aspect, 1) + (c.p.fw >= 1500 ? 1 : 0) }))
      .sort((a, b) => b.score - a.score)[0]?.p;
  };

  const make = async (recipe, events, host, options = {}) => {
    const [W, H] = PAPERS[recipe.paper] || PAPERS.letter;
    const o = { W, H, root: options.root || "", site: options.site || "", words: recipe.words, sell: recipe.sell, covers: options.covers, codes: recipe.codes !== false, problems: [] };
    const known = new Map(events.map(e => [e.id, e]));
    const stop = options.stopped || (() => false);
    host.replaceChildren();

    const items = recipe.events.map(i => (typeof i === "string" ? { id: i } : i)).map(i => ({ ...i, ev: known.get(i.id) })).filter(i => i.chapter || i.ev);
    const stories = items.filter(i => i.ev);

    // The front: cover, a first page with the dedication, the contents
    const PER = 34, lists = recipe.contents !== false ? Math.ceil(items.length / PER) : 0, front = 2 + lists;
    const title = text(recipe.title || "History of Spaceflight"), long = (recipe.title || "").length;
    const big = pickCover(stories, recipe.cover, o, W / (H * .66));
    host.append(sheet(W, H, "cover", (big ? image({ p: big, x: 0, y: H * .34, w: W, h: H * .66 }, o.root) : "") +
      `<div class="bk-col bk-cover-words" style="${place({ x: M, y: M, w: W - 2 * M, h: H * .34 - M })}"><h1 style="font-size:${long > 44 ? 34 : long > 26 ? 42 : 54}pt">${title}</h1>${recipe.subtitle ? `<p>${text(recipe.subtitle)}</p>` : ""}</div>`));
    host.append(sheet(W, H, "paper", `<div class="bk-col bk-first" style="${place({ x: M, y: H * .3, w: W - 2 * M - 1, h: H * .6 })}">${recipe.dedication ? `<p class="bk-ded">${text(recipe.dedication)}</p>` : `<h1>${title}</h1>`}</div>` +
      `<div class="bk-col bk-made" style="${place({ x: M, y: H - 1.5, w: W - 2 * M, h: .9 })}"><p>Made from <b>History of Spaceflight</b>, a free timeline by Kalin Ringkvist, researched and written with Claude, an AI: <a href="${esc(o.site)}">${esc(o.site.replace(/^https?:\/\/(www\.)?|\/$/g, ""))}</a></p></div>`));

    // The stories
    const state = { last: [], count: 0, flips: 0, bands: 0, banded: 3 }, contents = [], credits = [], pages = [];
    let since = 2;             // stories since the last page of nothing but pictures
    const add = page => { pages.push(page); return front + pages.length; };   // its page number
    let done = 0;
    for (const item of items) {
      if (stop()) return null;
      if (item.chapter) {
        const page = sheet(W, H, "night", `<div class="bk-col bk-chapter" style="${place({ x: M, y: H * .36, w: W - 2 * M, h: H * .5 })}"><h1>${text(item.chapter)}</h1>${item.text ? `<p>${text(item.text)}</p>` : ""}</div>`);
        host.append(page);
        contents.push({ chapter: item.chapter, n: add(page) });
        continue;
      }
      let pics = usable(item.ev, o), facing = null, shown = [];
      const next = front + pages.length + 1;
      // The biggest stories get a page of pictures facing their words: left-hand (even) pages only
      if (((item.ev.wt || 1) >= 4 ? since >= 1 : item.ev.wt === 3 && since >= 4) && pics.length >= 3 && next % 2 === 0 && item.pages !== 1 && recipe.words !== "short" || item.pages === 2) {
        const w = wall(pics.slice(1), W, H);
        if (w && pics.length > w.length) {
          const page = sheet(W, H, "night", w.map(b => image(b, o.root)).join(""));
          page.dataset.event = item.ev.id;
          page.classList.add("lay-wall");
          host.append(page);
          const n = add(page);
          facing = { pics: w, where: n % 2 === 0 ? "Facing page" : "Page before" };
          shown = w.map(b => b.p);
          credits.push(...shown.map(p => [n, p]));
          pics = pics.filter(p => !shown.includes(p));
        }
      }
      since = facing ? 0 : since + 1;
      const { page, pics: here } = fillPage(host, item, item.ev, pics, state, o, facing);
      const n = add(page);
      page.querySelector(".bk-folio").textContent = n;
      credits.push(...here.map(p => [n, p]));
      contents.push({ title: item.title ? curly(item.title) : item.ev.title, y: item.ev.y, n: facing ? n - 1 : n, id: item.ev.id });
      if (++done % 4 === 0) {
        options.progress?.(done, stories.length);
        await new Promise(r => setTimeout(r));
      }
    }

    // The contents, now that the page numbers are known
    const second = host.children[1];
    for (let i = lists - 1; i >= 0; i--) {
      second.after(sheet(W, H, "paper", `<div class="bk-col bk-contents${contents.length > 26 ? " tight" : ""}" style="${place({ x: M, y: .62, w: W - 2 * M, h: H - 1.2 })}">${i ? "" : "<h2>Contents</h2>"}<ol>` +
        contents.slice(i * PER, (i + 1) * PER).map(c => c.chapter ? `<li class="ch"><span>${text(c.chapter)}</span><i>${c.n}</i></li>`
          : `<li><b>${esc(c.y)}</b><span>${esc(c.title)}</span><i>${c.n}</i></li>`).join("") + `</ol></div>`));
    }

    // Picture credits: every picture, by page
    const lines = credits.map(([n, p]) => `<p><b>${n}</b> ${esc(first(p.c)).slice(0, 90)}${first(p.c).length > 90 ? "…" : ""} <i>${esc(p.by.replace(/\.$/, ""))}. ${esc(p.l)}.</i></p>`);
    if (big) lines.unshift(`<p><b>Cover</b> ${esc(first(big.c)).slice(0, 90)} <i>${esc(big.by.replace(/\.$/, ""))}. ${esc(big.l)}.</i></p>`);
    const reworded = stories.some(i => i.text != null || i.title);
    const about = `<p class="bk-about">The words from History of Spaceflight are in the public domain.${reworded ? " Some were rewritten for this book; the originals, with their sources, are" : " Their sources are"} ${o.codes ? "behind the codes on the pages" : `at ${esc(o.site.replace(/^https?:\/\/(www\.)?|\/$/g, ""))}`}. Pictures keep their own licenses, and some are cropped. CC BY and CC BY-SA licenses are at creativecommons.org/licenses.</p>`;
    let col = null;
    const newCredits = head => {
      const page = sheet(W, H, "paper", `<div class="bk-col bk-credits" style="${place({ x: M, y: .62, w: W - 2 * M, h: H - 1.3 })}">${head ? `<h2>Picture credits</h2>${about}` : ""}<div class="bk-lines"></div></div><span class="bk-folio"></span>`);
      host.append(page);
      page.querySelector(".bk-folio").textContent = host.children.length;
      col = page.querySelector(".bk-lines");
    };
    newCredits(true);
    for (const line of lines) {
      col.insertAdjacentHTML("beforeend", line);
      if (col.scrollWidth > col.clientWidth + 2) {
        const last = col.lastElementChild;
        last.remove();
        newCredits(false);
        col.append(last);
      }
    }
    return { pages: host.children.length, stories: stories.length, problems: o.problems };
  };

  return { make, PAPERS };
})();
