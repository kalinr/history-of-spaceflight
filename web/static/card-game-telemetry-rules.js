// Telemetry, the card game: its rules, with nothing about the screen (Kalin, 2026-12-29).
//
// This is the printed game (data/card-game/games.yaml, "telemetry") written as code, and the
// two have to stay the same: change a rule there and change it here, then run
// scripts/card_game_playtest/telemetry_screen_check.js. card-game-telemetry.js draws the table,
// passes on what the players tap, and keeps each player from seeing their own cards.
//
//   const game = TelemetryRules(cards);                // the deck: [{ n, suit, decade, mem }, ...]
//   let state = game.deal({ players: 3 });
//   state = game.hint(state, 1, "suit", "worlds");     // tell player 1 which of their cards are Worlds
//   state = game.archive(state, 60);                   // throw a card away, get a token back, draw
//   state = game.launch(state, 60);                    // play a card onto its suit's row, draw
//
// A state is plain JSON and is never changed in place. A move that breaks a rule throws a
// Refused error whose `why` says which rule.
(function (root, factory) {
  const rules = factory();
  if (typeof module === "object" && module.exports) module.exports = rules;   // Node, for the checks
  else root.TelemetryRules = rules;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const DECK = players => (players <= 4 ? 50 : 60);   // cards used; the others are put away unseen
  const HAND = players => (players <= 3 ? 5 : 4);
  const TOKENS = 8;                                   // comms tokens: each pays for one hint
  const DEBRIS = 3;                                   // the bad play that ends the game

  class Refused extends Error {
    constructor(why) { super(why); this.why = why; }
  }

  function TelemetryRules(deck) {
    const card = new Map(deck.map(c => [c.n, c]));
    const suits = [...new Set(deck.map(c => c.suit))];
    const copy = state => JSON.parse(JSON.stringify(state));
    const refuse = why => { throw new Refused(why); };

    function shuffle(random) {
      const a = deck.map(c => c.n);
      for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
      return a;
    }

    // `order` is the cards for this game, top card first; only the checks pass their own.
    function deal({ players, order = null, random = Math.random }) {
      const cards = order ? [...order] : shuffle(random).slice(0, DECK(players)), hands = [];
      for (let p = 0; p < players; p++) hands.push(cards.splice(0, HAND(players)));
      return {
        players, hands,                               // each hand oldest card first; new cards go at the end
        deck: cards,                                  // the draw pile; [0] is the top card
        told: {},                                     // what's been said about a held card: { n: { is: [...], not: [...] } }
        rows: Object.fromEntries(suits.map(s => [s, []])),   // each low to high
        gone: [],                                     // thrown away or lost, in order
        tokens: TOKENS, debris: 0,
        grounded: false,                              // a memorial card was just played: no launching this turn
        last: null,                                   // once the draw pile is empty: turns still to come, this one included
        who: 0, turn: 1,
        step: "move",                                 // or "over"
        news: [],                                     // what the last move did, for the screen to tell and animate
      };
    }

    /* ------------------------------------------------------------ looking at the table */

    // Where a card would go: "first" (it starts the row), "low" or "high" (an end), "lost" (the middle).
    function lands(state, n) {
      const r = state.rows[card.get(n).suit];
      if (!r.length) return "first";
      return n < r[0] ? "low" : n > r[r.length - 1] ? "high" : "lost";
    }
    // The cards a hint would point at. `about` is "suit" or "decade".
    const matches = (state, to, about, value) => state.hands[to].filter(n => card.get(n)[about] === value);
    const score = state => suits.reduce((sum, s) => sum + state.rows[s].length, 0);
    function whyNotHint(state, to) {
      if (state.step !== "move") return "not-now";
      if (to === state.who || !state.hands[to]) return "no-one";
      return state.tokens ? null : "no-tokens";
    }

    /* ------------------------------------------------------------ the moves: one of these three a turn */

    // Telemetry: use up a comms token and point at every card of one suit, or one decade, in
    // one other player's hand. There has to be at least one.
    function hint(before, to, about, value) {
      const why = whyNotHint(before, to);
      if (why) refuse(why);
      const hits = matches(before, to, about, value);
      if (!hits.length) refuse("no-match");
      const state = copy(before);
      state.tokens -= 1;
      // The cards that weren't pointed at were told something too: they aren't that.
      for (const n of state.hands[to]) {
        const t = state.told[n] || (state.told[n] = { is: [], not: [] });
        const list = hits.includes(n) ? t.is : t.not;
        if (!list.some(x => x.about === about && x.value === value)) list.push({ about, value });
      }
      state.news = [{ what: "hinted", who: state.who, to, about, value, cards: hits }];
      return next(state, false);
    }

    function pull(before, n) {
      if (before.step !== "move") refuse("not-now");
      if (!before.hands[before.who].includes(n)) refuse("not-in-hand");
      const state = copy(before), hand = state.hands[state.who];
      hand.splice(hand.indexOf(n), 1);
      delete state.told[n];
      return state;
    }

    // Archive: throw a card away, get a used token back, draw.
    function archive(before, n) {
      const state = pull(before, n), back = state.tokens < TOKENS;
      state.gone.push(n);
      if (back) state.tokens += 1;
      state.news = [{ what: "archived", who: state.who, card: n, back }];
      return next(drawOne(state), false);
    }

    // Launch: turn a card over and play it. Lower or higher than its whole row goes on that end;
    // the middle loses it and costs a debris token, and the third one stops the game. Then draw.
    function launch(before, n) {
      if (before.step === "move" && before.grounded) refuse("stand-down");
      const state = pull(before, n), c = card.get(n), where = lands(before, n);
      state.news = [{ what: "launched", who: state.who, card: n, where }];
      if (where === "lost") {
        state.gone.push(n);
        state.debris += 1;
        if (state.debris >= DEBRIS) return stop(state, "debris");
      } else if (where === "high") state.rows[c.suit].push(n);
      else state.rows[c.suit].unshift(n);
      // A memorial card on a row: the next player can't launch. A lost one has no stand-down.
      return next(drawOne(state), c.mem && where !== "lost");
    }

    // The new card goes in face away from its owner. Whoever draws the last one starts the
    // final round: one more turn each, theirs included.
    function drawOne(state) {
      if (!state.deck.length) return state;
      const n = state.deck.shift();
      state.hands[state.who].push(n);
      state.news.push({ what: "drew", who: state.who });
      if (!state.deck.length) { state.last = state.players + 1; state.news.push({ what: "empty" }); }
      return state;
    }
    function next(state, grounded) {
      if (state.last !== null) state.last -= 1;
      if (state.last === 0) return stop(state, "deck");
      state.who = (state.who + 1) % state.players;
      state.turn += 1;
      state.grounded = grounded;
      return state;
    }
    function stop(state, why) {
      state.step = "over";
      state.news.push({ what: "over", why, score: score(state) });
      return state;
    }

    return { suits, TOKENS, DEBRIS, card: n => card.get(n), deal, lands, matches, score, whyNotHint, hint, archive, launch };
  }

  TelemetryRules.Refused = Refused;
  return TelemetryRules;
});
