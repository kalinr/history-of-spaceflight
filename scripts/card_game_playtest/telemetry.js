// Telemetry: playtest by simulation.
// You hold your cards facing away: everyone can see them except you. The team builds one
// row per suit; a card may be launched onto either end of its suit's row: the left end if it
// is lower than every card there, the right end if it is higher. A card that belongs in the
// middle is lost and adds debris. (opts.both = false tries rows that only grow to the right.)
// On your turn: give telemetry (spend a comms token: point out every card in one teammate's
// hand that is one suit, or every card from one decade), archive a card (discard, get a
// token back, draw), or launch a card (then draw).
// The game ends on the third debris, or one round after the draw pile runs out.
// After a memorial card is launched, the next player may not launch.
// Score: the number of cards in the rows.
//
// The bots launch what they know is safe, take a risk when the odds are good, and choose
// the telemetry that makes a teammate's best card safe. They use none of the conventions a
// practiced team would invent, so treat their scores as a first evening's play.
// Run: node telemetry.js [games per line]
const { loadDeck, rng, shuffled, pct, mean, quantile } = require("./common");

const DECK = loadDeck();
const SUITS = ["people", "moon", "worlds", "earth", "orbit"];
const CARDS = DECK.map(c => ({ n: c.n, s: SUITS.indexOf(c.suit), d: c.decade, mem: c.mem }));
const DECADES = [...new Set(CARDS.map(c => c.d))].sort((a, b) => a - b);
const DIDX = {}; DECADES.forEach((d, i) => { DIDX[d] = i; });
CARDS.forEach(c => { c.di = DIDX[c.d]; });
const ALLDEC = (1 << DECADES.length) - 1;

function handSize(P) { return P <= 3 ? 5 : 4; }

function game(opts, rnd) {
  const P = opts.players, H = opts.hand || handSize(P);
  const D = opts.deck || (P <= 4 ? 50 : 60), TOK = opts.tokens || 8, MAXDEB = opts.debris || 3;
  const deck = shuffled(CARDS, rnd).slice(0, D);
  const trace = opts.trace || (() => {}); // told every move, for telemetry_screen_check.js
  trace("deck", deck.map(c => c.n));
  const inGame = new Uint8Array(101); deck.forEach(c => { inGame[c.n] = 1; });
  // each held card: {c, sm: possible suits (bitmask), dm: possible decades (bitmask), age}
  const hands = [];
  let clock = 0;
  const draw = () => ({ c: deck.pop(), sm: 31, dm: ALLDEC, age: clock++ });
  for (let p = 0; p < P; p++) { const h = []; for (let i = 0; i < H; i++) h.push(draw()); hands.push(h); }
  const top = [0, 0, 0, 0, 0];
  const bot = [0, 0, 0, 0, 0];   // lowest card in each row (0 = empty row)
  const BOTH = opts.both !== false;
  const fits = c => top[c.s] === 0 || c.n > top[c.s] || (BOTH && c.n < bot[c.s]);
  const out = new Uint8Array(101); // placed or discarded: seen by all
  let tokens = TOK, debris = 0, score = 0, turn = 0, p = 0, noLaunch = false, finalTurns = -1;
  let clues = 0, discards = 0, launches = 0, misfires = 0, skipped = 0;

  // cards a player cannot rule out for their own hand: everything not visible to them.
  // (Players know which cards exist, not which were set aside, so they reason over the whole deck.)
  function pool(me) {
    const seen = out.slice();
    for (let q = 0; q < P; q++) if (q !== me) for (const k of hands[q]) seen[k.c.n] = 1;
    return CARDS.filter(c => !seen[c.n]);
  }
  function judge(k, pl) {
    let n = 0, ok = 0, skip = 0;
    for (const c of pl) {
      if (!((k.sm >> c.s) & 1) || !((k.dm >> c.di) & 1)) continue;
      n++;
      if (fits(c)) { ok++; skip += GAP[c.n]; }
    }
    return { n, p: n ? ok / n : 0, skip: ok ? skip / ok : 0 };
  }
  // GAP[n]: the live cards of the same suit that launching card n would pass over for good
  const GAP = new Int16Array(101);
  function refreshGaps() {
    // CARDS are in number order, so one pass per suit counts the live cards below each card
    // above the row: live cards between the row's top and the card; below it: between the card and the row's bottom
    const live = [0, 0, 0, 0, 0];
    for (const x of CARDS) { if (x.n > top[x.s]) { GAP[x.n] = live[x.s]; if (!out[x.n]) live[x.s]++; } }
    if (BOTH) {
      const liveDown = [0, 0, 0, 0, 0];
      for (let i = CARDS.length - 1; i >= 0; i--) { const x = CARDS[i]; if (top[x.s] && x.n < bot[x.s]) { GAP[x.n] = liveDown[x.s]; if (!out[x.n]) liveDown[x.s]++; } }
    }
    for (const x of CARDS) if (top[x.s] && x.n <= top[x.s] && !(BOTH && x.n < bot[x.s])) GAP[x.n] = 0;
  }

  while (true) {
    const h = hands[p];
    refreshGaps();
    const pl = pool(p);
    const mine = h.map(k => judge(k, pl));
    let act = null;
    // 1. a card I know is safe
    if (!noLaunch) {
      let bi = -1;
      for (let i = 0; i < h.length; i++) if (mine[i].p === 1 && (bi < 0 || mine[i].skip < mine[bi].skip)) bi = i;
      if (bi >= 0 && (mine[bi].skip <= (opts.patience === undefined ? 3 : opts.patience) || tokens === 0)) act = { kind: "launch", i: bi };
      else if (bi >= 0) act = { kind: "maybe", i: bi };
    }
    // 2. telemetry for a teammate
    if ((!act || act.kind === "maybe") && tokens > 0) {
      let best = null;
      for (let step = 1; step < P; step++) {
        const q = (p + step) % P, hq = hands[q];
        const plq = pool(q);
        const before = hq.map(k => judge(k, plq));
        const tryClue = (kind, val) => {
          let total = 0, touched = 0;
          for (let i = 0; i < hq.length; i++) {
            const k = hq[i], c = k.c;
            const hit = kind === "s" ? c.s === val : c.di === val;
            if (hit) touched++;
            const k2 = { sm: kind === "s" ? (hit ? 1 << val : k.sm & ~(1 << val)) : k.sm, dm: kind === "d" ? (hit ? 1 << val : k.dm & ~(1 << val)) : k.dm };
            const after = judge(k2, plq);
            const playable = fits(c);
            if (playable && after.p === 1 && before[i].p < 1) total += 1 / (1 + 0.5 * GAP[c.n]);
            else if (playable) total += 0.25 * (after.p - before[i].p) / (1 + 0.5 * GAP[c.n]);
            else if (after.p === 0 && before[i].p > 0) total += 0.25;
          }
          if (!touched) return;
          total -= 0.02 * step; // sooner is better
          if (!best || total > best.total) best = { q, clueKind: kind, val, total };
        };
        for (let s = 0; s < 5; s++) tryClue("s", s);
        for (let d = 0; d < DECADES.length; d++) tryClue("d", d);
      }
      if (best && best.total >= (act ? 0.5 : 0.2)) act = { ...best, kind: "clue" };
      else if (act) act = { kind: "launch", i: act.i };
    } else if (act && act.kind === "maybe") act = { kind: "launch", i: act.i };
    // 3. a calculated risk
    if (!act && !noLaunch) {
      let bi = -1;
      for (let i = 0; i < h.length; i++) if (bi < 0 || mine[i].p > mine[bi].p) bi = i;
      const need = debris === 0 ? (opts.risk1 || 0.8) : debris === 1 ? (opts.risk2 || 0.9) : (opts.risk3 || 1.01);
      if (bi >= 0 && mine[bi].p >= need && (h[bi].sm !== 31 || h[bi].dm !== ALLDEC)) act = { kind: "launch", i: bi };
    }
    // 4. archive: the card least likely to be of use, oldest first
    if (!act) {
      if (tokens >= TOK && !noLaunch) {
        // nothing to gain from archiving at full comms: take the best gamble or the oldest card
        let bi = 0; for (let i = 1; i < h.length; i++) if (mine[i].p > mine[bi].p) bi = i;
        act = mine[bi].p >= 0.6 && debris < MAXDEB - 1 ? { kind: "launch", i: bi } : { kind: "discard", i: pickDiscard() };
      } else act = { kind: "discard", i: pickDiscard() };
    }
    function pickDiscard() {
      let bi = 0, bv = Infinity;
      for (let i = 0; i < h.length; i++) {
        const known = (h[i].sm !== 31 ? 1 : 0) + (h[i].dm !== ALLDEC ? 1 : 0);
        const v = mine[i].p * 10 + known * 2 + h[i].age / 1000;
        if (v < bv) { bv = v; bi = i; }
      }
      return bi;
    }

    noLaunch = false;
    if (act.kind === "clue") { tokens--; clues++; }
    if (act.kind === "clue") { applyClue(act); trace("hint", act.q, act.clueKind === "s" ? "suit" : "decade", act.clueKind === "s" ? SUITS[act.val] : DECADES[act.val]); }
    else {
      const k = h.splice(act.i, 1)[0];
      trace(act.kind, k.c.n);
      if (act.kind === "launch") {
        launches++;
        if (fits(k.c)) {
          skipped += GAP[k.c.n];
          if (top[k.c.s] === 0) { top[k.c.s] = k.c.n; bot[k.c.s] = k.c.n; }
          else if (k.c.n > top[k.c.s]) top[k.c.s] = k.c.n; else bot[k.c.s] = k.c.n;
          score++;
          if (opts.memorial && k.c.mem) noLaunch = true;
        } else { debris++; misfires++; }
      } else { discards++; if (tokens < TOK) tokens++; }
      out[k.c.n] = 1;
      if (deck.length) { h.push(draw()); if (!deck.length) finalTurns = P; }
      if (debris >= MAXDEB) return { score, end: "debris", turn, clues, discards, launches, misfires, skipped };
    }
    function applyClue(a) {
      for (const k of hands[a.q]) {
        const hit = a.clueKind === "s" ? k.c.s === a.val : k.c.di === a.val;
        if (a.clueKind === "s") k.sm = hit ? 1 << a.val : k.sm & ~(1 << a.val);
        else k.dm = hit ? 1 << a.val : k.dm & ~(1 << a.val);
      }
    }
    if (finalTurns >= 0) { if (finalTurns === 0) return { score, end: "deck", turn, clues, discards, launches, misfires, skipped }; finalTurns--; }
    if (hands.every(x => x.length === 0)) return { score, end: "deck", turn, clues, discards, launches, misfires, skipped };
    p = (p + 1) % P; turn++;
    if (turn > 2000) return { score, end: "stuck", turn, clues, discards, launches, misfires, skipped };
  }
}

function run(label, opts, n) {
  const rnd = rng(31337);
  const scores = [], turns = []; let deb = 0, stuck = 0, cl = 0, di = 0, la = 0, mi = 0;
  for (let i = 0; i < n; i++) {
    const r = game(opts, rnd);
    scores.push(r.score); turns.push(r.turn);
    if (r.end === "debris") deb++;
    if (r.end === "stuck") stuck++;
    cl += r.clues; di += r.discards; la += r.launches; mi += r.misfires;
  }
  console.log(`${label.padEnd(34)} score mean ${mean(scores).toFixed(1).padStart(5)}   middle 80% ${quantile(scores, 0.1)}-${quantile(scores, 0.9)}   best ${Math.max(...scores)}   turns ${mean(turns).toFixed(0)}   per game: telemetry ${(cl / n).toFixed(0)}, archived ${(di / n).toFixed(0)}, launched ${(la / n).toFixed(0)}, lost ${(mi / n).toFixed(1)}   ended on debris ${pct(deb, n)}${stuck ? "   NEVER ENDED " + stuck : ""}`);
}

// A team that could see every card, for the ceiling: launch the card that shuts out the
// fewest others, archive what can no longer be launched.
function seeAll(P, H, D, rnd) {
  const deck = shuffled(CARDS, rnd).slice(0, D);
  const hands = []; for (let p = 0; p < P; p++) hands.push(deck.splice(0, H));
  const top = [0, 0, 0, 0, 0], bot = [0, 0, 0, 0, 0];
  const fits = c => top[c.s] === 0 || c.n > top[c.s] || c.n < bot[c.s];
  const inPlay = () => hands.flat().concat(deck);
  const gap = c => inPlay().filter(x => x !== c && x.s === c.s && fits(x) && (top[c.s] === 0 ? false : c.n > top[c.s] ? x.n > top[c.s] && x.n < c.n : x.n < bot[c.s] && x.n > c.n)).length;
  let score = 0, p = 0, final = -1;
  while (true) {
    const h = hands[p];
    if (h.length) {
      const playable = h.filter(fits).map(c => ({ c, g: gap(c) })).sort((a, b) => a.g - b.g);
      const dead = h.filter(c => !fits(c));
      let pick, launch = false;
      if (playable.length && (playable[0].g <= 1 || !dead.length)) { pick = playable[0].c; launch = true; }
      else pick = dead.length ? dead[0] : h[0];
      h.splice(h.indexOf(pick), 1);
      if (launch) { score++; if (top[pick.s] === 0) top[pick.s] = bot[pick.s] = pick.n; else if (pick.n > top[pick.s]) top[pick.s] = pick.n; else bot[pick.s] = pick.n; }
      if (deck.length) { h.push(deck.pop()); if (!deck.length) final = P; }
    }
    if (final >= 0) { if (final === 0) return score; final--; }
    if (hands.every(x => !x.length)) return score;
    p = (p + 1) % P;
  }
}

if (require.main === module) {
  const n = +(process.argv[2] || 400);
  console.log(`Telemetry: ${n} games per line`);
  console.log("\nas written (50 cards for 2-4 players, 60 for 5-6)");
  for (const P of [2, 3, 4, 5, 6]) run(`  ${P} players`, { players: P, memorial: true }, n);
  console.log("\nmore or fewer comms tokens (4 players)");
  for (const t of [6, 8, 10]) run(`  ${t} tokens`, { players: 4, memorial: true, tokens: t }, n);
  console.log("\nif everyone could see every card (the ceiling)");
  for (const P of [2, 4, 6]) {
    const rnd = rng(5), xs = [];
    for (let i = 0; i < n; i++) xs.push(seeAll(P, handSize(P), P <= 4 ? 50 : 60, rnd));
    console.log(`  ${P} players`.padEnd(34) + ` score mean ${mean(xs).toFixed(1).padStart(5)}   middle 80% ${quantile(xs, 0.1)}-${quantile(xs, 0.9)}`);
  }
  console.log("\nrows that grow only to the right (not used: too few cards get home)");
  for (const P of [2, 4]) run(`  ${P} players`, { players: P, memorial: true, both: false }, n);
}
module.exports = { game };
