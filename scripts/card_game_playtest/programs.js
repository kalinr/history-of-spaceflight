// Programs: playtest by simulation.
// A program is a row of cards of one suit with suit numbers in a row (Moon 7, 8, 9).
// Programs are built on the table: start one with two neighbours from your hand, then
// anyone may add a card to either end. A suit is flying once a program in it has NEED cards.
// Get every suit flying before the budget (the draw pile) runs out.
// Each turn: take one proposal (face-up card); play to the table; optionally hand one card
// to a teammate; come down to the hand limit; then the oldest proposal is cut.
// While a memorial card lies among the proposals, its suit is on stand-down: nothing may be
// started or added in that suit.
//
// The bots take the proposal worth most to the team, leave a card a teammate can use at
// once, and hand off a card when it sits next to a neighbour in someone else's hand. They
// never take a memorial card just to end a stand-down, which people will.
// Run: node programs.js [games per line]
const { loadDeck, rng, shuffled, pct, mean } = require("./common");

const DECK = loadDeck();
const SUITS = ["people", "moon", "worlds", "earth", "orbit"];
const CARD = {}; DECK.forEach(c => { CARD[c.n] = { n: c.n, s: SUITS.indexOf(c.suit), r: c.rank, mem: c.mem }; });
const PER_SUIT = 20;

function game(opts, rnd) {
  const P = opts.players;
  const LIMIT = opts.limit || (P === 1 ? 8 : 5);        // hand limit: 5, or 8 playing alone
  const START = opts.start !== undefined ? opts.start : (P === 1 ? 5 : 3);
  const M = opts.market || 5;
  const NEED = opts.need || 3;
  const OPEN = opts.open || 2;          // cards needed to start a program (2 = a pair; 3 = a full run)
  const deck = shuffled(DECK.map(c => c.n), rnd);
  const trace = opts.trace || (() => {}); // told every move, for programs_screen_check.js
  trace("deck", deck.slice());
  const hands = [];
  for (let p = 0; p < P; p++) hands.push(deck.splice(0, START).map(n => CARD[n]));
  const market = deck.splice(0, M).map(n => CARD[n]);
  const table = [[], [], [], [], []];   // per suit: list of {min, max}
  const gone = [new Set(), new Set(), new Set(), new Set(), new Set()]; // ranks cut or discarded, per suit
  let turn = 0, p = 0, passes = 0, sdTurns = 0;

  const len = g => g.max - g.min + 1;
  const done = s => table[s].some(g => len(g) >= NEED);
  const allDone = () => [0, 1, 2, 3, 4].every(done);
  const stoodDown = s => opts.memorial && market.some(c => c.mem && c.s === s);
  const onTable = (s, r) => table[s].some(g => r >= g.min && r <= g.max);
  const avail = (s, r) => r >= 1 && r <= PER_SUIT && !gone[s].has(r) && !onTable(s, r);
  // can this program still reach NEED cards?
  function alive(s, g) {
    let lo = g.min, hi = g.max;
    while (avail(s, lo - 1)) lo--;
    while (avail(s, hi + 1)) hi++;
    return hi - lo + 1 >= NEED;
  }
  const live = s => table[s].filter(g => alive(s, g));

  function holders(s, r, except) {
    for (let q = 0; q < P; q++) if (hands[q].some(c => c !== except && c.s === s && c.r === r)) return q;
    return -1;
  }
  // what a card is worth to player p (in hand or as a proposal)
  function value(card, p) {
    const s = card.s, r = card.r;
    if (done(s)) return 0;
    const progs = live(s);
    let v = 0;
    for (const g of progs) {
      if (r === g.min - 1 || r === g.max + 1) v = Math.max(v, 60 + 10 * len(g));
      else if ((r === g.min - 2 && holders(s, g.min - 1, card) >= 0) || (r === g.max + 2 && holders(s, g.max + 1, card) >= 0)) v = Math.max(v, 20);
      else if ((r === g.min - 2 && avail(s, g.min - 1)) || (r === g.max + 2 && avail(s, g.max + 1))) v = Math.max(v, 4);
    }
    if (progs.length) return Math.max(v, 0.3);
    // no live program in this suit yet: neighbours make a start
    for (const d of [-1, 1]) {
      const q = holders(s, r + d, card);
      if (q === p) v = Math.max(v, 30);
      else if (q >= 0) v = Math.max(v, opts.pass === false ? 5 : 14);
    }
    if (v) return v;
    // a card whose neighbours are both gone can never start anything
    if (!avail(s, r - 1) && !avail(s, r + 1) && holders(s, r - 1, card) < 0 && holders(s, r + 1, card) < 0) return 0.1;
    for (const d of [-2, 2]) if (holders(s, r + d, card) >= 0 && (avail(s, r + d / 2) || holders(s, r + d / 2, card) >= 0)) v = Math.max(v, 5);
    return Math.max(v, 1);
  }
  function playAll(h) {
    let changed = true, did = 0;
    while (changed) {
      changed = false;
      for (let s = 0; s < 5; s++) {
        if (done(s) && !opts.keepAdding) continue;
        if (stoodDown(s)) continue;
        // add to programs
        for (const g of table[s]) for (const c of h.filter(x => x.s === s)) {
          if (c.r === g.min - 1) { g.min--; h.splice(h.indexOf(c), 1); changed = true; did++; trace("add", c.n); }
          else if (c.r === g.max + 1) { g.max++; h.splice(h.indexOf(c), 1); changed = true; did++; trace("add", c.n); }
        }
        // start a program
        if (!live(s).length) {
          const rs = h.filter(c => c.s === s).map(c => c.r).sort((a, b) => a - b);
          for (const r of rs) {
            let hi = r; while (rs.includes(hi + 1)) hi++;
            if (hi - r + 1 >= OPEN) {
              const g = { min: r, max: hi };
              table[s].push(g);
              trace("start", h.filter(c => c.s === s && c.r >= r && c.r <= hi).map(c => c.n));
              for (let k = r; k <= hi; k++) h.splice(h.findIndex(c => c.s === s && c.r === k), 1);
              changed = true; did++; break;
            }
          }
        }
      }
    }
    return did;
  }
  const lost = () => ({ win: false, turn, flying: [0, 1, 2, 3, 4].filter(done).length, left: 0, passes, sdTurns });

  while (true) {
    const h = hands[p];
    if ([0, 1, 2, 3, 4].some(stoodDown)) sdTurns++;
    // 1. take a proposal
    let bi = 0, bv = -1;
    for (let i = 0; i < market.length; i++) {
      let v = value(market[i], p);
      // leave it for a teammate who can use it at once, unless it is about to be cut
      if (opts.leave !== false && P > 1 && v < 30) {
        for (let q = 0; q < P; q++) if (q !== p && value(market[i], q) >= 30 && i >= ((q - p + P) % P)) v = Math.min(v, 0.5);
      }
      if (v > bv) { bv = v; bi = i; }
    }
    trace("take", market[bi].n);
    h.push(market.splice(bi, 1)[0]);
    if (!deck.length) return lost();
    market.push(CARD[deck.pop()]);
    // 2. play to the table, hand off, play again
    playAll(h);
    if (allDone()) return { win: true, turn, flying: 5, left: deck.length, passes, sdTurns };
    if (P > 1 && opts.pass !== false) {
      let best = null;
      for (const c of h) {
        const mine = value(c, p);
        for (let q = 0; q < P; q++) {
          if (q === p || hands[q].length >= LIMIT) continue;
          // worth more over there: it would sit next to a neighbour in that hand
          const s = c.s; if (done(s) || live(s).length) continue;
          const theirs = hands[q].some(x => x.s === s && Math.abs(x.r - c.r) === 1) ? 30 : 0;
          const here = h.some(x => x !== c && x.s === s && Math.abs(x.r - c.r) === 1) ? 30 : 0;
          const gain = theirs - here;
          if (gain > 0 && (!best || gain > best.gain)) best = { c, q, gain };
        }
      }
      if (best) { h.splice(h.indexOf(best.c), 1); hands[best.q].push(best.c); passes++; trace("give", best.c.n, best.q); }
    }
    // 3. hand limit
    const out = [];
    while (h.length > LIMIT) {
      let wi = 0, wv = Infinity;
      for (let i = 0; i < h.length; i++) { const v = value(h[i], p); if (v < wv) { wv = v; wi = i; } }
      gone[h[wi].s].add(h[wi].r);
      out.push(h[wi].n);
      h.splice(wi, 1);
    }
    trace("end", out);
    // 4. the budget cut: the oldest proposal goes
    const cut = market.shift();
    gone[cut.s].add(cut.r);
    if (!deck.length) return lost();
    market.push(CARD[deck.pop()]);
    p = (p + 1) % P; turn++;
  }
}

function run(label, opts, n) {
  const rnd = rng(99);
  let wins = 0; const left = [], turns = [], passes = [];
  for (let i = 0; i < n; i++) {
    const r = game(opts, rnd);
    if (r.win) { wins++; left.push(r.left); }
    turns.push(r.turn); passes.push(r.passes);
  }
  console.log(`${label.padEnd(34)} win ${pct(wins, n).padStart(6)}   budget left when won ${mean(left).toFixed(0).padStart(3)}   turns ${mean(turns).toFixed(0)}   hand-offs ${mean(passes).toFixed(1)}`);
}

if (require.main === module) {
  const n = +(process.argv[2] || 2000);
  console.log(`Programs: ${n} games per line`);
  for (const [name, need] of [["standard (programs of five)", 5], ["first game (programs of four)", 4], ["hard (programs of six)", 6]]) {
    console.log(`\n${name}`);
    for (const P of [1, 2, 3, 4, 5, 6]) run(`  ${P} player${P > 1 ? "s" : ""}`, { players: P, memorial: true, need }, n);
  }
  console.log("\nwhat the rules are worth (4 players, programs of five)");
  run("  as written", { players: 4, memorial: true, need: 5 }, n);
  run("  no hand-offs", { players: 4, memorial: true, need: 5, pass: false }, n);
  run("  no stand-downs", { players: 4, memorial: false, need: 5 }, n);
  run("  a whole run of three to start", { players: 4, memorial: true, need: 5, open: 3 }, n);
}
module.exports = { game };
