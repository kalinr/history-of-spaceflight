// The picture viewer (Kalin, 2026-12-28). A click on a picture on an event page opens it over the
// page, as the videos do (site.js, part 4), instead of leaving for a bare image file. It works the
// same way: a <dialog>, with Escape, the X or a click outside to close, and arrows that go round.
// site.js ("Pictures") loads this file and picture-viewer.css the first time they're needed, and
// decides when a click is ours; without it, every picture stays a plain link to its file.
(() => {
  const links = [...document.querySelectorAll(".pic a.frame")];      // the main picture, then the gallery in order
  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  };
  // Round buttons with the look of the video pop-out's X (.watch-x in style.css).
  const button = (cls, name, path, act) => {
    const b = el("button", `watch-x ${cls}`);
    b.type = "button";
    b.setAttribute("aria-label", name);
    b.innerHTML = `<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="${path}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
    b.addEventListener("click", act);
    return b;
  };

  const box = el("dialog", "pv");
  box.tabIndex = -1;                          // so the arrow keys still work after a click on the picture or its caption
  box.setAttribute("aria-label", "Pictures");
  const x = button("pv-x", "Close picture", "M5 5l14 14M19 5L5 19", () => box.close());
  const prev = button("pv-prev", "Previous picture", "M15 4l-8 8 8 8", () => show(at - 1, -1));
  const next = button("pv-next", "Next picture", "M9 4l8 8-8 8", () => show(at + 1, 1));
  const stage = el("div", "pv-stage"), words = el("div", "pv-words"), count = el("p", "pv-count");
  const status = el("p", "sr");               // tells a screen reader which picture is showing
  status.setAttribute("role", "status");
  prev.hidden = next.hidden = count.hidden = links.length < 2;
  box.append(x, prev, stage, next, words, count, status);
  document.body.append(box);

  let at = 0, from = 0;                       // the picture showing, and the one that was clicked

  // The largest copy we have, at most half again its real size: some old portraits are only 150 to
  // 300 pixels wide. The copy already on the page shows underneath until the large one is in.
  const picture = (link, dir) => {
    const small = link.querySelector("img"), img = el("img");
    const onPage = small.complete && small.naturalWidth ? small.currentSrc : "";
    const size = (w, h) => { img.style.setProperty("--w", w); img.style.setProperty("--h", h); };
    const w = +small.getAttribute("width"), h = +small.getAttribute("height");
    const widest = Math.max(w, ...[...small.srcset.matchAll(/ (\d+)w/g)].map(m => +m[1]));
    if (w && h) size(widest, widest * h / w);
    img.alt = small.alt;
    if (onPage) img.style.backgroundImage = `url(${JSON.stringify(onPage)})`;
    if (dir) img.style.setProperty("--from", `${dir * 32}px`);
    const ahead = () => {                     // then fetch the next one only, in the direction of travel
      if (box.open && links.length > 1 && img.isConnected) new Image().src = links[wrap(at + (dir || 1))].href;
    };
    img.addEventListener("load", () => { size(img.naturalWidth, img.naturalHeight); ahead(); });
    img.addEventListener("error", () => {     // the page's own copy, or the note the page itself uses (site.js, part 3)
      if (onPage && img.src !== onPage) { img.src = onPage; return; }
      const note = el("p", "pv-missing", "This picture can\u2019t be shown here. "), a = el("a", "", "Open the original.");
      a.href = link.href;
      note.append(a);
      img.replaceWith(note);
    });
    img.src = link.href;
    return img;
  };

  const wrap = i => (i + links.length) % links.length;

  const show = (i, dir = 0) => {
    at = wrap(i);
    const link = links[at], fig = link.closest(".pic");
    stage.replaceChildren(picture(link, dir));
    // The page's own caption, credit, license, Source link and "License unknown" tag, whichever it has.
    words.replaceChildren(...[".caption", ".credit", ".uncleared"]
      .map(s => fig.querySelector(`figcaption ${s}`)).filter(Boolean).map(n => n.cloneNode(true)));
    words.scrollTop = 0;
    const file = el("a", "pv-file", "Image file"), credit = words.querySelector(".credit");
    file.href = link.href;
    file.target = "_blank";
    file.rel = "noopener";
    if (credit.textContent.trim()) credit.append("\u2003");       // a wide space, which can end a line
    credit.append(file);
    count.textContent = `${at + 1} of ${links.length}`;
    status.textContent = [links.length > 1 && `Picture ${at + 1} of ${links.length}`, link.querySelector("img").alt].filter(Boolean).join(". ");
    remember("replaceState");
  };

  // The browser's Back button closes the viewer instead of leaving the page. Opening adds a history
  // entry at the same address, marked with the picture; closing any other way takes that entry off
  // again, so Back then goes where it would have gone (to the same spot on the timeline, say).
  // Going Forward, reloading, or coming back from a Source link lands on the entry and reopens it.
  const marked = () => history.state && history.state.hsfPic != null;
  const remember = how => {
    if (how === "replaceState" && !marked()) return;
    try { history[how]({ ...history.state, hsfPic: at, hsfFrom: from }, ""); } catch { /* refused: Back leaves the page, as before */ }
  };
  const scrolling = how => { try { history.scrollRestoration = how; } catch { /* the browser decides */ } };
  // Back to the picture that was clicked, not the last one shown: the main picture is at the top and
  // the gallery far below, so anything else would lose the reader's place in the story.
  box.addEventListener("close", () => {
    const link = links[from];
    stage.replaceChildren();
    link.focus({ preventScroll: true });
    const { top, bottom } = link.getBoundingClientRect();            // a phone turned meanwhile can move it off the screen
    if (bottom < 0 || top > innerHeight) link.scrollIntoView({ block: "center", behavior: "instant" });
    if (marked()) history.back();
  });
  addEventListener("popstate", () => {
    if (marked()) return;                     // Forward: site.js opens it again
    scrolling("auto");
    if (box.open) box.close();
  });

  // A click outside the picture closes it, but not the second half of a double click on the page's
  // picture, and not the end of a drag that started on the caption (selecting its text).
  let down = null;
  box.addEventListener("pointerdown", e => { down = e.target; });
  box.addEventListener("click", e => {
    if ((e.target === box || e.target === stage) && e.target === down && e.detail < 2) box.close();
  });
  box.addEventListener("keydown", e => {
    e.stopPropagation();                      // the page's own keys (E for edit mode) wait until this is closed
    if (links.length < 2 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    const dir = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (dir) { e.preventDefault(); show(at + dir, dir); }
  });
  // Swipe. One finger only, and not while zoomed in, when a finger moves the picture around.
  let start = null;
  box.addEventListener("touchstart", e => {
    const zoomed = window.visualViewport && visualViewport.scale > 1.05;
    start = e.touches.length === 1 && !zoomed ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null;
  }, { passive: true });
  box.addEventListener("touchmove", e => {    // or Chrome on Android takes a swipe to the right for "go back"
    const t = e.touches[0];
    if (start && e.cancelable && Math.abs(t.clientX - start.x) > Math.abs(t.clientY - start.y)) e.preventDefault();
  }, { passive: false });
  box.addEventListener("touchend", e => {
    if (!start || links.length < 2) return;
    const end = e.changedTouches[0], dx = end.clientX - start.x, dy = end.clientY - start.y;
    start = null;
    if (Math.abs(dx) > 45 && Math.abs(dx) > 2 * Math.abs(dy)) show(at + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
  });

  // Open picture i. `clicked` is only given when it's reopened from the history entry.
  window.HSF_PICTURES = (i, clicked = i) => {
    if (box.open) return;
    from = links[clicked] ? clicked : i;
    at = i;
    if (!marked()) {
      // The page stays where it is behind the viewer. Left to itself, the browser would scroll it to
      // where it was at the click, which is wrong if it was still gliding there or the phone has been
      // turned. So that's off for the page's own entry until we're back on it (popstate, above).
      scrolling("manual");
      remember("pushState");
      scrolling("auto");
    }
    box.showModal();
    show(i);
    x.focus();
  };
})();
