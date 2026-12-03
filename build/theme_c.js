// Look C: the route bar over the overview ("you are here" as the reader scrolls through Q0-Q4).
(() => {
  const main = document.getElementById("main");
  let cur = null;
  const update = () => {
    if (!cur || !cur.bar.isConnected) return;
    let n = 0; cur.qs.forEach((q, i) => { if (q.getBoundingClientRect().top < window.innerHeight * 0.4) n = i; });
    cur.btns.forEach((b, i) => { b.classList.toggle("here", i === n); b.classList.toggle("past", i < n); if (i === n) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current"); });
    cur.segs.forEach((s, i) => s.classList.toggle("past", i < n));
  };
  const build = () => {
    const spine = document.getElementById("spine");
    if (!spine || (spine.previousElementSibling && spine.previousElementSibling.classList.contains("route"))) return;
    const qs = [...spine.querySelectorAll(":scope > .q")];
    if (!qs.length) return;
    const bar = document.createElement("nav"); bar.className = "route"; bar.setAttribute("aria-label", "The questions, in order");
    const btns = [], segs = [];
    qs.forEach((q, i) => {
      const key = q.querySelector(".qkey").textContent.trim(); q.id = "q-" + key;
      if (i) { const s = document.createElement("span"); s.className = "seg"; bar.appendChild(s); segs.push(s); }
      const b = document.createElement("button"); b.type = "button";
      const title = q.querySelector("h2").textContent;
      b.innerHTML = "<i></i><span></span><span class=\"lbl\"></span>"; b.children[1].textContent = key; b.children[2].textContent = "You are here";
      b.title = title; b.setAttribute("aria-label", key + ": " + title);
      b.onclick = () => q.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
      bar.appendChild(b); btns.push(b);
    });
    spine.parentNode.insertBefore(bar, spine);
    cur = { bar, qs, btns, segs };
    update();
  };
  window.addEventListener("scroll", update, { passive: true });
  window.addEventListener("resize", update);
  new MutationObserver(build).observe(main, { childList: true, subtree: true });
  build();
})();
