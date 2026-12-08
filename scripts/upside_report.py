"""呈现远期情景的输入表和证据，复用中档汇总与单颗规格。"""
import json
from decimal import Decimal
from html import escape

from cluster_parameters import POWER_COLUMNS, it_kw
from h200_report import weights


def upside_section(h200, section, link, image_dir, source_url, popup):
    if image_dir != "figures":
        section("h200-upside", "远期增量试算",
                '<p><a href="https://tomlose549-droid.github.io/AnthropicAIDC/index.html#h200-upside">打开 2027–2030 年交互式瀑布图</a></p>')
        return

    years = {}
    for year in h200.stock.years:
        if year < 2027:
            continue
        batches = {r["批次"]: rule["counts"]["mid"] / 10000 for r, rule, _ in h200.rows[year]}
        aws_rule = next(rule for row, rule, _ in h200.rows[year] if row["批次"] == "新增 Trainium 混合批次")
        t3_count = Decimal(aws_rule["counts"]["mid"]) * weights(aws_rule["mid"]).get("T3", Decimal(0))
        included = {"replace": 0, "aws": 0, "space": 0, "google": 0}
        included.update(h200.upside_already_included.get(str(year), {}))
        years[year] = {
            "base": float(sum(h200.summary(year, "mid")[0].values())),
            "awsT3Pool": float(t3_count / 10000),
            "spaceEarly": batches.get("Colossus 1+2 早期合约", 0),
            "included": included,
        }
    peak = {key: Decimal(str(spec["tflops"])) for key, spec in h200.specs.items()}
    tpu_power = {mode: it_kw(h200.power_parameters, "8I", mode) for mode in POWER_COLUMNS}
    mix = h200.rules["Colossus 1+2 早期合约"]["low"]
    settings = {
        "years": years,
        "t4Net": float(peak["T4"] / h200.base),
        "t4Replace": float((peak["T4"] - peak["T3"]) / h200.base),
        "spaceRates": {
            "hopper": float(peak["H200"] / h200.base),
            "mix": float(sum(peak[key] * weight for key, weight in weights(mix).items()) / h200.base),
            "blackwell": float(peak["GB300"] / h200.base),
        },
        "googleRates": {
            mode: float(Decimal(100) / power * peak["8I"] / h200.base)
            for mode, power in tpu_power.items()
        },
    }
    data = json.dumps(settings).replace("<", "\\u003c")
    options = "".join(f'<option value="{year}">{year} 年末</option>' for year in years)
    notes = {
        "aws": ("TR4", "替换已计入的三代时扣回三代算力。仅在客户明确获得独立新增量时选净新增。",
                [h200.refs["TR4"], h200.refs["T4DATE"], h200.specs["T3"], h200.specs["T4"]]),
        "space": ("SPEXT", "填入超过当年中档早期合同的扩约量。2029 年起中档未预设续期，可填该年获证仍可用的客户净增量。",
                  [h200.refs["SPEXT"], h200.refs["JPM"], h200.specs["H200"], h200.specs["GB300"]]),
        "google": ("AVGO8I", f'填写首个 5 GW 框架之外、年末可用的客户 IT GW。博通将后续增量指向 2028 年。按 TPU 8i 集群功率 {tpu_power["high"]:.3f} 至 {tpu_power["low"]:.3f} kW/颗折算，等效系数采用 FP8÷2 估算。',
                   [h200.refs["AVGO8I"], h200.refs["TPU8IPOWER"], h200.specs["8I"]]),
    }
    templates = "".join(
        f'<template id="upside-proof-{key}">{popup.source_line(primary,link)}' +
        "".join(h200.article(source, link) for source in sources) + f"<p>{escape(note)}</p></template>"
        for key, (primary, note, sources) in notes.items()
    )
    controls = f"""
<form id="upside-form">
  <div class="upside-toolbar">
    <label for="upside-year">观察年份</label>
    <select id="upside-year" name="year">{options}</select>
    <button type="button" id="upside-reset">清空本年试算</button>
  </div>
  <div class="upside-chart-window">
    <div class="stock-chart upside-plot">
      <svg id="upside-chart" viewBox="0 0 900 300" role="img" aria-labelledby="upside-chart-title">
        <title id="upside-chart-title">年度中档与增量试算，单位为万颗 H200 SXM 等效</title>
        <defs><pattern id="upside-hatch" width="7" height="7" patternUnits="userSpaceOnUse">
          <rect width="7" height="7" fill="#ede7f6"/>
          <path d="M-2 2L2 -2 M0 7L7 0 M5 9L9 5" stroke="#735693" stroke-width="1.3"/>
        </pattern></defs>
        <g id="upside-bars"></g>
      </svg>
      {"".join(f'<button type="button" class="segment" data-upside-bar="{key}" data-proof="upside-proof-{key}" aria-label="{label}依据" aria-haspopup="dialog" aria-controls="source-panel" aria-expanded="false"></button>' for key, label in [("aws","AWS Trainium4"),("space","SpaceX 扩约"),("google","Google 后续 TPU")])}
    </div>
  </div>
  <p id="upside-result" role="status"></p>
  <div class="upside-inputs">
    <fieldset>
      <legend>AWS Trainium4</legend>
      <label for="upside-aws-mode">计算方式</label>
      <select id="upside-aws-mode" name="awsMode">
        <option value="replace">替换已计 Trainium3</option><option value="aws">独立净新增</option>
      </select>
      <label for="upside-aws">四代芯片量（万颗）</label>
      <input id="upside-aws" name="aws" type="number" min="0" step="any" placeholder="待披露"
             aria-describedby="upside-aws-note">
      <small id="upside-aws-note"></small>
    </fieldset>
    <fieldset>
      <legend>SpaceX 扩约</legend>
      <label for="upside-space-mode">新增 GPU 型号</label>
      <select id="upside-space-mode" name="spaceMode">
        <option value="mix">早期合同混合配比</option><option value="hopper">Hopper</option>
        <option value="blackwell">Blackwell</option>
      </select>
      <label for="upside-space">扩约净增加 GPU（万颗）</label>
      <input id="upside-space" name="space" type="number" min="0" step="any" placeholder="待披露"
             aria-describedby="upside-space-note">
      <small id="upside-space-note"></small>
    </fieldset>
    <fieldset>
      <legend>Google 后续 TPU</legend>
      <label for="upside-google-mode">暂按 TPU 8i 的折算效率</label>
      <select id="upside-google-mode" name="googleMode">
        <option value="mid">中档集群 IT 功率</option><option value="low">低档效率</option>
        <option value="high">高档效率</option>
      </select>
      <label for="upside-google">额外可用容量（IT GW）</label>
      <input id="upside-google" name="google" type="number" min="0" max="10" step="any" placeholder="待披露"
             aria-describedby="upside-google-note">
      <small id="upside-google-note"></small>
    </fieldset>
  </div>
</form>
<noscript><p>启用 JavaScript 后可使用增量试算。中档和证据仍可在年度表中查阅。</p></noscript>
"""
    section("h200-upside","远期增量试算 · 2027–2030 年",
            '<p>先选年份，再填入该年末可用的增量假设。输入按同批次累计，图中扣除该年中档已计入的同批次增量。斜纹表示试算增量，单位为万颗 H200 SXM 等效，合计使用未舍入值。</p>',
            templates, controls, f'<script id="upside-data" type="application/json">{data}</script>',
            '<p>'+link("规格、原文及年度增量扣减设置", source_url)+'</p>')
