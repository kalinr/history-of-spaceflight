// Shared by the checks of the on-screen games (*_screen_check.js): each runs the very rules file
// its page uses (web/static/card-game-<game>-rules.js) and compares it with the printed rules.
//
//   1. The rules page's own example and pictures, from games.yaml, played move by move.
//   2. Each rule on its own: what a move does, and what it refuses.
//   3. Thousands of random games, checking after every move that no card is lost or doubled.
//   4. Thousands of the playtest's games replayed move by move. The playtests have their own copy
//      of the rules, written earlier for the printed games, so both would have to be wrong the
//      same way for a mistake to get through.
//
// Run from the repo's root:
//   python3 scripts/card_game.py --export-deck build/card-game-deck.json
//   python3 -c "import yaml,json;print(json.dumps(yaml.safe_load(open('data/card-game/games.yaml'))))" > build/card-game-games.json
//   node scripts/card_game_playtest/two_directions_screen_check.js [games]     (and the others)
const assert = require("assert");
const fs = require("fs");
const path = require("path");
const { loadDeck } = require("./common");

const ROOT = path.join(__dirname, "..", "..");
const DECK = loadDeck();
const N = Object.fromEntries(DECK.map(c => [c.key, c.n]));   // a card's number, by the key games.yaml uses
const key = n => DECK[n - 1].key;
let checks = 0;

module.exports = {
  assert, DECK, N, key,
  games: +(process.argv[2] || 2000),
  page: id => JSON.parse(fs.readFileSync(path.join(ROOT, "build", "card-game-games.json"), "utf8")).games.find(g => g.id === id),
  // A picture's cards by key, without the highlight marks; "." is an empty place.
  bare: list => list.map(c => String(c).replace(/[*~!]+$/, "")),
  sorted: list => [...list].sort((a, b) => a - b),
  refuses: (why, fn) => assert.throws(fn, e => e.why === why, `should refuse: ${why}`),
  // A deck in a chosen order: these cards first, then the rest as they come.
  stacked: (...first) => { const f = first.flat().map(k => N[k]); return [...f, ...DECK.map(c => c.n).filter(n => !f.includes(n))]; },
  // Every card in exactly one place.
  whole: (all, size = 100) => assert(all.every(n => n >= 1 && n <= 100) && all.length === size && new Set(all).size === size, "every card in exactly one place"),
  check: (name, fn) => { fn(); checks++; console.log("  ok  " + name); },
  done: () => console.log(`\n${checks} checks passed.`),
};
