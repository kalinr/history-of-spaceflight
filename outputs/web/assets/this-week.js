// This week in spaceflight (scripts/this_week.py; Kalin, 2026-12-19): the events whose
// anniversaries fall in a Monday-to-Sunday week, laid out from the JSON embedded in the page.
// Each entry: y, m, d (the date), t (title), s (teaser), u (link), and i, a (picture, alt text).
{
  const data = document.getElementById("week-data");
  const section = document.getElementById("week");
  if (data && section) {
    const events = JSON.parse(data.textContent);
    const list = section.querySelector(".week-list");
    const range = section.querySelector(".week-range");
    const empty = section.querySelector(".week-empty");
    const bar = section.querySelector(".week-bar");
    const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
    const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
                    "September", "October", "November", "December"];

    // Opened from disk there's no server to pick a folder's index.html (see site.js, part 2).
    const href = u => (location.protocol === "file:" && u.endsWith("/")) ? u + "index.html" : u;
    const noon = d => { const x = new Date(d); x.setHours(12, 0, 0, 0); return x; };
    const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
    const sameDay = (a, b) => a.toDateString() === b.toDateString();
    const today = noon(new Date());
    const monday = addDays(today, -((today.getDay() + 6) % 7));
    const onDay = d => events.filter(e => e.m === d.getMonth() + 1 && e.d === d.getDate() && e.y <= d.getFullYear())
                            .sort((a, b) => a.y - b.y);
    let step = 0;

    const make = (tag, cls, text) => {
      const el = document.createElement(tag);
      if (cls) el.className = cls;
      if (text != null) el.textContent = text;
      return el;
    };

    function card(e, day) {
      const li = make("li", "week-ev" + (e.i ? " has-img" : "") + (sameDay(day, today) ? " is-today" : ""));
      if (e.i) {
        const pic = make("a", "week-img");
        pic.href = href(e.u);
        pic.tabIndex = -1;                 // the title is the link to tab to
        const img = make("img");
        img.src = e.i; img.alt = e.a || ""; img.loading = "lazy"; img.decoding = "async";
        pic.append(img);
        li.append(pic);
      }
      const txt = make("div", "week-txt");
      const when = make("p", "week-when");
      when.append(make("span", "week-day", `${DAYS[day.getDay()]} ${day.getDate()} ${MONTHS[day.getMonth()]}`), " ");
      const years = day.getFullYear() - e.y;
      when.append(make("span", "week-ago", `${e.y} · ${years === 0 ? "this year" : years === 1 ? "1 year ago" : years + " years ago"}`));
      if (sameDay(day, today)) when.append(" ", make("span", "week-today", "Today"));
      const h = make("h3");
      const a = make("a", null, e.t);
      a.href = href(e.u);
      h.append(a);
      txt.append(when, h, make("p", "week-teaser", e.s));
      li.append(txt);
      return li;
    }

    function show() {
      const start = addDays(monday, 7 * step), end = addDays(start, 6);
      const sameMonth = start.getMonth() === end.getMonth();
      const span = sameMonth
        ? `${start.getDate()}\u2060–\u2060${end.getDate()} ${MONTHS[end.getMonth()]}`   // word joiners: no line break at the dash
        : `${start.getDate()} ${MONTHS[start.getMonth()]} – ${end.getDate()} ${MONTHS[end.getMonth()]}`;
      const label = step === 0 ? "This week" : step === -1 ? "Last week" : step === 1 ? "Next week" : null;
      range.textContent = (label ? label + ": " : "") + span + " " + end.getFullYear();
      list.replaceChildren();
      let found = 0;
      for (let i = 0; i < 7; i++) {
        const day = addDays(start, i);
        for (const e of onDay(day)) { list.append(card(e, day)); found++; }
      }
      empty.hidden = found > 0;
      if (!found) {
        // A quiet week: show the next three anniversaries after it instead.
        for (let i = 7, shown = 0; i < 7 + 366 && shown < 3; i++) {
          const day = addDays(start, i);
          for (const e of onDay(day)) { if (shown < 3) { list.append(card(e, day)); shown++; } }
        }
      }
      for (const b of bar.querySelectorAll("[data-step='0']")) b.disabled = step === 0;
    }

    bar.hidden = false;
    bar.addEventListener("click", ev => {
      const b = ev.target.closest("button");
      if (!b) return;
      if (b.hasAttribute("data-full")) {
        if (document.fullscreenElement) document.exitFullscreen();
        else section.requestFullscreen().catch(() => {});
        return;
      }
      const n = Number(b.dataset.step);
      step = n === 0 ? 0 : step + n;
      show();
    });
    const full = bar.querySelector("[data-full]");
    if (!section.requestFullscreen) full.hidden = true;
    document.addEventListener("fullscreenchange", () => {
      full.textContent = document.fullscreenElement ? "Exit full screen" : "Full screen";
    });
    // Arrow keys change the week, for a teacher at the projector.
    document.addEventListener("keydown", ev => {
      if (ev.altKey || ev.ctrlKey || ev.metaKey || /^(INPUT|TEXTAREA|SELECT)$/.test(ev.target.tagName)) return;
      if (ev.key === "ArrowLeft" || ev.key === "ArrowRight") {
        step += ev.key === "ArrowLeft" ? -1 : 1;
        show();
      }
    });
    show();
  }
}
