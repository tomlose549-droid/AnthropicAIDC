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
  const pinnedPanels = new Map();
  let panelSequence = 0;
  let topLayer = 20;

  // Share an agreement only across the same batch and exact adopted quantity.
  const chipHistory = new Map();
  for (const [key, rows] of Object.entries(groups)) {
    const [metric, year] = key.split("/");
    if (metric !== "芯片") continue;
    for (const row of rows) {
      const identity = JSON.stringify([row.name, row.value]);
      const history = chipHistory.get(identity) ?? {firstYear: Number(year), agreementYear: Infinity};
      history.firstYear = Math.min(history.firstYear, Number(year));
      if (row.longTermAgreement && Number(year) < history.agreementYear) {
        history.agreement = row.longTermAgreement;
        history.agreementYear = Number(year);
      }
      chipHistory.set(identity, history);
    }
  }
  // U2 retains the chosen pair colors and supports later-year comparisons.
  const comparisonPairs = new Map([
    ["2026 TPU 扩容批次", {ink: "#233f7b"}],
    ["Trainium2 基础批次", {ink: "#146a59"}],
    ["Colossus 1+2 早期合约", {ink: "#865025"}],
    ["新增 Trainium 混合批次", {ink: "#67328f"}],
    ["Azure GPU 批次", {ink: "#963c58"}]
  ]);
  function refreshComparisons() {
    const panels = [...document.querySelectorAll(".source-panel")];
    for (const target of panels) {
      for (const agreement of target.querySelectorAll(".popup-retained-entry > .popup-contract")) {
        agreement.hidden = true;
      }
      for (const entry of target.querySelectorAll("[data-compare-batch]")) {
        delete entry.dataset.matchKind;
        entry.style.removeProperty("--match-ink");
      }
    }
    const visible = panels.filter(target => !target.hidden);
    if (visible.length < 2) return;
    const entries = visible.flatMap(target => target.dataset.compareGroup?.startsWith("芯片/") &&
      Number(target.dataset.compareGroup.split("/")[1]) >= 2026
      ? [...target.querySelectorAll("[data-compare-batch]")].map(entry => ({entry, target})) : []);
    for (const {entry, target} of entries) {
      const pair = comparisonPairs.get(entry.dataset.compareBatch);
      const peers = entries.filter(other => other.target !== target &&
        other.target.dataset.compareGroup.split("/")[1] !== target.dataset.compareGroup.split("/")[1] &&
        other.entry.dataset.compareBatch === entry.dataset.compareBatch);
      if (!peers.length) continue;
      const exact = peers.some(other => other.entry.dataset.compareValue === entry.dataset.compareValue);
      const fallbackColors = exact ? ["#233f7b", "#146a59", "#865025"] : ["#67328f", "#963c58"];
      const colorIndex = [...entry.dataset.compareBatch].reduce((hash, char) => (hash * 31 + char.codePointAt(0)) >>> 0, 0);
      entry.dataset.matchKind = exact ? "exact" : "partial";
      entry.style.setProperty("--match-ink", pair?.ink ?? fallbackColors[colorIndex % fallbackColors.length]);
      const agreement = entry.parentElement.classList.contains("popup-retained-entry")
        ? entry.parentElement.querySelector(":scope > .popup-contract") : null;
      if (agreement) agreement.hidden = false;
    }
  }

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
    panel.dataset.compareGroup = key;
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
      detail.dataset.compareBatch = row.name;
      detail.dataset.compareValue = String(row.value);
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
      const history = chipHistory.get(JSON.stringify([row.name, row.value]));
      const agreementData = metric === "芯片" && Number(year) >= 2026 ? history?.agreement : row.longTermAgreement;
      if (agreementData) {
        const entry = node("div");
        entry.className = "popup-retained-entry";
        const agreement = node("details");
        agreement.className = "popup-contract";
        agreement.hidden = true;
        agreement.append(node("summary", agreementData.summary));
        const content = node("div");
        content.className = "popup-contract-content";
        content.append(sourceArticle(agreementData.sourceId, row.name, undefined, agreementData.source));
        if (agreementData.judgment && (!history || Number(year) > history.firstYear)) {
          const wording = agreementData.judgment
            .replace(/假设\d{4}年继续留用/g, "假设" + year + "年继续留用")
            .replace(/\d{4}年采用数据/g, (history?.firstYear ?? year) + "年采用数据");
          const judgment = node("p", (agreementData.judgmentLabel ?? "留用判断：") + wording);
          judgment.className = "popup-contract-judgment";
          content.append(judgment);
        }
        agreement.append(content);
        entry.append(detail, agreement);
        body.append(entry);
      } else {
        body.append(detail);
      }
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
    const previous = active;
    active = null;
    panel.hidden = true;
    refreshComparisons();
    if (previous) syncTrigger(previous);
    if (restoreFocus && previous) previous.focus({preventScroll: true});
  }
  function show(trigger) {
    if (active !== trigger) {
      const previous = active;
      active = trigger;
      if (previous) syncTrigger(previous);
      if (trigger.dataset.proof) {
        delete panel.dataset.compareGroup;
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
    panel.hidden = false;
    syncTrigger(trigger);
    panel.style.zIndex = ++topLayer;
    position();
    refreshComparisons();
  }
  function triggerKey(trigger) {
    return trigger.dataset.group ? "group:" + trigger.dataset.group : "proof:" + trigger.dataset.proof;
  }
  function syncTrigger(trigger) {
    const key = triggerKey(trigger);
    const controls = [...pinnedPanels].filter(([, source]) => triggerKey(source) === key).map(([fixed]) => fixed.id);
    if (active && triggerKey(active) === key) controls.push(panel.id);
    for (const equivalent of document.querySelectorAll("[data-group],[data-proof]")) {
      if (triggerKey(equivalent) !== key) continue;
      equivalent.setAttribute("aria-expanded", String(controls.length > 0));
      equivalent.setAttribute("aria-controls", controls.join(" ") || panel.id);
    }
  }
  function removePinned(fixed) {
    const trigger = pinnedPanels.get(fixed);
    pinnedPanels.delete(fixed);
    fixed.remove();
    refreshComparisons();
    syncTrigger(trigger);
  }
  function toggle(trigger) {
    const key = triggerKey(trigger);
    if (active && triggerKey(active) === key) {
      hide();
      return false;
    }
    const matching = [...pinnedPanels].filter(([, source]) => triggerKey(source) === key);
    if (matching.length) {
      for (const [fixed] of matching) removePinned(fixed);
      return false;
    }
    show(trigger);
    return true;
  }
  function clampPanel(target, x, y) {
    target.style.left = Math.max(8, Math.min(x, document.documentElement.clientWidth - target.offsetWidth - 8)) + "px";
    target.style.top = Math.max(8, Math.min(y, window.innerHeight - target.offsetHeight - 8)) + "px";
  }
  function pinPanel() {
    if (!active) return;
    const trigger = active;
    const fixed = panel.cloneNode(true);
    fixed.id = "source-panel-" + ++panelSequence;
    fixed.classList.add("is-pinned");
    fixed.querySelector("h3").id = fixed.id + "-heading";
    fixed.querySelector("#source-subheading").removeAttribute("id");
    fixed.setAttribute("aria-labelledby", fixed.id + "-heading");
    const button = fixed.querySelector(".close-panel");
    button.textContent = "关闭";
    button.setAttribute("aria-label", "关闭证据浮框");
    pinnedPanels.set(fixed, trigger);
    document.body.append(fixed);
    fixed.querySelector(".panel-body").scrollTop = body.scrollTop;
    fixed.style.zIndex = ++topLayer;
    fixed.addEventListener("pointerdown", () => { fixed.style.zIndex = ++topLayer; });
    button.addEventListener("click", () => {
      removePinned(fixed);
      trigger.focus({preventScroll: true});
    });
    const handle = fixed.querySelector("h3");
    handle.title = "按住标题拖动浮框";
    let drag = null;
    handle.addEventListener("pointerdown", e => {
      if (e.button !== 0) return;
      const rect = fixed.getBoundingClientRect();
      drag = {id: e.pointerId, x: e.clientX - rect.left, y: e.clientY - rect.top};
      handle.setPointerCapture(e.pointerId);
      fixed.classList.add("is-dragging");
      e.preventDefault();
    });
    handle.addEventListener("pointermove", e => {
      if (drag?.id === e.pointerId) clampPanel(fixed, e.clientX - drag.x, e.clientY - drag.y);
    });
    const endDrag = () => { drag = null; fixed.classList.remove("is-dragging"); };
    handle.addEventListener("pointerup", endDrag);
    handle.addEventListener("pointercancel", endDrag);
    handle.addEventListener("lostpointercapture", endDrag);
    hide();
    button.focus({preventScroll: true});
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
    trigger.addEventListener("click", e => {
      const opened = toggle(trigger);
      if (opened && e.detail === 0) close.focus();
    });
  }
  close.addEventListener("click", pinPanel);
  document.addEventListener("keydown", e => { if (e.key === "Escape" && active) hide(true); });
  document.addEventListener("pointerdown", e => {
    if (active && !e.target.closest(".source-panel,[data-group],[data-proof]")) hide();
  });
  window.addEventListener("resize", () => {
    position();
    for (const fixed of pinnedPanels.keys()) {
      const rect = fixed.getBoundingClientRect();
      clampPanel(fixed, rect.left, rect.top);
    }
  });
  window.addEventListener("scroll", position, {passive: true});
  new ResizeObserver(position).observe(panel);
})();
