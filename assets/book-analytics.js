// Umami's /api/send format. Count a document once, then numbered readings as events.
(() => {
  "use strict";
  if (location.origin !== "https://yunskim.github.io" || window.top !== window ||
      navigator.doNotTrack === "1" || navigator.globalPrivacyControl) return;

  const query = new URLSearchParams(location.search);
  const preference = query.get("analytics");
  try {
    if (preference === "off") localStorage.setItem("book.analyticsOff", "1");
    if (preference === "on") localStorage.removeItem("book.analyticsOff");
    if (localStorage.getItem("book.analyticsOff")) return;
  } catch { if (preference === "off") return; }

  const website = "ac795cd7-a514-4d73-a7cc-b1e914d9ea45";
  const endpoint = "https://tw-oracle.tailee70d7.ts.net:10000/api/send";
  const edition = document.documentElement.lang.toUpperCase();
  const url = location.pathname;
  const ref = /^https?:\/\//.test(document.referrer) ? new URL(document.referrer) : null;
  const internal = ref?.origin === location.origin;
  const fromReddit = /(^|\.)(reddit\.com|redd\.it)$/i.test(ref?.hostname || "") ||
    query.get("utm_source")?.toLowerCase() === "reddit";

  function start() {
    if (document.visibilityState !== "visible") return;
    document.removeEventListener("visibilitychange", start);
    // Keep only a short-lived source flag in this tab, never a visitor identifier.
    let reddit = fromReddit;
    try {
      const key = "book.redditUntil";
      if (fromReddit) sessionStorage.setItem(key, String(Date.now() + 30 * 60_000));
      else if (internal) reddit = Number(sessionStorage.getItem(key)) > Date.now();
      else sessionStorage.removeItem(key);
    } catch { /* Storage is optional. */ }

    const base = {website, hostname: location.hostname, url, title: document.title,
      language: navigator.language, screen: screen.width + "x" + screen.height};
    if (ref && !internal) base.referrer = ref.origin + "/";
    if (reddit) base.tag = "reddit";
    function send(fields) {
      fetch(endpoint, {
        method: "POST", credentials: "omit", referrerPolicy: "origin", keepalive: true,
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({type: "event", payload: {...base, ...fields}}),
      }).catch(() => {}); // Reading must work even when the collector is blocked.
    }
    send({});
    if (!/^\/(ko|en)\/(volumes\/[\w-]+|full)\.html$/.test(url)) return;

    const marks = [];
    for (const h of document.querySelectorAll("h2,h3,h4,h5,h6")) {
      const text = h.textContent.trim();
      if (h.tagName === "H2") {
        marks.push({h}); // Do not attribute a part introduction to the previous chapter.
      } else if (h.tagName === "H3") {
        const chapter = text.match(/^(?:Chapter\s+)?(\d+[A-Z]*)(?:장|\.)/)?.[1];
        marks.push({h, chapter});
      } else {
        const section = text.match(/^(\d+[A-Z]*)(?:\.\d+[A-Z]*)+/);
        if (section) marks.push({h, chapter: section[1], section: section[0]});
      }
    }
    // Read live positions so fonts, images and opened sidenotes can change the layout.
    function current() {
      let lo = 0, hi = marks.length;
      while (lo < hi) {
        const mid = (lo + hi) >>> 1;
        if (marks[mid].h.getBoundingClientRect().top <= innerHeight / 3) lo = mid + 1;
        else hi = mid;
      }
      return marks[lo - 1];
    }

    const seen = new Set();
    let timer, pending;
    function assess() {
      const mark = document.visibilityState === "visible" ? current() : undefined;
      if (pending === mark) return;
      clearTimeout(timer);
      pending = mark;
      if (!mark?.chapter || seen.has(mark.section || mark.chapter)) return;
      timer = setTimeout(() => {
        pending = undefined;
        if (document.visibilityState !== "visible") return;
        if (current() !== mark) return assess();
        const {chapter, section} = mark;
        if (!seen.has(chapter)) {
          seen.add(chapter);
          send({name: edition + " Ch " + chapter, data: {edition, chapter}});
        }
        if (section && !seen.has(section)) {
          seen.add(section);
          send({name: edition + " § " + section, data: {edition, chapter, section}});
        }
      }, 3000);
    }
    for (const event of ["scroll", "resize", "hashchange", "pageshow", "load"]) {
      window.addEventListener(event, assess, {passive: true});
    }
    document.addEventListener("visibilitychange", assess);
    assess();
  }
  document.addEventListener("visibilitychange", start);
  start();
})();
