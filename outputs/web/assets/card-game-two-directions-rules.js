// Two Directions, the card game: its rules, with nothing about the screen (Kalin, 2026-12-29).
//
// This is the printed game (data/card-game/games.yaml, "two-directions") written as code, and
// the two have to stay the same: change a rule there and change it here, then run
// scripts/card_game_playtest/two_directions_screen_check.js. card-game-two-directions.js draws
// the table and passes on what the players tap.
//
//   const game = TwoDirectionsRules(cards);            // the deck: [{ n, mem }, ...]
//   let state = game.deal({ players: 2, less: 0 });    // less: cards fewer in each hand (the harder levels)
//   state = game.play(state, 29, 0);                   // card 29 onto pile 0
//   state = game.draw(state);                          // done: draw back up, next player
//
// A state is plain JSON and is never changed in place: every move returns a new one. A move
// that breaks a rule throws a Refused error whose `why` says which rule.
(function (root, factory) {
  const rules = factory();
  if (typeof module === "object" && module.exports) module.exports = rules;   // Node, for the checks
  else root.TwoDirectionsRules = rules;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const HAND = players => (players === 1 ? 11 : players === 2 ? 9 : 8);
  const DIRECTIONS = [1, 1, -1, -1];                  // two piles go up (Forward), two go down (Looking Back)
  const JUMP = 10;                                    // exactly this far the wrong way is allowed

  class Refused extends Error {
    constructor(why) { super(why); this.why = why; }
  }

  function TwoDirectionsRules(deck) {
    const memorial = new Set(deck.filter(c => c.mem).map(c => c.n));
    const copy = state => JSON.parse(JSON.stringify(state));
    const refuse = why => { throw new Refused(why); };

    function shuffle(random) {
      const a = deck.map(c => c.n);
      for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
      return a;
    }

    // `order` is the shuffled deck, top card first; only the checks pass their own.
    function deal({ players, less = 0, order = null, random = Math.random }) {
      const cards = order ? [...order] : shuffle(random), size = HAND(players) - less, hands = [];
      for (let p = 0; p < players; p++) hands.push(cards.splice(0, size));
      return {
        players, size, hands,                         // size: how many cards everyone draws back up to
        deck: cards,                                  // the draw pile; [0] is the top card
        piles: DIRECTIONS.map(dir => ({ dir, cards: [] })),   // the last card is the one on top
        closed: [0, 0, 0, 0],                         // the last turn each pile is closed for (a stand-down)
        who: 0, turn: 1,
        need: 2,                                      // the fewest cards this player has to play this turn
        played: [],                                   // this turn's cards so far: [{ card, pile, was }]
        step: "play",                                 // or "stuck" (see settle), "won", "lost"
        news: [],                                     // what the last move did, for the screen to tell and animate
      };
    }

    /* ------------------------------------------------------------ looking at the table */

    const top = (state, j) => state.piles[j].cards[state.piles[j].cards.length - 1] || null;
    const isClosed = (state, j) => state.closed[j] >= state.turn;
    // How a card would go on a pile: { gap, jump }, or null if it can't. An empty pile takes any card.
    function fits(state, n, j) {
      if (isClosed(state, j)) return null;
      const on = top(state, j), dir = state.piles[j].dir;
      if (on === null) return { gap: dir > 0 ? n : 101 - n, jump: false, first: true };
      const gap = (n - on) * dir;
      if (gap > 0) return { gap, jump: false };
      return gap === -JUMP ? { gap, jump: true } : null;
    }
    const anyMove = state => state.hands[state.who].some(n => state.piles.some((_, j) => fits(state, n, j)));
    // Cards that never made it onto a pile: the score. 0 is a win.
    const left = state => state.deck.length + state.hands.reduce((sum, h) => sum + h.length, 0);

    /* ------------------------------------------------------------ the moves */

    // Put a card on a pile, with none of the checks: play() and the search in settle() share it.
    function put(state, n, j) {
      const hand = state.hands[state.who];
      hand.splice(hand.indexOf(n), 1);
      state.piles[j].cards.push(n);
      state.played.push({ card: n, pile: j, was: state.closed[j] });
      // A memorial card: its pile is closed for the rest of this turn and all of the next player's.
      if (memorial.has(n)) state.closed[j] = state.turn + 1;
    }

    // 1. Play cards, at least `need` of them.
    function play(before, n, j) {
      if (before.step !== "play") refuse("not-now");
      if (!before.hands[before.who].includes(n)) refuse("not-in-hand");
      if (isClosed(before, j)) refuse("closed");
      const how = fits(before, n, j);
      if (!how) refuse("no-fit");
      const state = copy(before);
      put(state, n, j);
      state.news = [{ what: "played", who: state.who, card: n, pile: j, jump: how.jump, closes: memorial.has(n) }];
      if (!left(state)) { state.step = "won"; state.news.push({ what: "won" }); return state; }
      return settle(state);
    }

    // After a card, and when a turn starts: can this player still play enough? If nothing
    // fits and it isn't enough yet, the game is over, unless playing the first card
    // somewhere else would have left room for a second. Then they're "stuck": they can take it
    // back (the rules: "If you can play two cards, you have to") or give up.
    function settle(state) {
      if (state.played.length >= state.need || anyMove(state)) return state;
      if (anotherWay(state)) { state.step = "stuck"; return state; }
      return lose(state);
    }
    function anotherWay(state) {
      if (!state.played.length) return false;
      const start = copy(state);
      for (const { card, pile, was } of [...state.played].reverse()) {
        start.piles[pile].cards.pop();
        start.hands[start.who].push(card);
        start.closed[pile] = was;
      }
      start.played = [];
      return start.hands[start.who].some(n => start.piles.some((_, j) => {
        if (!fits(start, n, j)) return false;
        const next = copy(start);
        put(next, n, j);
        return next.played.length >= next.need || anyMove(next);
      }));
    }
    function lose(state) {
      state.step = "lost";
      state.news.push({ what: "lost", who: state.who });
      return state;
    }
    function giveUp(before) {
      if (before.step !== "stuck") refuse("not-now");
      const state = copy(before);
      state.news = [];
      return lose(state);
    }

    // 2. Draw back up to a full hand, and it's the next player's turn. With an empty draw pile
    //    nobody draws, one card a turn is enough, and players with no cards are skipped.
    function draw(before) {
      if (before.step !== "play") refuse("not-now");
      if (before.played.length < before.need) refuse("not-enough");
      const state = copy(before), hand = state.hands[state.who], drawn = [];
      while (hand.length < state.size && state.deck.length) { const n = state.deck.shift(); hand.push(n); drawn.push(n); }
      state.news = [{ what: "drew", who: state.who, cards: drawn }];
      if (drawn.length && !state.deck.length) state.news.push({ what: "empty" });
      for (;;) {
        state.who = (state.who + 1) % state.players;
        state.turn += 1;
        if (state.hands[state.who].length) break;
        state.news.push({ what: "skipped", who: state.who });
      }
      state.played = [];
      // One card is enough with no draw pile, or when the player before you closed a pile.
      state.need = state.deck.length && !state.closed.some(t => t >= state.turn) ? 2 : 1;
      return settle(state);
    }

    return { deal, top, isClosed, fits, left, play, draw, giveUp };
  }

  TwoDirectionsRules.Refused = Refused;
  return TwoDirectionsRules;
});
