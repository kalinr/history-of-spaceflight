// Spaceflight in your calendar (scripts/calendar_feed.py; PLAN, Phase 8): Copy buttons for the
// feed addresses, and the "build your own" form, which writes a one-time .ics in the browser
// from the JSON embedded in the page. Each event: id, y m d (date), t (title), v (teaser),
// h (threads), c (countries), o (outputs it's in). escape(), fold(), summary() and description()
// must match scripts/calendar_feed.py.
{
  // ---------------------------------------------------------------- Copy buttons
  for (const btn of document.querySelectorAll("[data-copy]")) {
    const input = btn.parentElement.querySelector("input");
    if (!input || !navigator.clipboard) continue;
    btn.hidden = false;
    btn.addEventListener("click", () => {
      navigator.clipboard.writeText(input.value).then(() => {
        btn.textContent = "Copied";
        setTimeout(() => { btn.textContent = "Copy"; }, 2000);
      }, () => { input.select(); });
    });
    input.addEventListener("focus", () => input.select());
  }

  // ---------------------------------------------------------------- iCalendar text (RFC 5545)
  const escape = t => String(t).replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,")
                                .replace(/\r\n/g, "\n").replace(/\n/g, "\\n");
  const enc = new TextEncoder();
  function fold(line) {
    // At 75 octets, continuations starting with a space, never inside a character.
    const out = [];
    let cur = "", size = 0;
    for (const ch of line) {
      const n = enc.encode(ch).length;
      if (size + n > (out.length ? 74 : 75)) { out.push(cur); cur = ""; size = 0; }
      cur += ch; size += n;
    }
    out.push(cur);
    return out.join("\r\n ");
  }
  const ymd = (y, m, d) => {
    const x = new Date(Date.UTC(2000, m - 1, d));
    x.setUTCFullYear(y);
    return x;
  };
  const fmt = x => String(x.getUTCFullYear()).padStart(4, "0") + String(x.getUTCMonth() + 1).padStart(2, "0")
                   + String(x.getUTCDate()).padStart(2, "0");

  const summary = e => `${e.y}: ${e.t}`;                // the year first: no "N years ago"
  const description = e => `${e.v}\n\n${e.a}`;          // the teaser, then the page (Google ignores URL:)

  function calendarText(name, about, url, events, host, info) {
    const lines = ["BEGIN:VCALENDAR", "VERSION:2.0", `PRODID:${info.prodid}`, "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
                   `X-WR-CALNAME:${escape(name)}`, `NAME:${escape(name)}`,
                   `X-WR-CALDESC:${escape(about)}`, `DESCRIPTION:${escape(about)}`, `URL:${url}`];
    // When the file was made, so importing a newer download over an older one updates its events.
    const stamp = new Date().toISOString().replace(/[-:]|\.\d+/g, "");
    for (const e of events) {
      const start = ymd(e.y, e.m, e.d);
      const end = new Date(start); end.setUTCDate(end.getUTCDate() + 1);
      const rule = e.m === 2 && e.d === 29 ? "FREQ=YEARLY;BYMONTH=2;BYMONTHDAY=-1" : "FREQ=YEARLY";
      lines.push("BEGIN:VEVENT", `UID:${e.id}@${host}`, `DTSTAMP:${stamp}`, `LAST-MODIFIED:${stamp}`,
                 `DTSTART;VALUE=DATE:${fmt(start)}`, `DTEND;VALUE=DATE:${fmt(end)}`, `RRULE:${rule}`,
                 `SUMMARY:${escape(summary(e))}`, `DESCRIPTION:${escape(description(e))}`, `URL:${e.a}`,
                 "TRANSP:TRANSPARENT", "END:VEVENT");
    }
    lines.push("END:VCALENDAR");
    return lines.map(l => fold(l) + "\r\n").join("");
  }

  // ---------------------------------------------------------------- the builder
  const dataEl = document.getElementById("cal-data");
  const form = document.getElementById("cal-builder");
  if (dataEl && form) {
    const info = JSON.parse(dataEl.textContent);
    const events = info.events;
    for (const e of events) {
      e.a = info.base + e.id + "/";                       // its page, for the calendar
      e.u = info.rel + e.id + "/" + info.ix;              // its page, from here
    }
    const chosen = new Set();
    const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    const MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July", "August",
                         "September", "October", "November", "December"];
    const href = u => (location.protocol === "file:" && u.endsWith("/")) ? u + "index.html" : u;
    const make = (tag, props = {}, kids = []) => {
      const el = Object.assign(document.createElement(tag), props);
      el.append(...kids);
      return el;
    };
    // Accents and case don't matter when finding an event (Gürragchaa, Tereshkova).
    const plain = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

    // Group checkboxes: threads (h) and countries (c). Each is a bulk toggle; its state is worked
    // out from the events chosen (ticked when all are, a dash when some are).
    const groups = [];
    for (const [key, list] of [["h", info.threads], ["c", info.countries]]) {
      const box = form.querySelector(`[data-group="${key}"]`);
      for (const [id, name] of list) {
        const members = events.filter(e => e[key].includes(id)).map(e => e.id);
        const input = make("input", { type: "checkbox" });
        input.addEventListener("change", () => {
          for (const m of members) input.checked ? chosen.add(m) : chosen.delete(m);
          refresh();
        });
        box.append(make("label", { className: "check" }, [input, make("span", {}, [name, " ", make("span", { className: "n", textContent: members.length })])]));
        groups.push({ input, members });
      }
    }

    // Every event, by decade.
    const list = form.querySelector(".cal-list");
    const rows = [];
    let decade = null, section = null;
    for (const e of events) {
      const label = e.y < 1945 ? "Before 1945" : `${Math.floor(e.y / 10) * 10}s`;
      if (label !== decade) {
        decade = label;
        section = make("div", { className: "cal-decade" }, [make("h4", { textContent: label })]);
        list.append(section);
      }
      const input = make("input", { type: "checkbox", value: e.id });
      input.addEventListener("change", () => { input.checked ? chosen.add(e.id) : chosen.delete(e.id); refresh(); });
      // The title ticks the box; the small arrow after it opens the event's page in a new tab.
      const open = make("a", { href: href(e.u), target: "_blank", rel: "noopener", className: "cal-open",
                               textContent: "↗", title: "Open its page", ariaLabel: `Open the page: ${e.t}` });
      const row = make("div", { className: "cal-row" }, [
        make("label", { className: "check" }, [input, make("span", {}, [
          make("time", { textContent: `${e.d} ${MONTHS[e.m - 1]} ${e.y}` }), " ", e.t])]), open]);
      section.append(row);
      rows.push({ e, input, row, section, text: plain(`${e.t} ${e.y}`) });
    }

    const filter = form.querySelector(".cal-filter input");
    filter.addEventListener("input", () => {
      const q = plain(filter.value.trim());
      for (const r of rows) r.row.hidden = !!q && !q.split(/\s+/).every(w => r.text.includes(w));
      for (const s of list.querySelectorAll(".cal-decade")) s.hidden = !s.querySelector(".cal-row:not([hidden])");
    });

    for (const btn of form.querySelectorAll("[data-start]")) {
      btn.addEventListener("click", () => {
        chosen.clear();
        const out = btn.dataset.start;
        if (out) for (const e of events) if (e.o.includes(out)) chosen.add(e.id);
        refresh();
      });
    }

    const count = form.querySelector(".cal-count");
    const submit = form.querySelector("[type=submit]");
    const nameInput = form.querySelector(".cal-name input");
    function refresh() {
      for (const r of rows) r.input.checked = chosen.has(r.e.id);
      for (const g of groups) {
        const n = g.members.filter(m => chosen.has(m)).length;
        g.input.checked = n > 0 && n === g.members.length;
        g.input.indeterminate = n > 0 && n < g.members.length;
      }
      const picked = events.filter(e => chosen.has(e.id));
      const days = new Set(picked.map(e => `${e.m}-${e.d}`)).size;
      count.textContent = picked.length
        ? `${picked.length} ${picked.length === 1 ? "event" : "events"} chosen, on ${days} ${days === 1 ? "day" : "days"} of the year.`
        : "Nothing chosen yet: tick a thread, a country or single events, or start from one of the two sets.";
      submit.disabled = !picked.length;
    }

    form.addEventListener("submit", ev => {
      ev.preventDefault();
      const picked = events.filter(e => chosen.has(e.id));
      if (!picked.length) return;
      const name = nameInput.value.trim() || nameInput.defaultValue;
      const now = new Date();                              // the reader's own date, not UTC's
      const today = `${now.getDate()} ${MONTHS_LONG[now.getMonth()]} ${now.getFullYear()}`;
      const about = `${picked.length} anniversaries picked from the History of Spaceflight timeline on ${today}. `
        + `A one-time copy: it won't update. To make a new one, or to subscribe to a calendar that keeps itself current: ${info.page}`;
      const text = calendarText(name, about, info.page, picked, info.host, info);
      const file = (plain(name).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "spaceflight-anniversaries") + ".ics";
      const url = URL.createObjectURL(new Blob([text], { type: "text/calendar;charset=utf-8" }));
      const a = make("a", { href: url, download: file });
      document.body.append(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 10000);
    });

    form.hidden = false;
    refresh();
  }
}
