// Launch Schedule on screen: does it keep the printed rules? How these checks work and how to
// run them is at the top of screen_check.js.
const { assert, DECK, N, key, games, page, bare, sorted, refuses, stacked, whole, check, done } = require("./screen_check");
const { rng, pct } = require("./common");
const Rules = require("../../web/static/card-game-launch-schedule-rules.js");
const playtest = require("./launch_schedule.js").game;

const game = Rules(DECK);
const rules = page("launch-schedule");
// A picture of a grid as the state's 25 spots. A corner of a grid goes at the top left.
const grid = fig => {
  const g = Array(25).fill(null);
  fig.zones.find(z => z.kind === "grid").rows.forEach((r, y) => bare(r).forEach((k, x) => { if (k !== ".") g[y * 5 + x] = N[k]; }));
  return g;
};
const marked = fig => fig.zones[0].rows.flatMap((r, y) => r.map((k, x) => (k === ".*" ? y * 5 + x : -1))).filter(i => i >= 0);
const hand = fig => bare(fig.zones.find(z => z.label === "Your hand").cards).map(k => N[k]);
const table = (g, h, parts = {}) => {
  const used = [...g.filter(Boolean), ...h];
  return { ...game.deal({ players: 2 }), grid: g, hands: [h, []], deck: DECK.map(c => c.n).filter(n => !used.includes(n)), ...parts };
};
const spots = s => s.grid.map((_, i) => i);

console.log("The rules page's pictures");
check("Where a card can go: the marked spot takes 24 to 39 and nothing else", () => {
  const fig = rules.setup.grid_rule.figure, s = table(grid(fig), []), [spot] = marked(fig);
  assert.deepStrictEqual(game.around(s, spot), { left: N.rice, above: N["mariner-4"], right: N["sts-1"], below: N["pioneer-10"] });
  for (let n = 1; n <= 100; n++) assert.strictEqual(game.fits(s, n, spot), n > N["mariner-4"] && n < N["pioneer-10"]);
});
check("the grid partway through: every card in it fits where it is", () => {
  const s = table(grid(rules.setup.grid_rule.figure2), []);
  s.grid.forEach((n, i) => n && assert(game.fits(s, n, i)));
});
check("Why swap: none of the three fits the last spot, the swap does, and the next card wins", () => {
  const [before, after] = [rules.rules[0].figure, rules.rules[0].figure2], [spot] = marked(before);
  const s = table(grid(before), hand(before));
  assert(hand(before).every(n => !game.fits(s, n, spot)));
  const t = game.swap(s, N.collision, s.grid.indexOf(N.yang));
  assert.deepStrictEqual(t.grid, grid(after));
  assert.deepStrictEqual(sorted(t.hands[0]), sorted(hand(after)));
  assert.strictEqual(t.draws, false);
  const u = game.endTurn({ ...game.endTurn(t), step: "after" });              // round to the same player again
  assert.strictEqual(game.place(u, N.yang, spot).step, "won");
});
check("the trap: a low card below and right of a high one is allowed, and ruins the two spots between", () => {
  const fig = rules.rules[1].figure, g = grid(fig), low = g.indexOf(N["luna-3"]);
  const s = game.place(table(g.map((n, i) => (i === low ? null : n)), [N["luna-3"]]), N["luna-3"], low);
  marked(fig).forEach(spot => { for (let n = 1; n <= 100; n++) assert(!game.fits(s, n, spot)); });
});
check("One hand, three choices: each card fits where the page says", () => {
  const fig = rules.example.steps[0].figure, s = table(grid(fig), hand(fig)), at = n => spots(s).filter(i => !s.grid[i] && game.fits(s, N[n], i));
  assert(at("apollo-8").includes(marked(fig)[0]));
  assert(at("collision").includes(9) && at("tianhe").includes(19));
  // "Only the numbers between 15 and 31 fit there, and you have one."
  assert.strictEqual(hand(fig).filter(n => game.fits(s, n, marked(fig)[0])).length, 1);
  const t = game.endTurn(game.place(s, N["apollo-8"], marked(fig)[0]));
  assert.deepStrictEqual([t.hands[0].length, t.who], [3, 1]);
});

console.log("Rule by rule");
check("deal: 3 each for one or two, 2 each for three to six; 5, 7 or 3 debris tokens", () => {
  [1, 2, 3, 4, 5, 6].forEach(players => [5, 7, 3].forEach(limit => {
    const s = game.deal({ players, limit });
    assert(s.hands.length === players && s.hands.every(h => h.length === (players <= 2 ? 3 : 2)) && game.left(s) === limit);
  }));
});
check("the first card goes anywhere", () => {
  const s = game.deal({ players: 1 });
  spots(s).forEach(i => assert(game.fits(s, s.hands[0][0], i)));
});
check("place: an empty spot where it fits, from your own hand, one move a turn, then draw one", () => {
  const s = table(grid(rules.example.steps[0].figure), [N["apollo-8"], N.collision, N.tianhe]);
  refuses("not-empty", () => game.place(s, N["apollo-8"], 0));
  refuses("no-fit", () => game.place(s, N.tianhe, 15));
  refuses("not-in-hand", () => game.place(s, N.verne, 15));
  const t = game.place(s, N["apollo-8"], 15);
  refuses("not-now", () => game.place(t, N.collision, 9));
  refuses("not-now", () => game.scrub(t, N.collision));
  refuses("not-now", () => game.endTurn(s));                                 // no passing
  const u = game.endTurn(t);
  assert(u.hands[0].includes(s.deck[0]) && u.deck.length === s.deck.length - 1);
});
check("swap: it has to fit once the old card is gone; the old one comes to your hand; no draw", () => {
  const s = table(grid(rules.example.steps[0].figure), [N["apollo-8"], N.collision, N.tianhe]);
  refuses("empty", () => game.swap(s, N["apollo-8"], 15));
  refuses("no-fit", () => game.swap(s, N.tianhe, 0));
  const t = game.swap(s, N.collision, s.grid.indexOf(N.yang)), u = game.endTurn(t);
  assert(t.hands[0].includes(N.yang) && !t.hands[0].includes(N.collision));
  assert.deepStrictEqual([u.hands[0].length, u.deck.length], [3, s.deck.length]);
});
check("scrub: out of the game, one debris token, draw; the fifth ends it at once", () => {
  let s = game.deal({ players: 1 });
  for (let i = 1; i <= 4; i++) {
    const n = s.hands[0][0];
    s = game.scrub(s, n);
    assert(s.gone.includes(n) && game.left(s) === 5 - i);
    s = game.endTurn(s);
    assert.strictEqual(s.hands[0].length, 3);
  }
  assert.strictEqual(game.scrub(s, s.hands[0][0]).step, "lost");
});
check("stand-down: placing or swapping in a memorial card closes its row for the next player's turn only", () => {
  const g = Array(25).fill(null); g[12] = 40;
  const base = table(g, [N["apollo-1"], 60, 61], { hands: [[N["apollo-1"], 60, 61], [41, 80, 81]] });
  for (const s of [game.place(base, N["apollo-1"], 10), game.swap(base, N["apollo-1"], 12)]) {
    const t = game.endTurn(s);
    [10, 11, 12, 13, 14].forEach(i => assert(game.isClosed(t, i)));
    refuses("closed", () => game.place(t, 80, 14));
    refuses("closed", () => game.swap(t, 41, 12));
    game.place(t, 80, 20);
    const u = game.endTurn(game.place(t, 80, 20));
    assert(!game.isClosed(u, 14));
  }
});
check("alone, the row is closed for your own next turn", () => {
  const s = { ...game.deal({ players: 1 }), hands: [[N["apollo-1"], 60, 61]] };
  const t = game.endTurn(game.place(s, N["apollo-1"], 0));
  refuses("closed", () => game.place(t, 60, 4));
  assert(!game.isClosed(game.endTurn(game.place(t, 60, 9)), 4));
});
check("a memorial card can be swapped out later, and a scrubbed one closes nothing", () => {
  const g = Array(25).fill(null); g[0] = N["apollo-1"];
  const s = table(g, [20, 60, 61]);
  assert.strictEqual(game.isClosed(game.endTurn(game.swap(s, 20, 0)), 0), false);
  const t = game.endTurn(game.scrub(table(Array(25).fill(null), [N["apollo-1"], 60, 61]), N["apollo-1"]));
  spots(t).forEach(i => assert(!game.isClosed(t, i)));
});
check("winning: at once, when the 25th spot is filled", () => {
  const g = DECK.map(c => c.n).slice(0, 24).concat(null);
  assert.strictEqual(game.place(table(g, [90, 91, 92]), 90, 24).step, "won");
});
check("a move never changes the state it was given (Undo depends on it)", () => {
  const s = game.deal({ players: 2 }), was = JSON.stringify(s);
  game.place(s, s.hands[0][0], 7);
  assert.strictEqual(JSON.stringify(s), was);
});

console.log(`Random play: ${games} games`);
check("no card lost or doubled, the grid always climbs, nothing changes in a closed row, every game ends", () => {
  const rnd = rng(5), any = list => list[Math.floor(rnd() * list.length)];
  for (let i = 0; i < games; i++) {
    let s = game.deal({ players: 1 + (i % 6), limit: [5, 7, 3][i % 3], random: rnd }), moves = 0;
    while (s.step === "move" || s.step === "after") {
      assert(++moves < 5000, "a game that never ends");
      if (s.step === "after") { s = game.endTurn(s); continue; }
      const h = s.hands[s.who], open = h.flatMap(n => spots(s).filter(j => game.fits(s, n, j)).map(j => [n, j]));
      const empty = open.filter(([, j]) => s.grid[j] === null), full = open.filter(([, j]) => s.grid[j] !== null), was = s;
      if (empty.length && rnd() < .8) s = game.place(s, ...any(empty));
      else if (full.length && rnd() < .7) s = game.swap(s, ...any(full));
      else s = game.scrub(s, any(h));
      whole([...s.deck, ...s.hands.flat(), ...s.grid.filter(Boolean), ...s.gone]);
      was.grid.forEach((n, j) => { if (game.isClosed(was, j)) assert.strictEqual(s.grid[j], n); });
      for (let k = 0; k < 5; k++) for (const line of [s.grid.slice(k * 5, k * 5 + 5), [0, 1, 2, 3, 4].map(r => s.grid[r * 5 + k])]) {
        const nums = line.filter(Boolean);
        nums.forEach((n, j) => assert(!j || n > nums[j - 1], "climbs"));
      }
    }
    assert.strictEqual(s.step === "won", s.grid.every(Boolean));
    assert.strictEqual(s.step === "lost", s.gone.length === s.limit);
  }
});

const replays = Math.min(games, 600);                                        // this playtest's players think slowly
console.log(`The playtest's games, replayed: ${replays} games`);
check("every move is allowed, and every game ends the same way with the same debris", () => {
  const rnd = rng(4242);
  let won = 0;
  for (let i = 0; i < replays; i++) {
    const players = 1 + (i % 6), limit = [5, 7, 3][i % 3], size = players <= 2 ? 3 : 2, moves = [];
    const result = playtest({ players, hand: size, limit, memorial: true, reschedule: true, trace: (...m) => moves.push(m) }, rnd);
    const deck = moves.shift()[1], dealt = players * size;
    // launch_schedule.js draws from the bottom of its list; the page draws from the top
    let s = game.deal({ players, limit, order: [...deck.slice(0, dealt), ...deck.slice(dealt).reverse()] });
    for (const [what, n, spot] of moves) {
      s = what === "place" ? game.place(s, n, spot) : what === "swap" ? game.swap(s, n, spot) : game.scrub(s, n);
      if (s.step === "after") s = game.endTurn(s);
    }
    assert.strictEqual(s.step, result.win ? "won" : "lost");
    assert.strictEqual(s.gone.length, result.debris);
    if (result.win) won++;
  }
  console.log(`      (${pct(won, replays)} of them won, over all levels and numbers of players)`);
});
done();
