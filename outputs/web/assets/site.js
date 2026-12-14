// History of Spaceflight: small progressive enhancements. Every page works without this.
{
  // 1. Timeline: underline the decade you're reading in the sticky decade bar.
  const links = new Map(
    [...document.querySelectorAll(".decades a[data-decade]")].map(a => [a.dataset.decade, a]));
  const sections = document.querySelectorAll(".timeline .decade");
  const bar = document.querySelector(".decades .wrap");
  if (links.size && sections.length && bar && "IntersectionObserver" in window) {
    const visible = new Set();
    let shown = null;
    const mark = () => {
      // the first decade (in page order) that has any part in the reading band
      const current = [...sections].find(s => visible.has(s));
      const a = current && links.get(current.id.slice(1));
      if (!a || a === shown) return;          // only touch the bar when the decade changes
      if (shown) shown.removeAttribute("aria-current");
      a.setAttribute("aria-current", "true");
      shown = a;
      // On narrow screens the bar scrolls sideways: bring the current decade into it.
      // Scroll only the bar itself. (scrollIntoView would also scroll the window to
      // "reveal" a link inside a sticky element, which fights the reader's own scrolling.)
      const left = a.offsetLeft - bar.offsetLeft, right = left + a.offsetWidth;
      if (left < bar.scrollLeft || right > bar.scrollLeft + bar.clientWidth) {
        bar.scrollLeft = left - 16;
      }
    };
    const watcher = new IntersectionObserver(entries => {
      for (const e of entries) (e.isIntersecting ? visible.add(e.target) : visible.delete(e.target));
      mark();
    }, { rootMargin: "-80px 0px -55% 0px" });
    sections.forEach(s => watcher.observe(s));
  }

  // 2. Opened straight from disk (file://), a link to a folder shows the folder listing
  //    instead of its index.html, because there's no web server to pick the index page.
  //    Point folder links at index.html explicitly, so a downloaded copy browses like
  //    the real site. On the web nothing changes, and URLs stay clean (/spaceflight/<id>/).
  if (location.protocol === "file:") {
    for (const a of document.querySelectorAll("a[href]")) {
      const href = a.getAttribute("href");
      if (/^[a-z][a-z0-9+.-]*:/i.test(href) || href.startsWith("#")) continue;
      const [path, hash] = href.split("#");
      if (path.endsWith("/")) a.setAttribute("href", path + "index.html" + (hash ? "#" + hash : ""));
    }
  }

  // 3. Pictures that can't load here (an original host that blocks this page, or a
  //    private preview that can't reach other sites) get a plain note and a link.
  const missing = img => {
    const fig = img.closest(".pic");
    if (!fig || fig.classList.contains("missing")) return;
    fig.classList.add("missing");
    const frame = fig.querySelector(".frame");
    if (frame) frame.append("This picture can’t be shown here. Open the original.");
  };
  for (const img of document.querySelectorAll(".pic img")) {
    if (img.complete && img.naturalWidth === 0 && img.getAttribute("src")) missing(img);
    else img.addEventListener("error", () => missing(img), { once: true });
  }
}
