(() => {
  const {groups, sources, books} = JSON.parse(document.getElementById("stock-evidence").textContent);
  const panel = document.getElementById("source-panel");
  const heading = document.getElementById("source-heading");
  const body = panel.querySelector(".panel-body");
  const close = panel.querySelector(".close-panel");
  const format = new Intl.NumberFormat("zh-CN", {maximumFractionDigits: 4});
  const grades = {A: "直接核实", B: "较强依据", C: "有据测算", D: "情景推测"};
  let active = null;
  let pinned = false;
  let timer;

  function node(tag, content) {
    const el = document.createElement(tag);
    if (content !== undefined) el.textContent = content;
    return el;
  }
  function externalLink(title, url) {
    const link = node("a", title + " ↗");
    link.href = url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    return link;
  }
  function sourceArticle(id, batch) {
    const s = sources[id];
    const article = node("article");
    article.append(externalLink(s.title, s.url), node("small", [s.publisher, s.date, s.location].join(" · ")));
    for (const p of s.passages) {
      if (!p.batches || p.batches.includes(batch)) {
        const excerpt = node("blockquote", p.text);
        excerpt.lang = "en";
        article.append(excerpt);
      }
    }
    if (s.indexedUrl !== s.url) article.append(externalLink("底稿收录的完整文件", s.indexedUrl));
    return article;
  }
  function render(key) {
    const [metric, year, grade] = key.split("/");
    const rows = groups[key];
    const total = rows.reduce((n, row) => n + row.value, 0);
    heading.textContent = year + " 年 · " + metric + " · " + grade + " " + grades[grade] + " · " + format.format(total) + " " + rows[0].unit;
    body.replaceChildren();
    for (const [index, row] of rows.entries()) {
      const detail = node("details");
      detail.open = index === 0;
      detail.append(node("summary", row.name + " · " + format.format(row.value) + " " + row.unit));
      const refs = [...row.sources];
      // Put the disclosure closest to the adopted number above the supporting context.
      const primary = {"Barber Lake": year === "2026" ? "SR2_06" : "G24", "Abernathy": "G20",
        "TPU 容量扣除具名园区后的余额": "G01", "Colossus 1 客户份额": "H28",
        "Monarch 专属 Rubin 批次": "H07"}[row.name];
      if (primary && refs.includes(primary)) refs.unshift(...refs.splice(refs.indexOf(primary), 1));
      detail.append(sourceArticle(refs[0], row.name), node("p", "研究采用 · " + row.reason),
        node("small", "底稿位置 · " + row.cell));
      for (const [prefix, url] of Object.entries(books)) {
        if (row.cell.includes(prefix + "·")) detail.append(externalLink(prefix + "表", url), " ");
      }
      if (refs.length > 1) {
        const more = node("details");
        more.append(node("summary", "其他依据（" + (refs.length - 1) + "）"));
        for (const id of refs.slice(1)) more.append(sourceArticle(id, row.name));
        detail.append(more);
      }
      body.append(detail);
    }
    body.scrollTop = 0;
  }
  function position() {
    if (!active) return;
    const rect = active.getBoundingClientRect();
    const width = document.documentElement.clientWidth;
    const height = window.innerHeight;
    const gap = 6;
    let x = rect.right + gap;
    if (x + panel.offsetWidth > width - 8) x = rect.left - panel.offsetWidth - gap;
    panel.style.left = Math.max(8, Math.min(x, width - panel.offsetWidth - 8)) + "px";
    const y = width <= 600 ? height - panel.offsetHeight - 8 :
      Math.min(Math.max(8, rect.top + rect.height / 2 - 45), height - panel.offsetHeight - 8);
    panel.style.top = Math.max(8, y) + "px";
  }
  function hide(restoreFocus = false) {
    clearTimeout(timer);
    if (active) active.setAttribute("aria-expanded", "false");
    const previous = active;
    active = null;
    pinned = false;
    panel.hidden = true;
    if (restoreFocus && previous) previous.focus({preventScroll: true});
  }
  function show(trigger, pin) {
    clearTimeout(timer);
    if (!pin && pinned) return;
    if (active !== trigger) {
      if (active) active.setAttribute("aria-expanded", "false");
      active = trigger;
      if (trigger.dataset.proof) {
        heading.textContent = trigger.getAttribute("aria-label");
        body.replaceChildren(document.getElementById(trigger.dataset.proof).content.cloneNode(true));
        for (const a of body.querySelectorAll("a")) {
          a.target = "_blank";
          a.rel = "noopener noreferrer";
        }
        body.scrollTop = 0;
      } else {
        render(trigger.dataset.group);
      }
    }
    pinned = pin || pinned;
    trigger.setAttribute("aria-expanded", "true");
    panel.hidden = false;
    position();
  }
  function leave() {
    clearTimeout(timer);
    if (!pinned) timer = setTimeout(() => hide(), 400);
  }

  // The table provides larger tap targets for very thin chart segments.
  for (const [id, metric] of [["chips", "芯片"], ["capacity", "容量"]]) {
    const table = document.getElementById(id).querySelector("table");
    for (const row of table.tBodies[0].rows) {
      for (const [i, grade] of Object.keys(grades).entries()) {
        const cell = row.cells[i + 1];
        const key = [metric, row.cells[0].textContent, grade].join("/");
        if (!groups[key]) continue;
        const button = node("button", cell.textContent);
        button.type = "button";
        button.className = "grade-value";
        button.dataset.group = key;
        button.setAttribute("aria-label", key + " · " + cell.textContent + " " + groups[key][0].unit + "，查看证据");
        button.setAttribute("aria-haspopup", "dialog");
        button.setAttribute("aria-controls", panel.id);
        button.setAttribute("aria-expanded", "false");
        cell.replaceChildren(button);
      }
    }
  }
  for (const trigger of document.querySelectorAll("[data-group],[data-proof]")) {
    trigger.addEventListener("pointerenter", e => { if (e.pointerType !== "touch") show(trigger, false); });
    trigger.addEventListener("pointerleave", leave);
    trigger.addEventListener("click", e => {
      show(trigger, true);
      if (e.detail === 0) close.focus();
    });
  }
  panel.addEventListener("pointerenter", () => clearTimeout(timer));
  panel.addEventListener("pointerleave", leave);
  panel.addEventListener("pointerdown", () => { clearTimeout(timer); pinned = true; });
  panel.addEventListener("focusin", () => { clearTimeout(timer); pinned = true; });
  close.addEventListener("click", () => hide(true));
  document.addEventListener("keydown", e => { if (e.key === "Escape" && active) hide(true); });
  document.addEventListener("pointerdown", e => {
    if (active && !panel.contains(e.target) && !e.target.closest("[data-group],[data-proof]")) hide();
  });
  window.addEventListener("resize", position);
  window.addEventListener("scroll", position, {passive: true});
  new ResizeObserver(position).observe(panel);
})();
