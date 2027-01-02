// Reading positions stay in this browser, independently of traffic statistics.
(() => {
  const header = document.getElementById("title-block-header");
  if (!header || header.closest(".book-contents")) return;
  const english = document.documentElement.lang.startsWith("en");
  const prefix = "book.position:";
  const path = location.pathname;
  const headings = [...document.querySelectorAll("h2[id],h3[id],h4[id],h5[id],h6[id]")];
  const anchor = h => h.querySelector('.heading-anchor[id^="xref-"]')?.id || h.id;
  const title = h => h.textContent.trim().replace(/\s+/g, " ");

  function read(url) {
    try {
      const item = JSON.parse(localStorage.getItem(prefix + url));
      if (item && typeof item.id === "string" && typeof item.label === "string" &&
          Number.isFinite(item.time) && Number.isInteger(item.block) && item.block >= 0 &&
          item.offset >= 0 && item.offset <= 1) return item;
    } catch { /* Browsing without storage still works. */ }
  }

  const line = document.createElement("span");
  line.style.display = "block";
  line.style.paddingInline = "1.4rem 2.5rem";
  line.className = "book-resume";
  line.style.overflowWrap = "anywhere";
  function show() {
    line.remove();
    const saved = read(path);
    if (!saved) return;
    // The contents list may stop at chapters. Find the nearest listed ancestor.
    const h = document.getElementById(saved.id)?.closest("h2,h3,h4,h5,h6");
    let entry, depth = 7;
    for (let i = headings.indexOf(h); i >= 0; i--) {
      const level = Number(headings[i].tagName[1]);
      if (level >= depth) continue;
      depth = level;
      entry = document.getElementById("toc-" + headings[i].id);
      if (entry?.closest("#TOC")) break;
    }
    if (!entry?.closest("#TOC")) return;
    const link = document.createElement("a");
    link.href = path + "#" + encodeURIComponent(saved.id);
    link.textContent = (english ? "Continue reading · " : "이어 읽기 · ") + saved.label;
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      history.pushState(null, "", link.href);
      restore(saved);
    });
    line.replaceChildren(link);
    entry.after(line);
  }

  function restore(saved) {
    const h = document.getElementById(saved.id)?.closest("h2,h3,h4,h5,h6");
    if (!h) return;
    let target = h;
    for (let n = 0; n < saved.block; n++) {
      const next = target.nextElementSibling;
      if (!next || next.matches("h1,h2,h3,h4,h5,h6")) {
        target = h;
        break;
      }
      target = next;
    }
    if (!target.getClientRects().length) target = h;
    if (!target.hasAttribute("tabindex")) {
      target.setAttribute("tabindex", "-1");
      target.addEventListener("blur", () => target.removeAttribute("tabindex"), {once: true});
    }
    target.focus({preventScroll: true});
    const rect = target.getBoundingClientRect();
    window.scrollBy(0, rect.top + rect.height * saved.offset - 16);
  }

  show();
  window.addEventListener("pageshow", e => { if (e.persisted) show(); });
  if (!headings.length) return;

  let timer, dirty = false;
  function save() {
    clearTimeout(timer);
    if (!dirty) return;
    dirty = false;
    // The title and long contents list must never replace a saved reading position.
    let lo = 0, hi = headings.length;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (headings[mid].getBoundingClientRect().top <= 24) lo = mid + 1;
      else hi = mid;
    }
    const h = headings[lo - 1];
    if (!h) {
      if (window.scrollY < 2 && !document.hidden) show();
      return;
    }
    let block = 0, target = h;
    for (let n = h.nextElementSibling; n && !n.matches("h1,h2,h3,h4,h5,h6"); n = n.nextElementSibling) {
      if (n.getBoundingClientRect().top > 16) break;
      target = n;
      block++;
    }
    const rect = target.getBoundingClientRect();
    const offset = Math.max(0, Math.min(1, (16 - rect.top) / (rect.height || 1)));
    try {
      localStorage.setItem(prefix + path, JSON.stringify({
        id: anchor(h), label: title(h), block, offset, time: Date.now()
      }));
    } catch { /* Storage is optional. */ }
  }
  window.addEventListener("scroll", () => {
    if (document.hidden) return;
    dirty = true;
    clearTimeout(timer);
    timer = setTimeout(save, 600);
  }, {passive: true});
  document.addEventListener("visibilitychange", () => { if (document.hidden) save(); });
  window.addEventListener("pagehide", save);
})();
