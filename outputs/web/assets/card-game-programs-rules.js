// Programs, the card game: its rules, with nothing about the screen (Kalin, 2026-12-29).
//
// This is the printed game (data/card-game/games.yaml, "programs") written as code, and the
// two have to stay the same: change a rule there and change it here. What a turn does and
// what it refuses is all in this file; card-game-programs.js only draws the table and passes
// on what the players tap. scripts/card_game_playtest/programs_screen_check.js plays the rules
// page's own example through it, card by card, and thousands of whole games. Run it after any change.
//
//   const game = ProgramsRules(cards);                 // the deck: [{ n, suit, rank, mem }, ...]
//   let state = game.deal({ players: 2, need: 5 });
//   state = game.take(state, 54);                      // card 54, by its place in the deck
//
// A state is plain JSON, so it can be saved as it is. Nothing changes a state in place: every
// move returns a new one, which makes Undo a matter of going back to the one before. A move
// that breaks a rule throws a Refused error whose `why` says which rule.
(function (root, factory) {
  const rules = factory();
  if (typeof module === "object" && module.exports) module.exports = rules;   // Node, for the checks
  else root.ProgramsRules = rules;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const LINE = 5;                                   // proposals face up in the middle
  const START = players => (players === 1 ? 5 : 3); // cards dealt to each player
  const LIMIT = players => (players === 1 ? 8 : 5); // cards you may keep at the end of a turn

  class Refused extends Error {
    constructor(why) { super(why); this.why = why; }
  }

  function ProgramsRules(deck) {
    const card = new Map(deck.map(c => [c.n, c]));
    const suits = [...new Set(deck.map(c => c.suit))];
    const byRank = new Map(deck.map(c => [c.suit + c.rank, c.n]));
    const at = (suit, rank) => byRank.get(suit + rank);          // undefined past 1 or 20
    const copy = state => JSON.parse(JSON.stringify(state));
    const refuse = why => { throw new Refused(why); };

    /* ------------------------------------------------------------ setting up */

    function shuffle(random) {
      const a = deck.map(c => c.n);
      for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
      return a;
    }

    // `order` is the shuffled deck, top card first; only the checks pass their own.
    function deal({ players, need = 5, order = null, random = Math.random }) {
      const cards = order ? [...order] : shuffle(random);
      const hands = [];
      for (let p = 0; p < players; p++) hands.push(cards.splice(0, START(players)));
      return {
        players, need, limit: LIMIT(players),
        hands,                        // hands[player] = [n, ...]
        line: cards.splice(0, LINE),  // the proposals; [0] is the left end, which the budget cut takes
        budget: cards,                // the draw pile; [0] is the top card
        programs: [],                 // [{ suit, lo, hi }], suit numbers; everyone's
        gone: [],                     // thrown away, in order
        who: 0, turn: 1,
        step: "take",                 // take > build > (trim) > the next player's take; or won, lost
        gave: false,                  // has this player given a card away this turn?
        news: [],                     // what the last move did, for the screen to tell and animate
      };
    }

    /* ------------------------------------------------------------ looking at the table */

    const length = p => p.hi - p.lo + 1;
    const programsIn = (state, suit) => state.programs.filter(p => p.suit === suit);
    const best = (state, suit) => Math.max(0, ...programsIn(state, suit).map(length));
    const finished = (state, suit) => best(state, suit) >= state.need;
    // The memorial cards in the line that hold this suit on stand-down (usually none).
    const standDown = (state, suit) => state.line.filter(n => card.get(n).mem && card.get(n).suit === suit);
    // The program this card would go on the end of, if there is one.
    const fits = (state, n) => {
      const c = card.get(n);
      return state.programs.find(p => p.suit === c.suit && (c.rank === p.lo - 1 || c.rank === p.hi + 1)) || null;
    };
    // The ways this card could start a program from the hand it's in: each neighboring pair,
    // and the whole run when it's longer. Lists of cards, longest first.
    function starts(state, n) {
      const hand = state.hands[state.who], c = card.get(n);
      const has = rank => { const m = at(c.suit, rank); return m !== undefined && hand.includes(m); };
      let lo = c.rank, hi = c.rank;
      while (has(lo - 1)) lo--;
      while (has(hi + 1)) hi++;
      const run = (a, b) => { const out = []; for (let r = a; r <= b; r++) out.push(at(c.suit, r)); return out; };
      const ways = [];
      if (hi - lo + 1 > 2) ways.push(run(lo, hi));
      if (lo < c.rank) ways.push(run(c.rank - 1, c.rank));
      if (hi > c.rank) ways.push(run(c.rank, c.rank + 1));
      return ways;
    }
    // Why this player can't be given a card just now, or null if they can.
    function whyNotGive(state, to) {
      if (state.step !== "build") return "not-now";
      if (to === state.who || !state.hands[to]) return "no-one";
      if (state.gave) return "gave-already";
      if (state.hands[to].length >= state.limit) return "full-hand";
      return null;
    }

    /* ------------------------------------------------------------ the moves */

    const holding = (state, n) => state.hands[state.who].includes(n) || refuse("not-in-hand");
    const drop = (list, n) => { list.splice(list.indexOf(n), 1); };

    // 1. Take a proposal. The others slide left and the budget's top card goes in at the right.
    function take(before, n) {
      if (before.step !== "take") refuse("not-now");
      if (!before.line.includes(n)) refuse("not-a-proposal");
      const state = copy(before);
      drop(state.line, n);
      state.hands[state.who].push(n);
      state.news = [{ what: "took", who: state.who, card: n }];
      if (!turnOver(state)) return state;
      state.step = "build";
      return state;
    }

    // The top card of the budget goes to the right end of the line. If one is needed and
    // there are none, the game is over; then this returns false.
    function turnOver(state) {
      if (!state.budget.length) { lose(state); return false; }
      const n = state.budget.shift();
      state.line.push(n);
      state.news.push({ what: "turned", card: n });
      return true;
    }
    function lose(state) {
      state.step = "lost";
      state.news.push({ what: "lost", who: state.who });
    }

    // 2. Put cards down, as many times as you like: start a program with two or more
    //    neighbors from your hand, add to either end of any program, or (once) give a card away.
    function start(before, cards) {
      if (before.step !== "build") refuse("not-now");
      const list = [...cards].sort((a, b) => card.get(a).rank - card.get(b).rank);
      if (list.length < 2) refuse("needs-two");
      list.forEach(n => holding(before, n));
      const suit = card.get(list[0]).suit;
      list.forEach((n, i) => {
        if (card.get(n).suit !== suit || card.get(n).rank !== card.get(list[0]).rank + i) refuse("not-neighbors");
      });
      if (standDown(before, suit).length) refuse("stand-down");
      const state = copy(before);
      list.forEach(n => drop(state.hands[state.who], n));
      state.programs.push({ suit, lo: card.get(list[0]).rank, hi: card.get(list[list.length - 1]).rank });
      state.news = [{ what: "started", who: state.who, cards: list, suit }];
      return settle(before, state, suit);
    }

    function add(before, n) {
      if (before.step !== "build") refuse("not-now");
      holding(before, n);
      const c = card.get(n);
      if (standDown(before, c.suit).length) refuse("stand-down");
      if (!fits(before, n)) refuse("no-fit");
      const state = copy(before);
      const program = fits(state, n);
      drop(state.hands[state.who], n);
      program.lo = Math.min(program.lo, c.rank);
      program.hi = Math.max(program.hi, c.rank);
      state.news = [{ what: "added", who: state.who, card: n, suit: c.suit }];
      return settle(before, state, c.suit);
    }

    // After cards go down: programs that now meet become one, and the game may be won.
    function settle(before, state, suit) {
      const mine = programsIn(state, suit).sort((a, b) => a.lo - b.lo);
      const joined = [];
      for (const p of mine) {
        const last = joined[joined.length - 1];
        if (last && p.lo === last.hi + 1) last.hi = p.hi; else joined.push(p);
      }
      if (joined.length < mine.length) state.news.push({ what: "joined", suit });
      state.programs = state.programs.filter(p => p.suit !== suit).concat(joined);
      if (finished(state, suit) && !finished(before, suit)) state.news.push({ what: "finished", suit });
      if (suits.every(s => finished(state, s))) {
        state.step = "won";
        state.news.push({ what: "won", left: state.budget.length });
      }
      return state;
    }

    function give(before, n, to) {
      holding(before, n);
      const why = whyNotGive(before, to);
      if (why) refuse(why);
      const state = copy(before);
      drop(state.hands[state.who], n);
      state.hands[to].push(n);
      state.gave = true;
      state.news = [{ what: "gave", who: state.who, card: n, to }];
      return state;
    }

    // 3. Done putting cards down. Too many in your hand? Then some have to go first.
    function endTurn(before) {
      if (before.step !== "build") refuse("not-now");
      const state = copy(before);
      state.news = [];
      if (state.hands[state.who].length > state.limit) { state.step = "trim"; return state; }
      return cut(state);
    }
    function throwAway(before, n) {
      if (before.step !== "trim") refuse("not-now");
      holding(before, n);
      const state = copy(before);
      drop(state.hands[state.who], n);
      state.gone.push(n);
      state.news = [{ what: "threw", who: state.who, card: n }];
      return state.hands[state.who].length > state.limit ? state : cut(state);
    }

    // 4. The budget cut: the left end of the line goes, and a new card comes in at the right.
    //    Then it's the next player's turn. With an empty budget that player couldn't replace
    //    the card they have to take, so the game ends here instead of after a pointless tap.
    function cut(state) {
      const n = state.line.shift();
      state.gone.push(n);
      state.news.push({ what: "cut", card: n });
      if (!turnOver(state)) return state;
      state.who = (state.who + 1) % state.players;
      state.turn += 1;
      state.gave = false;
      state.step = "take";
      if (!state.budget.length) lose(state);
      return state;
    }

    return { suits, card: n => card.get(n), at, deal, best, finished, standDown, fits, starts, whyNotGive,
      take, start, add, give, endTurn, throwAway };
  }

  ProgramsRules.Refused = Refused;
  return ProgramsRules;
});
