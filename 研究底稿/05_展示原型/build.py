"""从同项目第四步裁定工作簿生成离线页面与 CSV。依赖 openpyxl。"""
import calendar
import csv
import re
from datetime import date
from html import escape
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "dist"
SOURCE = ROOT.parent / "04_独立试填" / "试填差异与裁定.xlsx"
workbook = load_workbook(SOURCE, read_only=True, data_only=True)

def sheet(name):
    rows = workbook[name].iter_rows(min_row=4, values_only=True)
    header = next(rows)
    return [dict(zip(header, row)) for row in rows if row[0] is not None]

def h(value):
    return escape(str(value or ""), quote=True)

def record_id(code):
    return "EV-" + code

scope = sheet("核对摘要")[0]["结论与使用方法"]
cutoff = re.search(r"公开资料截止\s*(\d{4}-\d{2}-\d{2})", scope)[1]
checked = re.search(r"核对日期\s*(\d{4}-\d{2}-\d{2})", scope)[1]
sources = {r["一手来源"]: r for r in sheet("来源清单")}
objects = {r["对象ID"]: r for r in sheet("对象口径")}
details = {(r["对齐键"], r["字段"]): r["裁定或处理"] for r in sheet("逐字段对照") if r["工作表"] == "公开证据"}
rows = {}
for claim in sheet("主张裁定"):
    code = claim["主张"]
    eid = record_id(code)
    origin = sources[claim["一手来源"]]
    supplement = code == "C0"
    obj = origin["对象"] if supplement else details[eid, "对象ID"]
    r = {"证据ID": eid, "对象ID": obj, "对象": claim["对象"],
         "统计边界": objects[obj]["身份与统计边界"],
         "指标": "交付窗口" if supplement else details[eid, "指标"],
         "芯片型号或范围": "不适用" if supplement else details[eid, "芯片型号"]}
    for name in ("裁定状态","数量限定","原文数值","单位","功率边界","披露日期","观察日期","观察期或目标期","目标起点","目标终点","展示类别","原文核查与年度处理","前版证据ID"):
        r[name] = claim[name]
    r.update({"发布方": details[("EV-C1" if supplement else eid), "发布方"],
              "原文定位": "公告开头交期摘要" if supplement else details[eid, "页码或章节"],
              "一手来源": origin["一手来源"], "核对方式": "裁定时补录" if supplement else "双模型提取并裁定",
              "资料截止日": cutoff})
    r["校核补注"] = ""
    r["补注来源"] = ""
    if code == "C1":
        r["校核补注"] = "168 MW 仅覆盖初始合同。2025-11-20 另签 39 MW 关键 IT，两个批次合计 207 MW；设施总容量口径为 300 MW。所列容量均为合同规模。"
        r["补注来源"] = "https://investors.cipherdigital.com/news-releases/news-release-details/cipher-mining-signs-additional-56-mw-10-year-ai-hosting/"
    if code == "G2":
        r["校核补注"] = "公告以整体 Google Cloud 扩容为主语；其中包括 TPU，未给出 TPU 单独对应的 GW。"
        r["芯片型号或范围"] = "Google Cloud 整体扩容（含 TPU）"
    if code in rows or any(ch in r["一手来源"] for ch in '"<>') or not r["一手来源"].startswith("https://"):
        raise ValueError(f"证据ID或来源无效 {eid}")
    rows[code] = r
workbook.close()

def amount(r):
    n = r["原文数值"]
    if n is None:
        return "仅披露交期"
    q = {"精确":"","大于":"超过","接近":"接近","至多":"至多"}.get(r["数量限定"],r["数量限定"])
    if r["证据ID"] == "EV-G2":
        q = "远超"
    if r["单位"] == "颗" and n >= 10000 and n % 10000 == 0:
        return f'{q} {n//10000} 万颗'.strip()
    return f'{q} {n:g} {r["单位"]}'.strip()

def link(r):
    return f'<a class="source" href="{h(r["一手来源"])}" target="_blank" rel="noopener noreferrer">{h(r["发布方"])}原文</a>'

def to_record(r):
    return f'<a class="eid" href="#{h(r["证据ID"])}">{h(r["证据ID"])}</a>'

def chip_card(code):
    r = rows[code]
    return f"""<article class="card"><div class="card-meta"><span class="badge">{h(r['展示类别'])}</span>{to_record(r)}</div>
    <h3>{h(r['对象'])}</h3><p class="amount">{h(amount(r))}</p>
    <p class="chiptype">{h(r['芯片型号或范围'])}</p><footer><span>披露于 {h(r['披露日期'])}</span>{link(r)}</footer></article>"""

def date_bound(raw, last):
    parts = str(raw).split("-"); y = int(parts[0])
    if len(parts) == 1: return date(y,12,31) if last else date(y,1,1)
    month = parts[1]
    if month.startswith("Q"):
        m = 3*int(month[1:]) - (0 if last else 2)
    else:
        m = int(month)
    d = int(parts[2]) if len(parts) == 3 else (calendar.monthrange(y,m)[1] if last else 1)
    return date(y,m,d)

windows = ["C0","B1","R1","R2","R3"]
years = [int(str(rows[c]["目标终点"])[:4]) for c in windows]
first, end = date(min(years),1,1),date(max(years)+1,1,1)
def pos(d):
    return (d-first).days / (end-first).days * 100

def timeline(code):
    r = rows[code]; start, finish = r["目标起点"], r["目标终点"]
    # 单端月份以月份范围表示，避免捏造具体的合同日。
    left, right = pos(date_bound(start or finish,False)),pos(date_bound(finish,True))
    period = str(finish) if not start or start==finish else f"{start} – {finish}"
    css = "historic" if code=="C0" else "instant" if left==right else "window"
    label = {"B1":"修订后逐厅交付","C0":"原定交付期限"}.get(code,r["对象"].replace("Corsicana ",""))
    desc = r["展示类别"] if code in ("C0","B1") else amount(r)
    return f"""<div class="timeline-row"><div class="phase"><strong>{h(label)}</strong> <span>{h(desc)}</span></div>
    <div class="plot"><div class="rail"><b class="{css}" style="--left:{left:.4f}%;--width:{right-left:.4f}%"></b></div>
    <div class="dates">{h(period)} · {to_record(r)}</div></div></div>"""

def axis():
    return ''.join(f'<span style="left:{pos(date(y,1,1)):.4f}%">{y}</span>' for y in range(first.year,end.year))

def site_title(code):
    r = rows[code]
    extra = f'<p class="timeline-note">{h(r["校核补注"])} <a href="{h(r["补注来源"])}">扩容公告</a></p>' if r["补注来源"] else ""
    return f'<div class="site-title"><h3>{h(r["对象"])}</h3><span>{h(amount(r))} · 关键 IT</span>{to_record(r)}</div>' + extra

def evidence_row(code,r):
    eid = r["证据ID"]; value = amount(r)
    when = r["观察期或目标期"] or r["观察日期"]
    if r["指标"] == "交付窗口": value = r["目标终点"] if not r["目标起点"] else f'{r["目标起点"]} – {r["目标终点"]}'
    group = "芯片" if r["单位"]=="颗" else "云容量" if r["单位"]=="GW" else "园区"
    prev = r["前版证据ID"]
    prevlink = f' · 前版 <a href="#{h(prev)}">{h(prev)}</a>' if prev else ''
    supplement = h(r["校核补注"])
    if r["补注来源"]:
        supplement += f' <a href="{h(r["补注来源"])}">补注原文</a>'
    return f"""<tr id="{h(eid)}" data-group="{group}"><td><span class="mono">{h(eid)}</span></td>
    <td><details><summary>{h(r['对象'])}</summary><p>{h(r['原文核查与年度处理'])}{prevlink}</p><p>统计边界　{h(r['统计边界'])}</p>{'<p>'+supplement+'</p>' if supplement else ''}</details></td>
    <td>{h(value)}</td><td>{h(r['展示类别'])}</td><td>{h(when)}</td><td><time>{h(r['披露日期'])}</time><br>{link(r)}</td></tr>"""

DEST.mkdir(exist_ok=True)
with (DEST/"claims.csv").open("w",encoding="utf-8-sig",newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(next(iter(rows.values()))))
    writer.writeheader();writer.writerows(rows.values())
template = (ROOT/"page.template.html").read_text(encoding="utf-8")
tokens = {"cutoff":cutoff,"checked":checked,"count":str(len(rows)),"sources":str(len(sources)),
 "chips":''.join(chip_card(c) for c in ("A1","T1","G1")),"axis":axis(),
 "barber":site_title("C1")+''.join(timeline(c) for c in ("C0","B1")),
 "riot":site_title("R0")+''.join(timeline(c) for c in ("R1","R2","R3")),
 "table":''.join(evidence_row(c,r) for c,r in rows.items())}
(DEST/"index.html").write_text(re.sub(r"@@(\w+)@@",lambda m:tokens[m[1]],template),encoding="utf-8")
print(f"{len(rows)} 条证据，{len(sources)} 个原文链接。")

