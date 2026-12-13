"""按逐年采用明细折算稠密矩阵峰值，保留型号与精度假设。"""
from collections import defaultdict
from decimal import Decimal
from html import escape
import json
from math import ceil
from urllib.parse import quote

from cluster_parameters import chip_count, it_kw, parameter_evidence, trainium_mix
from popup_presentation import azure_2026_analysis, chip_batch_sources
from pue_parameters import budget, conversion, boundary_text, power_analysis
from stock_report import GRADES, report_number as number, stock_number
from chip_chart_style import CHIP_PALETTE, chart_asset_url, svg_c4_bar


def weights(choice):
    if isinstance(choice, str):
        return {choice: Decimal(1)}
    result = {key: Decimal(str(value)) / 100 for key, value in choice.items()}
    assert all(v > 0 for v in result.values()) and sum(result.values()) == 1
    return result


MID_IRONWOOD_MW = 1000
IRONWOOD_COUNTS = {"low": 340_000, "high": 1_000_000}
IRONWOOD_LIMIT = IRONWOOD_COUNTS["high"]
MODES = {"strict": "严格", "low": "低档", "mid": "中档", "high": "高档"}


def process_name(spec):
    process = spec["process"]
    label = (f'{min(process["nodes_nm"]):g}nm'
             if len(set(process["nodes_nm"])) > 1 else process["label"])
    marker = "（第三方）" if process["source_kind"] == "third_party" else ""
    return spec["name"] + "（" + label + "）" + marker


def tpu_framework_mw(year, mode="mid"):
    if year < 2027:
        return 0
    return 2500 if year == 2027 and mode != "high" else 5000


class H200Report:
    def __init__(self, path, stock, excerpts, power_parameters, aws_t2_share, power_sources, aws_2026_it_mw):
        data = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
        self.specs = {s["id"]: s for s in data["specs"]}
        self.base = self.specs["H200"]["tflops"]
        assert self.base == 990
        self.refs = data["refs"]
        self.as_of = data["as_of"]
        self.upside_already_included = data["upside_already_included"]
        self.rules = {r["batch"]: r for r in data["rules"]}
        self.stock = stock
        self.power_parameters = power_parameters
        self.power_sources = power_sources
        self.excerpts = excerpts
        self.rows = defaultdict(list)
        power_budgets = {(r["年末"], r["批次"]): Decimal(r["采用值"])
                         for r in stock.rows if r["指标"] == "容量"}
        for r in stock.rows:
            if r["指标"] != "芯片":
                continue
            rule = self.rules[r["批次"]]
            rule = rule | rule.get("by_year", {}).get(r["年末"], {})
            year = int(r["年末"])
            physical = int(r["采用值"])
            rule["mid"] = rule["low"]
            if row_boundary := boundary_text(r["批次"], r["年末"]):
                rule["note"] = row_boundary + "年末实物数量按对应集群IT功耗折算，完整依据见年度采用明细。"

            rule["counts"] = dict.fromkeys(MODES, physical)
            if r["批次"] == "2026 TPU 扩容批次":
                rule["counts"].update(IRONWOOD_COUNTS)
            elif r["批次"] == "新一代 TPU 框架":
                for mode in ("low", "high"):
                    mode_mw = Decimal(tpu_framework_mw(year, mode))
                    if power_conversion := conversion("新一代 TPU 框架", year):
                        mode_mw /= power_conversion["pue"]
                    rule["counts"][mode] = chip_count(mode_mw, it_kw(power_parameters, "8I", mode))
            elif r["批次"] == "Azure GPU 批次" and year >= 2027:
                mw = budget("Azure GPU 批次", year, power_budgets[r["年末"], "NVIDIA 云合同"])
                rule["counts"]["high"] = chip_count(mw, it_kw(power_parameters, "R"))
            elif r["批次"] == "新增 Trainium 混合批次":
                mw = budget(r["批次"], year, power_budgets[r["年末"], r["批次"]])
                if year == 2026:
                    assert power_budgets[r["年末"], r["批次"]] == round(aws_2026_it_mw, 3)
                    mw = aws_2026_it_mw
                for mode in ("low", "mid", "high"):
                    rule["counts"][mode], rule[mode] = trainium_mix(power_parameters, mw, mode, aws_t2_share)
                assert rule["counts"]["mid"] == physical
            values = {}
            for mode in MODES:
                choice = rule[mode]
                if choice is None:
                    values[mode] = None
                    continue
                mix = weights(choice)
                if mode == "strict":
                    assert isinstance(choice, str) and self.specs[choice]["precision"] == "FP16"
                peak = sum(w * Decimal(str(self.specs[k]["tflops"])) for k, w in mix.items())
                values[mode] = rule["counts"][mode] * peak / self.base / 10000
            assert values["low"] <= values["mid"] <= values["high"]
            if rule["strict"]:
                assert values["low"] == values["high"] == values["strict"]
            self.rows[int(r["年末"])].append((r, rule, values))

    def summary(self, year, mode):
        vals = dict.fromkeys(GRADES, Decimal(0))
        covered = 0
        for row, rule, values in self.rows[year]:
            if values[mode] is not None:
                grade = row["等级"] if rule["strict"] else "D"
                vals[grade] += values[mode]
                covered += rule["counts"][mode]
        return vals, covered

    def mix_text(self, choice):
        return " + ".join(self.specs[k]["name"] + (f" × {number(w * 100)}%" if w != 1 else "")
                          for k, w in weights(choice).items())

    def article(self, s, link):
        if s.get("hideTitleLink"):
            introduction = (f'<p class="popup-source">{link(s["sourceLabel"] + " ↗", s.get("titleUrl", s["url"]))}</p>'
                            if s.get("sourceLabel") else "")
            passages = s.get("displayPassages") or [next((p for p in s.get("passages", []) if p["text"] == s["quote"]), {})]
            location = s["displayLocation"]
            if len(passages) == 1 and passages[0].get("paragraph"):
                location = location.rsplit("·", 1)[0] + "· " + passages[0]["paragraph"]
            parts = [f'<article data-source-url="{escape(s["url"], quote=True)}">{introduction}<small>{escape(location)}</small>']
            for passage in passages:
                label = passage.get("label")
                if passage.get("paragraph"):
                    label = "官方公告·" + passage["paragraph"]
                address = passage.get("url", s["url"])
                if passage.get("paragraph") and not passage.get("url"):
                    address += "#:~:text=" + quote(passage["text"], safe="").replace("-", "%2D")
                if label:
                    parts.append(f'<p>{link(label + " ↗", address)}</p>')
                parts.append(f'<blockquote lang="en">{escape(passage.get("text", s["quote"]))}</blockquote>')
            return "".join(parts) + '</article>'
        return (f'<article>{link(s["title"], s["url"])}'
                f'<blockquote lang="en">{escape(s["quote"])}</blockquote></article>')

    def batch_evidence(self, record, link, include_heading=True):
        row, rule, values = record
        parts = []
        if include_heading:
            parts.append(f'<h4>{escape(row["批次"])} · 中档实物 {stock_number("芯片",rule["counts"]["mid"])} 万颗 · {row["等级"]} 级</h4>')
        analysis = [f'<p>{escape(rule["note"])}</p>']
        for mode in ("low", "mid", "high"):
            count = stock_number("芯片",rule["counts"][mode])
            model = self.mix_text(rule[mode])
            analysis.append(f'<p>{MODES[mode]} · {model} · {count} 万颗 → {number(values[mode])} 万颗 H200 等效</p>')
        azure_analysis = power_analysis(row, self.power_parameters)
        if azure_analysis:
            formula = ''.join(f'<p>{escape(line)}</p>' for line in azure_analysis["formula"].split("\n"))
            analysis.append(f'<p>{escape(azure_analysis["summary"])}</p>'
                            '<details><summary>折算公式</summary>' + formula + '</details>')
        else:
            analysis.append(f'<p>年末数量依据 · {escape(row["采用与去重理由"])}</p>')
        refs = chip_batch_sources(row["批次"], dict.fromkeys([*row["信源ID"].split(), *rule["refs"]]), row["年末"])
        for id_ in refs:
            if id_ in self.refs:
                parts.append(self.article(self.refs[id_], link))
            else:
                source = self.excerpts[id_]
                passage = next(p for p in source["passages"] if "batches" not in p or row["批次"] in p["batches"])
                combined = {**source, "quote": passage["text"]}
                if row["批次"] == "2026 TPU 扩容批次" and id_ == "G01":
                    combined["displayPassages"] = [p for p in source["passages"] if "batches" not in p or row["批次"] in p["batches"]]
                parts.append(self.article(combined, link))
        for id_ in dict.fromkeys([*weights(rule["low"]), *weights(rule["mid"]), *weights(rule["high"]), "H200"]):
            s = self.specs[id_]
            analysis.append(f'<p>{s["name"]} · {s["precision"]} {s["tflops"]:,} TFLOPS/颗。{s["note"]}</p>')
            parts.append(self.article(s, link))
        return ''.join(parts + analysis)

    def render(self, section, table, link, img, image_dir, source_url, popup):
        live = image_dir == "figures"
        def chart(name, title, width, height, shapes, targets):
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"><title>{title}</title>'
                   '<style>text{font:16px "Microsoft YaHei",sans-serif;fill:#183340}.tick{font-size:14px}</style>'
                   + ''.join(shapes) + '</svg>')
            if live:
                (img / (name + ".svg")).write_text(svg, encoding="utf-8")
            buttons, templates = [], []
            if live:
                for i, (x,y,w,h,label,content) in enumerate(targets):
                    key = f"{name}-tip-{i}"
                    pos = f"left:{x/width:.6%};top:{y/height:.6%};width:{w/width:.6%};height:{h/height:.6%}"
                    buttons.append(f'<button type="button" class="segment" data-proof="{key}" aria-label="{escape(label)}" aria-haspopup="dialog" aria-expanded="false" aria-controls="source-panel" style="{pos}"></button>')
                    templates.append(f'<template id="{key}">{content}</template>')
            return (f'<div class="stock-chart eq-chart"><img src="{chart_asset_url(image_dir, name + ".svg", img)}" alt="{title}，精确数值见表">'
                    + ''.join(buttons) + '</div>' + ''.join(templates))

        def label(x,y,value,anchor="start"):
            return f'<text x="{x}" y="{y}" text-anchor="{anchor}">{escape(str(value))}</text>'

        def rect(x,y,w,h,color):
            return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'

        def spec_chart(strict, name, title):
            selected = [s for s in self.specs.values() if (s["precision"] == "FP16") == strict]
            shapes, targets = [], []
            height = 40 + len(selected)*38
            scale = 113
            x0 = 390
            for i,s in enumerate(selected):
                y = 34 + i*38
                rate = Decimal(str(s["tflops"])) / self.base
                width = float(rate)*scale
                display_name = process_name(s)
                shapes += [label(8,y+14,display_name),svg_c4_bar(x0,y,width,19,CHIP_PALETTE["B" if strict else "D"],f"{name}-{i}",horizontal=True),
                           label(x0+width+9,y+15,number(rate,3))]
                targets.append((x0,y,width,19,f'{display_name} · {number(rate,3)} 颗 H200 等效',
                                popup.source_line(s["id"],link) +
                                self.article(s,link)
                                + (self.article(self.specs["H200"],link) if s["id"]!="H200" else "")
                                + process_evidence(s)
                                + '<h4>功耗与工程折算依据</h4>'
                                + parameter_evidence(self.power_parameters[s["id"]], self.power_sources,
                                                     self.excerpts, link, "sources/index.html")
                                + f'<p>{s["precision"]} · {s["tflops"]:,} ÷ 990。{s["note"]}</p>'))
            baseline = x0+scale
            shapes += [f'<path d="M{baseline},24 V{height-9}" stroke="#465b67" stroke-dasharray="3 4"/>',
                       label(baseline+5,16,"H200 SXM = 1")]
            return chart(name,title,1170,height,shapes,targets)

        def process_evidence(s):
            p = s["process"]
            marker = "（第三方）" if p["source_kind"] == "third_party" else ""
            return ('<h4>制程依据' + marker + '</h4><p>' + escape(p["note"]) + '</p><p>'
                    + link(p["title"] + " ↗", p["url"]) + '</p><small>'
                    + escape(p["location"] + " · 制程核查日期：" + p["checked"]) + '</small>'
                    + ''.join('<p>' + link(extra["title"] + " ↗", extra["url"]) + '</p><small>'
                              + escape(extra["location"]) + '</small><p>' + escape(extra["note"]) + '</p>'
                              for extra in p.get("additional_evidence", [])))

        spec_table = [[process_name(s),s["precision"],number(s["tflops"], 2 if s["precision"] == "FP8÷2 估算" else 1),
                       number(Decimal(str(s["tflops"]))/self.base,3),
                       s["note"]+" "+link(s["title"],s["url"]) + process_evidence(s)] for s in self.specs.values()]
        section("h200-models","每颗芯片折合多少颗 H200 SXM",
                '<p>单颗系数 = 每颗稠密矩阵峰值（TFLOPS）÷ 990。H200 SXM 取 1。优先采用厂商同型号、同精度的单颗技术规格。等效量比较理论算力，实际吞吐还取决于内存、互联、软件和负载。悬停或点击色条可查看规格原文。</p>',
                '<p>型号括号内为逻辑芯片制程；不含 HBM 或配套 CPU。4N／4NP 保留厂商工艺名称；多制程组合仅标最先进节点（nm数值最小者），完整组合保留在制程依据中。非原厂制程统一加注“（第三方）”，预期值另保留“预期”。制程不参与 H200 系数计算。</p>',
                '<h3>主图 · 有 FP16 规格的型号</h3>',spec_chart(True,"h200-factors","单颗 FP16 稠密折算系数"),
                '<h3>情景图 · 代理和推导系数</h3><p>TPU7x 采用 Google Cloud 的 BF16 规格。Trainium3按AWS单颗FP8精确峰值2,517÷2＝1,258.5 TFLOPS作情景估算，原厂直接FP16规格671另保留作对照。TPU 8t、8i 按 JAX 单颗 FP8 峰值除以 2 作情景估算。Trainium4 使用 AWS 原厂BF16相对倍率及原671基数推导。</p>',
                spec_chart(False,"h200-proxy","单颗情景折算系数"),
                table(["型号","精度或估算口径","TFLOPS/颗","H200 等效颗/颗","采用口径与规格出处"],spec_table),
                f'<p>规格与批次映射复核于 {self.as_of}。'+link("查看研究底稿和原文摘录",source_url)+'</p>')

        years = self.stock.years
        def popup_batch(record, mode):
            row, _, values = record
            name, primary, site = popup.stock_item(row)
            return (f'<details class="popup-entry"><summary><span class="popup-lines">'
                    f'<span class="popup-name">{escape(name)} · {number(values[mode])} 万颗 H200 等效</span>'
                    + popup.source_line(primary,link) + f'</span></summary><p>园区 · {escape(site)}</p>'
                    + self.batch_evidence(record,link,include_heading=False) + '</details>')

        def annual_chart(mode, filename, title):
            step = 250 if mode == "mid" else 60
            ceiling = step * ceil(max(sum(self.summary(y,mode)[0].values()) for y in years)/step)
            shapes, targets = [], []
            left, top, bottom, right = 66, 44, 286, 877
            scale = (bottom-top)/ceiling
            shapes.append(label(left,20,"万颗 H200 SXM 等效"))
            for tick in range(0,ceiling+1,step):
                y = bottom-tick*scale
                shapes += [rect(left,y,right-left,1,"#d3dfe3"),label(left-9,y+5,number(tick),"end")]
            for i,year in enumerate(years):
                vals, _ = self.summary(year,mode)
                x = left + (i+.5)*(right-left)/len(years)
                y = bottom
                for g,val in vals.items():
                    if val <= 0:
                        continue
                    h = float(val)*scale
                    y -= h
                    shapes.append(svg_c4_bar(x-24,y,48,h,GRADES[g][1],f"{filename}-{year}-{g}"))
                    selected = [entry for entry in self.rows[year] if entry[2][mode] is not None and
                                (entry[0]["等级"] if entry[1]["strict"] else "D")==g]
                    targets.append((x-24,y,48,h,f"{year} 年 · {title} · {g} · {number(val)} 万颗 H200 等效",
                                    ''.join(popup_batch(entry,mode) for entry in selected)))
                shapes += [label(x,y-7,number(sum(vals.values())),"middle"),label(x,bottom+25,year,"middle")]
            return chart(filename,title,900,326,shapes,targets)

        totals, comparisons, details = [], [], []
        for year in years:
            strict, covered = self.summary(year,"strict")
            mid, count = self.summary(year,"mid")
            totals.append([year,stock_number("芯片",count,places=1),stock_number("芯片",covered,places=1),stock_number("芯片",count-covered,places=1),
                           number(100*Decimal(covered)/count,1)+"%",number(sum(strict.values())),
                           number(sum(mid.values()))])
            bands = [self.summary(year,mode) for mode in ("low", "mid", "high")]
            comparisons.append([year,*[number(sum(split.values())) for split, _ in bands],
                                *[stock_number("芯片",n,places=1) for _, n in bands]])
            rows = []
            for row,rule,values in self.rows[year]:
                evidence = self.batch_evidence((row,rule,values),link)
                rows.append([escape(row["批次"]),row["等级"],stock_number("芯片",rule["counts"]["mid"],places=1),
                             number(values["strict"]) if values["strict"] is not None else "待折算",
                             number(values["low"]),number(values["mid"]),number(values["high"]),
                             '<details><summary>型号、计算与原文</summary>'+evidence+'</details>'])
            details.append(f'<details><summary>{year} 年 · 批次与出处</summary>'+
                           table(["批次","实物等级","中档实物万颗","严格等效","低档","中档","高档","证据"],rows)+'</details>')
        legend = "　".join(f'<span style="color:{color}">■</span> {g} {description}' for g,(description,color) in GRADES.items())
        section("h200-annual","年末可用芯片折合 H200 SXM（万颗等效）",
                '<p>每年独立计算 12 月 31 日存量。各批次实物万颗 × 单颗系数，先求和再四舍五入。覆盖率按实物颗数计算。严格折算要求型号和 FP16 系数可核实，实物颗数仍沿用原底稿的证据等级。</p>',
                '<p>'+legend+'</p><h3>主图 · 年末中档，按证据等级</h3>',
                annual_chart("mid","h200-scenario","年末中档 H200 等效量"),
                '<p>采用型号配比或情景系数的折算归 D。悬停或点击色段可查各批次数量、型号和规格。</p>',
                table(["年末","中档实物（万颗）","严格已覆盖（万颗）","严格待折算（万颗）","严格覆盖率",
                       "严格小计（万颗等效）","中档合计（万颗等效）"],totals),
                '<h3>低、中、高对照</h3><p>Ironwood 低档参考供应链出货估算，中档按约 1 GW 集群 IT 功率重算，高档取 100 万颗框架上限。新 TPU 8i 框架的 2027 年投产量和集群功耗按档位变化。远期 Azure 高档按同等 IT MW 换装 Rubin。</p>',
                table(["年末","低档等效","中档等效","高档等效","低档实物","中档实物","高档实物"],comparisons),
                '<details id="google-low-delivery"><summary>Google TPU低档交付估计依据</summary>'
                + self.article(self.refs["EPOCHQ3"], link)
                + f'<p>Epoch AI 根据芯片价格等假设，估计博通2026财年第三季度向 Anthropic 交付约{stock_number("芯片", IRONWOOD_COUNTS["low"])}万颗 TPUv7。'
                  '本项目将其作为低档情景参考；它是单财季的研究估计，不是核实的交付下限，也不作为中档数量的直接依据。</p></details>',
                '<p>等效与实物单位均为万颗。另见 <a href="#h200-upside">远期增量情景图</a>。</p>',
                '<details><summary>查看严格折算主图</summary>'+
                annual_chart("strict","h200-strict","年末严格折算小计")+'</details>',
                '<h3>逐年复算</h3><p>各档等效值以万颗 H200 SXM 计。展开批次可核对实物来源、型号映射与厂商规格。</p>',*details)
