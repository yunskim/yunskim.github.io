// Reading positions stay in this browser, independently of traffic statistics.
(() => {
  const header = document.getElementById("title-block-header");
  if (!header) return;
  const english = document.documentElement.lang.startsWith("en");
  const home = !!header.closest(".book-contents");
  const prefix = "book.position:";
  const pending = "book.resumeTarget";
  const path = location.pathname;
  const headings = home ? [] : [...document.querySelectorAll("h2[id],h3[id],h4[id],h5[id],h6[id]")];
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

  const line = document.createElement("p");
  line.className = "book-resume";
  line.style.overflowWrap = "anywhere";
  function show() {
    line.remove();
    // Restrict destinations to the actual contents of this edition.
    const paths = home ? [...document.links].map(a => new URL(a.href))
      .filter(u => u.origin === location.origin &&
        u.pathname.startsWith(english ? "/en/" : "/ko/") &&
        /\/(volumes\/[\w-]+|full)\.html$/.test(u.pathname)).map(u => u.pathname) : [path];
    let saved, url;
    for (const candidate of new Set(paths)) {
      const item = read(candidate);
      if (item && (!saved || item.time > saved.time)) {
        saved = item;
        url = candidate;
      }
    }
    if (!saved || (!home && !document.getElementById(saved.id))) return;
    const link = document.createElement("a");
    link.href = url + "#" + encodeURIComponent(saved.id);
    link.textContent = (english ? "Continue reading · " : "이어 읽기 · ") + saved.label;
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      if (home) {
        try { sessionStorage.setItem(pending, JSON.stringify({href: link.href, saved})); } catch {}
      } else {
        event.preventDefault();
        history.pushState(null, "", link.href);
        restore(saved);
      }
    });
    line.replaceChildren(link);
    // Both contents pages end their shared navigation with a top-level nav.
    const navigation = home && header.parentElement.querySelector(":scope > nav");
    (navigation || header).after(line);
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

  // Only the explicit contents link requests a finer position than a normal fragment.
  let restoring = false;
  try {
    const intent = JSON.parse(sessionStorage.getItem(pending));
    sessionStorage.removeItem(pending);
    if (intent?.href === location.href && intent.saved?.id === read(path)?.id) {
      restoring = true;
      const cancel = () => { restoring = false; };
      for (const type of ["wheel", "touchstart", "pointerdown", "keydown", "hashchange"])
        window.addEventListener(type, cancel, {once: true, passive: true});
      window.addEventListener("load", async () => {
        await document.fonts.ready;
        // WebKit can still perform its initial fragment jump after load.
        requestAnimationFrame(() => requestAnimationFrame(() => {
          if (restoring) restore(intent.saved);
          restoring = false;
        }));
      }, {once: true});
    }
  } catch { /* The regular fragment remains usable. */ }

  let timer, dirty = false;
  function save() {
    clearTimeout(timer);
    if (!dirty || restoring) return;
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
    if (document.hidden || restoring) return;
    dirty = true;
    clearTimeout(timer);
    timer = setTimeout(save, 600);
  }, {passive: true});
  document.addEventListener("visibilitychange", () => { if (document.hidden) save(); });
  window.addEventListener("pagehide", save);
})();
