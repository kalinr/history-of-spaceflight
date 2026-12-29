// Programs on screen: checks that the game people play on /card-game/programs/play/ keeps the
// printed rules. It runs the very file the page uses (web/static/card-game-programs-rules.js).
//
//   1. The rules page's own example ("Three turns, card by card"), played move by move and
//      compared with the pictures of the table in games.yaml.
//   2. Each rule on its own: what a move does, and what it refuses.
//   3. Thousands of random games, checking after every move that no card is lost or doubled,
//      nobody's hand is over the limit, and nothing was put down in a suit on stand-down.
//   4. Thousands of the playtest's games (programs.js, which has its own copy of the rules),
//      replayed move by move: each has to be legal here and end the same way.
//
// Run from the repo's root:
//   python3 scripts/card_game.py --export-deck build/card-game-deck.json
//   python3 -c "import yaml,json;print(json.dumps(yaml.safe_load(open('data/card-game/games.yaml'))))" > build/card-game-games.json
//   node scripts/card_game_playtest/programs_screen_check.js [games]
const assert = require("assert");
const fs = require("fs");
const path = require("path");
const { loadDeck, rng, pct } = require("./common");
const ProgramsRules = require("../../web/static/card-game-programs-rules.js");

const ROOT = path.join(__dirname, "..", "..");
const DECK = loadDeck();
const game = ProgramsRules(DECK);
const N = Object.fromEntries(DECK.map(c => [c.key, c.n]));
const key = n => DECK[n - 1].key;
const keys = list => list.map(key);
const sorted = list => [...list].sort();
const refuses = (why, fn) => assert.throws(fn, e => e.why === why, `should refuse: ${why}`);
let checks = 0;
const check = (name, fn) => { fn(); checks++; console.log("  ok  " + name); };

// A deck in a chosen order: these cards first, then the rest as they come.
const stacked = (...first) => { const f = first.flat().map(k => N[k]); return [...f, ...DECK.map(c => c.n).filter(n => !f.includes(n))]; };
// A state with chosen parts, for trying one rule at a time.
const table = parts => ({ ...game.deal({ players: 2, need: 5 }), step: "build", hands: [[], []], programs: [], gone: [],
  line: [N.verne, N.goddard, N["mariner-2"], N["first-photo"], N.v2], ...parts });

/* ------------------------------------------------------------ 1. the rules page's example */
console.log("The rules page's example");
{
  const file = path.join(ROOT, "build", "card-game-games.json");
  const rules = JSON.parse(fs.readFileSync(file, "utf8")).games.find(g => g.id === "programs");
  // A picture in games.yaml as { "Ana's hand": [keys], ... }, without the highlight marks.
  const picture = fig => Object.fromEntries(fig.zones.map(z => [z.label, z.cards.map(c => String(c).replace(/[*~!]+$/, ""))]));
  const same = (state, fig, what) => {
    const p = picture(fig);
    assert.deepStrictEqual(keys(state.line), p.Proposals, `${what}: proposals`);
    assert.deepStrictEqual(sorted(keys(state.hands[0])), sorted(p["Ana's hand"]), `${what}: Ana's hand`);
    assert.deepStrictEqual(sorted(keys(state.hands[1])), sorted(p["Ben's hand"]), `${what}: Ben's hand`);
    const shown = Object.keys(p).filter(l => l.endsWith(" program")).map(l => p[l]);
    const down = state.programs.map(g => { const out = []; for (let r = g.lo; r <= g.hi; r++) out.push(key(game.at(g.suit, r))); return out; });
    assert.deepStrictEqual(sorted(down.map(String)), sorted(shown.map(String)), `${what}: programs`);
  };
  const setup = picture(rules.setup.figure), steps = rules.example.steps;
  // The budget's order is what the example says gets turned over, turn by turn.
  const order = stacked(setup["Ana's hand"], setup["Ben's hand"], setup.Proposals,
    ["columbia", "zarya", "opportunity", "elevator", "funk", "first-child"]);
  let s = game.deal({ players: 2, need: 5, order });
  check("set up: hands, proposals and 89 cards in the budget", () => {
    same(s, rules.setup.figure, "set up");
    assert.strictEqual(`${s.budget.length} cards`, rules.setup.figure.zones[1].count);
  });
  check("Ana's turn", () => {
    s = game.take(s, N.ozone);
    assert.strictEqual(key(s.line[4]), "columbia");
    assert.deepStrictEqual(game.standDown(s, "people"), [N.columbia]);
    s = game.start(s, [N.ozone, N["pale-blue-dot"]]);
    s = game.endTurn(s);
    same(s, steps[0].figure, "after Ana's turn");
  });
  check("Ben's turn", () => {
    s = game.add(game.take(s, N.huygens), N.srtm);
    s = game.endTurn(s);
    same(s, steps[1].figure, "after Ben's turn");
  });
  check("Ana's second turn", () => {
    s = game.endTurn(game.start(game.take(s, N.zarya), [N.mir, N.zarya]));
    same(s, steps[2].figure, "after Ana's second turn");
  });
  check("Ben's next turn: three Worlds cards at once", () => {
    s = game.take(s, N.opportunity);
    assert.deepStrictEqual(game.starts(s, N.opportunity)[0], [N.pathfinder, N.opportunity, N.huygens]);
    s = game.start(s, [N.huygens, N.pathfinder, N.opportunity]);
    assert.deepStrictEqual(s.programs.find(p => p.suit === "worlds"), { suit: "worlds", lo: 10, hi: 12 });
  });
}

/* ------------------------------------------------------------ 2. rule by rule */
console.log("Rule by rule");
check("deal: 3 cards each, or 5 alone; keep 5, or 8 alone; five proposals", () => {
  for (const players of [1, 2, 3, 4, 5, 6]) {
    const s = game.deal({ players });
    assert(s.hands.every(h => h.length === (players === 1 ? 5 : 3)) && s.hands.length === players);
    assert.strictEqual(s.limit, players === 1 ? 8 : 5);
    assert.strictEqual(s.line.length, 5);
    assert.strictEqual(s.budget.length, 95 - s.hands.flat().length);
  }
});
check("take: the line slides left and the new card goes in at the right", () => {
  const s = game.deal({ players: 3 }), t = game.take(s, s.line[2]);
  assert.deepStrictEqual(t.line, [s.line[0], s.line[1], s.line[3], s.line[4], s.budget[0]]);
  assert(t.hands[0].includes(s.line[2]));
  refuses("not-a-proposal", () => game.take(s, s.budget[0]));
  refuses("not-now", () => game.take(t, t.line[0]));
  refuses("not-now", () => game.endTurn(s));
});
check("start: two or more neighbors of one suit, all from your own hand", () => {
  const s = table({ hands: [[N["apollo-8"], N["apollo-11"], N["apollo-13"], N.telstar], [N["apollo-12"]]] });
  assert.deepStrictEqual(game.start(s, [N["apollo-11"], N["apollo-8"]]).programs, [{ suit: "moon", lo: 7, hi: 8 }]);
  refuses("needs-two", () => game.start(s, [N["apollo-8"]]));
  refuses("not-neighbors", () => game.start(s, [N["apollo-8"], N["apollo-13"]]));
  refuses("not-neighbors", () => game.start(s, [N["apollo-8"], N.telstar]));       // 7 and 7, different suits
  refuses("not-in-hand", () => game.start(s, [N["apollo-11"], N["apollo-12"]]));    // the other player's card
});
check("add: either end of any program, only the very next number", () => {
  const s = table({ hands: [[N["apollo-8"], N["apollo-11"], N["apollo-12"], N["apollo-4"], N["luna-9"]], []], programs: [{ suit: "moon", lo: 9, hi: 10 }].map(p => ({ ...p })) });
  const t = table({ hands: [[N["apollo-11"], N["luna-16"], N["apollo-8"]], []], programs: [{ suit: "moon", lo: 9, hi: 10 }] });
  assert.deepStrictEqual(game.add(t, N["apollo-11"]).programs, [{ suit: "moon", lo: 8, hi: 10 }]);
  assert.deepStrictEqual(game.add(t, N["luna-16"]).programs, [{ suit: "moon", lo: 9, hi: 11 }]);
  refuses("no-fit", () => game.add(t, N["apollo-8"]));
  refuses("no-fit", () => game.add(s, N["apollo-4"]));
});
check("two programs in a suit that meet become one", () => {
  const s = table({ hands: [[N["apollo-8"]], []], programs: [{ suit: "moon", lo: 5, hi: 6 }, { suit: "moon", lo: 8, hi: 9 }] });
  const t = game.add(s, N["apollo-8"]);
  assert.deepStrictEqual(t.programs, [{ suit: "moon", lo: 5, hi: 9 }]);
  assert(t.news.some(x => x.what === "finished"));
  const u = game.start(table({ hands: [[N["apollo-11"], N["apollo-12"]], []], programs: [{ suit: "moon", lo: 6, hi: 7 }] }), [N["apollo-11"], N["apollo-12"]]);
  assert.deepStrictEqual(u.programs, [{ suit: "moon", lo: 6, hi: 9 }]);
});
check("a second program in a suit is allowed, and only one has to be long enough", () => {
  const s = game.start(table({ hands: [[N["luna-2"], N["luna-3"]], []], programs: [{ suit: "moon", lo: 8, hi: 12 }] }), [N["luna-2"], N["luna-3"]]);
  assert.strictEqual(s.programs.length, 2);
  assert(game.finished(s, "moon"));
});
check("stand-down: a memorial card in the line closes its suit, and only its suit", () => {
  const s = table({ line: [N.verne, N.columbia, N["mariner-2"], N["first-photo"], N.v2], hands: [[N.ride, N.yang, N.funk, N.telstar, N.transit], []],
    programs: [{ suit: "people", lo: 11, hi: 12 }, { suit: "earth", lo: 6, hi: 6 }] });
  refuses("stand-down", () => game.add(s, N.ride));
  refuses("stand-down", () => game.start({ ...s, hands: [[N.funk, N.inspiration4], []] }, [N.funk, N.inspiration4]));
  game.add(s, N.telstar);
});
check("taking the memorial card opens the suit in the same turn, and it then plays like any card", () => {
  const s = table({ step: "take", line: [N.verne, N.columbia, N["mariner-2"], N["first-photo"], N.v2], budget: [N.mir, N.salyut, N.dragon], hands: [[N.tito], []] });
  const t = game.start(game.take(s, N.columbia), [N.tito, N.columbia]);
  assert.deepStrictEqual(t.programs, [{ suit: "people", lo: 14, hi: 15 }]);
  // unless a second one is still in the line
  const two = { ...s, line: [N.challenger, N.columbia, N["mariner-2"], N["first-photo"], N.v2] };
  refuses("stand-down", () => game.start(game.take(two, N.columbia), [N.tito, N.columbia]));
});
check("the budget cut throwing the memorial card away opens the suit too", () => {
  const s = table({ line: [N.columbia, N.verne, N["mariner-2"], N["first-photo"], N.v2] });
  const t = game.endTurn(s);
  assert.deepStrictEqual(game.standDown(t, "people"), []);
  assert.deepStrictEqual(t.gone, [N.columbia]);
});
check("a memorial card turned over closes the suit before you can put cards down", () => {
  const s = table({ step: "take", budget: [N.nedelin, N.salyut, N.dragon], hands: [[N.mir, N.zarya], []] });
  refuses("stand-down", () => game.start(game.take(s, N.verne), [N.mir, N.zarya]));
});
check("give: once a turn, to a player with fewer than five cards, and then keep going", () => {
  const five = [N.verne, N["luna-2"], N["luna-3"], N.rice, N["luna-9"]];
  const s = table({ hands: [[N.mir, N.zarya, N.pluto, N.webb], [N.dragon], five].slice(0, 3), players: 3 });
  const t = game.give(s, N.mir, 1);
  assert(t.hands[1].includes(N.mir) && !t.hands[0].includes(N.mir));
  refuses("gave-already", () => game.give(t, N.zarya, 1));
  refuses("full-hand", () => game.give(s, N.mir, 2));
  refuses("no-one", () => game.give(s, N.mir, 0));
  assert.strictEqual(t.step, "build");
  assert.strictEqual(game.whyNotGive(game.take(game.endTurn(t), game.endTurn(t).line[0]), 0), null);   // a new turn, a new gift
});
check("hand limit: over five, throw away down to five, then the budget cut", () => {
  const s = table({ hands: [[N.mir, N.zarya, N.pluto, N.webb, N.dragon, N.dart, N.gps], []] });
  const t = game.endTurn(s);
  assert.strictEqual(t.step, "trim");
  assert.strictEqual(t.who, 0);
  refuses("not-now", () => game.throwAway(s, N.mir));
  const u = game.throwAway(t, N.mir);
  assert.strictEqual(u.step, "trim");
  const v = game.throwAway(u, N.zarya);
  assert.deepStrictEqual([v.step, v.who, v.hands[0].length], ["take", 1, 5]);
  assert.deepStrictEqual(v.gone, [N.mir, N.zarya, s.line[0]]);
});
check("each full turn costs the budget two cards, and turns go around", () => {
  let s = game.deal({ players: 3 });
  for (let i = 0; i < 7; i++) {
    assert.strictEqual(s.who, i % 3);
    const left = s.budget.length;
    s = game.take(s, s.line[0]);
    s = game.endTurn(s);
    while (s.step === "trim") s = game.throwAway(s, s.hands[s.who][0]);
    assert.strictEqual(s.budget.length, left - 2);
  }
});
check("losing: a card is needed and the budget is empty", () => {
  const even = game.endTurn(table({ budget: [N.mir] }));                    // the cut takes the last card
  assert.strictEqual(even.step, "lost");
  const odd = table({ step: "take", budget: [N.mir] });
  const played = game.take(odd, odd.line[0]);                                // the last card replaces the one taken...
  assert.strictEqual(played.step, "build");                                  // ...so there is still time to put cards down
  assert.strictEqual(game.endTurn(played).step, "lost");
  assert.strictEqual(game.take(table({ step: "take", budget: [] }), N.verne).step, "lost");
});
check("winning: at once, on the last card down, even with an empty budget; the score is what's left", () => {
  const near = ["people", "worlds", "earth", "orbit"].map(suit => ({ suit, lo: 3, hi: 7 }));
  for (const need of [4, 5, 6]) {
    const s = table({ need, budget: [], hands: [[game.at("moon", need)], []],
      programs: [...near.map(p => ({ ...p, hi: p.lo + need - 1 })), { suit: "moon", lo: 1, hi: need - 1 }] });
    const t = game.add(s, game.at("moon", need));
    assert.strictEqual(t.step, "won");
    assert.strictEqual(t.news.find(x => x.what === "won").left, 0);
  }
});
check("a move never changes the state it was given (Undo depends on it)", () => {
  const s = game.deal({ players: 2 }), was = JSON.stringify(s);
  game.take(s, s.line[1]);
  assert.strictEqual(JSON.stringify(s), was);
});

/* ------------------------------------------------------------ 3. random games */
const games = +(process.argv[2] || 2000);
console.log(`Random play: ${games} games`);
function sound(s) {
  const down = s.programs.flatMap(p => { const out = []; for (let r = p.lo; r <= p.hi; r++) out.push(game.at(p.suit, r)); return out; });
  const all = [...s.hands.flat(), ...s.line, ...s.budget, ...s.gone, ...down];
  assert(all.every(n => n !== undefined) && all.length === 100 && new Set(all).size === 100, "every card in exactly one place");
  assert(s.hands.every((h, p) => h.length <= s.limit + (p === s.who && s.step !== "take" ? 1 : 0)), "hand limits");
  assert(s.step === "lost" || s.line.length === 5, "five proposals");
  for (const a of s.programs) assert(!s.programs.some(b => b !== a && b.suit === a.suit && b.lo <= a.hi + 1 && a.lo <= b.hi + 1), "no programs that touch");
}
check("no card lost or doubled, limits kept, nothing built on stand-down, every game ends", () => {
  const rnd = rng(7), any = list => list[Math.floor(rnd() * list.length)];
  for (let i = 0; i < games; i++) {
    let s = game.deal({ players: 1 + (i % 6), need: 4 + (i % 3), random: rnd }), moves = 0;
    while (s.step !== "won" && s.step !== "lost") {
      assert(++moves < 1000, "a game that never ends");
      const hand = s.hands[s.who], was = s;
      if (s.step === "take") s = game.take(s, any(s.line));
      else if (s.step === "trim") s = game.throwAway(s, any(hand));
      else {
        const moves = [];
        for (const n of hand) {
          const open = !game.standDown(s, game.card(n).suit).length;
          if (open && game.fits(s, n)) moves.push(() => game.add(s, n));
          if (open) for (const run of game.starts(s, n)) moves.push(() => game.start(s, run));
          for (let p = 0; p < s.players; p++) if (!game.whyNotGive(s, p)) moves.push(() => game.give(s, n, p));
        }
        s = moves.length && rnd() < .85 ? any(moves)() : game.endTurn(s);
        for (const x of s.news) if (x.what === "started" || x.what === "added") assert(!game.standDown(was, x.suit).length);
      }
      sound(s);
    }
    assert.strictEqual(s.step === "won", game.suits.every(x => game.finished(s, x)));
  }
});

/* ------------------------------------------------------------ 4. the same games as the playtest */
// programs.js has its own copy of the rules, written a week earlier for the printed game. Its
// computer players' games, replayed here move by move, have to be legal and end the same way.
const playtest = require("./programs.js").game;
console.log(`The playtest's games, replayed: ${games} games`);
check("every move is allowed, and every game ends the same way with the same budget left", () => {
  const rnd = rng(99);
  let won = 0;
  for (let i = 0; i < games; i++) {
    const players = 1 + (i % 6), need = 4 + (i % 3), moves = [];
    const result = playtest({ players, need, memorial: true, trace: (what, ...rest) => moves.push([what, ...rest]) }, rnd);
    const deck = moves.shift()[1];
    // programs.js draws from the bottom of its list; the page draws from the top
    const dealt = players * (players === 1 ? 5 : 3) + 5;
    let s = game.deal({ players, need, order: [...deck.slice(0, dealt), ...deck.slice(dealt).reverse()] });
    for (const [what, a, b] of moves) {
      // The page ends a lost game as soon as the next player couldn't replace a card; the
      // playtest lets them take it first. Nothing can happen in between.
      if (s.step === "lost") { assert(what === "take" && !result.win); break; }
      if (s.step === "won") break;
      if (what === "take") s = game.take(s, a);
      else if (what === "add") s = game.add(s, a);
      else if (what === "start") s = game.start(s, a);
      else if (what === "give") s = game.give(s, a, b);
      else { s = game.endTurn(s); for (const n of a) s = game.throwAway(s, n); }
    }
    assert.strictEqual(s.step, result.win ? "won" : "lost");
    if (result.win) { won++; assert.strictEqual(s.budget.length, result.left); }
  }
  console.log(`      (${pct(won, games)} of them won, over all levels and numbers of players)`);
});
console.log(`\n${checks} checks passed.`);
