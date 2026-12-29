// Programs on one shared screen (Kalin, 2026-12-29): the table for /card-game/programs/play/.
//
// This file draws the game and turns taps into moves. It knows no rules of its own: every
// question ("does this card fit?") and every move goes to card-game-programs-rules.js, which
// is loaded first. The page is scripts/card_game.py, play_page, and card_game_play.html.
//
// How it is played: everyone's cards are face up, as in the printed game, so the whole table
// shows all the time and nothing is passed around or hidden. Tap a card to pick it up; the
// bar at the bottom tells its story and has a button for each thing it can do now, and the
// places it can go light up. Tapping it again does the obvious thing. With a mouse, cards
// can also be dragged.
//
// How it draws: render() rebuilds the table from the state after every move, but each card
// keeps its one element for the whole game and is moved to its new place. That is what lets
// slide() animate a card from where it was to where it is, and keeps pictures from flashing.
{
  const $ = id => document.getElementById(id);
  const config = JSON.parse($("pg-config").textContent);
  const cards = new Map(config.cards.map(c => [c.n, c]));
  const game = window.ProgramsRules(config.cards);
  const pg = $("pg"), start = $("pg-start"), form = $("pg-setup");
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const scrolls = matchMedia("(max-width: 999px)");     // card-game-play.css, "narrower": the table is taller than the window

  // make("p", {className: "x"}, "text", otherElement): an element with its properties and contents.
  const make = (tag, props = {}, ...kids) => {
    const el = Object.assign(document.createElement(tag), props);
    el.append(...kids.flat().filter(k => k != null && k !== false && k !== ""));
    return el;
  };
  const mark = id => {
    const span = document.createElement("span");
    span.innerHTML = `<svg class="mk" viewBox="0 0 24 24" aria-hidden="true"><use href="#mk-${id}"/></svg>`;
    return span.firstChild;
  };

  /* ------------------------------------------------------------ the game in play */

  let state = null;       // the rules' state; null while the form is up
  let names = [];         // as typed, youngest first; "" where nothing was typed
  let picked = null;      // the card someone has picked up (its number), or null
  let past = [];          // the states Undo can go back to: this turn's, since the last card was turned over

  const suits = config.suits.map(s => s.id);            // in the rules page's order
  const suitOf = Object.fromEntries(config.suits.map(s => [s.id, s]));
  const suitName = suit => suitOf[suit].name;
  const over = () => state.step === "won" || state.step === "lost";
  const alone = () => state.players === 1;
  const nameOf = p => (alone() ? "You" : names[p] || `Player ${p + 1}`);
  const whose = (p, thing) => (alone() ? `Your ${thing}` : `${nameOf(p)}’s ${thing}`);

  // The game is kept in this browser, so a reload or a closed tab doesn't lose it. A saved
  // game from another deck (the cards changed since) is ignored.
  const KEY = "spaceflight-programs";
  const recall = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } };
  const keep = () => {
    const f = form.elements;
    const saved = { deck: config.deck, state, names, setup: { players: f.players.value, need: f.need.value, names: typed() } };
    try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch { /* private window: play on without */ }
  };

  // Do a move and show it. Nothing new was seen after putting a card down, giving one away or
  // throwing one out, so those can be undone. Once a card has been turned over, they can't.
  function play(next) {
    past = next.news.some(x => x.what === "turned") || next.step === "won" || next.step === "lost" ? [] : [...past, state];
    const newTurn = next.turn !== state.turn, was = state;
    state = next;
    picked = null;
    keep();
    render(was);
    if (state.step === "won") liftOff();
    // Where the table scrolls, the next player starts back at the top, with the proposals.
    if (!scrolls.matches) return;
    if (newTurn || over()) toTable("smooth");
    else pg.querySelector(".pg-seat.now").scrollIntoView({ block: "nearest", behavior: calm.matches ? "auto" : "smooth" });
  }
  function undo() {
    if (!past.length) return;
    const was = state;
    state = past.pop();
    state = { ...state, news: [] };
    picked = null;
    keep();
    render(was);
  }

  /* ------------------------------------------------------------ what a card can do now */

  function placeOf(n) {
    if (state.line.includes(n)) return { in: "line" };
    const p = state.hands.findIndex(h => h.includes(n));
    return p >= 0 ? { in: "hand", player: p } : { in: "table" };
  }

  // The moves open to a card: [{ say, go, kind }]. `kind` is what the table lights up for it.
  function movesFor(n) {
    const place = placeOf(n), c = cards.get(n), list = [];
    if (state.step === "take" && place.in === "line") {
      list.push({ kind: "take", say: ["Take it"], go: () => play(game.take(state, n)) });
    }
    if (place.in !== "hand" || place.player !== state.who) return list;
    if (state.step === "trim") list.push({ kind: "out", say: ["Throw it away"], go: () => play(game.throwAway(state, n)) });
    if (state.step !== "build") return list;
    if (!game.standDown(state, c.suit).length) {
      if (game.fits(state, n)) list.push({ kind: "add", say: [`Add it to the ${suitName(c.suit)} program`], go: () => play(game.add(state, n)) });
      for (const run of game.starts(state, n)) {
        list.push({ kind: "start", run, say: [`Start with ${listed(run.map(m => cards.get(m).rank))}`], go: () => play(game.start(state, run)) });
      }
    }
    for (let p = 0; p < state.players; p++) {
      if (!game.whyNotGive(state, p)) list.push({ kind: "give", to: p, go: () => play(game.give(state, n, p)) });
    }
    return list;
  }
  const listed = items => (items.length < 3 ? items.join(" and ") : `${items.slice(0, -1).join(", ")} and ${items[items.length - 1]}`);

  // Why a picked card has nothing to do, in words. Null when it does.
  function whyStuck(n) {
    const place = placeOf(n), c = cards.get(n);
    if (over() || place.in === "table") return null;
    if (place.in === "line") return state.step === "take" ? null : [`${nameOf(state.who)} ${alone() ? "have" : "has"} taken a card this turn.`];
    if (place.player !== state.who) return [`Only ${nameOf(place.player)} can put this one down, on ${nameOf(place.player)}’s turn.`];
    if (state.step === "take") return ["First take one of the five proposals."];
    if (state.step === "trim") return null;
    const closed = game.standDown(state, c.suit);
    if (closed.length) return [`${suitName(c.suit)} is on stand-down until `, chip(closed[0]), closed.length > 1 ? " and " : "", closed.length > 1 ? chip(closed[1]) : "", closed.length > 1 ? " are gone from the line." : " is gone from the line."];
    if (game.fits(state, n) || game.starts(state, n).length) return null;
    const next = [c.rank - 1, c.rank + 1].filter(r => game.at(c.suit, r)).map(r => `${suitName(c.suit)} ${r}`);
    return [`It can’t go down yet. It needs ${next.join(" or ")} beside it.`];
  }

  /* ------------------------------------------------------------ drawing */

  // One element per card, made the first time it's seen and kept.
  const made = new Map();
  function cardEl(n) {
    if (made.has(n)) return made.get(n);
    const c = cards.get(n);
    const el = make("button", { type: "button", className: `k s-${c.suit}${c.mem ? " mem" : ""}` },
      make("span", { className: "k-no" }, mark(suitOf[c.suit].mark), make("b", {}, String(c.rank))),
      make("span", { className: "k-pic" }, c.pic && make("img", { src: c.pic.src, alt: "", decoding: "async", draggable: false })),
      make("span", { className: "k-name" }, c.name),
      c.mem && make("span", { className: "k-mem" }, "In memory"));
    el.dataset.n = n;
    el.setAttribute("aria-label", `${suitName(c.suit)} ${c.rank}, ${c.name}${c.mem ? " (memorial card)" : ""}`);
    made.set(n, el);
    return el;
  }
  // A card named in a sentence: its suit's mark and number on its color.
  const chip = n => {
    const c = cards.get(n);
    return make("span", { className: `pg-chip s-${c.suit}${c.mem ? " mem" : ""}`, title: c.name }, mark(suitOf[c.suit].mark), make("span", { className: "sr" }, `${suitName(c.suit)} `), String(c.rank));
  };
  const button = (label, go, cls = "") => {
    const b = make("button", { type: "button", className: cls }, label);
    b.addEventListener("click", go);
    return b;
  };

  function render(was = null) {
    const before = was ? spots() : null;              // a dragged card is measured where it was dropped...
    for (const el of made.values()) el.style.transform = "";   // ...and let go here
    const moves = picked ? movesFor(picked) : [];
    const focus = document.activeElement?.closest?.(".k");
    const inBar = $("pg-bar").contains(document.activeElement);
    pg.dataset.players = state.players;
    pg.dataset.step = state.step;
    drawLine();
    drawLanes(moves);
    drawSeats(moves);
    drawBar(moves);
    if (was && was !== state) drawNews(was);
    for (const [n, el] of made) {
      if (!el.isConnected) continue;
      el.classList.toggle("up", n === picked);
      el.setAttribute("aria-pressed", String(n === picked));
    }
    // Moving a focused card, or redrawing the bar, drops the keyboard's place on the page: put it back.
    if (focus?.isConnected) focus.focus({ preventScroll: true });
    else if (inBar || focus) $("pg-bar").querySelector("button")?.focus({ preventScroll: true });
    if (before) slide(before, was);
    const next = cards.get(state.budget[0]);          // have the next card's picture ready
    if (next?.pic) new Image().src = next.pic.src;
  }

  function drawLine() {
    const left = state.budget.length;
    const pile = make("div", { className: `pg-pile${left <= 10 ? " low" : ""}`, id: "pg-pile" },
      make("b", {}, String(left)), make("span", {}, left === 1 ? "card left" : "cards left"));
    $("pg-line").replaceChildren(
      make("h3", {}, "Proposals", make("small", {}, "The left one is thrown away at the end of the turn.")),
      make("h3", { className: "pg-pile-h" }, "Budget"),
      make("div", { className: "pg-cards" }, ...state.line.map(cardEl)), pile);
  }

  function drawLanes(moves) {
    const add = moves.find(m => m.kind === "add"), begin = moves.filter(m => m.kind === "start");
    const suit = picked && cards.get(picked).suit;
    $("pg-lanes").replaceChildren(...suits.map(s => {
      const closed = game.standDown(state, s), done = game.finished(state, s), most = game.best(state, s);
      const gone = new Set(state.gone.filter(n => cards.get(n).suit === s).map(n => cards.get(n).rank));
      // The place past a program's end: the number it needs, or a stop where that card is gone.
      const end = (rank, touches) => {
        if (!game.at(s, rank)) return make("span", { className: "pg-end stop" });
        if (gone.has(rank)) return make("span", { className: "pg-end stop", title: `${suitName(s)} ${rank} was thrown away` }, make("s", {}, String(rank)));
        if (add && suit === s && cards.get(picked).rank === rank) return button(String(rank), add.go, "pg-end fit");
        return make("span", { className: "pg-end" }, String(rank), make("span", { className: "sr" }, " is next"));
      };
      const programs = state.programs.filter(p => p.suit === s).map(p => {
        const row = [];
        for (let r = p.lo; r <= p.hi; r++) row.push(cardEl(game.at(s, r)));
        return make("div", { className: `pg-prog${p.hi - p.lo + 1 >= state.need ? " done" : ""}` }, end(p.lo - 1), ...row, end(p.hi + 1));
      });
      if (suit === s) for (const m of begin) programs.push(button(m.say, m.go, "pg-begin fit"));
      const lane = make("section", { className: `pg-lane s-${s}${done ? " done" : ""}${closed.length ? " closed" : ""}` },
        make("h3", {}, mark(suitOf[s].mark), make("span", {}, suitName(s)),
          make("small", {}, done ? "✓ Finished" : `${most} of ${state.need}`)),
        make("div", { className: "pg-row" }, ...programs,
          closed.length ? make("p", { className: "pg-closed" }, "Stand-down while ", chip(closed[0]), closed.length > 1 ? " and " : "", closed.length > 1 ? chip(closed[1]) : "", closed.length > 1 ? " are in the line" : " is in the line")
            : !programs.length && make("p", { className: "pg-none" }, "No program yet")),
        make("p", { className: "pg-gone" }, gone.size ? [make("span", {}, "Thrown away "), [...gone].sort((a, b) => a - b).join(" ")] : ""));
      lane.dataset.suit = s;
      lane.setAttribute("aria-label", `${suitName(s)}: ${done ? "finished" : `${most} of ${state.need}`}`);
      return lane;
    }));
  }

  function drawSeats(moves) {
    $("pg-seats").replaceChildren(...state.hands.map((hand, p) => {
      const now = p === state.who && !over();
      const gift = moves.find(m => m.kind === "give" && m.to === p);
      const order = [...hand].sort((a, b) => a - b).sort((a, b) => suits.indexOf(cards.get(a).suit) - suits.indexOf(cards.get(b).suit));
      const seat = make("section", { className: `pg-seat${now ? " now" : ""}` },
        make("h3", {}, alone() ? "Your hand" : nameOf(p), now && !alone() && make("small", {}, "playing"),
          gift && button("Give it here", gift.go, "fit")),
        make("div", { className: "pg-hand" }, ...order.map(cardEl)));
      seat.style.setProperty("--n", Math.max(5, alone() ? 5 : hand.length));
      seat.dataset.player = p;
      return seat;
    }));
  }

  /* The bar: whose turn it is and which of its four steps, then either what to do or the
     picked card's story, then the buttons. */
  function drawBar(moves) {
    const bar = $("pg-bar");
    if (over()) {
      const done = suits.filter(s => game.finished(state, s)).length, left = state.budget.length;
      const won = state.step === "won";
      bar.replaceChildren(
        make("div", { className: "pg-who" }, make("h2", {}, won ? "You did it!" : "The budget ran out")),
        make("div", { className: "pg-tell" }, make("p", {}, won
          ? `All five programs are finished. Your score is ${left}, the number of cards left in the budget. Higher is better.`
          : `A new card was needed and there were none left. You finished ${done} of the five programs.`)),
        make("div", { className: "pg-do" }, button("Play again", () => deal(names, state.need), "btn primary"), button("Change players", toForm, "btn")));
      return;
    }
    const STEPS = [["take", "Take a card"], ["build", "Put cards down"], ["trim", "Check your hand"], ["cut", "The budget cut"]];
    const at = STEPS.findIndex(s => s[0] === state.step);
    const steps = make("ol", { className: "pg-steps" }, ...STEPS.map(([, text], i) => {
      const li = make("li", { className: i === at ? "on" : "" }, text);
      if (i === at) li.setAttribute("aria-current", "step");
      return li;
    }));
    const who = make("div", { className: "pg-who" }, make("h2", {}, whose(state.who, "turn")), steps);

    const tell = make("div", { className: "pg-tell" }), act = make("div", { className: "pg-do" });
    if (picked) {
      const c = cards.get(picked), stuck = whyStuck(picked);
      tell.classList.add("has-card");
      tell.append(...[c.pic && make("img", { src: c.pic.src, alt: "" }),
        make("div", {}, make("p", { className: "pg-card-name" }, chip(picked), " ", make("b", {}, c.name)),
          stuck ? make("p", { className: "pg-why" }, ...stuck) : make("p", { className: "pg-teaser" }, c.teaser)),
        make("div", { className: "pg-quiet" }, button("Read it", () => read(picked), "btn"), button("Put it back", () => pick(null), "btn"))].filter(Boolean));
      const gifts = moves.filter(m => m.kind === "give"), main = moves.filter(m => m.kind !== "give");
      act.append(...main.map((m, i) => button(m.say, m.go, i ? "btn" : "btn primary")));
      // For phones only, where the other players' hands may be out of sight. Elsewhere each hand has its own "Give it here".
      if (gifts.length) act.append(make("div", { className: "pg-gifts" }, make("span", {}, "Give it to"), ...gifts.map(m => button(nameOf(m.to), m.go, "btn"))));
    } else {
      const extra = state.hands[state.who].length - state.limit;
      const text = {
        take: "Pick one of the five proposals.",
        build: `Pick a card in ${alone() ? "your" : `${nameOf(state.who)}’s`} hand to see where it can go. End the turn when you’re done.`,
        trim: `Throw away ${extra === 1 ? "a card" : `${extra} cards`}. ${alone() ? "You" : nameOf(state.who)} can keep ${state.limit}.`,
      }[state.step];
      tell.append(make("p", {}, text));
      if (state.step === "build") act.append(button("End turn", () => play(game.endTurn(state)), "btn primary"));
      if (past.length) act.append(button("Undo", undo, "btn"));
    }
    bar.replaceChildren(who, tell, act);
  }

  // One line on what just happened, for everyone who was looking elsewhere.
  function drawNews(was) {
    const say = [];
    for (const x of state.news) {
      const who = x.who !== undefined ? nameOf(x.who) : "";
      if (x.what === "took") say.push([`${who} took `, chip(x.card), ". "]);
      if (x.what === "turned") say.push([chip(x.card), " is new in the line. "]);
      if (x.what === "started") say.push([`${who} started a program: `, ...x.cards.flatMap(n => [chip(n), " "])]);
      if (x.what === "added") say.push([`${who} added `, chip(x.card), ". "]);
      if (x.what === "gave") say.push([`${who} gave `, chip(x.card), ` to ${nameOf(x.to)}. `]);
      if (x.what === "threw") say.push([`${who} threw away `, chip(x.card), ". "]);
      if (x.what === "cut") say.push(["Budget cut: ", chip(x.card), " is gone. "]);
      if (x.what === "finished") say.push([`The ${suitName(x.suit)} program is finished! `]);
    }
    if (!over()) for (const s of suits) {
      const a = game.standDown(was, s).length, b = game.standDown(state, s).length;
      if (!a && b) say.push([make("strong", {}, `${suitName(s)} is on stand-down. `)]);
      if (a && !b) say.push([make("strong", {}, `${suitName(s)} is open again. `)]);
    }
    $("pg-news").replaceChildren(...say.flat());
  }

  /* ------------------------------------------------------------ cards that move */

  // Where every card on the table is now.
  function spots() {
    const m = new Map();
    for (const [n, el] of made) if (el.isConnected) m.set(n, el.getBoundingClientRect());
    return m;
  }

  // Each card goes from its old spot to its new one. New cards come off the budget; thrown
  // away ones shrink into their suit's "Thrown away" list. Only transforms move, so nothing
  // else on the page is laid out again.
  function slide(before, was) {
    if (calm.matches || !pg.animate) return;
    const ease = "cubic-bezier(.3,.7,.2,1)";
    const pile = $("pg-pile").getBoundingClientRect();
    const ending = state.news.some(x => x.what === "cut");
    for (const [n, el] of made) {
      if (!el.isConnected) continue;
      const to = el.getBoundingClientRect(), from = before.get(n);
      const old = from || (was.budget.includes(n) ? pile : null);
      if (!old || !to.width || (from && Math.abs(from.left - to.left) + Math.abs(from.top - to.top) + Math.abs(from.width - to.width) < 2)) continue;
      const shift = `translate(${old.left - to.left}px, ${old.top - to.top}px) scale(${old.width / to.width}, ${old.height / to.height})`;
      const a = el.animate(from ? [{ transform: shift, zIndex: 5 }, { transform: "none", zIndex: 5 }]
        : [{ transform: `${shift} rotateY(90deg)`, zIndex: 4 }, { transform: "none", zIndex: 4 }],
      { duration: from ? 420 : 460, delay: from ? (ending ? 140 : 0) : (ending ? 380 : 200), easing: ease, fill: "backwards" });
      el.classList.add("moving");
      a.finished.catch(() => {}).then(() => el.classList.remove("moving"));
    }
    for (const n of state.gone.filter(m => !was.gone.includes(m))) {
      const from = before.get(n), list = pg.querySelector(`[data-suit="${cards.get(n).suit}"] .pg-gone`);
      if (!from || !list) continue;
      const to = list.getBoundingClientRect(), ghost = made.get(n).cloneNode(true);
      ghost.className += " ghost";
      ghost.setAttribute("aria-hidden", "true");
      Object.assign(ghost.style, { left: `${from.left}px`, top: `${from.top}px`, width: `${from.width}px`, height: `${from.height}px` });
      pg.append(ghost);
      ghost.animate([{ transform: "none", opacity: 1 }, { opacity: 1, offset: .5 },
        { transform: `translate(${to.left + to.width / 2 - from.left - from.width / 2}px, ${to.top + to.height / 2 - from.top - from.height / 2}px) scale(.15)`, opacity: 0 }],
      { duration: 620, easing: "ease-in", fill: "forwards" }).finished.catch(() => {}).then(() => ghost.remove());
    }
  }

  // All five finished: the site's rocket goes up past the table.
  function liftOff() {
    const r = $("pg-rocket");
    if (calm.matches || !r.animate) return;
    r.classList.add("go");
    r.animate([{ transform: "translate(-50%, 100%)" }, { transform: "translate(-50%, 60%)", offset: .2 }, { transform: "translate(-50%, calc(-100dvh - 100%))" }],
      { duration: 3200, delay: 300, easing: "cubic-bezier(.6,0,.9,.6)", fill: "backwards" }).finished.catch(() => {}).then(() => r.classList.remove("go"));
  }

  /* ------------------------------------------------------------ taps, keys and drags */

  function pick(n) {
    picked = n;
    render();
  }

  pg.addEventListener("click", e => {
    const el = e.target.closest(".k");
    if (el && !el.classList.contains("ghost") && state) {
      if (dragged) return;                              // the click that ends a drag isn't a tap
      const n = +el.dataset.n;
      if (n !== picked) return pick(n);
      // The second tap does the one obvious thing. Giving and throwing away take their button.
      const main = movesFor(n).filter(m => m.kind === "take" || m.kind === "add" || m.kind === "start");
      return main.length === 1 ? main[0].go() : pick(null);
    }
    const what = e.target.closest("[data-do]")?.dataset.do;
    if (what === "rules") $("pg-rules").showModal();
    if (what === "new") { if (over()) toForm(); else $("pg-new").showModal(); }
    if (what === "full") document.fullscreenElement ? document.exitFullscreen() : pg.requestFullscreen({ navigationUI: "hide" }).catch(() => {});
    // a tap beside an open dialog closes it
    if (e.target.matches("dialog")) e.target.close();
  });
  $("pg-new").addEventListener("close", e => { if (e.target.returnValue === "end") toForm(); e.target.returnValue = ""; });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && state && picked && !document.querySelector("dialog[open]")) pick(null); });

  // Dragging, for a mouse or a pen. (With a finger, a drag has to stay a scroll.) A card can be
  // dropped anywhere it could go: a proposal on the player's hand, a hand card on its suit's
  // row or on another player. Where a drop could mean two things, the card is just picked up
  // and the bar asks.
  let drag = null, dragged = false;
  pg.addEventListener("pointerdown", e => {
    dragged = false;
    const el = e.target.closest(".k");
    if (!el || e.button || e.pointerType === "touch" || !state || over()) return;
    drag = { el, n: +el.dataset.n, x: e.clientX, y: e.clientY, id: e.pointerId, on: false };
  });
  pg.addEventListener("pointermove", e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!drag.on) {
      if (Math.hypot(dx, dy) < 7) return;
      if (!movesFor(drag.n).length) { drag = null; return; }
      drag.on = true;
      if (picked !== drag.n) pick(drag.n);              // lights up where it can go
      pg.setPointerCapture(drag.id);
      drag.el.classList.add("held");
    }
    drag.el.style.transform = `translate(${dx}px, ${dy}px)`;
  });
  const letGo = e => {
    if (!drag || e.pointerId !== drag.id) return;
    const { el, n, on } = drag;
    drag = null;
    if (!on) return;
    dragged = true;
    setTimeout(() => { dragged = false; }, 0);          // the click, if there is one, comes first
    el.style.pointerEvents = "none";
    const under = e.type === "pointerup" ? document.elementFromPoint(e.clientX, e.clientY) : null;
    const seat = under?.closest(".pg-seat"), lane = under?.closest(".pg-lane");
    el.style.pointerEvents = "";
    const moves = movesFor(n);
    let hits = [];
    if (seat && +seat.dataset.player === state.who) hits = moves.filter(m => m.kind === "take");
    else if (seat) hits = moves.filter(m => m.kind === "give" && m.to === +seat.dataset.player);
    else if (lane?.dataset.suit === cards.get(n).suit) {
      hits = moves.filter(m => m.kind === "add");
      if (!hits.length) hits = moves.filter(m => m.kind === "start");
    }
    el.classList.remove("held");
    if (hits.length === 1) hits[0].go(); else render(state);     // render(state): slides back to its place
  };
  pg.addEventListener("pointerup", letGo);
  pg.addEventListener("pointercancel", letGo);

  /* ------------------------------------------------------------ reading a card */

  function read(n) {
    const c = cards.get(n), box = $("pg-read").querySelector(".pg-read-in");
    const link = make("a", { href: c.url, target: "_blank", rel: "noopener" }, "Its page on the timeline");
    box.replaceChildren(...[
      c.pic && make("img", { src: c.pic.src, alt: "" }),
      make("p", { className: "pg-read-when" }, chip(n), ` ${suitName(c.suit)} · ${c.date}`),
      make("h2", { id: "pg-read-h" }, c.name),
      make("p", {}, c.teaser),
      c.moment && make("p", {}, c.moment),
      make("p", {}, link),
      c.pic?.credit && make("p", { className: "pg-credit" }, `Picture: ${c.pic.credit}${c.pic.license ? `, ${c.pic.license}` : ""}`),
    ].filter(Boolean));
    $("pg-read").showModal();
    $("pg-read").scrollTop = 0;
  }

  /* ------------------------------------------------------------ the form, and dealing */

  const typed = () => [1, 2, 3, 4, 5, 6].map(i => form.elements[`name${i}`].value.trim());
  function fitForm() {
    const n = +form.elements.players.value;
    form.querySelector(".pg-names").hidden = n === 1;                 // alone, it just says "You"
    for (let i = 1; i <= 6; i++) form.elements[`name${i}`].hidden = i > n;
  }
  form.addEventListener("change", fitForm);
  form.addEventListener("submit", e => {
    e.preventDefault();
    const n = +form.elements.players.value;
    deal(typed().slice(0, n), +form.elements.need.value);
  });

  function deal(who, need) {
    names = who;
    past = [];
    picked = null;
    state = game.deal({ players: who.length, need });
    keep();
    toPlay();
    announce(alone() ? "Dealt. Good luck!" : `Dealt. ${nameOf(0)} goes first.`);
  }
  const announce = text => $("pg-news").replaceChildren(text);
  const toTable = behavior => pg.scrollIntoView({ block: "start", behavior: calm.matches ? "auto" : behavior });
  function toPlay() {
    start.hidden = true;
    pg.hidden = false;
    render();
    toTable("instant");
    awake();
  }
  function toForm() {
    if (document.fullscreenElement) document.exitFullscreen();
    state = null;
    picked = null;
    past = [];
    keep();
    pg.hidden = true;
    start.hidden = false;
    lock?.release().catch(() => {});
    lock = null;
    scrollTo(0, 0);
    form.querySelector("[type=submit]").focus({ preventScroll: true });
  }

  // Full screen, where the browser has it (iPhones don't).
  const full = pg.querySelector("[data-do=full]"), GROW = "M3 8V3h5M16 3h5v5M21 16v5h-5M8 21H3v-5", SHRINK = "M8 3v5H3M21 8h-5V3M16 21v-5h5M3 16h5v5";
  full.hidden = !document.fullscreenEnabled;
  document.addEventListener("fullscreenchange", () => {
    const on = !!document.fullscreenElement;
    full.title = on ? "Exit full screen" : "Full screen";
    full.setAttribute("aria-label", full.title);
    full.querySelector("path").setAttribute("d", on ? SHRINK : GROW);
    if (!on && state) toTable("instant");
  });

  // Keep the screen on while people talk over a turn.
  let lock = null;
  async function awake() {
    if (lock && !lock.released) return;
    try { lock = await navigator.wakeLock.request("screen"); } catch { lock = null; }
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden && state) awake(); });

  // Last time's names and level, and the game that was going, if there was one.
  history.scrollRestoration = "manual";                 // a reload goes to the table, not to where the page was
  const saved = recall();
  if (saved.setup) {
    form.elements.players.value = saved.setup.players;
    form.elements.need.value = saved.setup.need;
    saved.setup.names?.forEach((n, i) => { form.elements[`name${i + 1}`].value = n; });
  }
  fitForm();
  form.hidden = false;
  if (saved.state && saved.deck === config.deck) {
    state = saved.state;
    names = saved.names || [];
    toPlay();
    if (!over()) announce("Here’s the game you left.");
  }
}
