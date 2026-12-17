// YouTube helpers for picking Watch-row videos (PLAN, Phase 3, "Watch row").
//
// YouTube isn't reachable from Claude's workspace, and Exa can't read channel pages or
// transcripts, so the 2026-12-17 batch read YouTube in Kalin's built-in browser (the
// Claude desktop app's browser pane). Open any youtube.com page there, then paste one of
// these into the browser's JavaScript tool. Nothing here signs in or changes anything;
// it only reads public pages. Keep results short: they come back into the chat.
//
// 1. A channel's whole Videos tab (live streams and Shorts aren't on it). Open
//    https://www.youtube.com/@<handle>/videos first. Big channels take minutes (Scott
//    Manley's ~2,900 videos took about four), so start it and check back.
//    Saves [id, length, age, title] rows in sessionStorage, which survives navigating
//    within the same tab.
window.__job = (async () => {
  const key = 'vids_' + location.pathname.split('/')[1];
  const items = () => document.querySelectorAll('ytd-rich-item-renderer');
  let prev = -1, same = 0;
  for (let i = 0; i < 900; i++) {
    window.scrollTo(0, document.documentElement.scrollHeight);
    await new Promise(r => setTimeout(r, 700));
    const n = items().length; if (n === prev) { if (++same >= 6) break; } else same = 0; prev = n;
  }
  const rows = [...items()].map(it => {
    const a = it.querySelector('a[href*="/watch?v="]'); if (!a) return null;
    const txt = it.innerText.split('\n').map(s => s.trim()).filter(Boolean);
    return [new URL(a.href).searchParams.get('v'),
            txt.find(s => /^\d+:\d\d(:\d\d)?$/.test(s)) || '',
            (txt.find(s => /ago$/.test(s)) || '').replace(' ago', ''),
            (it.querySelector('h3')?.textContent || '').trim().replace(/\s+/g, ' ')];
  }).filter(Boolean);
  sessionStorage.setItem(key, JSON.stringify(rows));
  return rows.length;
})();

// 2. YouTube's own search, videos only, without leaving the page:
//    await yts('Luna 9 first soft landing 1966')  ->  [id, length, age, views, channel, title]
// Many brand-new channels with a handful of views are AI narration over stock footage:
// skip them. Prefer the agencies, museums, newsreel archives and the channels in
// docs/notes/video-catalog.md.
async function yts(q, n = 6) {
  const html = await fetch('/results?search_query=' + encodeURIComponent(q) + '&sp=EgIQAQ%253D%253D').then(r => r.text());
  const d = JSON.parse(html.match(/var ytInitialData = (\{.*?\});<\/script>/s)[1]);
  const out = [];
  const walk = o => { if (!o || typeof o !== 'object') return;
    if (o.videoRenderer) { const v = o.videoRenderer; out.push([v.videoId, v.lengthText?.simpleText || 'LIVE?',
      v.publishedTimeText?.simpleText || '', v.viewCountText?.simpleText || '', v.ownerText?.runs?.[0]?.text,
      v.title?.runs?.map(r => r.text).join('')]); return; }
    for (const k in o) walk(o[k]); };
  walk(d); return out.slice(0, n);
}

// 3. One video's facts for data/videos.yaml: exact length, publish date, whether it was a
//    live stream (not allowed) or can't be embedded, and the chapter lines of its
//    description (use them for start and end).
async function vid(id) {
  const html = await fetch('/watch?v=' + id).then(r => r.text());
  const p = JSON.parse(html.match(/var ytInitialPlayerResponse = (\{.*?\});(?:var |<\/script>)/s)[1]);
  const vd = p.videoDetails, desc = vd.shortDescription || '';
  return { id, title: vd.title, channel: vd.author, seconds: +vd.lengthSeconds,
    published: (p.microformat?.playerMicroformatRenderer?.publishDate || '').slice(0, 10),
    live: vd.isLiveContent, embeddable: p.playabilityStatus?.playableInEmbed,
    chapters: desc.split('\n').filter(l => /^\s*\(?\d{1,2}:\d\d(:\d\d)?\)?\s*[-–—:|]?\s*\S/.test(l)) };
}

// 4. Where a word is said, for a start time in a video without chapters. YouTube refuses
//    transcript requests made from a script, so this opens the page's own "Show
//    transcript" panel. Navigate to the video first, then run with your words:
//    const WORDS = ['fruit fl', 'albert'];   ->  "5:37 sent up fruit flies aboard a ..."
const WORDS = [];
await (async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  for (let i = 0; i < 20 && !document.querySelector('ytd-video-description-transcript-section-renderer button'); i++) {
    document.querySelector('#description-inline-expander #expand, tp-yt-paper-button#expand')?.click(); await sleep(600); }
  document.querySelector('video')?.pause();
  const b = document.querySelector('ytd-video-description-transcript-section-renderer button');
  if (!b) return 'no transcript';
  b.click(); let segs = [];
  for (let i = 0; i < 30 && !segs.length; i++) { await sleep(500);
    segs = [...document.querySelectorAll('ytd-transcript-segment-renderer, transcript-segment-view-model')]; }
  document.querySelector('video')?.pause();
  const rows = segs.map(s => { const x = s.textContent.trim().replace(/\s+/g, ' ');
    return [(x.match(/^\d+:\d\d(:\d\d)?/) || ['?'])[0], x.replace(/^\d+:\d\d(:\d\d)?\s*(\d+ (hours?|minutes?|seconds?),?\s*)*/, '')]; });
  return WORDS.map(w => w + ': ' + rows.filter(r => new RegExp(w, 'i').test(r[1])).slice(0, 5)
    .map(r => r[0] + ' ' + r[1].slice(0, 60)).join(' || ')).join('\n');
})();
