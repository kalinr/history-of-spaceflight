// Telemetry on screen: does it keep the printed rules? How these checks work and how to run
// them is at the top of screen_check.js.
const { assert, DECK, N, key, games, page, bare, refuses, whole, check, done } = require("./screen_check");
const { rng, mean, quantile } = require("./common");
const Rules = require("../../web/static/card-game-telemetry-rules.js");
const playtest = require("./telemetry.js").game;

const game = Rules(DECK);
const rules = page("telemetry");
const rows = parts => ({ people: [], moon: [], worlds: [], earth: [], orbit: [], ...parts });
const held = s => [...s.deck, ...s.hands.flat(), ...Object.values(s.rows).flat(), ...s.gone];
const table = (parts = {}) => ({ ...game.deal({ players: 3 }), rows: rows(), deck: [N.verne, N.goddard, N.v2, N.sputnik], ...parts });
const names = label => ({ "The Worlds row": "worlds", "The Earth row": "earth" }[label]);

console.log("The rules page's example");
{
  const steps = rules.example.steps, z = steps[0].figure.zones;
  const hand = label => bare(z.find(x => x.label === label).cards).map(k => N[k]);
  const pictured = fig => Object.fromEntries(fig.zones.filter(x => x.kind === "trow").map(x => [names(x.label), bare(x.cards)]));
  // You go first, then Bea, then Carlos. Your cards are face down on the page, so any will do;
  // two of them are from the 2000s, as Carlos says later.
  let s = table({ rows: rows(Object.fromEntries(Object.entries(pictured(steps[0].figure)).map(([k, v]) => [k, v.map(c => N[c])]))),
    hands: [[N.tito, N.srtm, N["apollo-13"], N.corona], hand("Bea's hand"), hand("Carlos's hand")] });
  check("your hint points at one card, Mars Pathfinder, and costs a token", () => {
    s = game.hint(s, 1, "suit", "worlds");
    assert.deepStrictEqual(s.news[0].cards, [N.pathfinder]);
    assert.strictEqual(s.tokens, 7);
    assert.deepStrictEqual(s.told[N.pathfinder], { is: [{ about: "suit", value: "worlds" }], not: [] });
    assert.deepStrictEqual(s.told[N.rice], { is: [], not: [{ about: "suit", value: "worlds" }] });
  });
  check("Bea launches it: the high end", () => {
    s = game.launch(s, N.pathfinder);
    assert.strictEqual(s.news[0].where, "high");
    Object.entries(pictured(steps[1].figure)).forEach(([suit, row]) => assert.deepStrictEqual(s.rows[suit].map(key), row));
    assert.strictEqual(s.hands[1].length, 4);
  });
  check("Carlos points at your two cards from the 2000s", () => {
    s = game.hint(s, 0, "decade", 2000);
    assert.deepStrictEqual(s.news[0].cards, [N.tito, N.srtm]);
  });
  check("what a bad play looks like: 51 Pegasi b belongs in the middle and is lost", () => {
    const t = game.launch({ ...s, who: 2 }, N["51-peg"]);
    assert.deepStrictEqual([t.news[0].where, t.debris, t.gone], ["lost", 1, [N["51-peg"]]]);
  });
  check("the picture of launching: Neptune low, Pathfinder high, 51 Pegasi b lost", () => {
    const f = rules.turn.steps[2].figure.zones, t = table({ rows: rows({ worlds: bare(f[0].cards).map(k => N[k]) }) });
    assert.deepStrictEqual([1, 2, 3].map(i => game.lands(t, N[bare(f[i].cards)[0]])), ["low", "high", "lost"]);
  });
}

console.log("Rule by rule");
check("deal: 50 cards for two to four players, 60 for five or six; 5 each for two or three, 4 each for more", () => {
  [[2, 50, 5], [3, 50, 5], [4, 50, 4], [5, 60, 4], [6, 60, 4]].forEach(([players, size, each]) => {
    const s = game.deal({ players });
    whole(held(s), size);
    assert(s.hands.length === players && s.hands.every(h => h.length === each) && s.tokens === 8 && s.debris === 0);
  });
});
check("hint: one other player, at least one match, every match, and only with a token", () => {
  const s = table({ hands: [[N.mir], [N["apollo-8"], N["apollo-11"], N.gagarin], [N.pluto]] });
  assert.deepStrictEqual(game.hint(s, 1, "suit", "moon").news[0].cards, [N["apollo-8"], N["apollo-11"]]);
  assert.strictEqual(game.hint(s, 1, "decade", 1960).news[0].cards.length, 3);
  refuses("no-match", () => game.hint(s, 1, "suit", "orbit"));
  refuses("no-one", () => game.hint(s, 0, "suit", "orbit"));
  refuses("no-tokens", () => game.hint({ ...s, tokens: 0 }, 1, "suit", "moon"));
});
check("\"Future\" counts as a decade", () => {
  const s = table({ hands: [[N.mir], [N.galaxy, N.elevator, N.webb], [N.pluto]] });
  assert.deepStrictEqual(game.hint(s, 1, "decade", 9999).news[0].cards, [N.galaxy, N.elevator]);
});
check("archive: face up on the discard pile, a used token comes back (never more than 8), draw", () => {
  const s = table({ hands: [[N.mir, N["dfh-1"]], [N.pluto], [N.webb]], tokens: 5 });
  const t = game.archive(s, N.mir);
  assert.deepStrictEqual([t.tokens, t.gone, t.hands[0]], [6, [N.mir], [N["dfh-1"], N.verne]]);
  assert.strictEqual(game.archive({ ...s, tokens: 8 }, N.mir).tokens, 8);
  refuses("not-in-hand", () => game.archive(s, N.pluto));
});
check("launch: starts a row, goes on an end, or is lost in the middle; a launch gives no token back", () => {
  const s = table({ hands: [[N.hubble, N.neptune, N.pathfinder, N["51-peg"]], [], []], tokens: 5 });
  const a = game.launch(s, N.hubble);
  assert.deepStrictEqual([a.news[0].where, a.rows.worlds, a.tokens], ["first", [N.hubble], 5]);
  const b = game.launch({ ...a, who: 0 }, N.pathfinder), c = game.launch({ ...b, who: 0 }, N.neptune);
  assert.deepStrictEqual(c.rows.worlds, [N.neptune, N.hubble, N.pathfinder]);
  const d = game.launch({ ...c, who: 0 }, N["51-peg"]);
  assert.deepStrictEqual([d.debris, d.rows.worlds.length, d.gone], [1, 3, [N["51-peg"]]]);
});
check("stand-down: after a memorial card is played, the next player can't launch, but can hint or archive", () => {
  const s = table({ hands: [[N.columbia, N.mir], [N.pluto, N.webb], [N.dart]] });
  const t = game.launch(s, N.columbia);
  refuses("stand-down", () => game.launch(t, N.pluto));
  assert.strictEqual(game.launch(game.archive(t, N.pluto), N.dart).step, "move");   // and it's over after that turn
  game.hint(t, 2, "suit", "earth");
});
check("a memorial card that is a bad play, or is archived, has no stand-down", () => {
  const s = table({ hands: [[N.columbia, N.mir], [N.pluto], [N.dart]], rows: rows({ people: [N.gagarin, N.funk] }) });
  const t = game.launch(s, N.columbia);
  assert(t.debris === 1 && !t.grounded);
  assert(!game.archive(s, N.columbia).grounded);
});
check("the third bad play stops the game at once", () => {
  const s = table({ hands: [[N["51-peg"]], [N.pluto], [N.dart]], rows: rows({ worlds: [N.hubble, N["deep-field"]] }), debris: 2 });
  const t = game.launch(s, N["51-peg"]);
  assert.deepStrictEqual([t.step, t.news[1].why, t.news[1].score, t.deck.length], ["over", "debris", 2, 4]);
});
check("the last card drawn: one more turn each, including the player who drew it", () => {
  let s = table({ hands: [[N.mir, N.dart], [N.pluto, N.webb], [N.gps, N.gagarin]], deck: [N.verne] });
  s = game.archive(s, N.mir);
  assert.strictEqual(s.last, 3);
  const turns = [];
  while (s.step === "move") { turns.push(s.who); s = game.archive(s, s.hands[s.who][0]); }
  assert.deepStrictEqual(turns, [1, 2, 0]);
  assert.strictEqual(s.news[s.news.length - 1].why, "deck");
});
check("what was said about a card goes with it, and a new card starts with nothing", () => {
  let s = table({ hands: [[N.mir], [N["apollo-8"], N.gagarin], [N.pluto]] });
  s = game.hint(s, 1, "suit", "moon");
  s = game.archive(s, N["apollo-8"]);
  assert(!s.told[N["apollo-8"]] && !s.told[s.hands[1][1]]);
});
check("a move never changes the state it was given", () => {
  const s = game.deal({ players: 2 }), was = JSON.stringify(s);
  game.launch(s, s.hands[0][0]);
  assert.strictEqual(JSON.stringify(s), was);
});

console.log(`Random play: ${games} games`);
check("no card lost or doubled, rows always climb, tokens stay between 0 and 8, every game ends", () => {
  const rnd = rng(9), any = list => list[Math.floor(rnd() * list.length)];
  for (let i = 0; i < games; i++) {
    const players = 2 + (i % 5);
    let s = game.deal({ players, random: rnd }), moves = 0;
    while (s.step === "move") {
      assert(++moves < 1000, "a game that never ends");
      const to = (s.who + 1 + Math.floor(rnd() * (players - 1))) % players, h = s.hands[s.who];
      if (s.tokens && s.hands[to].length && rnd() < .4) { const c = game.card(any(s.hands[to])), about = any(["suit", "decade"]); s = game.hint(s, to, about, c[about]); }
      else if (!s.grounded && rnd() < .4) s = game.launch(s, h.find(n => game.lands(s, n) !== "lost") || h[0]);
      else s = game.archive(s, any(h));
      whole(held(s), players <= 4 ? 50 : 60);
      assert(s.tokens >= 0 && s.tokens <= 8 && s.debris <= 3);
      Object.values(s.rows).forEach(r => r.forEach((n, k) => assert(!k || n > r[k - 1])));
      assert(Object.keys(s.told).every(n => s.hands.flat().includes(+n)), "only held cards have been told anything");
    }
  }
});

console.log(`The playtest's games, replayed: ${games} games`);
check("every move is allowed, and every game ends the same way with the same score", () => {
  const rnd = rng(31337), scores = [];
  for (let i = 0; i < games; i++) {
    const players = 2 + (i % 5), moves = [];
    const result = playtest({ players, memorial: true, trace: (...m) => moves.push(m) }, rnd);
    let s = game.deal({ players, order: moves.shift()[1].reverse() });        // telemetry.js draws from the bottom of its list
    moves.forEach(([what, a, b, c], k) => {
      assert.strictEqual(s.step, "move", `over after ${k} of ${moves.length} moves`);
      s = what === "hint" ? game.hint(s, a, b, c) : what === "launch" ? game.launch(s, a) : game.archive(s, a);
    });
    assert.strictEqual(s.step, "over");
    assert.strictEqual(s.news[s.news.length - 1].why, result.end);
    assert.strictEqual(game.score(s), result.score);
    scores.push(result.score);
  }
  console.log(`      (scores: mean ${mean(scores).toFixed(1)}, middle 80 percent ${quantile(scores, .1)} to ${quantile(scores, .9)})`);
});
done();
