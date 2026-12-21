// History of Spaceflight: the Commons relay, browser side (see scripts/commons_relay.py).
// Run it on any https://commons.wikimedia.org page (Claude runs it in the desktop app's
// built-in browser). It fetches serially, keeps the answers in memory, and HOS.bundle()
// saves everything new as one .tar for the workspace to ingest. Defines window.HOS:
//   HOS.start(HOS.discover, events)   events: [{id, cats: [...], searches: [...], thumbs: 10}]
//   HOS.start(HOS.fulfil, [job])      job: the output of `commons_relay.py needed --js`
//   HOS.progress                      {done, total, running, errors}
//   HOS.bundle("relay-1")             download what's new as relay-1.tar; HOS.resave() repeats it
(() => {
  const H = (window.HOS = window.HOS || {});
  H.answers = H.answers || {};          // "cat|...", "search|...", "page|File:..." -> JSON
  H.files = H.files || {};              // upload.wikimedia.org URL -> Blob
  H.sent = H.sent || new Set();         // keys and URLs already in a bundle
  H.log = H.log || [];
  // The same title filters as scripts/starter_sheets.py (people shots are Kalin's to pick).
  const PEOPLE = /astronaut|cosmonaut|portrait|\bcrew\b|commander|\bpilot\b|president|premier|nixon|brezhnev|kosygin|\bford\b|carter|gagarin|tereshkova|\bdr\.|\bmr\.|\bmrs\.|\bwife\b|family|aldrin|armstrong|cernan|schmitt|(?<!new )shepard|mitchell|roosa|scott|irwin|worden|lovell|haise|swigert|conrad|kerwin|weitz|stafford|slayton|brand|leonov|kubasov|dobrovolsky|volkov|patsayev|lazarev|makarov|remek|gubarev|sagan|drake|van allen|kalam|rao\b/i;
  const JUNK = /stamp|colnect|\bmap\b|diagram|\bchart\b|\bgraph\b|logo|patch|insignia|emblem|scaled|comparison|trajectory|signature|\bcoin|medal|badge|\bcard\b|poster/i;
  const OK_LICENSE = /^(public domain|pd|cc0|no restrictions|no known copyright|cc[ -]by|kogl|godl)/i;
  const UPLOAD = "https://upload.wikimedia.org/wikipedia/commons/";
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  H.normTitle = (t) => {
    try { t = decodeURIComponent(t); } catch (e) { /* a literal % */ }
    t = t.replace(/_/g, " ").trim();
    const i = t.indexOf(":");
    let ns = "File", rest = t;
    if (i > 0) { ns = t.slice(0, i); rest = t.slice(i + 1); }
    ns = ns[0].toUpperCase() + ns.slice(1).toLowerCase();
    return ns + ":" + rest[0].toUpperCase() + rest.slice(1);
  };

  // One API request at a time, waiting when Commons asks (429, maxlag, too busy).
  H.call = async (params) => {
    const q = new URLSearchParams(Object.assign({}, params, { format: "json", maxlag: "5" }));
    for (let attempt = 0; attempt < 6; attempt++) {
      const r = await fetch("/w/api.php?" + q, { credentials: "omit" });
      if (r.status === 429 || r.status === 503) {
        await sleep(1000 * (+r.headers.get("Retry-After") || 20));
        continue;
      }
      const j = await r.json();
      if (j.error && /maxlag|toobusy|ratelimited/i.test(j.error.code)) {
        await sleep(5000 * (attempt + 1));
        continue;
      }
      return j;
    }
    throw new Error("Commons API kept refusing: " + JSON.stringify(params).slice(0, 120));
  };

  // starter_sheets.category_files: JPEGs in a category, plus two subcategories when it has few.
  H.cat = async (cat, depth = 1) => {
    const title = H.normTitle(cat.startsWith("Category:") ? cat : "Category:" + cat);
    const key = "cat|" + title;
    if (!H.answers[key])
      H.answers[key] = await H.call({ action: "query", generator: "categorymembers", gcmtitle: title,
        gcmtype: "file|subcat", gcmlimit: "200", prop: "imageinfo", iiprop: "size|mime" });
    let out = [], subcats = [];
    for (const p of Object.values((H.answers[key].query || {}).pages || {})) {
      if (p.title.startsWith("Category:")) subcats.push(p.title.slice(9));
      else if (p.imageinfo && p.imageinfo[0].mime === "image/jpeg")
        out.push([p.title, p.imageinfo[0].width, p.imageinfo[0].height]);
    }
    if (depth && out.length < 8)
      for (const s of subcats.sort().slice(0, 2)) out = out.concat(await H.cat(s, depth - 1));
    return out;
  };

  // starter_sheets.commons_search_titles (errors such as "too busy" aren't kept).
  H.search = async (q) => {
    const key = "search|" + q;
    for (let i = 0; i < 3 && !H.answers[key]; i++) {
      const j = await H.call({ action: "query", list: "search", srsearch: q, srnamespace: "6", srlimit: "40" });
      if (!j.error) H.answers[key] = j;
      else await sleep(15000);
    }
    return ((H.answers[key] || {}).query || { search: [] }).search.map((x) => x.title);
  };

  // media_lookup.commons_items, one page per file, with a 330 px thumbnail URL.
  H.pages = async (titles) => {
    titles = [...new Set(titles.map(H.normTitle))].filter((t) => !H.answers["page|" + t]);
    for (let i = 0; i < titles.length; i += 20) {
      const j = await H.call({ action: "query", titles: titles.slice(i, i + 20).join("|"),
        prop: "imageinfo|templates|categories", iiprop: "url|size|extmetadata|mime|metadata",
        iiurlwidth: "330", tlnamespace: "10", tllimit: "500", clshow: "hidden", cllimit: "500" });
      for (const p of Object.values((j.query || {}).pages || {})) {
        for (const ii of p.imageinfo || [])   // EXIF is bulky; only a video's length is used
          ii.metadata = (ii.metadata || []).filter((m) => m && /^(length|playtime_seconds)$/.test(m.name));
        H.answers["page|" + H.normTitle(p.title)] = p;
      }
    }
  };

  H.file = async (url) => {
    url = url.split("?")[0].replace("//thumb.wikimedia.org/", "//upload.wikimedia.org/");
    if (H.files[url]) return true;
    for (let attempt = 0; attempt < 5; attempt++) {
      const r = await fetch(url, { credentials: "omit" });
      if (r.status === 429 || r.status === 503) {
        await sleep(1000 * (+r.headers.get("Retry-After") || 20));
        continue;
      }
      if (!r.ok) { H.log.push(r.status + " " + url); return false; }
      H.files[url] = await r.blob();
      return true;
    }
    H.log.push("gave up " + url);
    return false;
  };

  // 'T1280 a/ab/Name.jpg [suffix]' -> a thumbnail URL, 'O a/ab/Name.jpg' -> the original.
  H.expand = (f) => {
    let m = f.match(/^T(\d+) (\S+)(?: (\S+))?$/);
    if (m) return UPLOAD + "thumb/" + m[2] + "/" + m[1] + "px-" + m[2].split("/").pop() + (m[3] || "");
    m = f.match(/^O (\S+)$/);
    return m ? UPLOAD + m[1] : f;
  };

  // What starter_sheets.py will ask for an event, fetched ahead (a little more than it needs).
  H.discover = async (ev) => {
    let fromCats = [];
    for (const c of ev.cats || []) fromCats = fromCats.concat(await H.cat(c));
    const size = new Map(fromCats.map(([t, w, h]) => [t, [w, h]]));
    const cats = [...size].sort((a, b) => b[1][0] * b[1][1] - a[1][0] * a[1][1])
      .filter(([, [w, h]]) => Math.max(w, h) >= 700).map((x) => x[0]);
    let fromSearch = [];
    for (const q of ev.searches || []) fromSearch = fromSearch.concat(await H.search(q + " filemime:image/jpeg"));
    const titles = [...new Set(cats.slice(0, 30).concat(fromSearch))]
      .filter((t) => !PEOPLE.test(t) && !JUNK.test(t)).slice(0, 50);
    await H.pages(titles);
    let n = 0;
    for (const t of titles) {
      const ii = ((H.answers["page|" + H.normTitle(t)] || {}).imageinfo || [])[0];
      if (!ii || Math.max(ii.width, ii.height) < 700 || !/\.jpe?g$/i.test(t)) continue;
      const lic = ((ii.extmetadata || {}).LicenseShortName || {}).value || "";
      if (!OK_LICENSE.test(lic.trim())) continue;
      if (n++ >= (ev.thumbs || 10)) break;
      if (ii.thumburl) await H.file(ii.thumburl);
    }
    return { id: ev.id, titles: titles.length, thumbs: Math.min(n, ev.thumbs || 10) };
  };

  // Whatever the scripts asked for and didn't find (commons_relay.py needed --js).
  H.fulfil = async (job) => {
    for (const c of job.cats || []) await H.cat(c, 0);
    for (const s of job.searches || []) await H.search(s);
    if (job.pages) await H.pages(job.pages);
    for (const f of job.files || []) {
      await H.file(H.expand(f));
      if (H.progress) H.progress.files = (H.progress.files || 0) + 1;
    }
  };

  // Run fn over items in the background; poll HOS.progress.
  H.start = (fn, items) => {
    H.progress = { done: 0, total: items.length, running: true, errors: [] };
    (async () => {
      for (const it of items) {
        try { await fn(it); } catch (e) { H.progress.errors.push(String(e).slice(0, 200)); }
        H.progress.done++;
      }
      H.progress.running = false;
    })();
    return H.progress;
  };

  function tarHeader(name, size) {
    const h = new Uint8Array(512), enc = new TextEncoder();
    const put = (s, off, len) => h.set(enc.encode(s).slice(0, len), off);
    put(name, 0, 100); put("0000644\0", 100, 8); put("0000000\0", 108, 8); put("0000000\0", 116, 8);
    put(size.toString(8).padStart(11, "0") + "\0", 124, 12);
    put(Math.floor(Date.now() / 1000).toString(8).padStart(11, "0") + "\0", 136, 12);
    put("        ", 148, 8); put("0", 156, 1); put("ustar\0", 257, 6); put("00", 263, 2);
    let sum = 0;
    for (const b of h) sum += b;
    put(sum.toString(8).padStart(6, "0") + "\0 ", 148, 8);
    return h;
  }

  // Everything fetched since the last bundle, as <name>.tar in the browser's downloads.
  H.bundle = async (name) => {
    const enc = new TextEncoder(), parts = [], index = { api: {}, files: {} };
    const sha = async (s) => [...new Uint8Array(await crypto.subtle.digest("SHA-1", enc.encode(s)))]
      .map((b) => b.toString(16).padStart(2, "0")).join("");
    const add = (path, bytes) => parts.push(tarHeader(path, bytes.length), bytes,
      new Uint8Array((512 - (bytes.length % 512)) % 512));
    for (const [k, v] of Object.entries(H.answers)) {
      if (H.sent.has(k)) continue;
      const p = "api/" + (await sha(k)) + ".json";
      add(p, enc.encode(JSON.stringify(v))); index.api[k] = p; H.sent.add(k);
    }
    for (const [u, b] of Object.entries(H.files)) {
      if (H.sent.has(u)) continue;
      const p = "files/" + (await sha(u));
      add(p, new Uint8Array(await b.arrayBuffer())); index.files[u] = p; H.sent.add(u);
    }
    add("index-" + name + ".json", enc.encode(JSON.stringify(index)));
    parts.push(new Uint8Array(1024));
    H.last = { name, blob: new Blob(parts, { type: "application/x-tar" }) };
    H.resave();
    return { name: name + ".tar", answers: Object.keys(index.api).length,
      files: Object.keys(index.files).length, mb: +(H.last.blob.size / 1e6).toFixed(1) };
  };
  H.resave = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(H.last.blob);
    a.download = H.last.name + ".tar";
    document.body.appendChild(a); a.click(); a.remove();
  };
  return "HOS ready";
})();
