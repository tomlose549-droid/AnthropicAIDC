(() => {
  const form = document.getElementById("upside-form");
  if (!form) return;
  const data = JSON.parse(document.getElementById("upside-data").textContent);
  const chart = document.getElementById("upside-bars");
  const chartTitle = document.getElementById("upside-chart-title");
  const status = document.getElementById("upside-result");
  const controls = form.elements;
  const year = controls.namedItem("year");
  const fields = ["aws", "space", "google", "awsMode", "spaceMode", "googleMode"];
  const defaults = Object.fromEntries(fields.map(name => [name, controls.namedItem(name).value]));
  const saved = {};
  const format = new Intl.NumberFormat("zh-CN", {minimumFractionDigits: 1, maximumFractionDigits: 1});
  const rateFormat = new Intl.NumberFormat("zh-CN", {minimumFractionDigits: 2, maximumFractionDigits: 2});
  const keys = ["aws", "space", "google"];
  const inputs = keys.map(key => controls.namedItem(key));
  const buttons = keys.map(key => form.querySelector('[data-upside-bar="' + key + '"]'));
  const notes = keys.map(key => document.getElementById("upside-" + key + "-note"));
  let activeYear = year.value;

  function svg(tag, attrs, text) {
    const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, value);
    if (text !== undefined) el.textContent = text;
    return el;
  }

  function render() {
    const annual = data.years[year.value];
    const replacing = controls.namedItem("awsMode").value === "replace";
    const rates = [
      replacing ? data.t4Replace : data.t4Net,
      data.spaceRates[controls.namedItem("spaceMode").value],
      data.googleRates[controls.namedItem("googleMode").value],
    ];
    const included = [annual.included[replacing ? "replace" : "aws"], annual.included.space, annual.included.google];
    if (replacing) inputs[0].max = annual.awsT3Pool + included[0];
    else inputs[0].removeAttribute("max");
    const units = ["万颗", "万颗", "IT GW"];
    const bounds = [
      replacing ? "中档估计的 Trainium3 共 " + format.format(annual.awsT3Pool) + " 万颗，为本年替换上限。" : "填入中档以外独立获得的四代数量。",
      annual.spaceEarly ? "中档已包含早期合同 " + format.format(annual.spaceEarly) + " 万颗，填写其外的扩约量。" : "本年中档未预设早期合同续用。",
      "按首个 5 GW 之外的项目计算。每 IT GW 的效率范围为 " + rateFormat.format(data.googleRates.low) + "–" + rateFormat.format(data.googleRates.high) + " 万颗等效。",
    ];
    const errors = [];
    const additions = inputs.map((input, index) => {
      const count = input.valueAsNumber;
      const pending = !input.value && !input.validity.badInput;
      const amount = Math.max(0, count - included[index]) * rates[index];
      const invalid = !pending && (!input.validity.valid || !Number.isFinite(amount) || amount > Number.MAX_SAFE_INTEGER);
      input.setAttribute("aria-invalid", String(invalid));
      if (invalid) errors.push(input.labels[0].textContent);
      const counted = included[index] ? "已计入主图 " + format.format(included[index]) + " " + units[index] : "本批增量待披露";
      notes[index].textContent = (invalid ? "请输入有效范围内的非负数量。 " : "") +
        "每 " + units[index] + " 折 " + rateFormat.format(rates[index]) + " 万颗等效。 " + counted + "。 " + bounds[index];
      return pending || invalid ? 0 : amount;
    });

    const total = additions.reduce((sum, value) => sum + value, annual.base);
    status.textContent = year.value + " 年末 · 中档 " + format.format(annual.base) +
      " ＋ 试算增量 " + format.format(total - annual.base) + " ＝ " + format.format(total) +
      " 万颗 H200 SXM 等效。" + (errors.length ? " 待修正：" + errors.join("、") + "。" : "");
    chartTitle.textContent = status.textContent;
    chart.replaceChildren();
    const scale = Math.max(100, 10 ** Math.floor(Math.log10(total)) / 2);
    const ceiling = Math.ceil(total * 1.08 / scale) * scale;
    const bottom = 246;
    const y = value => bottom - value / ceiling * 192;
    for (let tick = 0; tick <= 4; tick++) {
      const value = ceiling * tick / 4;
      chart.append(svg("line", {x1: 105, x2: 875, y1: y(value), y2: y(value), stroke: "#d3dfe3"}),
        svg("text", {x: 94, y: y(value) + 5, "text-anchor": "end"}, format.format(value)));
    }
    chart.append(svg("text", {x: 105, y: 28}, "万颗 H200 SXM 等效"));

    const names = ["中档", "AWS 换代", "SpaceX 扩约", "Google 新增", "试算合计"];
    const heights = [annual.base, ...additions, total];
    let running = 0;
    heights.forEach((height, index) => {
      const x = 175 + index * 155;
      const delta = index > 0 && index < 4;
      const start = delta ? running : 0;
      const end = start + height;
      if (index) {
        chart.append(svg("line", {x1: x - 111, x2: x - 44, y1: y(running), y2: y(running),
          stroke: "#627984", "stroke-dasharray": "4 4"}));
      }
      if (height) {
        chart.append(svg("rect", {x: x - 44, y: y(end), width: 88, height: y(start) - y(end),
          fill: delta ? "url(#upside-hatch)" : "#167b70"}));
      }
      const valueLabel = delta && height ? "+" + format.format(height) : format.format(height);
      chart.append(svg("text", {x, y: y(end) - 8, "text-anchor": "middle"}, valueLabel),
        svg("text", {x, y: 276, "text-anchor": "middle"}, names[index]));
      if (delta) {
        const button = buttons[index - 1];
        const top = y(end);
        const hitSize = Math.max(y(start) - top, 22);
        Object.assign(button.style, {left: ((x - 44) / 9) + "%", top: ((top - 3) / 3) + "%",
          width: (88 / 9) + "%", height: (hitSize / 3) + "%"});
        const evidenceValue = (delta && height ? "+" : "") + rateFormat.format(height);
        button.setAttribute("aria-label", names[index] + " · " + evidenceValue + " 万颗等效，查看依据");
      }
      running = end;
    });
  }
  function restore(values) {
    for (const name of fields) controls.namedItem(name).value = values[name];
    render();
  }
  year.addEventListener("change", () => {
    saved[activeYear] = Object.fromEntries(fields.map(name => [name, controls.namedItem(name).value]));
    activeYear = year.value;
    restore(saved[activeYear] || defaults);
  });
  form.addEventListener("input", event => { if (event.target !== year) render(); });
  form.addEventListener("submit", event => event.preventDefault());
  document.getElementById("upside-reset").addEventListener("click", () => restore(defaults));
  render();
})();
