"""重建 GitHub 首页审阅版与GitHub Pages 展示页 docs/index.html。依赖 openpyxl、Pillow。"""
import calendar
import csv
import hashlib
import json
import os
import re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

from cluster_parameters import (WORKBOOK_NAME, PARAMETER_SOURCE_IDS, chip_count, it_kw, load_aws_sensitivity, load_parameters,
                                parameter_section, source_id, trainium_mix)
from stock_report import CHIP_LEGEND, DISPLAY_UNITS, GRADES, YearEndStock, display_value, report_number, stock_number
from h200_report import H200Report, MID_IRONWOOD_MW
from popup_presentation import PopupPresentation, azure_2026_analysis, chip_batch_sources
from popup_2027 import chip_2027_analysis
from source_library import Library
from pue_parameters import render_table as render_pue_table, power_analysis, budget, source_id as pue_source_id
from popup_guard import assert_locked_popup
from upside_report import upside_section
from PIL import Image, ImageDraw, ImageFont
from chip_chart_style import chart_asset_url

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
IMG = DOCS / "figures"
IMG.mkdir(parents=True, exist_ok=True)
BASE = ROOT / "研究底稿"
PUBLIC = "https://github.com/tomlose549-droid/AnthropicAIDC/blob/main/"
CLAIMS = BASE / "05_展示原型/dist/claims.csv"
ANNUAL = BASE / "06_年度实绩/年度实绩表.csv"
EVENTS = BASE / "06_年度实绩/实绩证据.csv"
INK, MUTED, TEAL, BLUE, GRID = "#183340", "#445b66", "#11695c", "#365988", "#d0dce0"

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

events, claims = map(read_csv, (EVENTS, CLAIMS))
by_id = {row["证据ID"]:row for row in claims}
EVIDENCE = BASE / "信源与采用依据"
ledger_path = EVIDENCE / "逐年采用明细.csv"
index_path = EVIDENCE / "信源索引.csv"
excluded_path = EVIDENCE / "待核与排除.csv"
source_index = read_csv(index_path)
stock = YearEndStock(read_csv(ledger_path),source_index)
excerpt_path = EVIDENCE / "原文摘录" / "采用批次引文.json"
excerpts = json.loads(excerpt_path.read_text(encoding="utf-8"))
h200_path = EVIDENCE / "H200折算" / "规格与批次映射.json"
power_workbook = EVIDENCE / WORKBOOK_NAME
power_chips, power_sources = load_parameters(power_workbook)
power_parameters = {chip["ID"]: chip for chip in power_chips}
aws_facility_mw, aws_t2_share, aws_pue = load_aws_sensitivity(power_workbook)
aws_2026_it_mw = aws_facility_mw / aws_pue
extra_excerpts = {}
for code, source in power_sources.items():
    key = source_id(code)
    if key in excerpts:
        continue
    extra_excerpts[key] = {"title": f'{source["发布方"]} · {code}', "url": source["原文 URL"],
                                     "passages": [{"text": "信源定位摘要 · " + source["可复核内容"]}]}
h200 = H200Report(h200_path, stock, {**excerpts, **extra_excerpts}, power_parameters, aws_t2_share, power_sources, aws_2026_it_mw)
for key, ref in h200.refs.items():
    extra_excerpts[key] = {**ref, "passages": ref.get("passages", [{"text": ref["quote"]}])}
excerpts = {**excerpts, **extra_excerpts}
h200.excerpts = excerpts
popup = PopupPresentation(EVIDENCE / "浮框资料索引.json", {**excerpts, **h200.specs})
for row in stock.rows:
    for key in row["信源ID"].split():
        passages = excerpts[key]["passages"]
        if not any(p["text"].strip() and ("batches" not in p or row["批次"] in p["batches"]) for p in passages):
            raise ValueError(f"缺少批次原文：{key} / {row['批次']}")
years = stock.years
cutoff, = {row["资料截止日"] for row in events+claims}
font_path = os.environ.get("REPORT_CJK_FONT") or next((str(p) for p in (
    Path("C:/Windows/Fonts/msyh.ttc"),Path("/System/Library/Fonts/PingFang.ttc"),
    Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")) if p.is_file()), None)
if not font_path:
    raise SystemExit("请设置 REPORT_CJK_FONT 为支持中文的字体路径。")

def text(draw, xy, value, size=24, color=INK, anchor="lm"):
    draw.text(xy, str(value), font=ImageFont.truetype(font_path, size), fill=color, anchor=anchor)

for metric, filename in [("芯片","chips.png"),("容量","capacity.png")]:
    stock.chart(metric, IMG/filename, Image, ImageDraw, text)
stock.chart("芯片", IMG/"chips-plot.png", Image, ImageDraw, text, include_legend=False)

# 事实图按证据对象排列。客户、设施与框架的范围不同，不绘制可相加的柱高。
def evidence_plot(filename, title, rows):
    image = Image.new("RGB", (1480, 162 + 85 * len(rows)), "white")
    draw = ImageDraw.Draw(image)
    text(draw, (44, 48), title, 36)
    for i, (subject, value, detail) in enumerate(rows):
        y = 110 + i * 85
        draw.line((49, y, 49, y + 56), fill=TEAL, width=5)
        text(draw, (72, y + 13), subject, 24)
        text(draw, (462, y + 11), value, 27, TEAL)
        text(draw, (462, y + 44), detail, 21, MUTED)
    text(draw, (48, image.height - 32), "各行保留原始范围和披露时点；同一批设施或芯片可能出现多次。", 20, MUTED)
    image.save(IMG / filename)

progress_facts = [
    ("2026.08  ·  Barber Lake", "租户部分入场", "现场部署网络机架，客户已验收的关键 IT MW 待披露。"),
    ("2026.11  ·  Barber Lake", "租户在部署计算设备", "Cipher 三季度项目更新；首批 HPC 交付仍列在计划内。"),
    ("2026.11  ·  Corsicana", "租约已生效", "Riot 向 SEC 具名披露，项目仍处于分期交付之前。"),
]
evidence_plot("timeline-facts.png","项目进度 · 已发生的里程碑",progress_facts)

def boundary(value, last=False):
    if "-Q" in value:
        year,quarter=value.split("-Q")
        month = 3*int(quarter) if last else 3*int(quarter)-2
        day = calendar.monthrange(int(year),month)[1] if last else 1
        return date(int(year),month,day)
    if len(value)==7:return date.fromisoformat(value+"-01")
    return date.fromisoformat(value)

def draw_windows():
    image=Image.new("RGB",(1480,515),"white");d=ImageDraw.Draw(image)
    text(d,(44,48),"园区与合同 · 目标交付及起租窗口",38)
    start,end=date(2026,1,1),date(2029,1,1)
    def x(day):return 498+895*(day-start).days/(end-start).days
    for year in range(2026,2029):
        xp=x(date(year,1,1));text(d,(xp+5,105),year,24,MUTED)
        d.line((xp,130,xp,425),fill=GRID,width=2)
    names=["Barber Lake 原交付期限","Barber Lake 修订交付期","Corsicana 一期","Corsicana 二期","Corsicana 三期"]
    for j,(eid,name) in enumerate(zip(("EV-C0","EV-B1","EV-R1","EV-R2","EV-R3"),names)):
        row=by_id[eid];a=row["目标起点"];b=row["目标终点"];yp=151+59*j
        d.line((500,yp,1393,yp),fill=GRID,width=1)
        text(d,(44,yp-8),name,23)
        period=b if not a or a==b else a+" 至 "+b
        text(d,(44,yp+17),period,18,MUTED)
        if not a:
            # 只标示月份的中心位置，旁注保留月精度。
            xp=x(date.fromisoformat(b+"-15"));d.ellipse((xp-8,yp-8,xp+8,yp+8),fill="white",outline=MUTED,width=3)
        elif a==b:
            xp=x(boundary(a));d.polygon([(xp,yp-10),(xp+10,yp),(xp,yp+10),(xp-10,yp)],fill=BLUE)
        else:d.rounded_rectangle((x(boundary(a)),yp-7,x(boundary(b,True)),yp+7),radius=5,fill=TEAL)
    text(d,(44,468),"空心点表示历史截止月，条带表示预计窗口，菱形表示首块与整期目标起租日相同。",21,MUTED)
    image.save(IMG/"timeline.png")
draw_windows()

def esc(v):return escape(str(v),quote=True)
def url(path):return PUBLIC+quote(path.relative_to(ROOT).as_posix())
def link(label, address):return f'<a href="{esc(address)}">{esc(label)}</a>'
def source(r):return link(r["证据ID"],r["一手来源"])
def table(headers, body):
    head=''.join('<th scope="col">'+esc(v)+'</th>' for v in headers)
    cells=''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>\n' for row in body)
    return '<table><thead><tr>'+head+'</tr></thead><tbody>\n'+cells+'</tbody></table>'

def report(image_dir):
    sections=[]
    sec = 'https://www.sec.gov/Archives/edgar/data/'
    filing = sec + '2130357/000162828026074944/anthropicpbc-424b4.htm'
    tx = 'https://comptroller.texas.gov/taxes/data-centers/data-center-lists.php'
    riot = sec + '1167419/000110465926122417/riot-20260930x10q.htm'
    space = sec + '1181412/000162828026042639/spaceexplorationtechnologi.htm'
    lake = sec + '1083301/000162828026071306/terawulfq32026investorpr.htm'
    c1 = 'https://www.anthropic.com/news/higher-limits-spacex'
    def figure(filename,alt):
        path=chart_asset_url(image_dir, filename, IMG)
        img = f'<img src="{path}" alt="{esc(alt)}" width="100%">'
        metric = {"chips.png":"芯片", "capacity.png":"容量"}.get(filename)
        if image_dir != 'figures' or not metric:
            return img
        legend = ""
        if metric == "芯片":
            img = f'<img src="{chart_asset_url(image_dir, "chips-plot.png", IMG)}" alt="{esc(alt)}" width="100%">'
            items = "".join(
                f'<span class="chip-legend-item"><span class="chip-legend-swatch" style="background:{color}" aria-hidden="true"></span>{esc(label)}</span>'
                for label,color in CHIP_LEGEND.values())
            legend = '<div class="chip-legend" aria-label="芯片规模图例"><span class="chip-legend-label">图例</span>' + items + '</div>'
        buttons = []
        for year,grade,val,x,y,w,h in stock.segments[metric]:
            unit = DISPLAY_UNITS[metric]
            label = f"{year} 年{metric} · {grade} 类 · {stock_number(metric,val)} {unit}，查看证据"
            pos = f"left:{x:.6%};top:{y:.6%};width:{w:.6%};height:{h:.6%}"
            buttons.append(f'<button class="segment" type="button" data-group="{metric}/{year}/{grade}" style="{pos}" aria-label="{esc(label)}" aria-haspopup="dialog" aria-expanded="false" aria-controls="source-panel"></button>')
        hint = "" if metric == "芯片" else (
            '<p class="chart-hint">悬停查看原文，点击色段或表中分级数值可固定浮框。'
            + link("仓库原文摘录",url(excerpt_path)) + '</p>')
        return hint + legend + '<div class="stock-chart">'+img+''.join(buttons)+'</div>'
    def section(id,title,*blocks):
        heading = '<h2 align="center">' if id == "chips" else "<h2>"
        sections.append('<section id="'+id+'">\n'+heading+title+'</h2>\n'+'\n'.join(blocks)+'\n</section>')
    section('observed','年末可用存量 · 中档',
        '<p>年末存量按 12 月 31 日计。芯片为万颗，等效算力为万颗 H200 SXM，容量为额定 IT MW。2025 年为回溯估计，2026–2030 年包含分期投产与留用假设。芯片与容量分别按可归属客户的披露覆盖，个别批次的颗数和 IT MW 覆盖范围不同。</p>',
        table(["年末","物理芯片（万颗）","H200 SXM（万颗等效）","额定容量（IT MW）"],[
            [y,stock_number("芯片",sum(stock.split("芯片",y)),places=1),
             report_number(sum(h200.summary(y,"mid")[0].values())),stock_number("容量",sum(stock.split("容量",y)),places=1)]
            for y in years]),
        '<p>A 直接核实，需有对应年末、客户与单位的披露。B 较强依据，允许有限的年末延续推断。C 有据测算，依赖分期或换算。D 情景推测，含较强的兑现、分配或远期续用假设。某级合计为零表示该年没有采用该等级的记录。等级针对具体年份和指标，同一项目的颗数与 MW 可以不同级。</p>',
        '<p>年末测算按项目与批次汇总。各项采用值、证据等级、分期及去重依据见'+link('《逐年采用明细》',url(ledger_path))+'，待确认事项见'+link('《待核与排除》',url(excluded_path))+'。原文可按信源编号在'+link('信源资料索引','sources/index.html')+'中查阅。</p>')
    section('chips','Anthropic可用各类算力芯片规模（万颗）',*stock.section("芯片",figure,table,link))
    power_index = ("sources/index.html" if image_dir == "figures" else
                   "https://tomlose549-droid.github.io/AnthropicAIDC/sources/index.html")
    local_workbook = "../" + quote(power_workbook.relative_to(ROOT).as_posix()) if image_dir == "figures" else ""
    section('cluster-parameters','芯片与集群功耗参数',
            *parameter_section(power_chips, h200.specs, power_sources, excerpts, table, link, url(power_workbook), power_index, local_workbook))
    section('pue-parameters','各厂商与园区PUE参数',
            render_pue_table(table, link, url(EVIDENCE / "PUE参数.json"), power_index))
    aws_count, _ = trainium_mix(power_parameters, aws_2026_it_mw, t2_share=aws_t2_share)
    aws_counterfactual, _ = trainium_mix(power_parameters, aws_facility_mw, t2_share=aws_t2_share)
    section('aws-power-sensitivity','AWS 2026 年新增批次 · 整站功率折算',
            '<p>项目年度中档将 CTSC 的 900 MW 估计按整站功率处理。PUE 1.14 取 AWS 2025 年公布的平均值，具体站点的 PUE 和客户份额仍待核。</p>',
            table(["输入", "用于折算的 IT MW", "估算芯片（万颗）"], [
                [f"中档采用 · {report_number(aws_facility_mw)} MW 整站功率，PUE {aws_pue}",
                 report_number(aws_2026_it_mw), stock_number("芯片", aws_count, places=1)],
                [f"口径对照 · {report_number(aws_facility_mw)} MW 视为 IT 功率",
                 report_number(aws_facility_mw), stock_number("芯片", aws_counterfactual, places=1)],
            ]),
            '<p>'+link("CTSC 报告（PDF 第 95 页）", excerpts["PWR-CTSC"]["url"])+' · '+
            link("AWS PUE 参照", power_sources["PUE"]["原文 URL"])+'</p>')
    h200.render(section,table,link,IMG,image_dir,url(h200_path),popup)
    upside_section(h200,section,link,image_dir,url(h200_path),popup)
    section('capacity','年末园区与云端可用容量 · 中档（IT MW）',
        '<p>2026、2027年Google Ironwood按1,000.0 MW园区整站情景、2027年TPU 8i按2,500.0 MW园区整站情景，均暂按Google自营假设PUE 1.09折为IT。具名园区的明确IT容量再从同口径框架预算中扣除。</p>',
        '<p>2026、2027年的AWS扩容、Azure及Helios按PUE参数表由园区整站情景折为IT；Colossus 1保持Epoch的340.0 IT MW研究估计。明确IT容量不重复扣PUE。2028—2030年沿用原研究口径；Monarch合同约460 MW有IT负载依据，2028年先计230 IT MW为项目分期。'+
        link("查看功率口径核查","sources/index.html#field-audit")+'</p>',
        '<p>具名场址优先列示。为防止场地与设备合同重叠，六个可能承载框架设备的园区全额冲减未映射 TPU 容量，再计余额。这是最大重叠假设，各站的实际芯片归属仍待核实。AWS、Azure NVIDIA、SpaceX、Nscale 及 AMD 首批分别按所列客户批次估计。功率边界或排期依赖假设的行已降级。</p>',
        *stock.section("容量",figure,table,link))
    section('allocation','Google TPU 与 SpaceX 的交付核查',
        '<h3>Google TPU · 三个园区能否另外计入？</h3>',
        table(["园区","原底稿的 2026 年容量假设（IT MW）","客户与交付证据"],[
            ["Abernathy",report_number(168),link("得州登记",tx)+"列 Anthropic 为使用方，登记生效于 2026-01-20。未列 TPU 批次或验收容量。"],
            ["Barber Lake",report_number(168),link("得州登记",tx)+"列 Anthropic 为使用方，登记生效于 2025-11-07。"+link("Cipher 租约修订",sec+"1819989/000181998926000043/cifr-20260924.htm")+"显示逐厅交付预计跨 2026Q4 至 2027Q1。"],
            ["Lake Mariner",report_number(210),link("业主三季报材料",lake)+"列 Fluidstack 合同 378 MW，另有 Core42。"+link("Ars 的实地调查","https://arstechnica.com/ai/2026/09/the-ai-data-center-boom-is-causing-new-accountability-problems/")+"支持 Anthropic 与该址有关，逐厅份额与设备序列待证。"]]),
        '<p>'+link("Google Cloud 公告","https://www.googlecloudpresscorner.com/2025-10-23-Anthropic-to-Expand-Use-of-Google-Cloud-TPUs-and-Services")+'给出的上限为 100 万颗。'+link("SemiAnalysis 的原始研究","https://newsletter.semianalysis.com/p/tpuv7-google-takes-a-swing-at-the")+'估计约 60 万颗走云租用、40 万颗走直接采购。'+link("Anthropic 招股书",filing)+'确认直接租赁的 TPU 部分已上线，未把批次对应到上述三个园区。研究判断为存在实质重叠风险，重叠颗数待证。</p>',
        f'<p>原底稿三园区合计 546 IT MW。若容量独立、全数投产且装载 Ironwood，条件增量约为 {stock_number("芯片", chip_count(546, it_kw(power_parameters, "I7")), places=1)} 万颗。由于客户份额和项目重叠待核，中档采用最大重叠假设。</p>',
        '<h3>SpaceX · 客户协议与交付时间</h3>',
        table(["披露","可核实的规模或日期","研究采用"],[
            [link("Anthropic · 5 月 6 日",c1),"Colossus 1 超过 22 万颗 NVIDIA GPU、超过 300 MW（公告未限定为关键 IT 负载），预计一个月内开放。","一号园区协议规模。"],
            [link("SpaceX · 6 月招股书",space),"两园区早期协议约 32.5 万颗 GPU，5–6 月逐步提供容量。","已涵盖一号园区，不再另加 22 万颗。"],
            [link("SpaceX · 三季度业绩",sec+"1181412/000162828026066482/spaceexplorationtechnologi.htm"),"9 月 30 日公司铭牌算力达 1.7 GW（1,700 MW，供应商铭牌口径）。","涉及多个客户与自用，无法分配给 Anthropic。"],
            [link("Anthropic · 11 月最终招股书",filing),"5–10 月签订及修订数份协议。全部交付后约 31 亿美元/月，预计 12 月达到。","扩约后实际颗数和最终交付日待证。综合存量仅采用早期协议量并按年末延续条件分级。"]]),
        '<p>2025 年末还有独立的规模参照。'+link("Epoch AI 方法说明","https://epoch.ai/data/ai-chip-users-documentation/methodology")+'引述竞争方 OpenAI 对 Anthropic 的约 1.4 GW（1,400 MW）的估计，并讨论其不确定性。其功率边界及覆盖范围与本表不同，仅供对照。</p>')
    azure_framework = excerpts["H05"]
    microsoft_contract = excerpts["H02"]
    framework_quote = azure_framework["passages"][0]["text"]
    contract_quote = "we entered into an agreement with Microsoft"
    section('azure-background','Azure长期合作框架与合同背景',
        '<details id="azure-long-term-framework"><summary>长期合作框架说明</summary>'
        '<p class="popup-source">'+link('Anthropic（2025.11）发布的官方公告 ↗',azure_framework["url"])+'</p>'
        '<p>Anthropic官方公告（2025-11-18）· 《Microsoft, NVIDIA, and Anthropic announce strategic partnerships》· 第2段</p>'
        '<p>'+link('官方公告·第2段 ↗',azure_framework["url"]+'#:~:text='+quote(framework_quote,safe=''))+'</p>'
        '<blockquote lang="en">'+esc(framework_quote)+'</blockquote>'
        '<p>'+link('信源资料索引 ↗','sources/index.html#H05')+'</p>'
        '<p>公告说明长期合作初期最高1.0 GW，覆盖Grace Blackwell和Vera Rubin。该框架没有确认2026年末交付规模，也没有确认全部采用GB300，不作为2026年9.0万颗的直接依据。</p></details>',
        '<details id="azure-contract-background"><summary>合同背景说明</summary>'
        '<p class="popup-source">'+link('Anthropic（2026.11）发布的招股书 ↗',microsoft_contract["url"])+'</p>'
        '<p>Anthropic招股书（2026-11-18）· 《Anthropic, PBC Form 424B4》· 原文印刷第179页，Infrastructure Service Arrangements首段</p>'
        '<p>'+link('招股书·第179页（Microsoft合同） ↗',microsoft_contract["url"]+'#:~:text='+quote(contract_quote,safe=''))+'</p>'
        '<blockquote lang="en">'+contract_quote+'</blockquote>'
        '<p>'+link('信源资料索引 ↗','sources/index.html#H02')+'</p>'
        '<p>招股书披露Microsoft协议及支出承诺，未给出2026年末GB300的已交付颗数。短摘仅确认合同关系，不作为9.0万颗的数量依据。</p></details>')
    ids=["EV-C0","EV-B1","EV-R1","EV-R2","EV-R3"]
    section('timeline','园区交付时间线',
        '<h3>主图 · 已发生的项目进展</h3>',
        figure('timeline-facts.png','Barber Lake 租户入场和设备部署、Corsicana 租约生效。'),
        table(["披露期与项目","已发生的里程碑","可核实范围"],progress_facts),
        '<h3>情景图 · 合同列示的目标窗口</h3>',
        figure('timeline.png','Barber Lake 和 Corsicana 的预计窗口，具体日期与单位见下表。'),
        table(["项目","记录口径","披露窗口","一手来源"],[[esc(by_id[k]["对象"]),"预计逐厅交付" if k=="EV-B1" else "原交付期限" if k=="EV-C0" else f'{report_number(by_id[k]["原文数值"])} IT MW · 目标起租',esc(by_id[k]["观察期或目标期"]),source(by_id[k])] for k in ids]),
        '<p>按关键 IT 负载计，Barber Lake 初始合同 168 MW，追加 39 MW 后合计 207 MW。Riot 三期 400、200、310 MW 合计 910 MW，第二期跨年。'+link("Riot 季报",riot)+'已点名 Anthropic。</p>',
        '<p>合同依据　'+source(by_id["EV-C1"])+' · '+link("Barber Lake 追加合同",by_id["EV-C1"]["补注来源"])+' · '+source(by_id["EV-R0"])+'</p>')
    section('sources','实绩记录与出处',
        '<p>时点数量保留“接近”“至少”“超过”等限定词。相同集群的多次披露、集群与客户总体均有重叠可能。</p>',
        table(["观察年度","披露日期","对象","已证实的状态或数量","证据"],[[r["发生或观察年度"],r["披露日期"],esc(r["项目或协议"]),esc(r["事实状态"]+(" · "+r["数量限定"].split("（")[0]+" "+(stock_number("芯片",r["原文数值"],places=1)+" 万颗" if r["单位"]=="颗" else report_number(r["原文数值"])+" "+r["单位"]) if r["原文数值"] else "")),source(r)] for r in events]),
        '<p>第五步的 '+link("逐条披露口径",url(CLAIMS))+' 与第六步的 '+link("校核意见",url(BASE/"06_年度实绩/第六步校核意见.md"))+' 保留了补注及待补证事项。</p>')
    sections.append('<p>制图方法参考　'+link("Kassis 等，Scientific Agent Skills（2026）","https://doi.org/10.48550/arXiv.2609.00065")+'</p>')
    return '\n\n'.join(sections)

style="""
:root{color-scheme:light;--ink:#173441;--teal:#12695d;--muted:#4d666b;--rule:#cbd8d8}
*{box-sizing:border-box}body{margin:0;background:#f2f6f5;color:var(--ink);font:16px/1.7 Inter,"Microsoft YaHei",sans-serif}
header{background:#123940;color:white;border-bottom:5px solid #5bb9a0}.wrap,main{max-width:1120px;margin:auto;padding:0 clamp(16px,4vw,50px)}
header .wrap{padding-top:24px;padding-bottom:34px}.brand{font-family:"IBM Plex Mono",monospace;color:#b9e6db}
h1{font-size:clamp(28px,5vw,54px);line-height:1.2;letter-spacing:-.045em;margin:.5em 0 .35em}header p{margin:0;color:#dfedeb}
nav{background:white;border-bottom:1px solid var(--rule)}nav .wrap{display:flex;flex-wrap:wrap;gap:8px 23px;padding-top:12px;padding-bottom:12px}
a{color:var(--teal);text-underline-offset:3px}a:focus-visible{outline:3px solid #a55318}
section{margin:24px 0;background:white;border:1px solid var(--rule);border-radius:10px;padding:clamp(14px,3vw,32px)}
h2{font-size:clamp(21px,3vw,30px);line-height:1.25;margin:0 0 14px}p{margin:12px 0;color:var(--muted)}img{width:100%;height:auto;display:block;margin:20px 0}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{padding:11px 12px;border-bottom:1px solid var(--rule);text-align:left;vertical-align:top}
table:has(th:nth-child(7)):not(:has(th:nth-child(8))) th:nth-child(2){border-top:5px solid #234979} table:has(th:nth-child(7)) th:nth-child(3){border-top:5px solid #168577} table:has(th:nth-child(7)) th:nth-child(4){border-top:5px solid #e4ae3a} table:has(th:nth-child(7)) th:nth-child(5){border-top:5px solid #8266a8}
th{background:#e9f2ef;color:#1b4a47}tbody tr:nth-child(even){background:#f7faf9}
details{margin:10px 0}summary{cursor:pointer;font-weight:600;color:var(--teal)}
.cluster-table-scroll{overflow-x:auto}
.cluster-table-scroll:focus-visible{outline:2px solid var(--teal);outline-offset:3px}
.cluster-table-scroll table{min-width:960px}
.cluster-table-scroll table thead th{border-top:0}
.cluster-table-scroll th,.cluster-table-scroll td{padding:9px 8px}
.cluster-table-scroll td:nth-child(n+5):nth-child(-n+8){text-align:right;white-space:nowrap}
.cluster-table-scroll details{margin:0;min-width:6em}
.cluster-table-scroll details[open]{min-width:14em}
.cluster-table-scroll details p{font-size:.87rem;overflow-wrap:anywhere}

.chip-legend{display:flex;align-items:center;flex-wrap:wrap;gap:12px 28px;width:max-content;max-width:calc(100% - 8.1%);box-sizing:border-box;padding:6.99px 16px;margin:0 4.05% 0 auto;border:1px dashed #cbd0d5;border-radius:9px;font-size:14px;line-height:1.5;color:#445b66}
.chip-legend-label{font-size:13px;color:#667b85}
.chip-legend-item{display:inline-flex;align-items:center;gap:7px;white-space:nowrap}
.chip-legend-swatch{width:11px;height:11px;flex:none;border-radius:2px}
@media(max-width:650px){.chip-legend{gap:10px 18px;padding:7.095px 12px;font-size:13px}}
@media(max-width:650px){table{display:block;overflow-x:auto}th,td{min-width:76px;padding:8px}nav a{font-size:.94rem}.cluster-table-scroll table{display:table}}
"""
title="Anthropic 年末算力测算"
intro=f'2025–2030 年末存量 · 实绩资料截止 {cutoff} · 折算依据复核至 {h200.as_of}'
nav=' '.join(f'<a href="#{k}">{v}</a>' for k,v in [('observed','年末总览'),('chips','芯片规模'),('cluster-parameters','芯片与功耗'),('pue-parameters','PUE参数'),('h200-models','单颗 H200 折算'),('h200-annual','年度 H200 等效'),('h200-upside','远期增量试算'),('capacity','园区容量'),('allocation','专项核查'),('timeline','交付时间线'),('sources','证据表')]) + ' ' + link('信源资料索引','sources/index.html')
page=f'<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{style}</style></head><body><header><div class="wrap"><span class="brand">AnthropicAIDC</span><h1>{title}</h1><p>{intro}</p></div></header><nav aria-label="图表导航"><div class="wrap">{nav}</div></nav><main>{report('figures')}</main></body></html>'
source_library = Library(ROOT)
source_library.build(page)
archive_links = {url: row["id"] for row in source_library.records.values() for url in row["urls"]}
sources = {key: {**excerpt, "publisher": stock.sources[key]["发布方"],
                 "indexedUrl": stock.sources[key]["URL"],
                 "date": stock.sources[key]["日期"],
                 "location": excerpt.get("location", stock.sources[key]["原文定位"])}
           for key, excerpt in excerpts.items()}
popup_2025 = json.loads((EVIDENCE / "浮框展示/2025芯片C.json").read_text(encoding="utf-8"))
popup_2026_bc = json.loads((EVIDENCE / "浮框展示/2026芯片BC.json").read_text(encoding="utf-8"))["entries"]
popup_2027 = json.loads((EVIDENCE / "浮框展示/2027芯片D.json").read_text(encoding="utf-8"))
popup_2027_entries = {config["batch"]: config for config in popup_2027["entries"]}

groups = {}
for row in stock.rows:
    key = "/".join(row[column] for column in ("指标", "年末", "等级"))
    caption, primary, site = popup.stock_item(row)
    refs = row["信源ID"].split()
    if row["指标"] == "芯片":
        refs = [ref for ref in refs if ref not in PARAMETER_SOURCE_IDS and ref not in h200.specs]
        refs = chip_batch_sources(row["批次"], refs, row["年末"])
    assert primary in refs and primary in popup.sources, (row["批次"], primary)
    entry = {
        "name": row["批次"], "value": float(display_value(row["指标"], row["采用值"])), "unit": DISPLAY_UNITS[row["指标"]],
        "caption": caption, "site": site, "reason": row["采用与去重理由"],
        "sources": [primary, *[key for key in refs if key != primary]]}
    if (row["指标"], row["年末"], row["批次"]) == ("芯片", "2026", "新增 Trainium 混合批次"):
        t2_mw = aws_2026_it_mw * aws_t2_share
        t3_mw = aws_2026_it_mw - t2_mw
        t2_kw, t3_kw = (it_kw(power_parameters, model) for model in ("T2", "T3"))
        t2_count, t3_count = chip_count(t2_mw, t2_kw), chip_count(t3_mw, t3_kw)
        split = (f"Trainium2/Trainium3各{report_number(aws_t2_share * 100, 0)}%功率"
                 if aws_t2_share == 1 - aws_t2_share else
                 f"Trainium2 {report_number(aws_t2_share * 100)}%、Trainium3 {report_number((1 - aws_t2_share) * 100)}%功率")
        entry["analysis"] = {
            "summary": f"总功率{report_number(aws_facility_mw)}MW，按{split}分配，"
                       f"折算Trainium2约{stock_number('芯片', t2_count)}万颗，"
                       f"折算Trainium3约{stock_number('芯片', t3_count)}万颗，合计{stock_number('芯片', row['采用值'])}万颗。",
            "formula": f"将Center for Technology & Statecraft研究报告的 {report_number(aws_facility_mw)} MW 估计按整站功率处理，"
                       f"除以 AWS 2025 年平均 PUE {aws_pue}，得 {report_number(aws_2026_it_mw)} IT MW。"
                       f"Trainium2 按 {report_number(t2_mw)} IT MW ÷ {report_number(t2_kw, 3)} kW/颗，约 {t2_count:,} 颗。"
                       f"Trainium3 按 {report_number(t3_mw)} IT MW ÷ {report_number(t3_kw, 3)} kW/颗，约 {t3_count:,} 颗。"}
    elif row["指标"] == "芯片" and row["批次"] == "2026 TPU 扩容批次":
        ironwood_kw = it_kw(power_parameters, "I7")
        ironwood_count = chip_count(budget("2026 TPU 扩容批次", row["年末"], MID_IRONWOOD_MW), ironwood_kw)
        assert ironwood_count == int(row["采用值"])
        entry["analysis"] = {
            "summary": f"总功率{report_number(MID_IRONWOOD_MW)} IT MW，按TPU7x（Ironwood）技术参数，"
                       f"折算TPU7x（Ironwood）芯片约{stock_number('芯片', row['采用值'])}万颗。",
            "formula": f"将博通管理层发言实录中约1.0 GW的Ironwood部署规模，按Epoch AI的IT功率口径{report_number(MID_IRONWOOD_MW)} MW。"
                       f"TPU7x（Ironwood）按 {report_number(MID_IRONWOOD_MW)} IT MW ÷ {report_number(ironwood_kw, 3)} kW/颗，"
                       f"约 {ironwood_count:,} 颗，即{stock_number('芯片', ironwood_count)}万颗。"
                       + ("\n具体AIDC园区未披露" if row["年末"] != "2026" else "")}
    if key == popup_2025["group"] and row["批次"] == popup_2025["batch"]:
        entry["presentation"] = popup_2025["presentation"]
        entry["panelHeading"] = popup_2025["panelHeading"]
        entry["sourceOverrides"] = {key: {**sources[key], **override}
                                    for key, override in popup_2025["sourceOverrides"].items()}
        values = {"chip_count": f"{int(row['采用值']):,}", "wan_count": stock_number("芯片", row["采用值"])}
        entry["analysis"] = {key: template.format(**values) for key, template in popup_2025["analysis"].items()}
    if key == "芯片/2026/D" and row["批次"] == "2026 TPU 扩容批次":
        entry["presentation"] = {**popup.sources[primary]["chipBatch"],
                                 "caption": "Google 新增{quantity} · TPU7x（Ironwood）"}
    for config in popup_2026_bc:
        if key == config["group"] and row["批次"] == config["batch"]:
            entry["sources"] = config["sources"]
            entry["presentation"] = config["presentation"]
            entry["panelHeading"] = config["panelHeading"]
            entry["sourceOverrides"] = {key: {**sources[key], **override}
                                        for key, override in config["sourceOverrides"].items()}
            values = {"chip_count": f"{int(row['采用值']):,}", "wan_count": stock_number("芯片", row["采用值"])}
            entry["analysis"] = {key: template.format(**values) for key, template in config["analysis"].items()}
    azure_analysis = azure_2026_analysis(row, power_parameters, stock.rows)
    if azure_analysis:
        entry["analysis"] = azure_analysis
    if key == popup_2027["group"]:
        config = popup_2027_entries[row["批次"]]
        for field in ("sources", "presentation", "panelHeading"):
            entry[field] = config[field]
        entry["sourceOverrides"] = {ref: {**sources[ref], **override}
                                    for ref, override in config["sourceOverrides"].items()}
        entry["analysis"] = chip_2027_analysis(row, power_parameters, stock.rows, aws_t2_share)
        if "longTermAgreement" in config:
            entry["longTermAgreement"] = config["longTermAgreement"]
    if revised := power_analysis(row, power_parameters, aws_t2_share):
        entry["analysis"] = revised
        pue_ref = pue_source_id(row["批次"], row["年末"])
        entry["sources"] = [ref for ref in entry["sources"] if ref != "EPOCHIT"]
        if pue_ref not in entry["sources"]:
            entry["sources"].append(pue_ref)
        if row["批次"] == "2026 TPU 扩容批次" and "longTermAgreement" in entry:
            entry["longTermAgreement"] = dict(entry["longTermAgreement"])
            entry["longTermAgreement"]["judgment"] = entry["longTermAgreement"]["judgment"].replace(
                "81.6万颗", stock_number("芯片", row["采用值"]) + "万颗")
    groups.setdefault(key, []).append(entry)
assert_locked_popup(EVIDENCE / "浮框展示/2025芯片C已确认.json",
                    {"groups": groups, "sources": sources, "popupSources": popup.sources})
assert_locked_popup(EVIDENCE / "浮框展示/2026芯片D已确认.json",
                    {"groups": groups, "sources": sources, "popupSources": popup.sources})
# Display-only grouping approved by the user; source rows and model grades remain intact.
groups["芯片/2025/B"] = groups.pop("芯片/2025/C")
groups["芯片/2026/B"] += groups.pop("芯片/2026/C")
retained_2027, other_2027 = stock.chip_2027_display_groups()
entries_2027 = {entry["name"]: entry for entry in groups.pop("芯片/2027/D")}
groups["芯片/2027/B"] = [entries_2027[row["批次"]] for row in retained_2027]
groups["芯片/2027/D"] = [entries_2027[row["批次"]] for row in other_2027]
# User-approved popup order; quantities and each entry remain unchanged.
order_2026_d = ["新增 Trainium 混合批次", "Azure GPU 批次", "2026 TPU 扩容批次"]
order_2027_b = ["2026 TPU 扩容批次", "Trainium2 基础批次", "Colossus 1+2 早期合约"]
groups["芯片/2026/D"].sort(key=lambda entry: order_2026_d.index(entry["name"]))
groups["芯片/2027/B"].sort(key=lambda entry: order_2027_b.index(entry["name"]))
payload = json.dumps({"groups": groups, "sources": sources, "popupSources": popup.sources,
                      "archiveLinks": archive_links},
                     ensure_ascii=False).replace("<", "\\u003c")
evidence_version = hashlib.sha256((DOCS / "evidence.js").read_bytes()).hexdigest()[:12]
evidence_style_version = hashlib.sha256((DOCS / "evidence.css").read_bytes()).hexdigest()[:12]
upside_version = hashlib.sha256((DOCS / "upside.js").read_bytes()).hexdigest()[:12]
panel = ('<aside hidden id="source-panel" class="source-panel" role="dialog" aria-labelledby="source-heading">'
         '<div class="panel-head"><div class="panel-heading"><h3 id="source-heading"></h3><div id="source-subheading" class="source-subheading"></div></div>'
         '<button type="button" class="close-panel" aria-label="固定证据浮框">固定</button></div>'
         '<div class="panel-body"></div></aside>'
         f'<script id="stock-evidence" type="application/json">{payload}</script>'
         f'<script defer src="evidence.js?v={evidence_version}"></script><script defer src="upside.js?v={upside_version}"></script>')
page = page.replace("</head>", f'<link rel="stylesheet" href="evidence.css?v={evidence_style_version}"></head>').replace("</body>", panel+"</body>")
(DOCS/"index.html").write_text(page,encoding="utf-8")
# 首页采用 GitHub 可直接渲染的 HTML 子集；复用同一表格和图片。
preview=report('docs/figures').replace('href="#h200-upside"', 'href="https://tomlose549-droid.github.io/AnthropicAIDC/index.html#h200-upside"')
preview=preview.replace('href="sources/index.html"', 'href="https://tomlose549-droid.github.io/AnthropicAIDC/sources/index.html"')
preview=re.sub(r'<section id="[^"]+">\n|\n</section>','',preview)
path=ROOT/"README.md"
old=path.read_text(encoding="utf-8")
start="<!-- report:start -->"; end="<!-- report:end -->"
block=start+"\n\n"+f"## {title}\n\n{intro}\n\n[打开 GitHub Pages 展示页](https://tomlose549-droid.github.io/AnthropicAIDC/index.html)\n\n"+preview+"\n\n"+end
if start in old:
    prefix,tail=old.split(start,1);_,suffix=tail.split(end,1);old=prefix+block+suffix
else:
    head,rest=old.split("\n",1);old=head+"\n\n"+block+"\n"+rest
path.write_text(old,encoding="utf-8")
