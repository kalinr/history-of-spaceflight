// Two Directions on one shared screen (Kalin, 2026-12-29): /card-game/two-directions/play/.
//
// The table itself (hands and who may see them, picking up, dragging, saving...) is
// card-game-table.js, and the rules are card-game-two-directions-rules.js. This file has what
// only this game needs: the four piles, and what to say. It knows no rules of its own.
{
  const cards = JSON.parse(document.getElementById("pg-config").textContent).cards;
  const game = window.TwoDirectionsRules(cards);
  const NAME = ["left Forward pile", "right Forward pile", "left Looking Back pile", "right Looking Back pile"];
  const count = (k, one, many = `${one}s`) => (k === 1 ? `1 ${one}` : `${k} ${many}`);

  const t = window.CardTable({
    id: "two-directions",
    areas: ["pg-piles"],
    deal: ({ players, level }) => game.deal({ players, less: level }),
    reveals: state => state.news.some(x => x.what === "drew"),

    // This game goes by the number from 1 to 100, so that's all a card shows, and its color climbs with it.
    color: c => ({ tint: t.tint(c.n) }),
    face: c => [t.make("b", {}, String(c.n))],
    chip: c => [String(c.n)],
    spoken: c => String(c.n),

    hands: () => "own",
    sort: hand => hand.sort((a, b) => a - b),
    columns: hand => (t.alone() ? 4 : 5),

    steps: state => [state.need > 1 ? "Play two or more cards" : "Play one or more cards", state.deck.length ? "Draw" : "End turn"],
    at: state => (state.step === "play" && state.played.length >= state.need ? 1 : 0),

    moves(n) {
      const state = t.state;
      if (!t.ready() || state.step !== "play" || !state.hands[state.who].includes(n)) return [];
      return state.piles.map((_, pile) => ({ kind: "put", pile, how: game.fits(state, n, pile), go: () => t.play(game.play(state, n, pile)) })).filter(m => m.how);
    },
    obvious: ["put"],
    where: (n, moves) => (moves.length ? `Now tap ${moves.length === 1 ? "the orange pile" : "one of the orange piles"}.` : null),

    stuck(n) {
      const state = t.state, holder = state.hands.findIndex(h => h.includes(n));
      if (t.over() || holder < 0) return null;
      if (holder !== state.who) return [`Only ${t.nameOf(holder)} can play this one, on ${t.nameOf(holder)}’s turn.`];
      return t.ready() && state.piles.every((_, j) => !game.fits(state, n, j)) ? ["It doesn’t fit on any pile now."] : null;
    },

    onto(n, moves) {
      const pile = t.state.piles.findIndex(p => p.cards.includes(n));
      return moves.find(m => m.pile === pile);
    },
    drops(under, n, moves) {
      const box = under.closest(".pg-stack");
      return box ? moves.filter(m => m.pile === +box.dataset.pile) : [];
    },

    ask() {
      const state = t.state, more = state.need - state.played.length, one = state.need === 1;
      if (state.step === "stuck") {
        return { text: "Nothing else fits, and one card isn’t enough. Take it back and look for two cards you can play.",
          buttons: [{ say: "Give up", go: () => t.play(game.giveUp(state)) }] };
      }
      if (more > 0) {
        return { text: one ? `Pick a card, then a pile. One card is enough ${state.deck.length ? "this turn" : "now that the draw pile is empty"}.`
          : more === 2 ? "Pick a card, then a pile. You have to play at least two." : "One more to go. You can take the first one back." };
      }
      const draws = Math.min(state.size - state.hands[state.who].length, state.deck.length);
      return { text: draws ? "Play more if you like, or draw." : "Play more if you like, or end the turn.",
        buttons: [{ say: draws ? `Draw ${count(draws, "card")}` : "End turn", main: true, go: () => t.play(game.draw(state)) }] };
    },

    end() {
      const state = t.state, left = game.left(state), scale = t.config.scale.map(row => row[1]);
      if (!left) return { won: true, title: "You did it!", text: scale[0] };
      return { title: "No way to go on", text: `${t.nameOf(state.who)} can’t play enough cards. Your score is ${left}, the number of cards left over. Lower is better. ${scale[left < 10 ? 1 : left < 25 ? 2 : 3]}` };
    },

    tell(was, say) {
      const { chip, nameOf } = t;
      for (const x of t.state.news) {
        if (x.what === "played") say(`${nameOf(x.who)} played `, chip(x.card), ` on the ${NAME[x.pile]}. `, x.jump ? "A ten-jump! " : "", x.closes ? "That pile is on stand-down. " : "");
        if (x.what === "drew") {
          say(`${nameOf(x.who)} played `, ...was.played.flatMap((p, i) => [i ? " " : "", chip(p.card)]), x.cards.length ? ` and drew ${count(x.cards.length, "card")}. ` : ". ");
        }
        if (x.what === "empty") say("The draw pile is empty. From now on, one card a turn is enough. ");
        if (x.what === "skipped") say(`${nameOf(x.who)} has no cards left and is skipped. `);
      }
    },

    draw(moves) {
      const state = t.state;
      const piles = state.piles.map((pile, j) => {
        const up = pile.dir > 0, closed = game.isClosed(state, j), put = moves.find(m => m.pile === j), shown = pile.cards.slice(-4);
        const last = shown.pop();
        let foot = make("span", {}, pile.cards.length ? count(pile.cards.length, "card") : up ? "Start low" : "Start high");
        if (closed) foot = make("span", { className: "pg-shut-pile" }, untilWhen(state, j));
        if (put) foot = make("span", {}, make("b", {}, put.how.jump ? "Jump back 10!" : "Play here"), put.how.first || put.how.jump ? "" : ` ${put.how.gap} ${up ? "up" : "down"}`);
        const box = make("section", { className: `pg-stack ${up ? "goes-up" : "goes-down"}${closed ? " closed" : ""}` },
          make("h3", {}, up ? "Forward " : "Looking back ", make("span", { className: "pg-arrow" }, up ? "▲" : "▼"), make("small", {}, up ? "Play higher" : "Play lower")),
          make("div", { className: "pg-trail" }, ...shown.map(t.cardEl)),
          make("div", { className: "pg-top-card" }, last ? t.cardEl(last) : make("span", { className: "pg-hole" }, up ? "▲" : "▼")),
          put ? button(foot, put.go, `pg-foot fit${put.how.jump ? " jump" : ""}`) : make("p", { className: "pg-foot" }, foot));
        box.dataset.pile = j;
        box.setAttribute("aria-label", `The ${NAME[j]}${closed ? ", closed" : ""}`);
        return box;
      });
      const left = state.deck.length;
      t.area["pg-piles"].replaceChildren(...piles, make("section", { className: "pg-stack pg-draw" }, make("h3", {}, "Draw pile"),
        make("div", { className: `pg-pile${left <= 10 ? " low" : ""}`, id: "pg-pile" }, make("b", {}, String(left)), make("span", {}, left === 1 ? "card left" : "cards left")),
        make("p", { className: "pg-foot" }, make("span", {}, `${count(100 - game.left(state), "card")} played`))));
    },

    from: (n, was) => (was.deck.includes(n) ? document.getElementById("pg-pile") : null),
  });

  const { make, button } = t;
  // When a closed pile opens: after this turn, or after the next player's if it was closed just now.
  function untilWhen(state, j) {
    if (state.closed[j] === state.turn) return "Closed this turn";
    return `Closed until after ${t.alone() ? "your next" : `${t.nameOf((state.who + 1) % state.players)}’s`} turn`;
  }

  t.open();
}
