// Telemetry on one shared screen (Kalin, 2026-12-29): /card-game/telemetry/play/.
//
// The table itself (hands and who may see them, picking up, saving...) is card-game-table.js, and
// the rules are card-game-telemetry-rules.js. This file has what only this game needs: the
// tokens, the five rows, hints and the marks they leave, and what to say.
//
// The hands are the other way around here: you may see everyone's cards but your own. So on
// your turn the others look away while you see their cards; yours stay face down for good.
{
  const cards = JSON.parse(document.getElementById("pg-config").textContent).cards;
  const game = window.TelemetryRules(cards);
  const ORDINAL = ["first", "second", "third", "fourth", "fifth"];

  const t = window.CardTable({
    id: "telemetry",
    areas: ["pg-strip", "pg-lanes"],
    peek: 10,                                             // seconds: there are more cards to look at than in the other games
    deal: ({ players, level }) => ({ ...game.deal({ players }), faceUp: level === 1 }),   // faceUp: the practice round
    reveals: () => true,                                  // nothing here can be unsaid or unseen

    // The number, the suit and the decade all count, and the small suit number helps.
    color: c => ({ cls: `s-${c.suit}` }),
    face: c => [t.make("b", {}, String(c.n)), t.make("span", { className: "k-sub" }, t.mark(t.suitOf[c.suit].mark), `${c.rank}`, t.make("i", {}, c.decade))],
    chip: c => [t.mark(t.suitOf[c.suit].mark), t.make("span", { className: "sr" }, `${t.suitOf[c.suit].name} card `), String(c.n)],
    spoken: c => `${c.n}, ${t.suitOf[c.suit].name} ${c.rank}, ${c.decade}`,

    hands: state => (state.faceUp ? "open" : "others"),
    sort: hand => hand,                                   // oldest first, as they were drawn
    columns: hand => Math.max(hand.length, t.state.players <= 3 ? 5 : 4),

    steps: () => [],
    at: () => 0,

    moves(n) {
      const state = t.state, holder = state.hands.findIndex(h => h.includes(n));
      if (t.over() || holder < 0) return [];
      if (holder === state.who) {
        return [
          !state.grounded && { kind: "launch", say: "Launch it", go: () => t.play(game.launch(state, n)) },
          { kind: "archive", plain: true, say: "Throw it away", go: () => t.play(game.archive(state, n)) },
        ].filter(Boolean);
      }
      if (!t.seen(holder) || !t.ready() || game.whyNotHint(state, holder)) return [];
      const c = t.cards.get(n);
      return ["suit", "decade"].map(about => {
        const hits = game.matches(state, holder, about, c[about]).length;
        return { kind: "hint", plain: true, say: `Say “${these(hits, about, c[about])}”`, go: () => t.play(game.hint(state, holder, about, c[about])) };
      });
    },
    obvious: [],

    stuck(n) {
      const state = t.state, holder = state.hands.findIndex(h => h.includes(n));
      if (t.over() || holder < 0) return null;
      if (holder !== state.who) return t.ready() && !state.tokens ? ["No comms tokens left, so no hints. Throwing a card away brings one back."] : null;
      return state.grounded ? ["Stand-down: a memorial card was just played, so no launching this turn. ", said(n)] : null;
    },
    hidden(n) {
      const state = t.state, p = state.hands.findIndex(h => h.includes(n));
      return { name: `${p === state.who ? "Your" : `${t.nameOf(p)}’s`} ${ORDINAL[state.hands[p].indexOf(n)]} card`, text: said(n) };
    },
    // For someone else's card: where it would go, which is what a hint is for.
    story(n) {
      const state = t.state, holder = state.hands.findIndex(h => h.includes(n)), suit = t.suitOf[t.cards.get(n).suit].name;
      if (holder < 0 || t.over()) return null;
      const now = { first: `would start the ${suit} row`, low: `would go on the low end of the ${suit} row`, high: `would go on the high end of the ${suit} row`,
        lost: `belongs in the middle of the ${suit} row, so it would be lost` }[game.lands(state, n)];
      return [`It ${now}. `, state.told[n]?.is.length ? `${t.nameOf(holder)} has been told: ${facts(state.told[n].is)}.` : ""];
    },

    drops(under, n, moves) {
      return moves.filter(m => (m.kind === "launch" && under.closest(".pg-lanes")) || (m.kind === "archive" && under.closest(".pg-strip")));
    },

    ask() {
      const state = t.state, own = "one of your own to launch or throw away";
      return { text: state.grounded ? "Stand-down: a memorial card was just played, so no launching this turn. Give a hint or throw a card away."
        : state.tokens ? `Pick someone else’s card to give a hint, or ${own}.` : `No comms tokens left, so no hints. Pick ${own}.` };
    },

    end() {
      const state = t.state, score = game.score(state), scale = t.config.scale.map(row => row[1]);
      const over = state.debris >= game.DEBRIS ? "That was the third bad play." : "Everyone has had a last turn.";
      const result = { won: score >= 25, title: `Your score is ${score}`, text: `${scale[score < 15 ? 0 : score < 20 ? 1 : score < 25 ? 2 : score < 30 ? 3 : 4]} ${over}` };
      if (state.faceUp) return result;                    // practice doesn't count
      if (t.record) result.text += " A new best on this screen!";
      else if (t.best !== null && t.best !== score) result.text += ` The best on this screen is ${Math.max(t.best, score)}.`;
      return { ...result, score };
    },

    tell(was, say) {
      const state = t.state, { chip, nameOf } = t;
      for (const x of state.news) {
        const who = x.who !== undefined ? nameOf(x.who) : "", c = x.card && t.cards.get(x.card), suit = c && t.suitOf[c.suit].name;
        if (x.what === "hinted") say(`${who} told ${nameOf(x.to)}: `, make("strong", {}, `${these(x.cards.length, x.about, x.value)}.`), " ");
        if (x.what === "archived") say(`${who} threw away `, chip(x.card), ` ${c.name}. `, x.back ? "One comms token back. " : "");
        if (x.what === "launched") {
          say(`${who} launched `, chip(x.card), ` ${c.name}. `, make("strong", {}, { first: `It starts the ${suit} row. `, low: "It’s on the low end. ", high: "It’s on the high end. ",
            lost: `It belongs in the middle, so it’s lost. That’s bad play ${state.debris} of ${game.DEBRIS}. ` }[x.where]));
        }
        if (x.what === "empty") say("That was the last card in the draw pile. Everyone gets one more turn. ");
      }
      if (state.grounded) say(make("strong", {}, `Stand-down: ${nameOf(state.who)} can’t launch this turn.`));
    },

    draw() { drawStrip(); drawLanes(); drawTold(); },

    from: (n, was) => (was.deck.includes(n) ? document.getElementById("pg-pile") : null),
    away: n => t.area["pg-lanes"].querySelector(`[data-suit="${t.cards.get(n).suit}"] .pg-gone`),
  });

  const { make } = t;

  /* ------------------------------------------------------------ hints */

  const kind = (about, value, many = false) => (about === "suit" ? `${many ? "" : "a "}${t.suitOf[value].name} card${many ? "s" : ""}`.replace("a Earth", "an Earth").replace("a Orbit", "an Orbit")
    : value === "Future" ? "from the future" : `from the ${value}`);
  const these = (hits, about, value) => (hits === 1 ? `this one is ${kind(about, value)}` : `these ${hits} are ${kind(about, value, true)}`);
  const facts = list => t.listed(list.map(f => (f.about === "suit" ? t.suitOf[f.value].name : f.value)));
  // Everything that's been said about a face-down card, so nobody has to remember it.
  function said(n) {
    const told = t.state.told[n];
    if (!told) return "Nothing has been said about it yet.";
    return [told.is.length && `You’ve been told: ${facts(told.is)}.`, told.not.length && `Not ${told.not.map(f => (f.about === "suit" ? t.suitOf[f.value].name : `the ${f.value === "Future" ? "future" : f.value}`)).join(", ")}.`].filter(Boolean).join(" ");
  }

  // What a card in a hand has been told stays on it, front and back, and a hint that was just
  // given makes its cards glow.
  function drawTold() {
    const state = t.state, hint = state.news.find(x => x.what === "hinted");
    for (const n of state.hands.flat()) {
      const el = t.cardEl(n), is = state.told[n]?.is || [];
      el.querySelector(".k-told")?.remove();
      if (is.length) el.append(make("span", { className: "k-told" }, ...is.map(f => (f.about === "suit" ? make("i", { className: `s-${f.value}` }, t.mark(t.suitOf[f.value].mark), t.suitOf[f.value].name) : make("i", {}, f.value)))));
      el.classList.toggle("hit", !!hint?.cards.includes(n));
    }
    // off a card that has left its hand
    for (const el of document.querySelectorAll(".pg-lanes .k")) { el.querySelector(".k-told")?.remove(); el.classList.remove("hit"); }
  }

  /* ------------------------------------------------------------ the tokens and the rows */

  function drawStrip() {
    const state = t.state, left = state.deck.length;
    const dots = (n, of, cls, label) => make("p", { className: "pg-dots", role: "img", ariaLabel: label }, ...Array.from({ length: of }, (_, i) => make("i", { className: i < n ? cls : "" })));
    t.area["pg-strip"].replaceChildren(
      make("div", { className: `pg-tokens${state.tokens ? "" : " low"}` }, make("h3", {}, "Comms tokens"), dots(state.tokens, game.TOKENS, "good", `${state.tokens} of ${game.TOKENS} comms tokens left`)),
      make("div", { className: `pg-tokens${state.debris === game.DEBRIS - 1 ? " low" : ""}` }, make("h3", {}, "Bad plays"), dots(state.debris, game.DEBRIS, "bad", `${state.debris} of ${game.DEBRIS} bad plays`)),
      make("div", { className: "pg-tokens" }, make("h3", {}, "Cards in the rows"), make("p", { className: "pg-score" }, String(game.score(state)))),
      make("div", { className: `pg-pile${left <= 5 ? " low" : ""}`, id: "pg-pile" }, make("b", {}, String(left)),
        make("span", {}, state.last ? (state.last === 1 ? "The last turn" : `${state.last} turns to go`) : left === 1 ? "card left" : "cards left")));
  }

  function drawLanes() {
    const state = t.state;
    // With someone else's card picked up, light up the end it would go on.
    const held = t.picked && state.hands.some(h => h.includes(t.picked)) && !t.cardEl(t.picked).classList.contains("down") ? t.cards.get(t.picked) : null;
    t.area["pg-lanes"].replaceChildren(...t.suits.map(s => {
      const row = state.rows[s], name = t.suitOf[s].name, gone = state.gone.filter(n => t.cards.get(n).suit === s).sort((a, b) => a - b);
      const goes = held?.suit === s ? game.lands(state, held.n) : null;
      const end = (text, side) => make("span", { className: `pg-end${goes === side ? " would" : ""}` }, text);
      const lane = make("section", { className: `pg-lane s-${s}` },
        make("h3", {}, t.mark(t.suitOf[s].mark), make("span", {}, name), make("small", {}, row.length === 1 ? "1 card" : `${row.length} cards`)),
        make("div", { className: "pg-row" }, row.length
          ? make("div", { className: "pg-prog" }, row[0] > 1 && end(`under ${row[0]}`, "low"), ...row.map(t.cardEl), row[row.length - 1] < 100 && end(`over ${row[row.length - 1]}`, "high"))
          : make("p", { className: `pg-none${goes === "first" ? " would" : ""}` }, "Any card can start this row")),
        make("p", { className: "pg-gone" }, gone.length ? [make("span", {}, "Lost or thrown away "), gone.join(" ")] : ""));
      lane.dataset.suit = s;
      lane.setAttribute("aria-label", `The ${name} row: ${row.length === 1 ? "1 card" : `${row.length} cards`}`);
      return lane;
    }));
  }

  t.open();
}
