// Search (Kalin, 2026-12-28; docs/notes/search-2026-12-28.md): finds events and threads, and lists
// them in the panel that site.js opens ("Search"). site.js loads this file and the index,
// assets/search-index.js (written by scripts/search.py), the first time someone searches, and
// starts it with the index and the way to a page from here.
//
// An event matches when every word typed is somewhere in its title, craft, people, countries and
// organizations, date, extra words (web/search-words.yaml) or teaser. Accents, capitals, hyphens,
// apostrophes and spacing don't count: "sts1", "STS 1" and "STS-1" are the same.
window.HSF_SEARCH = (DATA, href) => {
  "use strict";

  // ------------------------------------------------------------ words
  const MARKS = /[\u0300-\u036f]/g;
  // Letters that don't come apart into a plain letter and an accent.
  const LETTERS = { "ß": "ss", "æ": "ae", "œ": "oe", "ø": "o", "đ": "d", "ł": "l", "ı": "i", "ð": "d", "þ": "th" };
  const fold = s => s.normalize("NFD").replace(MARKS, "").toLowerCase().replace(/[ßæœøđłıðþ]/g, c => LETTERS[c]).replace(/[\u2018\u2019\u02bc`]/g, "'");
  const isNumber = t => /^\d+$/.test(t.a);

  // Text to words. "STS-41B" is three: sts, 41, b. Each has two spellings, because people type
  // Chang'e with and without its apostrophe: a keeps it (and drops a possessive's: "Halley's" is
  // "halley"), b leaves it out. from and to are where the word is in the text, for highlighting.
  const words = text => {
    const out = [];
    for (const m of text.matchAll(/[\p{L}\p{M}\p{N}]+(?:['\u2018\u2019\u02bc`][\p{L}\p{M}\p{N}]+)*/gu)) {
      const from = m.index, to = from + m[0].length;
      for (const part of fold(m[0]).match(/\d+|[^\d]+/g) || []) {
        const a = part.replace(/'s$/, "").replace(/^'|'$/g, "");
        if (a) out.push({ a, b: part.replace(/'/g, ""), from, to });
      }
    }
    return out;
  };

  // ------------------------------------------------------------ the index, taken apart once
  // Two kinds of field: names (what an event is, who and where) count for more than the teaser.
  // A person or country can carry other spellings after a "|", which match but aren't shown.
  const field = (kind, text) => {
    const [shown, ...others] = text.split("|");
    return { kind, text: shown, spellings: [shown, ...others].map(words) };
  };
  const events = DATA.events.map((e, i) => ({
    ...e, i,
    fields: [
      field("title", e.t),
      ...(e.c ? [field("craft", e.c)] : []),
      ...(e.p || []).map(p => field("person", p)),
      ...(e.a || []).flatMap(([code, org]) => [field("who", DATA.countries[code]), ...(org ? [field("who", org)] : [])]),
      ...(e.w || []).map(w => field("extra", w)),
      field("teaser", e.v),
    ],
    date: words(e.d),
  }));
  const threads = DATA.threads.map(([id, name]) => ({ id, t: name, fields: [field("title", name)] }));

  // ------------------------------------------------------------ what was typed
  const MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"];
  const SMALL = new Set(["a", "an", "the", "of", "in", "on", "to", "and", "for", "at", "by", "with", "from", "is", "was", "who", "what", "when"]);
  const ask = text => {
    // "1980s", "the 80s": a decade, not a word
    let decade = null;
    const rest = text.replace(/(?:\b|')((?:1[89]|20)?\d0)'?s\b/i, (all, n) => {
      decade = n.length === 4 ? +n : +n < 30 ? 2000 + +n : 1900 + +n;
      return " ";
    });
    const all = words(rest);
    const dated = all.some(isNumber) && !/long march/i.test(text) && all.some(t => t.a.length > 2 && MONTHS.some(m => m.startsWith(t.a)));
    // A short number belongs to the word before it: "Apollo 14" is Apollo 14, not an Apollo event
    // with a 14 somewhere. So does a letter after a number (STS-41B). Not in dates (20 July).
    const units = [];
    for (const t of all) {
      const last = units[units.length - 1], before = last && last[last.length - 1];
      const joins = last && !dated && (isNumber(t) ? t.a.length < 4 : t.a.length === 1 && isNumber(before));
      joins ? last.push(t) : units.push([t]);
    }
    const main = units.filter(u => u.length > 1 || !SMALL.has(u[0].a));
    if (decade !== null && !main.length) return { all: [], units: [], decade };           // "the 1980s"
    return { all, units: main.length ? main : units, decade, dated };
  };

  // ------------------------------------------------------------ matching
  // How well some typed words fit a run of words, whatever the spacing ("space x" is SpaceX):
  // 0 whole words, 1 the start of one, 2 part of one or the start of a number. null: not at all.
  const fit = (typed, list) => {
    let best = null;
    for (const k of ["a", "b"]) {
      const want = typed.map(t => t[k]).join("");
      for (let i = 0; i < list.length; i++) {
        let have = "", j = i;
        while (have.length < want.length && j < list.length) have += list[j++][k];
        let how = null;
        if (have === want) how = 0;
        else if (have.startsWith(want) && (typed.length > 1 || j === i + 1)) how = /\d$/.test(want) && /^\d/.test(have.slice(want.length)) ? 2 : 1;
        else if (typed.length === 1 && want.length > 3 && list[i][k].includes(want)) { how = 2; j = i + 1; }
        if (how !== null && (!best || how < best.how)) best = { how, at: list.slice(i, j) };
        if (best && best.how === 0) return best;
      }
    }
    return best;
  };
  const fitField = (typed, f) => {
    let best = null;
    // "black holes" finds a black hole: a plural counts like the start of a word
    const one = typed.length === 1 && /^\D{3,}s$/.test(typed[0].a) ? [{ a: typed[0].a.slice(0, -1), b: typed[0].b.slice(0, -1) }] : null;
    f.spellings.forEach((list, n) => {          // the other spellings aren't shown, so there's nothing to mark
      let m = fit(typed, list);
      if (one && (!m || m.how === 2)) { const o = fit(one, list); if (o && !o.how) m = { ...o, how: 1 }; }
      // the extra words aren't shown either, so part of one has to be its beginning ("Margaret", not "Ham")
      if (m && m.how && f.kind === "extra" && m.at[0] !== list[0]) m = null;
      if (m && (!best || m.how < best.how)) best = { how: m.how, at: n ? [] : m.at, f };
    });
    return best;
  };
  const better = (list, get) => list.reduce((best, x) => { const m = get(x); return m && (!best || m.how < best.how) ? m : best; }, null);
  // The date as it's shown: years (three figures are enough), months, "someday". A day of the
  // month counts only beside a month ("20 July").
  const YEAR = d => d.a.length === 4 && isNumber(d);
  const onDate = (typed, e, q) => {
    const [t] = typed, some = test => (e.date.some(test) ? { how: 0, at: [] } : null);
    if (typed.length > 1) return null;
    if (!isNumber(t)) return some(d => d.a === t.a || (q.dated && t.a.length > 2 && MONTHS.includes(d.a) && d.a.startsWith(t.a)));
    if (t.a.length === 3) return e.date.some(d => YEAR(d) && d.a.startsWith(t.a)) ? { how: 1, at: [] } : null;
    return t.a.length > 3 || q.dated ? some(d => d.a === t.a) : null;
  };

  // The order of the results: the words together, whole, in the title (or the extra words); then in
  // another name; then apart, in names; the start of a word in a name; then the same three in the
  // teaser. LAST is for parts of words, shown only when nothing better turns up.
  const LAST = 9;
  const look = (e, q) => {
    if (q.decade !== null && !e.date.some(d => YEAR(d) && Math.floor(+d.a / 10) * 10 === q.decade)) return null;
    const names = e.fields.filter(f => f.kind !== "teaser"), teaser = e.fields.find(f => f.kind === "teaser");
    const together = q.all.length ? better(names, f => fitField(q.all, f)) : null;
    if (together && !together.how) return { e, level: ["title", "extra"].includes(together.f.kind) ? 0 : 1, hits: [together] };
    const quoted = q.all.length > 1 && teaser ? fitField(q.all, teaser) : null;

    const hits = [];
    let level = 2;
    for (const u of q.units) {
      // a single letter has to be a word of its own, unless it's the start of the next one being typed
      const letter = u.length === 1 && u[0].a.length === 1 && u !== q.units[q.units.length - 1];
      const only = m => (m && letter && m.how ? null : m);
      const name = better([...names.map(f => () => only(fitField(u, f))), () => (e.date ? onDate(u, e, q) : null)], get => get());
      const text = teaser && (!name || name.how) ? only(fitField(u, teaser)) : null;
      const hit = name && !(name.how === 2 && text && text.how < 2) ? name : text;
      if (!hit) { hits.length = 0; level = LAST + 1; break; }
      hits.push(hit);
      level = Math.max(level, hit.how === 2 ? LAST : (hit === text ? 5 : 2) + hit.how);
    }
    if (quoted && !quoted.how && level > 3) return { e, level: 4, hits: [quoted] };
    return level > LAST ? null : { e, level, hits };
  };
  // Someone's whole name: then only events that name them, under any spelling, in the order of
  // their dates, and not every John with something young.
  const joined = (list, k) => list.map(t => t[k]).join("");
  const person = q => q.all.length > 1 && q.decade === null && events.flatMap(e => e.fields).find(f => f.kind === "person" &&
    f.spellings.some(list => ["a", "b"].some(k => joined(list, k) === joined(q.all, k))));
  const named = (e, who) => {
    for (const f of e.fields) for (const name of who.spellings) {
      const m = fitField(name, f);
      if (m && !m.how) return { e, hits: [m] };
    }
    return null;
  };

  const find = text => {
    const q = ask(text);
    if (q.decade === null && joined(q.all, "a").length < 2) return null;      // not enough to go on
    const who = person(q);
    if (who) return { events: events.map(e => named(e, who)).filter(Boolean), threads: [] };
    let list = events.map(e => look(e, q)).filter(Boolean);
    if (list.some(r => r.level < LAST)) list = list.filter(r => r.level < LAST);
    list.sort((x, y) => x.level - y.level || x.e.i - y.e.i);
    const lines = q.decade === null ? threads.map(t => look(t, q)).filter(r => r && r.level < LAST) : [];
    return { events: list, threads: lines };
  };

  // ------------------------------------------------------------ the list
  const el = (tag, cls, ...kids) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    n.append(...kids);
    return n;
  };
  // Some text with the words that matched marked, or (long text) the part around the first of them.
  const marked = (text, at, most = Infinity) => {
    const spots = [...new Map(at.map(w => [w.from, w])).values()].sort((a, b) => a.from - b.from);
    let start = 0, end = text.length;
    if (end > most) {
      const first = spots.length ? spots[0].from : 0;
      start = first < most * .6 ? 0 : text.indexOf(" ", first - most * .4) + 1;
      if (start + most < end) end = text.lastIndexOf(" ", start + most);
    }
    const out = [start ? "…" : ""];
    let pos = start;
    for (const w of spots) {
      if (w.from < pos || w.to > end) continue;
      out.push(text.slice(pos, w.from), el("mark", "", text.slice(w.from, w.to)));
      pos = w.to;
    }
    out.push(text.slice(pos, end), end < text.length ? "…" : "");
    return out.filter(Boolean);
  };
  const row = ({ e, hits }) => {
    const by = kind => hits.filter(h => h.f && h.f.kind === kind);
    const parts = kind => [...new Set(by(kind).map(h => h.f))].map(f => marked(f.text, by(kind).filter(h => h.f === f).flatMap(h => h.at)));
    // Why it's here, when the title doesn't say: who, which craft, whose, or the words around the match.
    const why = [...parts("person"), ...parts("craft"), ...parts("who")].flatMap((p, i) => (i ? [" · ", ...p] : p));
    const quote = by("teaser");
    const a = el("a", "", el("span", "search-date", e.d), el("span", "search-title", ...marked(e.t, by("title").flatMap(h => h.at))));
    if (why.length) a.append(el("span", "search-why", ...why));
    if (quote.length) a.append(el("span", "search-why", ...marked(e.v, quote.flatMap(h => h.at), 130)));
    a.href = href(`${e.id}/`);
    return el("li", "", a);
  };
  const thread = ({ e, hits }) => {
    const a = el("a", "", el("span", "search-date", "Thread"), el("span", "search-title", ...marked(e.t, hits.flatMap(h => h.at))));
    a.href = href(`threads/${e.id}/`);
    return el("li", "", a);
  };

  // Fill `list` with what `text` finds; returns the line to say above it.
  const show = (text, list) => {
    const found = find(text);
    if (!found) { list.replaceChildren(); return ""; }
    list.replaceChildren(...found.threads.map(thread), ...found.events.map(row));
    const n = found.events.length, t = found.threads.length;
    const count = (k, word) => `${k} ${word}${k === 1 ? "" : "s"}`;
    if (!n && !t) return `Nothing found for “${text.trim()}”. Try fewer words or another spelling.`;
    return [t && count(t, "thread"), n && count(n, "event")].filter(Boolean).join(", ");
  };
  return { find, show };
};
