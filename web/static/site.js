// History of Spaceflight: small progressive enhancements. Every page works without this.
{
  // 1. Timeline: underline the decade you're reading in the sticky decade bar.
  const links = new Map(
    [...document.querySelectorAll(".decades a[data-decade]")].map(a => [a.dataset.decade, a]));
  const sections = document.querySelectorAll(".timeline .decade");
  if (links.size && sections.length && "IntersectionObserver" in window) {
    const visible = new Set();
    const mark = () => {
      // the first decade (in page order) that has any part in the reading band
      const current = [...sections].find(s => visible.has(s));
      for (const a of links.values()) a.removeAttribute("aria-current");
      const a = current && links.get(current.id.slice(1));
      if (a) {
        a.setAttribute("aria-current", "true");
        a.scrollIntoView({ block: "nearest", inline: "nearest" });
      }
    };
    const watcher = new IntersectionObserver(entries => {
      for (const e of entries) (e.isIntersecting ? visible.add(e.target) : visible.delete(e.target));
      mark();
    }, { rootMargin: "-80px 0px -55% 0px" });
    sections.forEach(s => watcher.observe(s));
  }

  // 2. Pictures that can't load here (an original host that blocks this page, or a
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
