// Programs on one shared screen (Kalin, 2026-12-29): /card-game/programs/play/.
//
// The table itself (hands, picking up, dragging, saving...) is card-game-table.js, and the
// rules are card-game-programs-rules.js. This file has what only Programs needs: the line of
// proposals, the five suits' programs, and what to say. It knows no rules of its own.
{
  const cards = JSON.parse(document.getElementById("pg-config").textContent).cards;
  const game = window.ProgramsRules(cards);
  const t = window.CardTable({
    id: "programs",
    areas: ["pg-line", "pg-lanes"],
    deal: ({ players, level }) => game.deal({ players, need: level }),
    reveals: state => state.news.some(x => x.what === "turned"),

    // This game goes by suit and suit number; the number from 1 to 100 isn't shown.
    color: c => ({ cls: `s-${c.suit}` }),
    face: c => [t.mark(t.suitOf[c.suit].mark), t.make("b", {}, String(c.rank))],
    chip: c => [t.mark(t.suitOf[c.suit].mark), t.make("span", { className: "sr" }, `${t.suitOf[c.suit].name} `), String(c.rank)],
    spoken: c => `${t.suitOf[c.suit].name} ${c.rank}`,

    hands: () => "open",
    sort: hand => hand.sort((a, b) => a - b).sort((a, b) => t.suits.indexOf(t.cards.get(a).suit) - t.suits.indexOf(t.cards.get(b).suit)),
    columns: hand => Math.max(5, t.alone() ? 5 : hand.length),
    seat: (p, moves) => moves.filter(m => m.kind === "give" && m.to === p).map(m => t.button("Give it here", m.go, "fit")),

    steps: () => ["Take a card", "Put cards down", "Check your hand", "The budget cut"],
    at: state => ["take", "build", "trim"].indexOf(state.step),

    moves(n) {
      const state = t.state, c = t.cards.get(n), list = [];
      if (state.step === "take" && state.line.includes(n)) list.push({ kind: "take", say: "Take it", go: () => t.play(game.take(state, n)) });
      if (!state.hands[state.who].includes(n)) return list;
      if (state.step === "trim") list.push({ kind: "out", say: "Throw it away", go: () => t.play(game.throwAway(state, n)) });
      if (state.step !== "build") return list;
      if (!game.standDown(state, c.suit).length) {
        if (game.fits(state, n)) list.push({ kind: "add", say: `Add it to the ${t.suitOf[c.suit].name} program`, go: () => t.play(game.add(state, n)) });
        for (const run of game.starts(state, n)) {
          list.push({ kind: "start", run, say: `Start with ${t.listed(run.map(m => t.cards.get(m).rank))}`, go: () => t.play(game.start(state, run)) });
        }
      }
      for (let p = 0; p < state.players; p++) {
        if (!game.whyNotGive(state, p)) list.push({ kind: "give", to: p, go: () => t.play(game.give(state, n, p)) });
      }
      return list;
    },
    obvious: ["take", "add", "start"],                  // giving and throwing away take their button

    stuck(n) {
      const state = t.state, c = t.cards.get(n), holder = state.hands.findIndex(h => h.includes(n)), suit = t.suitOf[c.suit].name;
      if (t.over()) return null;
      if (state.line.includes(n)) return state.step === "take" ? null : [`${t.nameOf(state.who)} ${t.alone() ? "have" : "has"} taken a card this turn.`];
      if (holder < 0) return null;
      if (holder !== state.who) return [`Only ${t.nameOf(holder)} can put this one down, on ${t.nameOf(holder)}’s turn.`];
      if (state.step === "take") return ["First take one of the five proposals."];
      if (state.step === "trim") return null;
      const closed = game.standDown(state, c.suit);
      if (closed.length) return [`${suit} is on stand-down until `, ...both(closed), closed.length > 1 ? " are gone from the line." : " is gone from the line."];
      if (game.fits(state, n) || game.starts(state, n).length) return null;
      const next = [c.rank - 1, c.rank + 1].filter(r => game.at(c.suit, r)).map(r => `${suit} ${r}`);
      return [`It can’t go down yet. It needs ${next.join(" or ")} beside it.`];
    },

    draw(moves) { drawLine(); drawLanes(moves); },

    drops(under, n, moves) {
      const seat = under.closest(".pg-seat"), lane = under.closest(".pg-lane");
      if (seat) return moves.filter(m => (+seat.dataset.player === t.state.who ? m.kind === "take" : m.kind === "give" && m.to === +seat.dataset.player));
      if (lane?.dataset.suit !== t.cards.get(n).suit) return [];
      const add = moves.filter(m => m.kind === "add");
      return add.length ? add : moves.filter(m => m.kind === "start");
    },

    ask() {
      const state = t.state, extra = state.hands[state.who].length - state.limit;
      return {
        text: {
          take: "Pick one of the five proposals.",
          build: `Pick a card in ${t.alone() ? "your" : `${t.nameOf(state.who)}’s`} hand to see where it can go. End the turn when you’re done.`,
          trim: `Throw away ${extra === 1 ? "a card" : `${extra} cards`}. ${t.nameOf(state.who)} can keep ${state.limit}.`,
        }[state.step],
        buttons: state.step === "build" ? [{ say: "End turn", main: true, go: () => t.play(game.endTurn(state)) }] : [],
      };
    },

    end() {
      const state = t.state, won = state.step === "won", done = t.suits.filter(s => game.finished(state, s)).length;
      return won ? { won, title: "You did it!", text: `All five programs are finished. Your score is ${state.budget.length}, the number of cards left in the budget. Higher is better.` }
        : { won, title: "The budget ran out", text: `A new card was needed and there were none left. You finished ${done} of the five programs.` };
    },

    tell(was, say) {
      const state = t.state, { chip, nameOf } = t;
      for (const x of state.news) {
        const who = x.who !== undefined ? nameOf(x.who) : "";
        if (x.what === "took") say(`${who} took `, chip(x.card), ". ");
        if (x.what === "turned") say(chip(x.card), " is new in the line. ");
        if (x.what === "started") say(`${who} started a program: `, ...x.cards.flatMap(n => [chip(n), " "]));
        if (x.what === "added") say(`${who} added `, chip(x.card), ". ");
        if (x.what === "gave") say(`${who} gave `, chip(x.card), ` to ${nameOf(x.to)}. `);
        if (x.what === "threw") say(`${who} threw away `, chip(x.card), ". ");
        if (x.what === "cut") say("Budget cut: ", chip(x.card), " is gone. ");
        if (x.what === "finished") say(`The ${t.suitOf[x.suit].name} program is finished! `);
      }
      if (!t.over()) for (const s of t.suits) {
        const a = game.standDown(was, s).length, b = game.standDown(state, s).length;
        if (!a && b) say(t.make("strong", {}, `${t.suitOf[s].name} is on stand-down. `));
        if (a && !b) say(t.make("strong", {}, `${t.suitOf[s].name} is open again. `));
      }
    },

    from: (n, was) => (was.budget.includes(n) ? document.getElementById("pg-pile") : null),
    away: n => t.area["pg-lanes"].querySelector(`[data-suit="${t.cards.get(n).suit}"] .pg-gone`),
  });

  const { make, mark, button, chip } = t;
  // One or two memorial cards, named.
  const both = list => [chip(list[0]), ...(list.length > 1 ? [" and ", chip(list[1])] : [])];

  function drawLine() {
    const left = t.state.budget.length;
    const pile = make("div", { className: `pg-pile${left <= 10 ? " low" : ""}`, id: "pg-pile" },
      make("b", {}, String(left)), make("span", {}, left === 1 ? "card left" : "cards left"));
    t.area["pg-line"].replaceChildren(
      make("h3", {}, "Proposals", make("small", {}, "The left one is thrown away at the end of the turn.")),
      make("h3", { className: "pg-pile-h" }, "Budget"),
      make("div", { className: "pg-cards" }, ...t.state.line.map(t.cardEl)), pile);
  }

  function drawLanes(moves) {
    const state = t.state, add = moves.find(m => m.kind === "add"), begin = moves.filter(m => m.kind === "start");
    const held = t.picked && t.cards.get(t.picked);
    t.area["pg-lanes"].replaceChildren(...t.suits.map(s => {
      const name = t.suitOf[s].name, closed = game.standDown(state, s), done = game.finished(state, s), most = game.best(state, s);
      const gone = new Set(state.gone.map(n => t.cards.get(n)).filter(c => c.suit === s).map(c => c.rank));
      // The place past a program's end: the number it needs, or a stop where that card is gone.
      const end = rank => {
        if (!game.at(s, rank)) return make("span", { className: "pg-end stop" });
        if (gone.has(rank)) return make("span", { className: "pg-end stop", title: `${name} ${rank} was thrown away` }, make("s", {}, String(rank)));
        if (add && held.suit === s && held.rank === rank) return button(String(rank), add.go, "pg-end fit");
        return make("span", { className: "pg-end" }, String(rank), make("span", { className: "sr" }, " is next"));
      };
      const programs = state.programs.filter(p => p.suit === s).map(p => {
        const row = [];
        for (let r = p.lo; r <= p.hi; r++) row.push(t.cardEl(game.at(s, r)));
        return make("div", { className: `pg-prog${p.hi - p.lo + 1 >= state.need ? " done" : ""}` }, end(p.lo - 1), ...row, end(p.hi + 1));
      });
      if (held?.suit === s) for (const m of begin) programs.push(button(m.say, m.go, "pg-begin fit"));
      const lane = make("section", { className: `pg-lane s-${s}${done ? " done" : ""}${closed.length ? " closed" : ""}` },
        make("h3", {}, mark(t.suitOf[s].mark), make("span", {}, name),
          make("small", {}, done ? "✓ Finished" : `${most} of ${state.need}`)),
        make("div", { className: "pg-row" }, ...programs,
          closed.length ? make("p", { className: "pg-closed" }, "Stand-down while ", ...both(closed), closed.length > 1 ? " are in the line" : " is in the line")
            : !programs.length && make("p", { className: "pg-none" }, "No program yet")),
        make("p", { className: "pg-gone" }, gone.size ? [make("span", {}, "Thrown away "), [...gone].sort((a, b) => a - b).join(" ")] : ""));
      lane.dataset.suit = s;
      lane.setAttribute("aria-label", `${name}: ${done ? "finished" : `${most} of ${state.need}`}`);
      return lane;
    }));
  }

  t.open();
}
