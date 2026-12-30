// Two Directions on screen: does it keep the printed rules? How these checks work and how to
// run them is at the top of screen_check.js.
const { assert, DECK, N, key, games, page, bare, sorted, refuses, stacked, whole, check, done } = require("./screen_check");
const { rng, pct } = require("./common");
const Rules = require("../../web/static/card-game-two-directions-rules.js");
const playtest = require("./two_directions.js").game;

const game = Rules(DECK);
const rules = page("two-directions");
const plays = (s, ...moves) => moves.reduce((t, [k, j]) => game.play(t, N[k], j), s);
const shown = zones => zones.filter(z => z.kind === "forward" || z.kind === "back").map(z => bare(z.cards).filter(c => c !== "."));
const piles = s => s.piles.map(p => p.cards.map(key));
// A state with chosen parts: `on` is what each pile shows.
const table = (on, parts = {}) => {
  const s = game.deal({ players: 2 });
  return { ...s, piles: s.piles.map((p, j) => ({ dir: p.dir, cards: on[j] ? [N[on[j]] || on[j]] : [] })), hands: [[], [50]], deck: [60, 61, 62, 63, 64], ...parts };
};

console.log("The rules page's example");
{
  const steps = rules.example.steps;
  const ana = bare(steps[0].figure.zones[0].cards), ben = [...bare(steps[2].figure.zones[4].cards), "tiros", "corona", "elevator"];
  let s = game.deal({ players: 2, order: stacked(ana, ben) });
  check("set up: nine cards each and 82 in the draw pile", () => {
    assert.deepStrictEqual(s.hands.map(h => h.length), [9, 9]);
    assert.strictEqual(`${s.deck.length} cards`, rules.setup.figure.zones[4].count);
  });
  check("Ana's turn: three cards down, three drawn", () => {
    s = plays(s, ["sputnik", 0]);
    refuses("not-enough", () => game.draw(s));
    s = plays(s, ["artemis-2", 2], ["luna-3", 0]);
    assert.deepStrictEqual(piles(s), shown(steps[1].figure.zones));
    s = game.draw(s);
    assert.deepStrictEqual([s.hands[0].length, s.deck.length, s.who], [9, 79, 1]);
  });
  check("Ben's turn", () => {
    s = plays(s, ["tiros", 0], ["corona", 0], ["elevator", 3]);
    assert.deepStrictEqual(piles(s), shown(steps[2].figure.zones));
    assert.deepStrictEqual(sorted(s.hands[1]), sorted(bare(steps[2].figure.zones[4].cards).map(k => N[k])));
  });
  check("the picture of being stuck is the end of the game", () => {
    const z = rules.end.figure.zones, on = shown(z).map(c => c[0]);
    const s = table(on, { hands: [[N.verne, N.goddard], bare(z[4].cards).map(k => N[k])], who: 0 });
    // Ana plays on without changing what the piles show, then it is that hand's turn
    const t = game.draw({ ...s, played: [{}, {}], hands: [[], s.hands[1]] });
    assert.strictEqual(t.step, "lost");
    assert.strictEqual(game.left(t), t.deck.length + t.hands.flat().length);
  });
  check("the ten-jump picture: 67 on 56, then 57 back on top of it", () => {
    const [a, b, c] = bare(rules.rules[1].figure.zones[0].cards);
    const s = plays(table([a], { hands: [[N[b], N[c], 99], [50]] }), [b, 0]);
    assert.deepStrictEqual(game.fits(s, N[c], 0), { gap: -10, jump: true });
    assert.strictEqual(game.top(plays(s, [c, 0]), 0), N[c]);
  });
}

console.log("Rule by rule");
check("deal: 9 for two, 8 for three to six, 11 alone; one or two fewer on the harder levels", () => {
  [[1, 11], [2, 9], [3, 8], [4, 8], [5, 8], [6, 8]].forEach(([players, size]) => [0, 1, 2].forEach(less => {
    const s = game.deal({ players, less });
    assert(s.hands.length === players && s.hands.every(h => h.length === size - less) && s.size === size - less);
  }));
});
check("Forward takes higher, Looking Back takes lower, an empty pile takes anything; and exactly 10 the wrong way", () => {
  const s = table([40, null, 40, null]);
  const ok = (n, j) => !!game.fits(s, n, j);
  [41, 55, 90, 30].forEach(n => assert(ok(n, 0), `${n} on Forward 40`));
  [39, 31, 29, 20, 10].forEach(n => assert(!ok(n, 0), `${n} on Forward 40`));
  [39, 25, 3, 50].forEach(n => assert(ok(n, 2), `${n} on Looking Back 40`));
  [41, 49, 51, 60].forEach(n => assert(!ok(n, 2), `${n} on Looking Back 40`));
  [1, 40, 100].forEach(n => assert(ok(n, 1) && ok(n, 3)));
  refuses("no-fit", () => game.play({ ...s, hands: [[39, 41], [50]] }, 39, 0));
  refuses("not-in-hand", () => game.play(s, 41, 0));
});
check("at least two cards while there's a draw pile; one when it's empty", () => {
  const s = plays(table([], { hands: [[10, 11, 12], [50]] }), ["luna-3", 0]);
  refuses("not-enough", () => game.draw(s));
  assert.strictEqual(game.draw(game.play(s, 11, 0)).who, 1);
  const last = game.draw(game.play(game.play(table([], { hands: [[10, 11, 12], [50, 51]], deck: [60] }), 10, 0), 11, 0));
  assert(last.news.some(x => x.what === "empty") && last.need === 1);
  assert.strictEqual(game.draw(game.play(last, 50, 0)).who, 0);
});
check("draw back up to a full hand, however many were played", () => {
  let s = game.deal({ players: 3, order: DECK.map(c => c.n) });
  for (let n = 1; n <= 8; n++) s = game.play(s, n, 0);
  s = game.draw(s);
  assert.deepStrictEqual([s.hands[0].length, s.deck.length], [8, 68]);
});
check("stand-down: the pile is closed for you, then for the next player, who needs one card; then it opens", () => {
  const s = plays(table([], { size: 4, hands: [[N["apollo-1"], 30, 31, 33], [40, 41, 42, 43]], deck: [90, 91, 92, 93, 94, 95, 96, 97, 98, 99] }), ["apollo-1", 0]);
  refuses("closed", () => game.play(s, 30, 0));
  assert.strictEqual(s.need, 2);                                             // it doesn't let you off your own second card
  const t = game.draw(game.play(s, 30, 1));
  assert(game.isClosed(t, 0) && t.need === 1);
  refuses("closed", () => game.play(t, 40, 0));
  const u = game.draw(game.play(t, 40, 1));
  assert(!game.isClosed(u, 0) && u.need === 2);
  game.play(u, 31, 0);
});
check("two piles closed at once: still one card", () => {
  const s = plays(table([], { hands: [[N["apollo-1"], N.columbia, 30], [40, 41]] }), ["apollo-1", 0], ["columbia", 2]);
  const t = game.draw(s);
  assert(game.isClosed(t, 0) && game.isClosed(t, 2) && t.need === 1);
});
check("alone, your own next turn is the one with the closed pile and one card", () => {
  const s = { ...game.deal({ players: 1 }), hands: [[N["apollo-1"], 30, 31, 32]] };
  const t = game.draw(game.play(game.play(s, N["apollo-1"], 0), 30, 1));
  assert(t.who === 0 && game.isClosed(t, 0) && t.need === 1);
  assert(!game.isClosed(game.draw(game.play(t, 31, 1)), 0));
});
check("a memorial card can jump, and be jumped on once its pile is open", () => {
  const s = table([35], { hands: [[N["apollo-1"], 60, 61], [15, 70, 71]] });   // 25 on 35
  const t = game.draw(game.play(game.play(s, N["apollo-1"], 0), 60, 1));
  const u = game.draw(game.play(t, 70, 1));
  assert.strictEqual(game.fits({ ...u, hands: [[15], []] }, 15, 0).jump, true);
});
check("players with no cards are skipped", () => {
  const s = game.draw(game.play({ ...game.deal({ players: 3 }), deck: [], need: 1, hands: [[10, 12], [], [20]] }, 10, 0));
  assert.deepStrictEqual([s.who, s.news.filter(x => x.what === "skipped").map(x => x.who)], [2, [1]]);
});
check("stuck after one card, when another first card would have left room for two: take it back or give up", () => {
  // Forward piles show 95 and 98, Looking Back 2 and 3. 96 then 97 works; 97 first leaves nothing.
  const s = table([95, 98, 2, 3], { hands: [[96, 97, 50], [51]] });
  const t = game.play(s, 97, 0);
  assert.strictEqual(t.step, "stuck");
  refuses("not-now", () => game.play(t, 50, 0));
  assert.strictEqual(game.giveUp(t).step, "lost");
  assert.strictEqual(game.play(game.play(s, 96, 0), 97, 0).step, "play");
});
check("no way to play two: over once the one that fits is down", () => {
  const s = table([95, 98, 2, 3], { hands: [[97, 50, 51], [52]] });
  assert.strictEqual(game.play(s, 97, 0).step, "lost");
});
check("winning: at once, when the last card goes down", () => {
  const s = game.play(table([], { hands: [[10], []], deck: [], need: 1 }), 10, 0);
  assert.strictEqual(s.step, "won");
  assert.strictEqual(game.left(s), 0);
});
check("a move never changes the state it was given (Undo depends on it)", () => {
  const s = game.deal({ players: 2 }), was = JSON.stringify(s);
  game.play(s, s.hands[0][0], 1);
  assert.strictEqual(JSON.stringify(s), was);
});

console.log(`Random play: ${games} games`);
check("no card lost or doubled, piles only ever step the right way or jump ten, every game ends", () => {
  const rnd = rng(3), any = list => list[Math.floor(rnd() * list.length)];
  for (let i = 0; i < games; i++) {
    let s = game.deal({ players: 1 + (i % 6), less: i % 3, random: rnd }), moves = 0;
    while (s.step === "play" || s.step === "stuck") {
      assert(++moves < 1000, "a game that never ends");
      if (s.step === "stuck") { s = game.giveUp(s); continue; }
      const can = s.hands[s.who].flatMap(n => [0, 1, 2, 3].filter(j => game.fits(s, n, j)).map(j => [n, j]));
      if (s.played.length >= s.need && (!can.length || rnd() < .6)) s = game.draw(s);
      else s = game.play(s, ...can.reduce((a, b) => (rnd() < .3 || game.fits(s, ...b).gap < game.fits(s, ...a).gap ? b : a)));
      whole([...s.deck, ...s.hands.flat(), ...s.piles.flatMap(p => p.cards)]);
      assert(s.hands.every(h => h.length <= s.size));
      for (const p of s.piles) p.cards.forEach((n, k) => { const d = k && (n - p.cards[k - 1]) * p.dir; assert(!k || d > 0 || d === -10); });
    }
    assert.strictEqual(s.step === "won", game.left(s) === 0);
  }
});

console.log(`The playtest's games, replayed: ${games} games`);
check("every move is allowed, and every game ends the same way with the same score", () => {
  const rnd = rng(777);
  let won = 0;
  for (let i = 0; i < games; i++) {
    const players = 1 + (i % 6), less = i % 3, size = (players === 1 ? 11 : players === 2 ? 9 : 8) - less, moves = [];
    const result = playtest({ players, hand: size, memorial: true, slow: true, talk: true, trace: (...m) => moves.push(m) }, rnd);
    const deck = moves.shift()[1], dealt = players * size;
    // two_directions.js draws from the bottom of its list; the page draws from the top
    let s = game.deal({ players, less, order: [...deck.slice(0, dealt), ...deck.slice(dealt).reverse()] });
    for (const [what, n, j] of moves) {
      if (s.step === "won") break;
      s = what === "play" ? game.play(s, n, j) : game.draw(s);
    }
    if (s.step === "stuck") s = game.giveUp(s);
    assert.strictEqual(s.step, result.win ? "won" : "lost");
    assert.strictEqual(game.left(s), result.left);
    if (result.win) won++;
  }
  console.log(`      (${pct(won, games)} of them won, over all levels and numbers of players)`);
});
done();
