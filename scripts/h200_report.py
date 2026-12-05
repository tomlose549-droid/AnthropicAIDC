"""按原底稿的物理颗数折算稠密矩阵峰值，保留型号与精度假设。"""
from collections import defaultdict
from decimal import Decimal
from html import escape
import json
from math import ceil

from stock_report import GRADES, stock_number


def number(value, places=2):
    return f"{value:,.{places}f}"


def weights(choice):
    if isinstance(choice, str):
        return {choice: Decimal(1)}
    result = {key: Decimal(str(value)) / 100 for key, value in choice.items()}
    assert all(v > 0 for v in result.values()) and sum(result.values()) == 1
    return result


class H200Report:
    def __init__(self, path, stock, excerpts):
        data = json.loads(path.read_text(encoding="utf-8"))
        self.specs = {s["id"]: s for s in data["specs"]}
        self.base = self.specs["H200"]["tflops"]
        assert self.base == 990
        self.refs = data["refs"]
        self.rules = {r["batch"]: r for r in data["rules"]}
        self.stock = stock
        self.excerpts = excerpts
        self.rows = defaultdict(list)
        for r in stock.rows:
            if r["指标"] != "芯片":
                continue
            rule = self.rules[r["批次"]]
            rule = rule | rule.get("by_year", {}).get(r["年末"], {})
            physical = int(r["采用值"])
            rule = {"scenario_chips": physical, **rule}
            assert 0 < rule["scenario_chips"] <= physical
            values = {}
            for mode in ("strict", "low", "high"):
                choice = rule[mode]
                if choice is None:
                    values[mode] = None
                    continue
                mix = weights(choice)
                if mode == "strict":
                    assert isinstance(choice, str) and self.specs[choice]["precision"] == "FP16"
                peak = sum(w * self.specs[k]["tflops"] for k, w in mix.items())
                chips = physical if mode == "strict" else rule["scenario_chips"]
                values[mode] = chips * peak / self.base / 10000
            assert values["low"] <= values["high"]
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
                covered += int(row["采用值"]) if mode == "strict" else rule["scenario_chips"]
        return vals, covered

    def mix_text(self, choice):
        return " + ".join(self.specs[k]["name"] + (f" × {w * 100:g}%" if w != 1 else "")
                          for k, w in weights(choice).items())

    def article(self, s, link):
        return (f'<article>{link(s["title"], s["url"])}'
                f'<blockquote lang="en">{escape(s["quote"])}</blockquote></article>')

    def batch_evidence(self, record, link):
        row, rule, values = record
        parts = [f'<h4>{escape(row["批次"])} · 实物 {stock_number("芯片",row["采用值"])} 万颗 · {row["等级"]} 级</h4>',
                 f'<p>{escape(rule["note"])}</p>']
        parts.append(f'<p>情景采用实物量 · {stock_number("芯片",rule["scenario_chips"])} 万颗</p>')
        lo, hi = self.mix_text(rule["low"]), self.mix_text(rule["high"])
        parts.append(f'<p>情景型号：{lo}' + (f' 至 {hi}' if lo != hi else '') + '。</p>')
        parts.append('<p>严格折算：' + (number(values["strict"]) if values["strict"] is not None else '待折算') +
                     '；情景：' + number(values["low"]) + ' 至 ' + number(values["high"]) + '（万颗 H200 等效）。</p>')
        parts.append(f'<p>年末数量依据 · {escape(row["采用与去重理由"])}（{escape(row["底稿定位"])}）</p>')
        for id_ in row["信源ID"].split():
            s = self.excerpts[id_]
            relevant = [p for p in s["passages"] if "batches" not in p or row["批次"] in p["batches"]]
            parts.append(self.article({**s, "quote": relevant[0]["text"]}, link))
        for id_ in rule["refs"]:
            parts.append(self.article(self.refs[id_], link))
        for id_ in dict.fromkeys([*weights(rule["low"]), *weights(rule["high"]), "H200"]):
            s = self.specs[id_]
            parts.append(f'<p>{s["name"]} · {s["precision"]} {s["tflops"]:,} TFLOPS/颗。{s["note"]}</p>')
            parts.append(self.article(s, link))
        return ''.join(parts)

    def render(self, section, table, link, img, image_dir, source_url):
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
                                f'<p>{s["precision"]} · {s["tflops"]:,} ÷ 990。{s["note"]}</p>'+self.article(s,link)
                                + (self.article(self.specs["H200"],link) if s["id"]!="H200" else "")))
            baseline = x0+scale
            shapes += [f'<path d="M{baseline},24 V{height-9}" stroke="#465b67" stroke-dasharray="3 4"/>',
                       label(baseline+5,16,"H200 SXM = 1")]
            return chart(name,title,900,height,shapes,targets)

        spec_table = [[s["name"],s["precision"],f'{s["tflops"]:,}',number(Decimal(s["tflops"])/self.base,3),
                       s["note"]+" "+link(s["title"],s["url"])] for s in self.specs.values()]
        section("h200-models","每颗芯片折合多少颗 H200 SXM",
                '<p>单颗系数 = 每颗稠密矩阵峰值（TFLOPS）÷ 990。H200 SXM 取 1。等效量比较理论算力，实际吞吐还取决于内存、互联、软件和负载。悬停或点击色条可查看规格原文。</p>',
                '<h3>主图 · 有 FP16 规格的型号</h3>',spec_chart("FP16","h200-factors","单颗 FP16 稠密折算系数"),
                '<h3>情景图 · 仅有 BF16 规格的型号</h3><p>以下暂按 BF16 与 FP16 等同折算。</p>',
                spec_chart("BF16","h200-proxy","单颗 BF16 代理折算系数"),
                table(["型号","规格精度","TFLOPS/颗","H200 等效颗/颗","采用口径与规格出处"],spec_table),
                '<p>规格与批次映射复核于 2026-12-04。'+link("查看研究底稿和原文摘录",source_url)+'</p>')

        years = self.stock.years
        ceiling = max(200, ceil(max(sum(self.summary(y,"high")[0].values()) for y in years)/200)*200)
        def annual_chart(scenario):
            mode = "low" if scenario else "strict"
            title = "年末情景折算区间" if scenario else "年末严格折算小计"
            shapes, targets = [], []
            left, top, bottom, right = 66, 44, 286, 877
            scale = (bottom-top)/ceiling
            shapes.append(label(left,20,"万颗 H200 SXM 等效"))
            for i in range(6):
                tick = ceiling*i/5
                y = bottom-tick*scale
                shapes += [rect(left,y,right-left,1,"#d3dfe3"),label(left-9,y+5,f"{tick:,.0f}","end")]
            for i,year in enumerate(years):
                vals, covered = self.summary(year,mode)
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
                    targets.append((x-24,y,48,h,f"{year} 年 · {title} · {g} · {number(val)} 万颗 H200 等效",
                                    ''.join(self.batch_evidence(entry,link) for entry in selected)))
                total = sum(vals.values())
                upper = sum(self.summary(year,"high")[0].values()) if scenario else total
                if upper > total:
                    h = float(upper-total)*scale
                    y -= h
                    shapes.append(rect(x-24,y,48,h,"url(#hatch)"))
                    targets.append((x-24,y,48,h,f"{year} 年 · 型号选择差额 · {number(upper-total)} 万颗 H200 等效",
                                    ''.join(self.batch_evidence(e,link) for e in self.rows[year] if e[2]["low"]!=e[2]["high"])))
                shapes += [label(x,y-7,number(upper),"middle"),label(x,bottom+25,year,"middle")]
            if scenario:
                shapes.insert(0,'<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#f0eaf8"/><path d="M-1,1 l2,-2 M0,6 l6,-6 M5,7 l2,-2" stroke="#60487e"/></pattern></defs>')
            return chart("h200-scenario" if scenario else "h200-strict",title,900,326,shapes,targets)

        totals, grade_rows, details = [], [], []
        for year in years:
            strict, covered = self.summary(year,"strict")
            low, low_count = self.summary(year,"low")
            high, high_count = self.summary(year,"high")
            count = int(sum(self.stock.split("芯片",year)))
            assert low_count == high_count <= count
            totals.append([year,stock_number("芯片",count),stock_number("芯片",covered),stock_number("芯片",count-covered),
                           number(100*Decimal(covered)/count,1)+"%",number(sum(strict.values())),
                           stock_number("芯片",low_count),number(sum(low.values())),number(sum(high.values()))])
            for mode_name, split in [("严格",strict),("情景低端",low),("情景高端",high)]:
                grade_rows.append([year,mode_name,*[number(split[g]) for g in GRADES],number(sum(split.values()))])
            rows = []
            for row,rule,values in self.rows[year]:
                evidence = self.batch_evidence((row,rule,values),link)
                rows.append([escape(row["批次"]),row["等级"],stock_number("芯片",row["采用值"]),
                             number(values["strict"]) if values["strict"] is not None else "待折算",
                             number(values["low"]),number(values["high"]),
                             '<details><summary>型号、计算与原文</summary>'+evidence+'</details>'])
            details.append(f'<details><summary>{year} 年 · 批次与出处</summary>'+
                           table(["批次","实物等级","实物万颗","严格等效","情景低端","情景高端","证据"],rows)+'</details>')
        legend = "　".join(f'<span style="color:{color}">■</span> {g} {description}' for g,(description,color) in GRADES.items())
        section("h200-annual","年末可用芯片折合 H200 SXM（万颗等效）",
                '<p>每年独立计算 12 月 31 日存量。各批次实物万颗 × 单颗系数，先求和再四舍五入。覆盖率按实物颗数计算。严格折算要求型号和 FP16 系数可核实，实物颗数仍沿用原底稿的证据等级。</p>',
                '<p>'+legend+'</p><h3>主图 · 型号与 FP16 可核实的批次</h3>',
                annual_chart(False),
                '<h3>情景图 · 纳入型号假设与 BF16 代理</h3><p>2026 年采用中档，Google 百万颗框架按 60 万颗 Ironwood 计入。2027 年起沿用原模型的百万颗兑现假设，当年仍须核实新增交付与留用。实色到情景低端，斜纹延伸到高端，柱顶标高端。区间表示给定实物量下的型号差异，采用型号配比或 BF16 代理的部分归 D。</p>',
                annual_chart(True),
                table(["年末","实物总量（万颗）","严格已覆盖（万颗）","严格待折算（万颗）","严格覆盖率",
                       "严格小计（万颗等效）","情景实物量（万颗）","情景低端（万颗等效）","情景高端（万颗等效）"],totals),
                '<details><summary>按 A、B、C、D 查看等效量（万颗）</summary>'+table(
                    ["年末","口径",*GRADES,"合计"],grade_rows)+'</details>',
                '<h3>逐年复算</h3><p>下表三列等效值均以万颗 H200 SXM 计。展开批次可核对实物来源、型号映射与厂商规格。</p>',*details)
