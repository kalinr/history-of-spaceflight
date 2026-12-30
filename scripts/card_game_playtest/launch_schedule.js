// Launch Schedule: playtest by simulation.
// A shared grid of launch windows. Numbers climb along every row and down every column.
// On your turn do one thing:
//   schedule   put a card from your hand in an empty window, then draw
//   reschedule swap a card from your hand with one on the grid (it must fit there); no draw
//   scrub      discard a card, add one piece of debris, then draw
// Fill every window before the debris limit. A memorial card puts its row on stand-down
// for the next player's turn.
//
// The bots weigh each move by how hard it leaves the rest of the grid to fill, look one
// step ahead when rescheduling, and don't talk to each other, so a team that plans out
// loud should do better.
// Run: node launch_schedule.js [games per line]
const { loadDeck, rng, shuffled, pct, mean } = require("./common");

const DECK = loadDeck();
const MEM = new Uint8Array(102); DECK.forEach(c => { if (c.mem) MEM[c.n] = 1; });
const SUITS = ["people", "moon", "worlds", "earth", "orbit"];
const SUIT = new Uint8Array(102); DECK.forEach(c => { SUIT[c.n] = SUITS.indexOf(c.suit); });

function game(opts, rnd) {
  const P = opts.players, H = opts.hand || 3, R = opts.rows || 5, C = opts.cols || 5, L = opts.limit;
  const N = R * C;
  const deck = shuffled(DECK.map(c => c.n), rnd);
  const trace = opts.trace || (() => {}); // told every move, for launch_schedule_screen_check.js
  trace("deck", deck.slice());
  const hands = [];
  for (let p = 0; p < P; p++) hands.push(deck.splice(0, H));
  const grid = new Int16Array(N);
  const gone = new Uint8Array(102);
  let debris = 0, placed = 0, turn = 0, p = 0, closedRow = -1, closedTurn = -1, swaps = 0, patches = 0;
  const cnt = new Int16Array(102); // cnt[v] = unseen cards numbered <= v
  let U = 0;
  const lo = new Int16Array(N), hi = new Int16Array(N);

  // lo/hi for every window: the highest card up-left of it and the lowest down-right,
  // not counting the window itself
  function boundsAll(g) {
    // prefix max including self
    const pm = new Int16Array(N), sm = new Int16Array(N);
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
      let m = g[r * C + c];
      if (r > 0 && pm[(r - 1) * C + c] > m) m = pm[(r - 1) * C + c];
      if (c > 0 && pm[r * C + c - 1] > m) m = pm[r * C + c - 1];
      pm[r * C + c] = m;
    }
    for (let r = R - 1; r >= 0; r--) for (let c = C - 1; c >= 0; c--) {
      let m = g[r * C + c] || 101;
      if (r < R - 1 && sm[(r + 1) * C + c] < m) m = sm[(r + 1) * C + c];
      if (c < C - 1 && sm[r * C + c + 1] < m) m = sm[r * C + c + 1];
      sm[r * C + c] = m;
    }
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
      let a = 0, b = 101;
      if (r > 0 && pm[(r - 1) * C + c] > a) a = pm[(r - 1) * C + c];
      if (c > 0 && pm[r * C + c - 1] > a) a = pm[r * C + c - 1];
      if (r < R - 1 && sm[(r + 1) * C + c] < b) b = sm[(r + 1) * C + c];
      if (c < C - 1 && sm[r * C + c + 1] < b) b = sm[r * C + c + 1];
      lo[r * C + c] = a; hi[r * C + c] = b;
    }
  }
  // how hard the rest of the grid is to fill: for each empty window, roughly how many
  // fresh cards it takes to see one that fits
  function phi(g) {
    boundsAll(g);
    let total = 0;
    for (let i = 0; i < N; i++) {
      if (g[i]) continue;
      const k = hi[i] - 1 >= lo[i] ? cnt[hi[i] - 1] - cnt[lo[i]] : 0;
      total += k <= 0 ? 400 : U / k;
    }
    return total;
  }

  while (true) {
    const hand = hands[p];
    // unseen from this player's seat: not on the grid, not scrubbed, not in their own hand
    U = 0;
    for (let v = 1; v <= 100; v++) {
      const unseen = !gone[v] && !hand.includes(v);
      if (unseen) U++;
      cnt[v] = cnt[v - 1] + (unseen ? 1 : 0);
    }
    cnt[101] = cnt[100];
    const before = phi(grid);
    const lo0 = lo.slice(), hi0 = hi.slice();
    const rowClosed = r => opts.memorial && closedRow === r && closedTurn >= turn;

    let bestPlace = null, bestSwap = null;
    const perCard = hand.map(() => Infinity);
    for (let i = 0; i < hand.length; i++) {
      const v = hand[i];
      for (let cell = 0; cell < N; cell++) {
        const r = (cell / C) | 0;
        if (rowClosed(r)) continue;
        if (!(v > lo0[cell] && v < hi0[cell])) continue;
        if (!grid[cell]) {
          grid[cell] = v;
          const s = phi(grid);
          grid[cell] = 0;
          if (s < perCard[i]) perCard[i] = s;
          if (!bestPlace || s < bestPlace.score) bestPlace = { kind: "place", i, cell, score: s };
        } else if (opts.reschedule) {
          // swap: the old card comes back to hand; look one step ahead for where it could go
          const u = grid[cell];
          grid[cell] = v;
          phi(grid);
          const lo1 = lo.slice(), hi1 = hi.slice();
          let follow = Infinity;
          const h1 = hand.filter((x, k) => k !== i).concat([u]);
          for (const w of h1) for (let c2 = 0; c2 < N; c2++) {
            if (grid[c2]) continue;
            if (!(w > lo1[c2] && w < hi1[c2])) continue;
            grid[c2] = w;
            const s2 = phi(grid);
            grid[c2] = 0;
            if (s2 < follow) follow = s2;
          }
          grid[cell] = u;
          if (follow < Infinity && (!bestSwap || follow < bestSwap.score)) bestSwap = { kind: "swap", i, cell, score: follow };
        }
      }
    }
    const room = L - debris;
    const theta = opts.theta !== undefined ? opts.theta : (room <= 1 ? 1e9 : room <= 2 ? 30 : 8);
    const margin = opts.swapMargin === undefined ? 3 : opts.swapMargin;
    let move = null;
    // a reschedule spends a turn to set up the next one: only when it clearly beats placing now
    if (bestSwap && bestSwap.score < before - margin && (!bestPlace || bestSwap.score < bestPlace.score - margin)) move = bestSwap;
    else if (bestPlace && bestPlace.score - before <= theta) move = bestPlace;
    else if (bestSwap && bestSwap.score - before <= theta && room <= 2) move = bestSwap;
    if (move) {
      const best = move;
      const v = hand[best.i];
      trace(best.kind, v, best.cell);
      if (best.kind === "place") {
        grid[best.cell] = v; hand.splice(best.i, 1); gone[v] = 1; placed++;
        if (deck.length) hand.push(deck.pop());
      } else {
        const u = grid[best.cell];
        grid[best.cell] = v; gone[v] = 1; gone[u] = 0; hand[best.i] = u; swaps++;
      }
      if (opts.memorial && MEM[v]) { closedRow = (best.cell / C) | 0; closedTurn = turn + 1; }
      if (opts.patch) {
        const r = (best.cell / C) | 0, c = best.cell % C;
        const lines = [[], []];
        for (let k = 0; k < C; k++) lines[0].push(grid[r * C + k]);
        for (let k = 0; k < R; k++) lines[1].push(grid[k * C + c]);
        for (const line of lines) if (line.every(x => x) && new Set(line.map(x => SUIT[x])).size === line.length && debris > 0) { debris--; patches++; }
      }
      if (placed === N) return { win: true, debris, turns: turn + 1, swaps, patches };
    } else {
      let worst = 0;
      for (let i = 1; i < hand.length; i++) if (perCard[i] > perCard[worst]) worst = i;
      trace("scrub", hand[worst]);
      gone[hand[worst]] = 1;
      hand.splice(worst, 1);
      debris++;
      if (debris >= L) return { win: false, debris, placed, turns: turn + 1, swaps, patches };
      if (deck.length) hand.push(deck.pop());
    }
    if (turn > 400) return { win: false, debris, placed, turns: turn, swaps, patches, stuck: true };
    p = (p + 1) % P; turn++;
  }
}

function run(label, opts, n) {
  const rnd = rng(4242);
  let wins = 0, stuck = 0; const debris = [], turns = [], swaps = [];
  for (let i = 0; i < n; i++) {
    const r = game(opts, rnd);
    if (r.win) { wins++; debris.push(r.debris); }
    if (r.stuck) stuck++;
    turns.push(r.turns); swaps.push(r.swaps);
  }
  console.log(`${label.padEnd(34)} win ${pct(wins, n).padStart(6)}   debris when won ${mean(debris).toFixed(1)}   turns ${mean(turns).toFixed(0)}   reschedules ${mean(swaps).toFixed(1)}${stuck ? "   NEVER ENDED " + stuck : ""}`);
}
// standard hands: three cards each for one or two players, two each for three to six
function handSize(P) { return P <= 2 ? 3 : 2; }

if (require.main === module) {
  const n = +(process.argv[2] || 600);
  const rules = { memorial: true, reschedule: true };
  console.log(`Launch Schedule: ${n} games per line`);
  for (const [name, L] of [["standard (the fifth debris ends it)", 5], ["easier (the seventh)", 7], ["harder (the third)", 3]]) {
    console.log(`\n${name}`);
    for (const P of [1, 2, 3, 4, 5, 6]) run(`  ${P} player${P > 1 ? "s" : ""}, hand ${handSize(P)}`, { ...rules, players: P, hand: handSize(P), limit: L }, n);
  }
  console.log("\nwhat rescheduling is worth (standard)");
  for (const P of [1, 4]) run(`  ${P}p, no rescheduling`, { memorial: true, players: P, hand: handSize(P), limit: 5 }, n);
}
module.exports = { game, handSize };
