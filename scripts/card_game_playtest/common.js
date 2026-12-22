// Shared helpers for the card game playtests: the deck and a seeded shuffle.
//
// The deck comes from the site's own data. Export it first:
//   python3 scripts/card_game.py --export-deck build/card-game-deck.json
// (or point DECK at another file). Each card: n (1-100), suit, rank (1-20 in its suit),
// mem (a memorial card), decade.
const fs = require("fs");
const path = require("path");

function loadDeck() {
  const file = process.env.DECK || path.join(__dirname, "..", "..", "build", "card-game-deck.json");
  return JSON.parse(fs.readFileSync(file, "utf8"));
}

// mulberry32: small, fast, good enough for shuffling
function rng(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffled(arr, rnd) {
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

function pct(x, n) { return (100 * x / n).toFixed(1) + "%"; }
function mean(xs) { return xs.reduce((a, b) => a + b, 0) / (xs.length || 1); }
function quantile(xs, q) { const s = xs.slice().sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.floor(q * s.length))]; }

module.exports = { loadDeck, rng, shuffled, pct, mean, quantile };
