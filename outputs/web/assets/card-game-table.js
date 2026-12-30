// The table every card game on a screen is played on (Kalin, 2026-12-29): /card-game/<game>/play/.
//
// This file has what the four games share: the form, dealing, saving, the players' hands and
// who may see them, picking up a card, the bar at the bottom, undo, dragging, cards that slide,
// the dialogs, full screen. Each game's own script (card-game-<game>.js) calls CardTable(spec)
// with the parts that differ, and its rules are in a third file (card-game-<game>-rules.js).
// The page is scripts/card_game.py, play_page, and card_game_play.html.
//
// How it is played: tap a card to pick it up. The bar tells its story and has a button for
// each thing it can do now, and the places it can go light up. Tapping it again does the
// obvious thing, if there is one. With a mouse, cards can also be dragged.
//
// Hidden hands, on a screen everyone shares: cards are face down until someone asks to see
// them. On your turn you show your cards and they stay up until you pass the screen on. At any
// other time "Peek" shows them for a few seconds. The rest is manners, as it is at a table.
//
// How it draws: render() rebuilds the table from the state after every move, but each card
// keeps its one element for the whole game and is moved to its new place. That is what lets
// slide() animate a card from where it was to where it is, and keeps pictures from flashing.
//
// The spec. Everything in it is a function unless it says otherwise; `t` is what CardTable returns.
//   id               (text) names the saved game
//   deal(options)    a new state: options are { players, level }, level as a number from the form
//   areas            (list) class names of the parts of the table before the hands, made in this order
//   draw(moves)      fill those parts; `moves` are the picked card's
//   color(c)         the class and custom color of a card's number: { cls, tint }
//   face(c)          what's on its number tile: a list of elements and texts
//   spoken(c)        its name for a screen reader and the start of a sentence: "Moon 8"
//   moves(n)         what a card can do now: [{ kind, go, say, plain, ... }]. Those with a `say` get a
//                    button in the bar; the first is the big one, unless it's `plain`
//   stuck(n)         why a picked card can't do anything, as a list of texts and elements; or null
//   obvious          (list) kinds of move that a second tap on the card may do
//   onto(n, moves)   with a card picked up, a tap on card n: the move it means, or nothing
//   drops(el, n, moves)   the moves a card means when it's dropped on el
//   hands(state)     "open" (everyone's face up), "own" (you see only yours) or "others" (you see all but yours)
//   sort(hand)       the order to show a hand in
//   columns(hand)    how many cards wide a hand is
//   seat(p, moves)   extra elements for the line with a player's name
//   hidden(n)        what to say about a face-down card that's picked up: { name, text }
//   steps(state)     the steps of a turn as texts, and at(state): which one it is
//   story(n)         (optional) what to say about a picked card in place of its story, or nothing
//   where(n, moves)  (optional) with a card picked up, how to use the places that light up
//   ask()            with nothing picked up: { text, buttons: [{ say, go, main }] }
//   tell(was, say)   what just happened: call say(...) with texts and elements
//   end()            the end of the game: { title, text, won }
//   from(n, was)     the element a card that wasn't on the table before comes out of
//   away(n)          the element a card that left the table goes into
//   reveals(state)   did this move show something new? Then it can't be undone
window.CardTable = function (spec) {
  const $ = id => document.getElementById(id);
  const config = JSON.parse($("pg-config").textContent);
  const cards = new Map(config.cards.map(c => [c.n, c]));
  const suits = config.suits.map(s => s.id);            // in the rules page's order
  const suitOf = Object.fromEntries(config.suits.map(s => [s.id, s]));
  const pg = $("pg"), start = $("pg-start"), form = $("pg-setup");
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const scrolls = matchMedia("(max-width: 999px)");     // card-game-play.css, "narrower": the table is taller than the window
  const PEEK = (spec.peek || 6) * 1000;                 // how long a peek lasts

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
  const button = (label, go, cls = "") => {
    const b = make("button", { type: "button", className: cls }, label);
    b.addEventListener("click", go);
    return b;
  };
  const listed = items => (items.length < 3 ? items.join(" and ") : `${items.slice(0, -1).join(", ")} and ${items[items.length - 1]}`);

  // For the games that go by the number from 1 to 100: blue for the oldest cards, through violet,
  // to orange for the newest, so an order that climbs also looks like one.
  const tint = n => (n <= 50 ? `color-mix(in oklab, #1c4cc0, #8a3a9b ${2 * n}%)` : `color-mix(in oklab, #8a3a9b, #c4400f ${2 * (n - 50)}%)`);

  // The parts of the table that belong to this game, in front of the hands.
  const area = Object.fromEntries(spec.areas.map(name => {
    const el = make("div", { className: name, id: name });
    $("pg-seats").before(el);
    return [name, el];
  }));
  pg.classList.add(`pg-${spec.id}`);

  /* ------------------------------------------------------------ the game in play */

  let state = null;       // the rules' state; null while the form is up
  let names = [];         // as typed, in turn order; "" where nothing was typed
  let level = 0;          // the level it was dealt at, for "Play again"
  let picked = null;      // the card someone has picked up (its number), or null
  let past = [];          // the states Undo can go back to: since something new was last seen
  let remark = null;      // something to say in the bar in place of the usual question, until the next tap
  let best = null;        // the best score on this screen, for a game that keeps one
  let record = false;     // did the game that just ended beat it?

  const over = () => ["won", "lost", "over"].includes(state.step);
  const alone = () => state.players === 1;
  const nameOf = p => (alone() ? "You" : names[p] || `Player ${p + 1}`);
  const whose = (p, thing) => (alone() ? `Your ${thing}` : `${nameOf(p)}’s ${thing}`);

  // The game is kept in this browser, so a reload or a closed tab doesn't lose it. A saved
  // game from another deck (the cards changed since) is ignored. The names are kept once for
  // all the games, so a group that moves on to the next one doesn't type them again.
  const KEY = `spaceflight-${spec.id}`, PLAYERS = "spaceflight-players";
  const recall = key => { try { return JSON.parse(localStorage.getItem(key)) || {}; } catch { return {}; } };
  const store = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* private window: play on without */ } };
  function keep() {
    const f = form.elements;
    store(KEY, { deck: config.deck, state, names, level, best, setup: { players: f.players.value, level: f.level.value } });
    store(PLAYERS, { names: typed(), players: f.players.value });
  }

  // Do a move and show it.
  function play(next) {
    const was = state, newTurn = next.turn !== state.turn;
    state = next;
    past = over() || spec.reveals(next) ? [] : [...past, was];
    picked = null;
    remark = null;
    if (over()) {
      uncover(null);
      const end = spec.end();
      record = best !== null && end.score > best;
      if (end.score !== undefined && (best === null || end.score > best)) best = end.score;
    } else if (newTurn && hides()) {
      // Whoever drew cards gets a moment to see them. Then, or when they pass it on, it's covered again.
      const drew = hides() === "own" && state.news.find(x => x.what === "drew" && x.cards.length);
      uncover(drew ? { player: drew.who, why: "drew", cards: drew.cards } : null);
    }
    keep();
    render(was);
    if (over() && spec.end().won) liftOff();
    // Where the table scrolls, the next player starts back at the top.
    if (!scrolls.matches) return;
    if (newTurn || over()) toTable("smooth");
    else if (spec.hands(state) !== "others") showHand();
  }
  function undo() {
    if (!past.length) return;
    const was = state;
    state = { ...past.pop(), news: [] };
    picked = null;
    remark = null;
    keep();
    render(was);
  }

  /* ------------------------------------------------------------ who may see what */

  // Who is looking at the screen now, when hands are hidden: { player, why, cards, from, timer },
  // or null when every hidden card is face down. `why` is "turn" (until they pass the screen
  // on), "peek" or "drew" (both for a few seconds).
  let view = null;

  // The kind of hiding going on now, or false: nothing is hidden alone, or once the game is over.
  const hides = () => (!alone() && !over() && spec.hands(state) !== "open" ? spec.hands(state) : false);
  function seen(p) {
    if (!hides()) return true;
    return !!view && (hides() === "own" ? view.player === p : view.player !== p);
  }
  // May the player whose turn it is go ahead, or do they have to show the cards first?
  const ready = () => !hides() || (view?.why === "turn" && view.player === state.who);

  function uncover(next) {
    clearTimeout(view?.timer);
    view = next;
    if (view && view.why !== "turn") {
      view.from = Date.now();
      view.timer = setTimeout(cover, PEEK);
    }
  }
  function show(next) {
    uncover(next);
    picked = null;
    remark = null;
    render();
    if (scrolls.matches && view?.why === "turn" && hides() === "own") showHand();
  }
  function cover() {
    if ($("pg-read").open) $("pg-read").close();          // it may be telling the story of a card that's hidden again
    show(null);
  }

  /* ------------------------------------------------------------ cards */

  // One element per card, made the first time it's seen and kept.
  const made = new Map();
  function cardEl(n) {
    if (made.has(n)) return made.get(n);
    const c = cards.get(n), look = spec.color(c);
    const el = make("button", { type: "button", className: `k ${look.cls || ""}${c.mem ? " mem" : ""}` },
      make("span", { className: "k-no" }, spec.face(c)),
      make("span", { className: "k-pic" }, c.pic && make("img", { src: c.pic.src, alt: "", decoding: "async", draggable: false })),
      make("span", { className: "k-name" }, c.name),
      c.mem && make("span", { className: "k-mem" }, "In memory"));
    if (look.tint) el.style.setProperty("--suit", look.tint);
    el.dataset.n = n;
    made.set(n, el);
    return el;
  }
  // Which way up a card in a hand is. Face down, nothing on it says what it is.
  function turn(el, down) {
    const c = cards.get(+el.dataset.n);
    el.classList.toggle("down", down);
    el.setAttribute("aria-label", down ? "A face-down card" : `${spec.spoken(c)}, ${c.name}${c.mem ? " (memorial card)" : ""}`);
  }
  // A card named in a sentence: its number on its color.
  function chip(n) {
    const c = cards.get(n), look = spec.color(c);
    const el = make("span", { className: `pg-chip ${look.cls || ""}${c.mem ? " mem" : ""}`, title: c.name }, spec.chip(c));
    if (look.tint) el.style.setProperty("--suit", look.tint);
    return el;
  }

  /* ------------------------------------------------------------ drawing */

  function render(was = null) {
    const before = was ? spots() : null;                 // a dragged card is measured where it was dropped...
    for (const el of made.values()) el.style.transform = "";   // ...and let go here
    const wasDown = new Set([...made].filter(([, el]) => el.isConnected && el.classList.contains("down")).map(([n]) => n));
    const moves = picked ? spec.moves(picked) : [];
    const focus = document.activeElement?.closest?.(".k");
    const inBar = $("pg-bar").contains(document.activeElement);
    pg.dataset.players = state.players;
    pg.dataset.step = state.step;
    pg.dataset.hides = hides() || "";
    spec.draw(moves);
    drawSeats(moves);
    drawBar(moves);
    if (was && was !== state) drawNews(was);
    for (const [n, el] of made) {
      if (!el.isConnected) continue;
      if (!el.closest(".pg-hand")) turn(el, false);
      el.classList.toggle("up", n === picked);
      el.setAttribute("aria-pressed", String(n === picked));
    }
    // Moving a focused card, or redrawing the bar, drops the keyboard's place on the page: put it back.
    if (focus?.isConnected) focus.focus({ preventScroll: true });
    else if (inBar || focus) $("pg-bar").querySelector("button")?.focus({ preventScroll: true });
    if (before) slide(before, was);
    else flip(wasDown);
    for (const n of (state.deck || state.budget).slice(0, 2)) {      // have the next cards' pictures ready
      const pic = cards.get(n).pic;
      if (pic) new Image().src = pic.src;
    }
  }

  function drawSeats(moves) {
    const mode = hides();
    $("pg-seats").replaceChildren(...state.hands.map((hand, p) => {
      const now = p === state.who && !over() && view?.why !== "drew";
      const up = seen(p), looking = view?.player === p;
      const order = spec.sort([...hand]);
      const head = make("h3", {}, alone() ? "Your hand" : nameOf(p), now && !alone() && make("small", {}, "playing"));
      if (looking && view.why !== "turn") {
        // how much longer; redrawing in the middle of a peek doesn't start it over
        const left = make("i", { className: "pg-left" });
        left.style.animationDuration = `${PEEK}ms`;
        left.style.animationDelay = `${view.from - Date.now()}ms`;
        head.append(left);
      }
      if (mode && looking && view.why === "peek") head.append(button("Hide", cover));
      else if (mode && !looking && p !== state.who) head.append(button("Peek", () => show({ player: p, why: "peek" })));
      head.append(...(spec.seat ? spec.seat(p, moves) : []));
      const seat = make("section", { className: `pg-seat${now ? " now" : ""}${mode === "own" && !up ? " shut" : ""}${looking && mode ? " looking" : ""}` }, head,
        make("div", { className: "pg-hand" }, ...order.map(cardEl)));
      for (const n of hand) {
        turn(cardEl(n), !up);
        cardEl(n).classList.toggle("new", view?.why === "drew" && view.cards.includes(n));
      }
      seat.style.setProperty("--n", spec.columns(hand));
      seat.dataset.player = p;
      return seat;
    }));
  }

  /* The bar: whose turn it is and which of its steps, then either what to do or the picked
     card's story, then the buttons. */
  function drawBar(moves) {
    const bar = $("pg-bar");
    const parts = (title, more, text, buttons) => bar.replaceChildren(
      make("div", { className: "pg-who" }, make("h2", {}, title), more || ""),
      text instanceof Element ? text : make("div", { className: "pg-tell" }, make("p", {}, text)),
      make("div", { className: "pg-do" }, buttons));
    if (over()) {
      const end = spec.end();
      return parts(end.title, null, end.text, [button("Play again", () => deal(names, level), "btn primary"), button("Change players", toForm, "btn")]);
    }
    const list = spec.steps(state);
    const steps = list.length > 0 && make("ol", { className: "pg-steps" }, ...list.map((text, i) => {
      const on = i === spec.at(state), li = make("li", { className: on ? "on" : "" }, text);
      if (on) li.setAttribute("aria-current", "step");
      return li;
    }));
    if (steps) steps.style.setProperty("--of", `"${list.length}"`);
    if (view?.why === "drew") {
      const k = view.cards.length;
      return parts(`${nameOf(view.player)} drew ${k === 1 ? "a card" : `${k} cards`}`, null,
        `Take a look. ${k === 1 ? "It hides" : "They hide"} again in a few seconds.`, button(`Pass to ${nameOf(state.who)}`, cover, "btn primary"));
    }
    if (picked) {
      const c = cards.get(picked), down = made.get(picked)?.classList.contains("down");
      const stuck = remark ? [remark] : spec.stuck(picked), story = spec.story?.(picked);
      const tell = make("div", { className: "pg-tell has-card" }), quiet = make("div", { className: "pg-quiet" });
      if (down) {
        const back = spec.hidden(picked);
        tell.append(make("div", {}, make("p", { className: "pg-card-name" }, make("b", {}, back.name)), make("p", { className: "pg-why" }, ...(stuck || [back.text]))));
      } else {
        if (c.pic) tell.append(make("img", { src: c.pic.src, alt: "" }));
        tell.append(make("div", {}, make("p", { className: "pg-card-name" }, chip(picked), " ", make("b", {}, c.name)),
          stuck || story ? make("p", { className: "pg-why" }, ...(stuck || story)) : make("p", { className: "pg-teaser" }, c.teaser)));
        quiet.append(button("Read it", () => read(picked), "btn"));
      }
      quiet.append(button("Put it back", () => pick(null), "btn"));
      tell.append(quiet);
      const act = moves.filter(m => m.kind !== "give" && m.say).map((m, i) => button(m.say, m.go, i || m.plain ? "btn" : "btn primary"));
      const where = !stuck && spec.where?.(picked, moves);
      if (where) act.unshift(make("p", { className: "pg-where" }, where));
      // For phones only, where the other players' hands may be out of sight. Elsewhere each hand has its own "Give it here".
      const gifts = moves.filter(m => m.kind === "give");
      if (gifts.length) act.push(make("div", { className: "pg-gifts" }, make("span", {}, "Give it to"), ...gifts.map(m => button(nameOf(m.to), m.go, "btn"))));
      return parts(whose(state.who, "turn"), steps, tell, act);
    }
    if (!ready()) {
      const own = hides() === "own", me = nameOf(state.who);
      const go = button(`I’m ${me}. Show ${own ? "my" : "the others’"} cards`, () => show({ player: state.who, why: "turn" }), "btn primary");
      return parts(whose(state.who, "turn"), steps, remark || (own ? `Take the screen, ${me}. Everyone else, look away for a moment.`
        : `Everyone else, look away while ${me} sees your cards.`), go);
    }
    const ask = spec.ask(), buttons = (ask.buttons || []).map(b => button(b.say, b.go, b.main ? "btn primary" : "btn"));
    if (past.length) buttons.push(button("Undo", undo, "btn"));
    if (hides() && view?.why === "turn" && buttons.length < 2) buttons.push(button("Hide the cards", cover, "btn"));
    parts(whose(state.who, "turn"), steps, remark || ask.text, buttons);
  }

  // One line on what just happened, for everyone who was looking elsewhere.
  function drawNews(was) {
    const line = [];
    spec.tell(was, (...parts) => line.push(...parts));
    $("pg-news").replaceChildren(...line.flat().filter(x => x !== "" && x != null));
  }
  const announce = text => $("pg-news").replaceChildren(text);

  /* ------------------------------------------------------------ cards that move */

  // Where every card on the table is now.
  function spots() {
    const m = new Map();
    for (const [n, el] of made) if (el.isConnected) m.set(n, el.getBoundingClientRect());
    return m;
  }

  // Each card goes from its old spot to its new one. New cards come out of the draw pile; cards
  // that leave the table shrink into the list that keeps track of them. Only transforms move, so
  // nothing else on the page is laid out again.
  function slide(before, was) {
    if (calm.matches || !pg.animate) return;
    const ease = "cubic-bezier(.3,.7,.2,1)";
    const leaving = [...before.keys()].filter(n => !made.get(n).isConnected);
    for (const [n, el] of made) {
      if (!el.isConnected) continue;
      const to = el.getBoundingClientRect(), from = before.get(n);
      const old = from || spec.from(n, was)?.getBoundingClientRect();
      if (!old?.width || !to.width || (from && Math.abs(from.left - to.left) + Math.abs(from.top - to.top) + Math.abs(from.width - to.width) < 2)) continue;
      const shift = `translate(${old.left - to.left}px, ${old.top - to.top}px) scale(${old.width / to.width}, ${old.height / to.height})`;
      const a = el.animate(from ? [{ transform: shift, zIndex: 5 }, { transform: "none", zIndex: 5 }]
        : [{ transform: `${shift} rotateY(90deg)`, zIndex: 4 }, { transform: "none", zIndex: 4 }],
      { duration: from ? 420 : 460, delay: from ? (leaving.length ? 140 : 0) : (leaving.length ? 380 : 200), easing: ease, fill: "backwards" });
      el.classList.add("moving");
      a.finished.catch(() => {}).then(() => el.classList.remove("moving"));
    }
    for (const n of leaving) {
      const from = before.get(n), list = spec.away?.(n);
      if (!list) continue;
      const to = list.getBoundingClientRect(), ghost = made.get(n).cloneNode(true);
      ghost.className += " ghost";
      ghost.classList.remove("down", "up");
      ghost.setAttribute("aria-hidden", "true");
      Object.assign(ghost.style, { left: `${from.left}px`, top: `${from.top}px`, width: `${from.width}px`, height: `${from.height}px` });
      pg.append(ghost);
      ghost.animate([{ transform: "none", opacity: 1 }, { opacity: 1, offset: .5 },
        { transform: `translate(${to.left + to.width / 2 - from.left - from.width / 2}px, ${to.top + to.height / 2 - from.top - from.height / 2}px) scale(.15)`, opacity: 0 }],
      { duration: 620, easing: "ease-in", fill: "forwards" }).finished.catch(() => {}).then(() => ghost.remove());
    }
  }

  // A hand that was shown or covered: its cards turn over where they are.
  function flip(wasDown) {
    if (calm.matches || !pg.animate) return;
    for (const [n, el] of made) {
      if (el.isConnected && el.classList.contains("down") !== wasDown.has(n)) el.animate([{ transform: "rotateY(80deg)" }, { transform: "none" }], { duration: 200, easing: "ease-out" });
    }
  }

  // A win: the site's rocket goes up past the table.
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
    remark = null;
    render();
  }
  // Say something in the bar: what an empty spot needs, say. A picked card stays picked up.
  function note(text) {
    remark = text;
    render();
  }

  pg.addEventListener("click", e => {
    const el = e.target.closest(".k");
    if (el && !el.classList.contains("ghost") && state) {
      if (dragged || view?.why === "drew") return;      // the click that ends a drag isn't a tap
      const n = +el.dataset.n, seat = el.closest(".pg-seat");
      // A face-down card in a hand its owner may see: tapping it is asking to see them, on your turn.
      if (el.classList.contains("down") && hides() === "own") {
        return +seat.dataset.player === state.who ? show({ player: state.who, why: "turn" }) : undefined;
      }
      if (n !== picked) {
        const onto = picked && spec.onto?.(n, spec.moves(picked));
        return onto ? onto.go() : pick(n);
      }
      // The second tap does the one obvious thing. Anything that can't be taken back needs its button.
      const main = spec.moves(n).filter(m => spec.obvious.includes(m.kind));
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
  document.addEventListener("keydown", e => { if (e.key === "Escape" && state && (picked || remark) && !document.querySelector("dialog[open]")) pick(null); });

  // Dragging, for a mouse or a pen. (With a finger, a drag has to stay a scroll.) A card can be
  // dropped anywhere it could go. Where a drop could mean two things, the card is just picked
  // up and the bar asks.
  let drag = null, dragged = false;
  pg.addEventListener("pointerdown", e => {
    dragged = false;
    const el = e.target.closest(".k");
    if (!el || e.button || e.pointerType === "touch" || !state || over() || view?.why === "drew") return;
    drag = { el, n: +el.dataset.n, x: e.clientX, y: e.clientY, id: e.pointerId, on: false };
  });
  pg.addEventListener("pointermove", e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!drag.on) {
      if (Math.hypot(dx, dy) < 7) return;
      if (!spec.moves(drag.n).length) { drag = null; return; }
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
    el.style.pointerEvents = "";
    const hits = under && picked === n ? spec.drops(under, n, spec.moves(n)) : [];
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
      make("p", { className: "pg-read-when" }, chip(n), ` ${suitOf[c.suit].name} · ${c.date}`),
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
    deal(typed().slice(0, +form.elements.players.value), +form.elements.level.value);
  });

  function deal(who, at) {
    names = who;
    level = at;
    past = [];
    picked = null;
    remark = null;
    state = spec.deal({ players: who.length, level });
    uncover(null);
    keep();
    toPlay();
    announce(alone() ? "Dealt. Good luck!" : `Dealt. ${nameOf(0)} goes first.`);
  }
  const toTable = behavior => pg.scrollIntoView({ block: "start", behavior: calm.matches ? "auto" : behavior });
  const showHand = () => pg.querySelector(".pg-seat.now")?.scrollIntoView({ block: "nearest", behavior: calm.matches ? "auto" : "smooth" });
  function toPlay() {
    start.hidden = true;
    pg.hidden = false;
    render();
    toTable("instant");
    awake();
  }
  function toForm() {
    if (document.fullscreenElement) document.exitFullscreen();
    uncover(null);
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

  // Last time's names and level, and the game that was going, if there was one. The spec's
  // functions use what this returns, so this waits until its script has it: t.open().
  function open() {
    history.scrollRestoration = "manual";               // a reload goes to the table, not to where the page was
    const saved = recall(KEY), group = recall(PLAYERS), setup = saved.setup || {};
    const radio = (name, value) => { if ([...form.elements[name]].some(r => r.value === String(value))) form.elements[name].value = value; };
    radio("players", setup.players ?? group.players);
    radio("level", setup.level ?? setup.need);          // "need": how Programs saved it at first
    (group.names || setup.names || []).forEach((n, i) => { form.elements[`name${i + 1}`].value = n; });
    fitForm();
    form.hidden = false;
    best = saved.best ?? null;
    if (saved.state && saved.deck === config.deck) {
      state = saved.state;
      names = saved.names || [];
      level = saved.level ?? state.need;
      toPlay();
      if (!over()) announce("Here’s the game you left.");
    }
  }

  return { config, cards, suits, suitOf, tint, area, make, mark, button, listed, chip, cardEl, play, pick, note, nameOf, whose, alone, over, seen, ready, open,
    get state() { return state; }, get picked() { return picked; }, get best() { return best; }, get record() { return record; } };
};
