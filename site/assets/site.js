// Reading works without this. It adds the arrow keys and remembers the reader's place.
const root = new URL(document.documentElement.dataset.root, location.href);
const key = `unsong-place:${root.pathname}`;

function savePlace(place, hash = location.hash) {
  try {
    localStorage.setItem(key, JSON.stringify({place, path: location.pathname.slice(root.pathname.length) + hash}));
  } catch { /* Storage can be turned off. */ }
}

const {place} = document.body.dataset;
if (place && !document.querySelector("[data-page]")) savePlace(place);

// "Read" and "Continue" go to the page the reader was on. Without one, "Read" starts from the beginning.
async function resume() {
  const {place: name, path} = JSON.parse(localStorage.getItem(key)) ?? {};
  if (!path?.startsWith("read/")) return;
  const url = new URL(path, root);
  const links = [...document.querySelectorAll("[data-resume], [data-continue]")];
  const starts = links.map(link => link.href);
  for (const link of links) {
    link.href = url;
    link.hidden = false;
    const label = link.querySelector("[data-place-name]");
    if (label) label.textContent = name;
  }
  // The page is gone if its issue has become shorter.
  if (place || (await fetch(url, {method: "HEAD"})).status !== 404) return;
  localStorage.removeItem(key);
  links.forEach((link, index) => {
    link.href = starts[index];
    if ("continue" in link.dataset) link.hidden = true;
  });
}
resume().catch(() => { /* Storage can be turned off, and the network can fail. */ });

// In an issue that scrolls, keep the address and the saved place on the page being read.
const pages = document.querySelectorAll("[data-page]");
if (pages.length) {
  const observer = new IntersectionObserver(entries => {
    for (const {target, isIntersecting} of entries) {
      if (!isIntersecting) continue;
      const hash = `#${target.id}`;
      if (location.hash !== hash) history.replaceState(null, "", hash);
      savePlace(target.dataset.page, hash);
      for (const other of document.querySelectorAll("[data-pages] a")) {
        if (other.hash === hash) other.setAttribute("aria-current", "page");
        else other.removeAttribute("aria-current");
      }
    }
  }, {rootMargin: "-45% 0px -55% 0px"});
  for (const page of pages) observer.observe(page);
}

addEventListener("keydown", event => {
  if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
  const rel = {ArrowLeft: "prev", ArrowRight: "next"}[event.key];
  // While zoomed in, the arrow keys have to move around the page.
  const zoomed = visualViewport?.scale > 1.01 || document.documentElement.scrollWidth > innerWidth + 1;
  if (!rel || zoomed) return;
  // In an issue that scrolls, they go to the next page there until it runs out.
  const tops = [...pages].map(page => Math.round(page.getBoundingClientRect().top));
  const index = rel === "next" ? tops.findIndex(top => top > 20) : tops.findLastIndex(top => top < -20);
  if (index >= 0) { event.preventDefault(); pages[index].scrollIntoView(); return; }
  const target = document.querySelector(`a[rel=${rel}]`);
  if (target) { event.preventDefault(); location.href = target.href; }
});
