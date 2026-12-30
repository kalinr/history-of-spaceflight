// Launch Schedule on one shared screen (Kalin, 2026-12-29): /card-game/launch-schedule/play/.
//
// The table itself (hands and who may see them, picking up, dragging, saving...) is
// card-game-table.js, and the rules are card-game-launch-schedule-rules.js. This file has what
// only this game needs: the grid, the debris, and what to say. It knows no rules of its own.
{
  const cards = JSON.parse(document.getElementById("pg-config").textContent).cards;
  const game = window.LaunchScheduleRules(cards);
  const ROW = ["top", "second", "third", "fourth", "bottom"];

  const t = window.CardTable({
    id: "launch-schedule",
    areas: ["pg-grid", "pg-side"],
    deal: ({ players, level }) => game.deal({ players, limit: level }),
    reveals: state => state.step === "move",              // until the turn ends, a move can be taken back

    // This game goes by the number from 1 to 100, so that's all a card shows. Its color climbs with
    // it, so a grid that's in order runs from blue at the top left to orange at the bottom right.
    color: c => ({ tint: t.tint(c.n) }),
    face: c => [t.make("b", {}, String(c.n))],
    chip: c => [String(c.n)],
    spoken: c => String(c.n),

    hands: () => "own",
    sort: hand => hand.sort((a, b) => a - b),
    columns: () => 3,

    steps: state => ["Make one move", state.step === "after" && !state.draws ? "End turn" : "Draw"],
    at: state => (state.step === "after" ? 1 : 0),

    moves(n) {
      const state = t.state;
      if (!t.ready() || state.step !== "move" || !state.hands[state.who].includes(n)) return [];
      const list = state.grid.flatMap((on, spot) => (!game.fits(state, n, spot) ? []
        : on === null ? [{ kind: "place", spot, go: () => t.play(game.place(state, n, spot)) }] : [{ kind: "swap", spot, go: () => t.play(game.swap(state, n, spot)) }]));
      const last = game.left(state) === 1;
      return [...list, { kind: "scrub", last, plain: true, say: last ? "Throw it away and lose" : "Throw it away", go: () => t.play(game.scrub(state, n)) }];
    },
    obvious: [],
    where(n, moves) {
      const place = moves.some(m => m.kind === "place"), swap = moves.some(m => m.kind === "swap");
      return place && swap ? "Tap an orange spot, or a card to swap." : place ? "Tap an orange spot." : swap ? "Tap a card to swap." : moves.length ? "It doesn’t fit anywhere." : null;
    },

    stuck(n) {
      const state = t.state, holder = state.hands.findIndex(h => h.includes(n));
      if (t.over() || holder < 0) return null;
      if (holder !== state.who) return [`Only ${t.nameOf(holder)} can play this one, on ${t.nameOf(holder)}’s turn.`];
      return state.step === "after" ? ["One move a turn, and it’s made. You can still undo it."] : null;
    },

    onto: (n, moves) => moves.find(m => m.kind === "swap" && m.spot === t.state.grid.indexOf(n)),
    drops(under, n, moves) {
      const spot = under.closest(".pg-spot");
      if (spot) return moves.filter(m => m.spot === +spot.dataset.spot);
      return under.closest(".pg-side") ? moves.filter(m => m.kind === "scrub" && !m.last) : [];
    },

    ask() {
      const state = t.state, x = state.news[0]?.what;
      if (state.step === "move") return { text: "Pick a card to place, swap or throw away." };
      const next = t.alone() ? "End turn" : `Pass to ${t.nameOf((state.who + 1) % state.players)}`;
      return {
        text: state.draws ? `${x === "scrubbed" ? "Thrown away" : "Placed"}. Draw a card to finish.` : "Swapped. The old card is in your hand, so there’s nothing to draw.",
        buttons: [{ say: state.draws ? "Draw a card" : next, main: true, go: () => t.play(game.endTurn(state)) }],
      };
    },

    end() {
      const state = t.state, left = game.left(state), full = state.grid.filter(Boolean).length;
      return state.step === "won" ? { won: true, title: "You did it!", text: `All 25 spots are full, with ${left === 1 ? "1 debris token" : `${left} debris tokens`} to spare.` }
        : { title: "Too much debris", text: `The last debris token is used up. You filled ${full} of the 25 spots.` };
    },

    tell(was, say) {
      const { chip, nameOf } = t;
      // The turn's one move, told again when it ends, so the next player sees it too.
      for (const x of [...(was.step === "after" ? was.news : []), ...t.state.news]) {
        const who = x.who !== undefined ? nameOf(x.who) : "", row = x.spot !== undefined && ROW[game.row(x.spot)];
        if (x.what === "placed") say(`${who} placed `, chip(x.card), ` in the ${row} row. `);
        if (x.what === "swapped") say(`${who} swapped `, chip(x.card), " in for ", chip(x.old), ` in the ${row} row. `);
        if (x.what === "scrubbed") say(`${who} threw away `, chip(x.card), ". ");
        if (x.closes) say("That row is on stand-down. ");
        if (x.what === "drew") say(`${who} drew a card. `);
      }
    },

    draw(moves) {
      const state = t.state, left = game.left(state);
      const closedRow = state.closed.until >= state.turn ? state.closed.row : null;
      t.area["pg-grid"].replaceChildren(...state.grid.map((n, spot) => {
        const move = moves.find(m => m.spot === spot), shut = game.row(spot) === closedRow;
        const cell = make("div", { className: `pg-spot${shut ? " closed" : ""}${move?.kind === "swap" ? " can-swap" : ""}` });
        cell.dataset.spot = spot;
        if (n !== null) cell.append(t.cardEl(n));
        else {
          const corner = spot === 0 ? "Low" : spot === 24 ? "High" : "";
          const b = button(move ? "Here" : corner, move ? move.go : () => t.note(needs(spot)), move ? "pg-empty fit" : "pg-empty");
          b.setAttribute("aria-label", `Empty spot, ${ROW[game.row(spot)]} row, number ${spot % 5 + 1} of 5${move ? ": place it here" : ""}`);
          cell.append(b);
        }
        return cell;
      }));
      const gone = [...state.gone].sort((a, b) => a - b);
      t.area["pg-side"].replaceChildren(
        make("div", { className: "pg-pile", id: "pg-pile" }, make("b", {}, String(state.deck.length)), make("span", {}, "cards left")),
        make("div", { className: `pg-tokens${left === 1 ? " low" : ""}` }, make("h3", {}, "Debris"),
          make("p", { className: "pg-dots", role: "img", ariaLabel: `${state.gone.length} of ${state.limit} debris tokens used` }, ...Array.from({ length: state.limit }, (_, i) => make("i", { className: i < state.gone.length ? "bad" : "" }))),
          make("p", {}, left === 1 ? "One more and it’s over" : `${left} left`)),
        make("div", { className: "pg-gone", id: "pg-gone" }, make("span", {}, "Thrown away"), gone.length ? gone.join(" ") : "Nothing yet"),
        closedRow === null ? "" : make("p", { className: "pg-row-shut" }, untilWhen(state)));
    },

    from: (n, was) => (was.deck.includes(n) ? document.getElementById("pg-pile") : null),
    away: () => document.getElementById("pg-gone"),
  });

  const { make, button } = t;
  // When the closed row opens: after this turn, or after the next player's if it was closed just now.
  function untilWhen(state) {
    const row = `The ${ROW[state.closed.row]} row is closed`;
    if (state.closed.until === state.turn) return `${row} this turn.`;
    return `${row} until after ${t.alone() ? "your next" : `${t.nameOf((state.who + 1) % state.players)}’s`} turn.`;
  }
  // What an empty spot asks for, in words.
  function needs(spot) {
    const state = t.state, { low, high } = game.limits(state, spot);
    if (game.isClosed(state, spot)) return untilWhen(state);
    if (high - low < 2) return `Nothing can go here: it would have to be higher than ${low} and lower than ${high}. Swapping one of its neighbors can fix that.`;
    if (low === 0 && high === 101) return "Any card fits here.";
    if (high - low === 2) return `Only ${low + 1} fits here.`;
    return low === 0 ? `This spot needs a number lower than ${high}.` : high === 101 ? `This spot needs a number higher than ${low}.` : `This spot needs a number from ${low + 1} to ${high - 1}.`;
  }

  t.open();
}
