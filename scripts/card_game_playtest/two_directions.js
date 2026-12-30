// Two Directions: playtest by simulation.
// Four piles: two that only climb, two that only fall. Play at least two cards a turn
// (one once the draw pile is gone). A card exactly ten away in the wrong direction may be
// played (the ten-jump). A memorial card puts its pile on stand-down for the rest of the
// turn and all of the next player's turn, and that next player needs to play only one card.
//
// The bots play a sensible, not expert, game: cheapest card first, pairs ten apart played
// as a jump, and a simple version of table talk ("please leave that pile alone").
// Run: node two_directions.js [games per line]
const { loadDeck, rng, shuffled, pct, mean, quantile } = require("./common");

const DECK = loadDeck();
const MEM = new Set(DECK.filter(c => c.mem).map(c => c.n));

// standard hands: 11 solo, 9 for two players, 8 for three to six
function handSize(players) { return players === 1 ? 11 : players === 2 ? 9 : 8; }

function game(opts, rnd) {
  const P = opts.players;
  const H = opts.hand || handSize(P);
  const minPlay = opts.minPlay || 2;
  const jump = opts.jump === undefined ? 10 : opts.jump;
  const deck = shuffled(DECK.map(c => c.n), rnd);
  const trace = opts.trace || (() => {}); // told every move, for two_directions_screen_check.js
  trace("deck", deck.slice());
  const hands = [];
  for (let p = 0; p < P; p++) hands.push(deck.splice(0, H));
  const piles = [{ dir: 1, top: 0 }, { dir: 1, top: 0 }, { dir: -1, top: 101 }, { dir: -1, top: 101 }];
  const closedThrough = [-1, -1, -1, -1]; // pile closed while turn <= this
  let turn = 0, p = 0, standdowns = 0, blockedBySD = 0;

  function cost(card, j) {
    const pile = piles[j];
    const d = (card - pile.top) * pile.dir;
    if (d > 0) return d;
    if (jump && d === -jump) return -jump;
    return null;
  }
  // What the other players would say out loud: "please leave that pile alone".
  function flags(me) {
    const f = [0, 0, 0, 0];
    if (!opts.talk) return f;
    for (let q = 0; q < P; q++) {
      if (q === me) continue;
      for (const c of hands[q]) for (let j = 0; j < 4; j++) {
        const k = cost(c, j);
        if (k !== null && (k < 0 || k <= 2)) f[j] = Math.max(f[j], k < 0 ? 2 : 1);
      }
    }
    return f;
  }

  while (true) {
    const hand = hands[p];
    if (hand.length === 0) {
      if (deck.length === 0 && hands.every(h => h.length === 0)) return { win: true, left: 0, turns: turn, standdowns, blockedBySD };
      p = (p + 1) % P; turn++; continue;
    }
    let need = deck.length > 0 ? minPlay : 1;
    if (opts.slow && closedThrough.some(t => t >= turn)) need = 1;
    let played = 0;
    const f = flags(p);
    while (hand.length) {
      // best move
      let best = null;
      for (let i = 0; i < hand.length; i++) {
        const c = hand[i];
        for (let j = 0; j < 4; j++) {
          if (closedThrough[j] >= turn) continue;
          const k = cost(c, j);
          if (k === null) continue;
          let score = k;
          // a pair exactly `jump` apart: playing the far one first sets up the jump back
          if (k > 0 && jump) {
            const partner = c - jump * piles[j].dir;
            if (hand.includes(partner) && (partner - piles[j].top) * piles[j].dir > 0) score = Math.min(score, (partner - piles[j].top) * piles[j].dir - 0.5);
          }
          if (f[j] && k > 2) score += 3 * f[j];
          // a memorial card closes its pile: better as the last card of the turn
          if (opts.memorial && MEM.has(c) && played + 1 < need) score += 2;
          if (best === null || score < best.score) best = { i, j, c, k, score };
        }
      }
      if (!best) break;
      if (played >= need) {
        const limit = opts.extra === undefined ? 2 : opts.extra;
        if (!(best.k < 0 || best.score <= limit)) break;
      }
      trace("play", best.c, best.j);
      hand.splice(best.i, 1);
      piles[best.j].top = best.c;
      played++;
      if (opts.memorial && MEM.has(best.c)) { closedThrough[best.j] = turn + 1; standdowns++; }
    }
    if (played < need) {
      // could a closed pile have saved the turn?
      let saved = false;
      for (const c of hand) for (let j = 0; j < 4; j++) if (closedThrough[j] >= turn && cost(c, j) !== null) saved = true;
      if (saved) blockedBySD++;
      const left = deck.length + hands.reduce((a, h) => a + h.length, 0);
      return { win: false, left, turns: turn, standdowns, blockedBySD };
    }
    trace("draw");
    while (hand.length < H && deck.length) hand.push(deck.pop());
    if (deck.length === 0 && hands.every(h => h.length === 0)) return { win: true, left: 0, turns: turn, standdowns, blockedBySD };
    p = (p + 1) % P; turn++;
  }
}

function run(label, opts, n) {
  const rnd = rng(777);
  const lefts = [], turns = [];
  for (let i = 0; i < n; i++) { const r = game(opts, rnd); lefts.push(r.left); turns.push(r.turns); }
  const le = k => pct(lefts.filter(x => x <= k).length, n).padStart(6);
  console.log(`${label.padEnd(34)} all 100 played ${le(0)}   9 or fewer left ${le(9)}   mean left ${mean(lefts).toFixed(1).padStart(5)}   turns ${mean(turns).toFixed(0)}`);
}

if (require.main === module) {
  const n = +(process.argv[2] || 4000);
  const rules = { memorial: true, slow: true, talk: true };
  console.log(`Two Directions: ${n} games per line`);
  for (const [name, delta] of [["standard", 0], ["harder (one card fewer)", -1], ["hardest (two fewer)", -2]]) {
    console.log(`\n${name}`);
    for (const P of [1, 2, 3, 4, 5, 6]) run(`  ${P} player${P > 1 ? "s" : ""}, hand ${handSize(P) + delta}`, { ...rules, players: P, hand: handSize(P) + delta }, n);
  }
  console.log("\nwhat the rules are worth (4 players, standard hand)");
  run("  as written", { ...rules, players: 4 }, n);
  run("  no memorial rule", { ...rules, memorial: false, slow: false, players: 4 }, n);
  run("  stand-down, still two cards", { ...rules, slow: false, players: 4 }, n);
  run("  no ten-jump", { ...rules, jump: 0, players: 4 }, n);
  run("  no table talk", { ...rules, talk: false, players: 4 }, n);
}
module.exports = { game, handSize };
