// The farthest-from-Earth chart (scripts/farthest.py, Kalin 2026-12-18): one tooltip, shown
// for a year on hover, tap or keyboard focus. It only adds convenience: every value is
// also in the list and the table under the chart. Text goes in with textContent.
{
  const wrap = document.querySelector(".chart-wrap");
  const tip = wrap && wrap.querySelector(".chart-tip");
  if (wrap && tip) {
    let current = null;
    const set = (sel, text) => { const el = tip.querySelector(sel); el.textContent = text || ""; el.hidden = !text; };
    const show = g => {
      if (current) current.classList.remove("on");
      current = g;
      g.classList.add("on");
      set(".tip-year", g.dataset.year);
      set(".tip-km", g.dataset.km);
      set(".tip-mi", g.dataset.mi);
      set(".tip-what", g.dataset.what);
      tip.hidden = false;
      const box = wrap.getBoundingClientRect();
      const hit = g.querySelector(".hit").getBoundingClientRect();
      const bar = g.querySelector(".bar");
      // Above the bar, or for a year in Earth orbit, a little above the baseline.
      const anchor = bar ? bar.getBoundingClientRect().top : hit.bottom - 70;
      const left = hit.left - box.left + hit.width / 2 - tip.offsetWidth / 2;
      tip.style.left = Math.max(0, Math.min(left, box.width - tip.offsetWidth)) + "px";
      tip.style.top = Math.max(0, anchor - box.top - tip.offsetHeight - 10) + "px";
    };
    const hide = () => {
      if (current) current.classList.remove("on");
      current = null;
      tip.hidden = true;
    };
    for (const g of wrap.querySelectorAll(".yr")) {
      g.addEventListener("pointerenter", () => show(g));
      g.addEventListener("pointerleave", e => { if (e.pointerType !== "touch") hide(); });
      const hit = g.querySelector(".hit");
      hit.addEventListener("focus", () => show(g));
      hit.addEventListener("blur", hide);
    }
    // A tap keeps the tooltip up; a tap anywhere else puts it away.
    document.addEventListener("pointerdown", e => { if (!e.target.closest(".chart .yr")) hide(); });
  }
}
