(() => {
  if (location.protocol === "file:") {
    const workbookLink = document.querySelector("[data-local-workbook]");
    if (workbookLink) workbookLink.href = workbookLink.dataset.localWorkbook;
  }
  const {groups, sources, popupSources, archiveLinks} = JSON.parse(document.getElementById("stock-evidence").textContent);
  const panel = document.getElementById("source-panel");
  const heading = document.getElementById("source-heading");
  const subheading = document.getElementById("source-subheading");
  const body = panel.querySelector(".panel-body");
  const close = panel.querySelector(".close-panel");
  const format = new Intl.NumberFormat("zh-CN", {minimumFractionDigits: 1, maximumFractionDigits: 1});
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
  function sourceArticle(id, batch, presentation, sourceOverride) {
    const s = sourceOverride ?? sources[id];
    const article = node("article");
    article.dataset.sourceUrl = s.url;
    const location = presentation?.location ?? s.displayLocation ?? [s.publisher, s.date, s.location].join(" · ");
    if (s.sourceLabel) {
      const introduction = node("p");
      introduction.className = "popup-source";
      introduction.append(externalLink(s.sourceLabel, s.titleUrl ?? s.url));
      article.append(introduction);
    }
    if (!s.hideTitleLink) article.append(externalLink(s.title, s.titleUrl ?? s.url));
    article.append(node("small", location));
    for (const p of presentation?.passages ?? s.passages) {
      if (!p.batches || p.batches.includes(batch)) {
        if (p.paragraph || p.label) {
          const paragraphUrl = new URL(p.url ?? s.url);
          if (!p.url) paragraphUrl.hash = ":~:text=" + encodeURIComponent(p.text).replace(/-/g, "%2D");
          const label = node("p");
          label.append(externalLink(p.label ?? "官方公告·" + p.paragraph, paragraphUrl.href));
          article.append(label);
        }
        const excerpt = node("blockquote", p.text);
        excerpt.lang = p.lang ?? "en";
        article.append(excerpt);
      }
    }
    if (!s.hideIndexedLink && s.indexedUrl !== s.url) article.append(externalLink(s.indexedLabel ?? "底稿收录的完整文件", s.indexedUrl));
    return article;
  }
  function linkArchive(article) {
    const url = article.dataset.sourceUrl ?? article.querySelector("a")?.getAttribute("href");
    if (archiveLinks[url]) {
      const index = node("small");
      index.append(externalLink("信源资料索引", "sources/index.html#" + encodeURIComponent(archiveLinks[url])));
      article.append(index);
    }
  }
  function sourceLine(id, announcement) {
    const source = popupSources[id];
    announcement = announcement ?? source.announcement;
    const line = node("span");
    line.className = "popup-source";
    if (!announcement) line.append(source.month + " · " + source.publisher + " · ");
    line.append(externalLink(announcement ?? source.label, source.url));
    return line;
  }
  function render(key) {
    const [metric, year, grade] = key.split("/");
    const rows = groups[key];
    const total = rows.reduce((n, row) => n + row.value, 0);
    heading.textContent = key === "芯片/2026/D"
      ? year + " 年 · 新增算力芯片 · " + format.format(total) + " " + rows[0].unit
      : year + " 年 · " + metric + " · " + grade + " " + grades[grade] + " · " + format.format(total) + " " + rows[0].unit;
    subheading.textContent = key === "芯片/2026/D" ? "预测数据" : "规模为项目中档估算";
    const panelHeading = rows[0].panelHeading;
    if (panelHeading) {
      heading.textContent = panelHeading.title.replace("{quantity}", format.format(total) + " " + rows[0].unit);
      subheading.textContent = panelHeading.subtitle;
    }
    body.replaceChildren();
    for (const row of rows) {
      const detail = node("details");
      detail.className = "popup-entry";
      const summary = node("summary");
      const lines = node("span");
      lines.className = "popup-lines";
      const [primary, ...others] = row.sources;
      const {chipBatch} = popupSources[primary];
      const presentation = row.presentation ?? (metric === "芯片" && chipBatch?.name === row.name ? chipBatch : null);
      const quantity = format.format(row.value) + " " + row.unit;
      const caption = presentation?.caption.replace("{quantity}", quantity) ?? row.caption + " · " + quantity;
      const name = node("span", caption);
      name.className = "popup-name";
      lines.append(name, sourceLine(primary, presentation?.announcement));
      summary.append(lines);
      detail.append(summary);
      const site = presentation?.site ?? (row.site && "园区 · " + row.site);
      if (site) detail.append(node("p", site));
      detail.append(sourceArticle(primary, row.name, presentation, row.sourceOverrides?.[primary]));
      if (others.length) {
        const more = node("details");
        more.append(node("summary", "其他依据（" + others.length + "）"));
        for (const [index, id] of others.entries()) {
          const article = sourceArticle(id, row.name, undefined, row.sourceOverrides?.[id]);
          article.className = "secondary-source";
          const number = node("span", String.fromCodePoint(0x2460 + index) + " ");
          number.className = "evidence-number";
          article.firstElementChild.prepend(number);
          more.append(article);
        }
        detail.append(more);
      }
      if (row.analysis) {
        detail.append(node("p", row.analysis.summary));
        if (row.analysis.formula) {
          const formula = node("details");
          formula.append(node("summary", "折算公式"), ...row.analysis.formula.split("\n").map(line => node("p", line)));
          detail.append(formula);
        }
      } else {
        detail.append(node("p", "研究采用 · " + row.reason));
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
        heading.textContent = trigger.getAttribute("aria-label").replace(/，查看依据$/, "");
        body.replaceChildren(document.getElementById(trigger.dataset.proof).content.cloneNode(true));
        const mainSource = body.firstElementChild;
        if (mainSource?.classList.contains("popup-source")) subheading.replaceChildren(mainSource);
        else subheading.textContent = "按批次列示规模与主要来源";
        for (const a of panel.querySelectorAll("a")) {
          a.target = "_blank";
          a.rel = "noopener noreferrer";
        }
        body.scrollTop = 0;
      } else {
        render(trigger.dataset.group);
      }
      for (const article of body.querySelectorAll("article")) linkArchive(article);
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
