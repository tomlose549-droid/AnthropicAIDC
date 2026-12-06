"""按原底稿的物理颗数折算稠密矩阵峰值，保留型号与精度假设。"""
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from html import escape
import json
from math import ceil

from stock_report import GRADES, report_number as number, stock_number


def weights(choice):
    if isinstance(choice, str):
        return {choice: Decimal(1)}
    result = {key: Decimal(str(value)) / 100 for key, value in choice.items()}
    assert all(v > 0 for v in result.values()) and sum(result.values()) == 1
    return result


MID_IRONWOOD_MW = 1000
TPU_POWER = {"low": Decimal("2.34"), "mid": Decimal("2.1125"), "high": Decimal("1.885")}
MODES = {"strict": "严格", "low": "低档", "mid": "中档", "high": "高档"}


def chips_from_mw(mw, kw):
    return int((Decimal(mw) * 1000 / kw).to_integral_value(rounding=ROUND_HALF_UP))


class H200Report:
    def __init__(self, path, stock, excerpts):
        data = json.loads(path.read_text(encoding="utf-8"))
        self.specs = {s["id"]: s for s in data["specs"]}
        self.base = self.specs["H200"]["tflops"]
        assert self.base == 990
        self.refs = data["refs"]
        self.as_of = data["as_of"]
        self.upside_already_included = data["upside_already_included"]
        self.rules = {r["batch"]: r for r in data["rules"]}
        self.stock = stock
        self.excerpts = excerpts
        self.rows = defaultdict(list)
        for r in stock.rows:
            if r["指标"] != "芯片":
                continue
            rule = self.rules[r["批次"]]
            rule = rule | rule.get("by_year", {}).get(r["年末"], {})
            year = int(r["年末"])
            physical = int(r["采用值"])
            rule["mid"] = rule["low"]
            rule["counts"] = dict.fromkeys(MODES, physical)
            if r["批次"] == "2026 TPU 扩容批次":
                rule["counts"].update(low=340000, mid=600000, high=1000000)
            elif r["批次"] == "新一代 TPU 框架":
                for mode, power in TPU_POWER.items():
                    mw = 2500 if year == 2027 and mode != "high" else 5000
                    rule["counts"][mode] = chips_from_mw(mw, power)
            elif r["批次"] == "Azure GPU 批次" and year >= 2027:
                rule["counts"]["high"] = chips_from_mw(Decimal(physical) * 2 / 1000, 3)
            elif r["批次"] == "新增 Trainium 混合批次":
                rule["mid"] = {"T2": 50, "T3": 50}
            values = {}
            for mode in MODES:
                choice = rule[mode]
                if choice is None:
                    values[mode] = None
                    continue
                mix = weights(choice)
                if mode == "strict":
                    assert isinstance(choice, str) and self.specs[choice]["precision"] == "FP16"
                peak = sum(w * self.specs[k]["tflops"] for k, w in mix.items())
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

    def middle_rows(self):
        by_batch = {(row["年末"], row["批次"]): rule
                    for entries in self.rows.values() for row, rule, _ in entries}
        for row in self.stock.rows:
            if row["指标"] == "芯片":
                rule = by_batch[row["年末"], row["批次"]]
                ids = " ".join(dict.fromkeys([*row["信源ID"].split(), *rule["refs"]]))
                note = f'中档按 {self.mix_text(rule["mid"])} 折算。{rule["note"]}'
                if row["批次"] == "新一代 TPU 框架":
                    mw = 2500 if row["年末"] == "2027" else 5000
                    note += f' 本年中档 {mw:,} IT MW ÷ 2.1125 kW/颗。'
                yield {**row, "采用值": str(rule["counts"]["mid"]), "信源ID": ids,
                       "采用与去重理由": note + " 原底稿记录：" + row["采用与去重理由"]}
            elif row["批次"] == "TPU 容量扣除具名园区后的余额":
                new_mw = 0 if row["年末"] == "2026" else 2500 if row["年末"] == "2027" else 5000
                named = Decimal(1250 + new_mw) - Decimal(row["采用值"])
                yield {**row, "采用值": str(Decimal(MID_IRONWOOD_MW + new_mw) - named),
                       "信源ID": row["信源ID"] + " AVGOQ3 EPOCHGW" + (" AVGO8I" if new_mw else ""),
                       "采用与去重理由": f"中档既有 Ironwood 约 {MID_IRONWOOD_MW:,} IT MW + 新框架 {new_mw:,} IT MW − 具名园区 {named:,} IT MW。按最大重叠扣除。60 万颗为按约 1.7 kW/颗换算后的规划取整。"}
            else:
                yield row

    def mix_text(self, choice):
        return " + ".join(self.specs[k]["name"] + (f" × {w * 100:g}%" if w != 1 else "")
                          for k, w in weights(choice).items())

    def article(self, s, link):
        return (f'<article>{link(s["title"], s["url"])}'
                f'<blockquote lang="en">{escape(s["quote"])}</blockquote></article>')

    def batch_evidence(self, record, link, include_heading=True):
        row, rule, values = record
        parts = []
        if include_heading:
            parts.append(f'<h4>{escape(row["批次"])} · 中档实物 {stock_number("芯片",rule["counts"]["mid"])} 万颗 · {row["等级"]} 级</h4>')
        parts.append(f'<p>{escape(rule["note"])}</p>')
        for mode in ("low", "mid", "high"):
            count = stock_number("芯片",rule["counts"][mode])
            model = self.mix_text(rule[mode])
            parts.append(f'<p>{MODES[mode]} · {model} · {count} 万颗 → {number(values[mode],2)} 万颗 H200 等效</p>')
        parts.append(f'<p>年末数量依据 · {escape(row["采用与去重理由"])}（{escape(row["底稿定位"])}）</p>')
        for id_ in row["信源ID"].split():
            s = self.excerpts[id_]
            relevant = [p for p in s["passages"] if "batches" not in p or row["批次"] in p["batches"]]
            parts.append(self.article({**s, "quote": relevant[0]["text"]}, link))
        for id_ in rule["refs"]:
            parts.append(self.article(self.refs[id_], link))
        for id_ in dict.fromkeys([*weights(rule["low"]), *weights(rule["mid"]), *weights(rule["high"]), "H200"]):
            s = self.specs[id_]
            parts.append(f'<p>{s["name"]} · {s["precision"]} {s["tflops"]:,} TFLOPS/颗。{s["note"]}</p>')
            parts.append(self.article(s, link))
        return ''.join(parts)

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
            return (f'<div class="stock-chart eq-chart"><img src="{image_dir}/{name}.svg" alt="{title}，精确数值见表">'
                    + ''.join(buttons) + '</div>' + ''.join(templates))

        def label(x,y,value,anchor="start"):
            return f'<text x="{x}" y="{y}" text-anchor="{anchor}">{escape(str(value))}</text>'

        def rect(x,y,w,h,color):
            return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'

        def spec_chart(precision, name, title):
            selected = [s for s in self.specs.values() if s["precision"] == precision]
            shapes, targets = [], []
            height = 40 + len(selected)*38
            scale = 113
            x0 = 200
            for i,s in enumerate(selected):
                y = 34 + i*38
                rate = Decimal(s["tflops"]) / self.base
                width = float(rate)*scale
                shapes += [label(8,y+14,s["name"]),rect(x0,y,width,19,"#167b70" if precision=="FP16" else "#8266a8"),
                           label(x0+width+9,y+15,number(rate,3))]
                targets.append((x0,y,width,19,f'{s["name"]} · {number(rate,3)} 颗 H200 等效',
                                popup.source_line(s["id"],link) +
                                f'<p>{s["precision"]} · {s["tflops"]:,} ÷ 990。{s["note"]}</p>'+self.article(s,link)
                                + (self.article(self.specs["H200"],link) if s["id"]!="H200" else "")))
            baseline = x0+scale
            shapes += [f'<path d="M{baseline},24 V{height-9}" stroke="#465b67" stroke-dasharray="3 4"/>',
                       label(baseline+5,16,"H200 SXM = 1")]
            return chart(name,title,900,height,shapes,targets)

        spec_table = [[s["name"],s["precision"],number(s["tflops"]),number(Decimal(s["tflops"])/self.base,3),
                       s["note"]+" "+link(s["title"],s["url"])] for s in self.specs.values()]
        section("h200-models","每颗芯片折合多少颗 H200 SXM",
                '<p>单颗系数 = 每颗稠密矩阵峰值（TFLOPS）÷ 990。H200 SXM 取 1。等效量比较理论算力，实际吞吐还取决于内存、互联、软件和负载。悬停或点击色条可查看规格原文。</p>',
                '<h3>主图 · 有 FP16 规格的型号</h3>',spec_chart("FP16","h200-factors","单颗 FP16 稠密折算系数"),
                '<h3>情景图 · BF16 代理和推导系数</h3><p>以下暂按 BF16 与 FP16 等同折算。Trainium4 为厂商相对性能推导值。</p>',
                spec_chart("BF16","h200-proxy","单颗 BF16 代理折算系数"),
                table(["型号","规格精度","TFLOPS/颗","H200 等效颗/颗","采用口径与规格出处"],spec_table),
                f'<p>规格与批次映射复核于 {self.as_of}。'+link("查看研究底稿和原文摘录",source_url)+'</p>')

        years = self.stock.years
        def popup_batch(record, mode):
            row, _, values = record
            name, primary, site = popup.stock_item(row)
            return (f'<details class="popup-entry"><summary><span class="popup-lines">'
                    f'<span class="popup-name">{escape(name)} · {number(values[mode],2)} 万颗 H200 等效</span>'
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
                    shapes.append(rect(x-24,y,48,h,GRADES[g][1]))
                    selected = [entry for entry in self.rows[year] if entry[2][mode] is not None and
                                (entry[0]["等级"] if entry[1]["strict"] else "D")==g]
                    targets.append((x-24,y,48,h,f"{year} 年 · {title} · {g} · {number(val,2)} 万颗 H200 等效",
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
                '<p>采用型号配比或 BF16 代理的折算归 D。悬停或点击色段可查各批次数量、型号和规格。</p>',
                table(["年末","中档实物（万颗）","严格已覆盖（万颗）","严格待折算（万颗）","严格覆盖率",
                       "严格小计（万颗等效）","中档合计（万颗等效）"],totals),
                '<h3>低、中、高对照</h3><p>旧 Ironwood 框架按 34／60／100 万颗并假设留用。首个新 TPU 8i 框架的 2027 年投产量和机架功率按档位变化。远期 Azure 高档按同等 IT MW 换装 Rubin。</p>',
                table(["年末","低档等效","中档等效","高档等效","低档实物","中档实物","高档实物"],comparisons),
                '<p>等效与实物单位均为万颗。另见 <a href="#h200-upside">远期增量情景图</a>。</p>',
                '<details><summary>查看严格折算主图</summary>'+
                annual_chart("strict","h200-strict","年末严格折算小计")+'</details>',
                '<h3>逐年复算</h3><p>各档等效值以万颗 H200 SXM 计。展开批次可核对实物来源、型号映射与厂商规格。</p>',*details)
