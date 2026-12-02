"""重建 GitHub 首页审阅版与GitHub Pages 展示页 docs/index.html。依赖 openpyxl、Pillow。"""
import calendar
import csv
import os
import re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

from openpyxl import load_workbook
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
IMG = DOCS / "figures"
IMG.mkdir(parents=True, exist_ok=True)
BASE = ROOT / "研究底稿"
PUBLIC = "https://github.com/tomlose549-droid/AnthropicAIDC/blob/main/"
AUDIT = BASE / "02_体检/底稿体检与差异清单.xlsx"
CLAIMS = BASE / "05_展示原型/dist/claims.csv"
ANNUAL = BASE / "06_年度实绩/年度实绩表.csv"
EVENTS = BASE / "06_年度实绩/实绩证据.csv"
INK, MUTED, TEAL, BLUE, GRID = "#183340", "#445b66", "#11695c", "#365988", "#d0dce0"

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

annual, events, claims = map(read_csv, (ANNUAL, EVENTS, CLAIMS))
by_id = {row["证据ID"]:row for row in claims}
workbook = load_workbook(AUDIT, read_only=True, data_only=True)
sheet = workbook["年度复算"]
data = {r[0]:r[2:8] for r in sheet.values if len(r)>=8 and r[0] != r[1]}
workbook.close()
years = data["指标"]
cutoff, = {row["资料截止日"] for row in events+claims}
font_path = os.environ.get("REPORT_CJK_FONT") or next((str(p) for p in (
    Path("C:/Windows/Fonts/msyh.ttc"),Path("/System/Library/Fonts/PingFang.ttc"),
    Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")) if p.is_file()), None)
if not font_path:
    raise SystemExit("请设置 REPORT_CJK_FONT 为支持中文的字体路径。")

def text(draw, xy, value, size=24, color=INK, anchor="lm"):
    draw.text(xy, str(value), font=ImageFont.truetype(font_path, size), fill=color, anchor=anchor)

def quantity_chart(file, title, labels, series, scale, ticks, unit):
    image = Image.new("RGB", (1480, 598), "white")
    d = ImageDraw.Draw(image)
    text(d,(44,54),title,39)
    for j,(name,color) in enumerate(zip(labels,(TEAL,BLUE))):
        x=48+j*580
        d.rectangle((x,104,x+24,120),fill=color)
        text(d,(x+35,112),name,25)
    left, top, width, height = 128,188,1218,300
    ceiling=ticks[-1]
    def y(v): return top+height-v/ceiling*height
    text(d,(48,159),unit,21,MUTED)
    for tick in ticks:
        yp=y(tick);d.line((left,yp,left+width,yp),fill=GRID,width=2)
        text(d,(left-15,yp),f"{tick:,}",21,MUTED,"rm")
    for i,year in enumerate(years):
        center=left+(i+0.5)*width/len(years)
        for j,(values,color) in enumerate(zip(series,(TEAL,BLUE))):
            v=values[i]/scale; x=center+(j-.5)*62
            if v>ceiling: raise ValueError("图形超出刻度，请调整轴上限")
            if v>0:d.rectangle((x-22,y(v),x+22,top+height),fill=color)
            label=f"{v:.1f}".rstrip("0").rstrip(".") if scale!=1 else f"{v:,.0f}"
            text(d,(x,y(v)-10),label,21,color,"mb")
        text(d,(center,top+height+30),year,23,anchor="mm")
    text(d,(48,563),"柱高按原始数值绘制。各年数值和统计范围见下表。",21,MUTED)
    image.save(IMG/file)

quantity_chart("chips.png","芯片采用量 · 两份模型的年度输出",
    ["ChatGPT｜已量化批次小计","Gemini｜基准情景期末芯片"],
    [data["已量化物理芯片"],data["期末芯片"]],10000,[0,300,600,900,1200],"万颗")
quantity_chart("capacity.png","数据中心容量 · 两种覆盖范围",
    ["ChatGPT｜七个具名合同","Gemini｜期末园区及框架"],
    [data["七个具名合同"],data["期末园区及框架"]],1,[0,5000,10000,15000,20000],"IT MW")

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

chip_facts = [
    ("2025.10  ·  AWS Rainier", "接近 50 万颗 Trainium2", "集群已上线，Anthropic 已使用；客户年末分配量未知。"),
    ("2026.04 / 12  ·  Amazon", "超过 100 万颗 Trainium2", "训练和服务 Claude 的时点数量，12 月初由 Amazon 再次披露。"),
    ("2026.05–06  ·  SpaceX", "约 32.5 万颗 NVIDIA GPU", "两座园区早期协议包含的数量；5 月单园区披露已包含在该范围。"),
    ("2026.11  ·  招股书", "Google TPU 部分上线，AMD GPU 已使用", "公司披露四类芯片架构，TPU 与 AMD 客户可用颗数未披露。"),
]
campus_facts = [
    ("2026.05  ·  Colossus 1", "超过 300 MW", "协议拟于一个月内开放的容量；原文未明确关键 IT 功率边界。"),
    ("2026.11  ·  Lake Mariner", "378 MW 关键 IT 已签给 Fluidstack", "包括已投运和建设中的机房，Anthropic 可用份额未知。"),
    ("2026.11  ·  Corsicana", "910 MW 关键 IT 已签约", "Riot 点名 Anthropic；计划自 2027 年分块交付。"),
    ("2026.11  ·  Anthropic Direct", "首个设施已投运", "公司确认运营状态；该披露未量化园区额定 MW。"),
]
progress_facts = [
    ("2026.08  ·  Barber Lake", "租户部分入场", "现场部署网络机架，客户已验收的关键 IT MW 待披露。"),
    ("2026.11  ·  Barber Lake", "租户在部署计算设备", "Cipher 三季度项目更新；首批 HPC 交付仍列在计划内。"),
    ("2026.11  ·  Corsicana", "租约已生效", "Riot 向 SEC 具名披露，项目仍处于分期交付之前。"),
]
for file, title_text, facts in [
    ("chips-facts.png", "芯片 · 公开披露的数量与使用状态", chip_facts),
    ("capacity-facts.png", "园区 · 可核实的容量边界与投运状态", campus_facts),
    ("timeline-facts.png", "项目进度 · 已发生的里程碑", progress_facts),
]:
    evidence_plot(file, title_text, facts)

gemini_path = BASE / "01_基线/Anthropic_Compute_Campus_Chip_Analysis_2025_2030_v3.xlsx"
families = ("AWS", "Google", "NVIDIA", "AMD")
family_counts = {year: {} for year in years}
model_book = load_workbook(gemini_path, read_only=True, data_only=True)
for raw_year, vendor, model, count, *_ in model_book["表1_年度芯片使用总量"].values:
    if vendor in families and isinstance(count, int):
        counts = family_counts[int(raw_year)]
        counts[vendor] = counts.get(vendor, 0) + count
model_book.close()
for year, total in zip(years, data["期末芯片"]):
    if sum(family_counts[year].values()) != total:
        raise ValueError(f"{year} 芯片分类和与原模型不一致")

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
def fmt(v):return f'{v:,.1f}'.rstrip('0').rstrip('.') if isinstance(v,float) else f'{v:,}' if isinstance(v,int) else esc(v)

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
        path=f'{image_dir}/{filename}'
        return f'<img src="{path}" alt="{esc(alt)}" width="100%">'
    def section(id,title,*blocks):
        sections.append('<section id="'+id+'">\n<h2>'+title+'</h2>\n'+'\n'.join(blocks)+'\n</section>')
    section('observed','各年末的总体规模',
        '<p>统计对象为 12 月 31 日可供 Anthropic 训练或提供服务的物理加速芯片，以及可归属该客户的园区额定关键 IT 容量（MW）。云端租用与直接部署均在研究范围内。一个批次只计一次。实际运行小时和利用率可另行补充。</p>',
        table(["年末","全公司可核实总量（颗 / MW）","模型估计的总体规模（颗）","模型估计的总体容量（IT MW）"],
              [[y,"年末盘点未披露" if int(y)==2025 else "年末未到",fmt(n),fmt(m)]
               for y,n,m in zip(years,data["期末芯片"],data["期末园区及框架"])]),
        '<p>右两列取 Gemini 原表的广覆盖情景，以便逐年比较；2025 年为回溯估算。它假定合同按模型排期兑现、已纳入批次持续可用，并按机型系统功率折算部分颗数。各年度均未取得覆盖全部供应商的客户年末实数。2026 年仅改变三园区与 Google TPU 的重叠假设，模型即变动 436,800 颗，详见专项核查。</p>',
        '<p>每年列示已核实的事件和年内时点。2025 年缺少全公司年末盘点，2026 年的年末晚于本版截止日。两年均缺完整的新增实装颗数和客户验收 MW。</p>',
        table(["年度","已核实事件","可量化的时点记录"],[[r["年度"],esc(r["已核实事件"]),esc(r["可量化的年内快照"])] for r in annual]),
        '<p>数据与限制见 '+link("年度实绩表",url(ANNUAL))+'、'+link("实绩证据",url(EVENTS))+'。</p>')
    modelrows=zip(years,data["已量化物理芯片"],data["期末芯片"])
    section('chips','2025–2030 年芯片模型',
        '<h3>主图 · 已披露的芯片数量与使用状态</h3>',
        figure('chips-facts.png','各时点及芯片家族的数量和使用状态，文字见下表。'),
        table(["观察期与对象","原文支持的规模","适用范围"],chip_facts),
        '<p>原文　'+link("Rainier",by_id["EV-A1"]["一手来源"])+' · '+link("Amazon 12 月更新","https://www.aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip")+' · '+link("SpaceX 招股书",space)+' · '+link("Anthropic 招股书",filing)+'</p>',
        '<h3>情景图 · 年末可用物理芯片</h3>',
        '<p>两份 AI 工作簿的原始情景并列展示。ChatGPT 按默认参考排期小计可量化批次，Gemini 给出基准情景的期末规模。批次覆盖变化也会改变小计，因此不能从柱高之差推断实际装机或退役。</p>',
        figure('chips.png','两份原始模型逐年芯片量，单位万颗。精确值列于下表。'),
        table(["年度","ChatGPT 已量化批次（颗）","Gemini 期末模型（颗）"],[[y,fmt(a),fmt(b)] for y,a,b in modelrows]),
        '<h3>Gemini 情景按芯片家族拆分（颗）</h3>',
        table(["年末","AWS Trainium","Google TPU","NVIDIA GPU","AMD GPU"],[[y,*[fmt(family_counts[y].get(f,"未列入")) for f in families]] for y in years]),
        '<p>2027 年 ChatGPT 小计减少 862,120 颗，其中 100 万颗 Trainium2 因后续年份缺披露而移出小计。Gemini 延续既有批次，并按交付排期和系统功率推算新增芯片。两列不能作为预测区间的两个端点。</p>')
    section('capacity','2025–2030 年园区容量模型',
        '<h3>主图 · 已披露的园区额定容量及状态</h3>',
        figure('capacity-facts.png','四项容量或运营披露，合同与运行状态见下表。'),
        table(["披露期与对象","容量或状态","边界与交付条件"],campus_facts),
        '<p>原文　'+link("Colossus 1",c1)+' · '+link("Lake Mariner",lake)+' · '+link("Corsicana",riot)+' · '+link("Anthropic Direct",filing)+'</p>',
        '<h3>情景图 · 年末关键 IT 容量</h3>',
        '<p>功率单位为关键 IT 兆瓦。ChatGPT 只列七个具名合同；Gemini 还计入框架安排。两列覆盖范围不同，应分别阅读。2025 年的零表示该模型组取零。</p>',
        figure('capacity.png','两个覆盖范围的年度容量模型，单位 IT MW。数值列于下表。'),
        table(["年度","ChatGPT 七个具名合同（IT MW）","Gemini 园区及框架（IT MW）"],
            [[y,fmt(a),fmt(b)] for y,a,b in zip(years,data["七个具名合同"],data["期末园区及框架"])]),
        '<p>两图数据取自 '+link("底稿体检与差异清单",url(AUDIT))+' 的“年度复算”表，第 5、7、25、28 行。图中芯片数换算为万颗，表内保留原始颗数。</p>')
    section('allocation','Google TPU 与 SpaceX 的交付核查',
        '<h3>Google TPU · 三个园区能否另外计入？</h3>',
        table(["园区","Gemini 2026 年输入","客户与交付证据"],[
            ["Abernathy","168 MW",link("得州登记",tx)+"列 Anthropic 为使用方，登记生效于 2026-01-20。未列 TPU 批次或验收容量。"],
            ["Barber Lake","168 MW",link("得州登记",tx)+"列 Anthropic 为使用方，登记生效于 2025-11-07。"+link("Cipher 租约修订",sec+"1819989/000181998926000043/cifr-20260924.htm")+"显示逐厅交付预计跨 2026Q4 至 2027Q1。"],
            ["Lake Mariner","210 MW",link("业主三季报材料",lake)+"列 Fluidstack 合同 378 MW，另有 Core42。"+link("Ars 的实地调查","https://arstechnica.com/ai/2026/09/the-ai-data-center-boom-is-causing-new-accountability-problems/")+"支持 Anthropic 与该址有关，逐厅份额与设备序列待证。"]]),
        '<p>'+link("Google Cloud 公告","https://www.googlecloudpresscorner.com/2025-10-23-Anthropic-to-Expand-Use-of-Google-Cloud-TPUs-and-Services")+'给出的上限为 100 万颗。'+link("SemiAnalysis 的原始研究","https://newsletter.semianalysis.com/p/tpuv7-google-takes-a-swing-at-the")+'估计约 60 万颗走云租用、40 万颗走直接采购。'+link("Anthropic 招股书",filing)+'确认直接租赁的 TPU 部分已上线，未把批次对应到上述三个园区。研究判断为存在实质重叠风险，重叠颗数待证。</p>',
        '<p>仅改变重叠假设，固定其余 Gemini 输入。三园区 546 MW 按 1.25 kW/颗折合 436,800 颗。假设这些全部已含在百万框架，2026 年全公司情景为 3,050,000 颗；假设全部独立则为 3,486,800 颗。两个数都保留框架取满、园区按时交付等假设。功率重复须另核同一设施和功率边界。</p>',
        '<h3>SpaceX · 客户协议与交付时间</h3>',
        table(["披露","可核实的规模或日期","研究采用"],[
            [link("Anthropic · 5 月 6 日",c1),"Colossus 1 超过 22 万颗 NVIDIA GPU、超过 300 MW，预计一个月内开放。","一号园区协议规模。"],
            [link("SpaceX · 6 月招股书",space),"两园区早期协议约 32.5 万颗 GPU，5–6 月逐步提供容量。","已涵盖一号园区，不再另加 22 万颗。"],
            [link("SpaceX · 三季度业绩",sec+"1181412/000162828026066482/spaceexplorationtechnologi.htm"),"9 月 30 日公司铭牌算力达 1.7 GW。","涉及多个客户与自用，无法分配给 Anthropic。"],
            [link("Anthropic · 11 月最终招股书",filing),"5–10 月签订及修订数份协议。全部交付后约 31 亿美元/月，预计 12 月达到。","扩约后实际颗数和最终交付日待证。Gemini 的 38 万颗仅进入情景。"]]),
        '<p>2025 年末还有独立的规模参照。'+link("Epoch AI 方法说明","https://epoch.ai/data/ai-chip-users-documentation/methodology")+'引述竞争方 OpenAI 对 Anthropic 的约 1.4 GW 估计，并讨论其不确定性。该估计的功率边界与 Gemini 的 862 IT MW 未对齐，仅供对照。</p>')
    ids=["EV-C0","EV-B1","EV-R1","EV-R2","EV-R3"]
    section('timeline','园区交付时间线',
        '<h3>主图 · 已发生的项目进展</h3>',
        figure('timeline-facts.png','Barber Lake 租户入场和设备部署、Corsicana 租约生效。'),
        table(["披露期与项目","已发生的里程碑","可核实范围"],progress_facts),
        '<h3>情景图 · 合同列示的目标窗口</h3>',
        figure('timeline.png','Barber Lake 和 Corsicana 的预计窗口，具体日期与单位见下表。'),
        table(["项目","记录口径","披露窗口","一手来源"],[[esc(by_id[k]["对象"]),"预计逐厅交付" if k=="EV-B1" else "原交付期限" if k=="EV-C0" else f'{by_id[k]["原文数值"]} MW · 目标起租',esc(by_id[k]["观察期或目标期"]),source(by_id[k])] for k in ids]),
        '<p>Barber Lake 初始合同 168 MW，追加 39 MW 后合计 207 MW 关键 IT。Riot 三期 400、200、310 MW 合计 910 MW，第二期跨年。'+link("Riot 季报",riot)+'已点名 Anthropic。</p>',
        '<p>合同依据　'+source(by_id["EV-C1"])+' · '+link("Barber Lake 追加合同",by_id["EV-C1"]["补注来源"])+' · '+source(by_id["EV-R0"])+'</p>')
    section('sources','实绩记录与出处',
        '<p>时点数量保留“接近”“至少”“超过”等限定词。相同集群的多次披露、集群与客户总体均有重叠可能。</p>',
        table(["观察年度","披露日期","对象","已证实的状态或数量","证据"],[[r["发生或观察年度"],r["披露日期"],esc(r["项目或协议"]),esc(r["事实状态"]+(" · "+r["数量限定"].split("（")[0]+" "+fmt(int(r["原文数值"]))+" "+r["单位"] if r["原文数值"] else "")),source(r)] for r in events]),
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
th{background:#e9f2ef;color:#1b4a47}tbody tr:nth-child(even){background:#f7faf9}
@media(max-width:650px){table{display:block;overflow-x:auto}th,td{min-width:76px;padding:8px}nav a{font-size:.94rem}}
"""
title="Anthropic 芯片与算力中心"
intro=f'工作簿截止 {cutoff}，公开材料复核至 2026-12-03。逐年查看可核实的规模和年末可用量情景。'
nav=' '.join(f'<a href="#{k}">{v}</a>' for k,v in [('observed','年末总览'),('chips','芯片规模'),('capacity','园区容量'),('allocation','专项核查'),('timeline','交付时间线'),('sources','证据表')])
page=f'<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{style}</style></head><body><header><div class="wrap"><span class="brand">AnthropicAIDC</span><h1>{title}</h1><p>{intro}</p></div></header><nav aria-label="图表导航"><div class="wrap">{nav}</div></nav><main>{report('figures')}</main></body></html>'
(DOCS/"index.html").write_text(page,encoding="utf-8")
# 首页采用 GitHub 可直接渲染的 HTML 子集；复用同一表格和图片。
preview=report('docs/figures')
preview=re.sub(r'<section id="[^"]+">\n|\n</section>','',preview)
path=ROOT/"README.md"
old=path.read_text(encoding="utf-8")
start="<!-- report:start -->"; end="<!-- report:end -->"
block=start+"\n\n"+f"## {title}\n\n{intro}\n\n展示页入口文件为 docs/index.html，图表图片位于 docs/figures/。\n\n"+preview+"\n\n"+end
if start in old:
    prefix,tail=old.split(start,1);_,suffix=tail.split(end,1);old=prefix+block+suffix
else:
    head,rest=old.split("\n",1);old=head+"\n\n"+block+"\n"+rest
path.write_text(old,encoding="utf-8")
