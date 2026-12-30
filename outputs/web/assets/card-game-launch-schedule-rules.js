// Launch Schedule, the card game: its rules, with nothing about the screen (Kalin, 2026-12-29).
//
// This is the printed game (data/card-game/games.yaml, "launch-schedule") written as code, and
// the two have to stay the same: change a rule there and change it here, then run
// scripts/card_game_playtest/launch_schedule_screen_check.js. card-game-launch-schedule.js draws
// the table and passes on what the players tap.
//
//   const game = LaunchScheduleRules(cards);           // the deck: [{ n, mem }, ...]
//   let state = game.deal({ players: 2, limit: 5 });   // limit: the debris tokens
//   state = game.place(state, 29, 15);                 // card 29 into spot 15 (row 4, first column)
//   state = game.endTurn(state);                       // draw if that move draws, next player
//
// The grid is 25 spots in reading order, 0 at the top left. A state is plain JSON and is never
// changed in place. A move that breaks a rule throws a Refused error whose `why` says which.
(function (root, factory) {
  const rules = factory();
  if (typeof module === "object" && module.exports) module.exports = rules;   // Node, for the checks
  else root.LaunchScheduleRules = rules;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const SIZE = 5;                                     // five rows of five
  const HAND = players => (players <= 2 ? 3 : 2);

  class Refused extends Error {
    constructor(why) { super(why); this.why = why; }
  }

  function LaunchScheduleRules(deck) {
    const memorial = new Set(deck.filter(c => c.mem).map(c => c.n));
    const copy = state => JSON.parse(JSON.stringify(state));
    const refuse = why => { throw new Refused(why); };
    const row = spot => Math.floor(spot / SIZE);

    function shuffle(random) {
      const a = deck.map(c => c.n);
      for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
      return a;
    }

    // `order` is the shuffled deck, top card first; only the checks pass their own.
    function deal({ players, limit = 5, order = null, random = Math.random }) {
      const cards = order ? [...order] : shuffle(random), hands = [];
      for (let p = 0; p < players; p++) hands.push(cards.splice(0, HAND(players)));
      return {
        players, limit, hands,
        deck: cards,                                  // the draw pile; [0] is the top card. It can't run out in this game
        grid: Array(SIZE * SIZE).fill(null),
        gone: [],                                     // thrown away: one debris token each
        closed: { row: null, until: 0 },              // a stand-down: that row, through that turn
        who: 0, turn: 1,
        step: "move",                                 // move > after (nothing new seen yet, so it can be taken back) > the next player's move; or won, lost
        draws: false,                                 // in "after": does this move end with a new card?
        news: [],                                     // what the last move did, for the screen to tell and animate
      };
    }

    /* ------------------------------------------------------------ looking at the table */

    // The first card you come to from a spot, each way. Null where there's none. Diagonals don't count.
    function around(state, spot) {
      const r = row(spot), c = spot % SIZE;
      const look = (dr, dc) => {
        for (let y = r + dr, x = c + dc; y >= 0 && y < SIZE && x >= 0 && x < SIZE; y += dr, x += dc) {
          if (state.grid[y * SIZE + x] !== null) return state.grid[y * SIZE + x];
        }
        return null;
      };
      return { left: look(0, -1), above: look(-1, 0), right: look(0, 1), below: look(1, 0) };
    }
    // What a spot asks for: higher than `low` and lower than `high` (0 and 101 when nothing limits it).
    function limits(state, spot) {
      const a = around(state, spot);
      return { low: Math.max(a.left || 0, a.above || 0), high: Math.min(a.right || 101, a.below || 101) };
    }
    const isClosed = (state, spot) => state.closed.until >= state.turn && state.closed.row === row(spot);
    // Would this card go here, whether the spot is empty or its card is swapped out?
    function fits(state, n, spot) {
      const { low, high } = limits(state, spot);
      return !isClosed(state, spot) && n > low && n < high;
    }
    const left = state => state.limit - state.gone.length;   // debris tokens not used yet

    /* ------------------------------------------------------------ the moves: one of these three a turn */

    function begin(before, n) {
      if (before.step !== "move") refuse("not-now");
      if (!before.hands[before.who].includes(n)) refuse("not-in-hand");
      const state = copy(before), hand = state.hands[state.who];
      hand.splice(hand.indexOf(n), 1);
      return state;
    }
    // A memorial card in the grid: its row is closed for the next player's turn.
    function land(state, n, spot) {
      state.grid[spot] = n;
      if (memorial.has(n)) state.closed = { row: row(spot), until: state.turn + 1 };
    }

    // Schedule: place a card in an empty spot where it fits, then draw.
    function place(before, n, spot) {
      const state = begin(before, n);
      if (before.grid[spot] !== null) refuse("not-empty");
      if (isClosed(before, spot)) refuse("closed");
      if (!fits(before, n, spot)) refuse("no-fit");
      land(state, n, spot);
      state.step = "after";
      state.draws = true;
      state.news = [{ what: "placed", who: state.who, card: n, spot, closes: memorial.has(n) }];
      if (state.grid.every(x => x !== null)) { state.step = "won"; state.news.push({ what: "won" }); }
      return state;
    }

    // Reschedule: trade a card for one in the grid. The old card comes into your hand. No draw.
    function swap(before, n, spot) {
      const state = begin(before, n), old = before.grid[spot];
      if (old === null) refuse("empty");
      if (isClosed(before, spot)) refuse("closed");
      if (!fits(before, n, spot)) refuse("no-fit");
      land(state, n, spot);
      state.hands[state.who].push(old);
      state.step = "after";
      state.draws = false;
      state.news = [{ what: "swapped", who: state.who, card: n, old, spot, closes: memorial.has(n) }];
      return state;
    }

    // Scrub: throw a card away. That uses up a debris token, and the last one ends the game. Then draw.
    function scrub(before, n) {
      const state = begin(before, n);
      state.gone.push(n);
      state.step = "after";
      state.draws = true;
      state.news = [{ what: "scrubbed", who: state.who, card: n }];
      if (!left(state)) { state.step = "lost"; state.news.push({ what: "lost", who: state.who }); }
      return state;
    }

    function endTurn(before) {
      if (before.step !== "after") refuse("not-now");
      const state = copy(before);
      state.news = [];
      if (state.draws) {
        const n = state.deck.shift();
        state.hands[state.who].push(n);
        state.news.push({ what: "drew", who: state.who, cards: [n] });
      }
      state.who = (state.who + 1) % state.players;
      state.turn += 1;
      state.draws = false;
      state.step = "move";
      return state;
    }

    return { SIZE, row, deal, around, limits, isClosed, fits, left, place, swap, scrub, endTurn };
  }

  LaunchScheduleRules.Refused = Refused;
  return LaunchScheduleRules;
});
