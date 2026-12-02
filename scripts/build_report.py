"""重建 GitHub 首页审阅版与可离线打开的 docs/index.html。依赖 openpyxl、Pillow。"""
import base64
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

def report(embedded):
    sections=[]
    def figure(filename,alt):
        png=IMG/filename
        path='data:image/png;base64,'+base64.b64encode(png.read_bytes()).decode() if embedded else "docs/figures/"+filename
        return f'<img src="{path}" alt="{esc(alt)}" width="100%">'
    def section(id,title,*blocks):
        sections.append('<section id="'+id+'">\n<h2>'+title+'</h2>\n'+'\n'.join(blocks)+'\n</section>')
    section('observed','公开披露的年度实绩',
        '<p>每年列示已核实的事件和年内时点。2025 年缺少全公司年末盘点，2026 年的年末晚于本版截止日。两年均缺完整的新增实装颗数和客户验收 MW。</p>',
        table(["年度","已核实事件","可量化的时点记录"],[[r["年度"],esc(r["已核实事件"]),esc(r["可量化的年内快照"])] for r in annual]),
        '<p>数据与限制见 '+link("年度实绩表",url(ANNUAL))+'、'+link("实绩证据",url(EVENTS))+'。</p>')
    modelrows=zip(years,data["已量化物理芯片"],data["期末芯片"])
    section('chips','2025–2030 年芯片模型',
        '<p>两份 AI 工作簿的原始情景并列展示。ChatGPT 按默认参考排期小计可量化批次，Gemini 给出基准情景的期末规模。批次覆盖变化也会改变小计，因此不能从柱高之差推断实际装机或退役。</p>',
        figure('chips.png','两份原始模型逐年芯片量，单位万颗。精确值列于下表。'),
        table(["年度","ChatGPT 已量化批次（颗）","Gemini 期末模型（颗）"],[[y,fmt(a),fmt(b)] for y,a,b in modelrows]))
    section('capacity','2025–2030 年园区容量模型',
        '<p>功率单位为关键 IT 兆瓦。ChatGPT 只列七个具名合同；Gemini 还计入框架安排。两列覆盖范围不同，应分别阅读。2025 年的零表示该模型组取零。</p>',
        figure('capacity.png','两个覆盖范围的年度容量模型，单位 IT MW。数值列于下表。'),
        table(["年度","ChatGPT 七个具名合同（IT MW）","Gemini 园区及框架（IT MW）"],
            [[y,fmt(a),fmt(b)] for y,a,b in zip(years,data["七个具名合同"],data["期末园区及框架"])]),
        '<p>两图数据取自 '+link("底稿体检与差异清单",url(AUDIT))+' 的“年度复算”表，第 5、7、25、28 行。图中芯片数换算为万颗，表内保留原始颗数。</p>')
    ids=["EV-C0","EV-B1","EV-R1","EV-R2","EV-R3"]
    section('timeline','园区交付时间线',
        figure('timeline.png','Barber Lake 和 Corsicana 的预计窗口，具体日期与单位见下表。'),
        table(["项目","记录口径","披露窗口","一手来源"],[[esc(by_id[k]["对象"]),"预计逐厅交付" if k=="EV-B1" else "原交付期限" if k=="EV-C0" else f'{by_id[k]["原文数值"]} MW · 目标起租',esc(by_id[k]["观察期或目标期"]),source(by_id[k])] for k in ids]),
        '<p>Barber Lake 初始合同 168 MW，追加 39 MW 后合计 207 MW 关键 IT。Riot 三期 400、200、310 MW 合计 910 MW。第二期跨年，各年交付量待证。上述合同文件未点名终端实验室。</p>',
        '<p>合同依据　'+source(by_id["EV-C1"])+' · '+link("Barber Lake 追加合同",by_id["EV-C1"]["补注来源"])+' · '+source(by_id["EV-R0"])+'</p>')
    section('sources','实绩记录与出处',
        '<p>时点数量保留“接近”“至少”“超过”等限定词。相同集群的多次披露、集群与客户总体均有重叠可能。</p>',
        table(["观察年度","披露日期","对象","已证实的状态或数量","证据"],[[r["发生或观察年度"],r["披露日期"],esc(r["项目或协议"]),esc(r["事实状态"]+(" · "+r["数量限定"].split("（")[0]+" "+fmt(int(r["原文数值"]))+" "+r["单位"] if r["原文数值"] else "")),source(r)] for r in events]),
        '<p>第五步的 '+link("逐条披露口径",url(CLAIMS))+' 与第六步的 '+link("校核意见",url(BASE/"06_年度实绩/第六步校核意见.md"))+' 保留了补注及待补证事项。</p>')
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
intro=f'资料截止 {cutoff}。年度实绩覆盖 2025–2026 年，模型对照延伸至 2030 年。'
nav=' '.join(f'<a href="#{k}">{v}</a>' for k,v in [('observed','年度实绩'),('chips','芯片模型'),('capacity','园区容量'),('timeline','交付时间线'),('sources','证据表')])
page=f'<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{style}</style></head><body><header><div class="wrap"><span class="brand">AnthropicAIDC</span><h1>{title}</h1><p>{intro}</p></div></header><nav aria-label="图表导航"><div class="wrap">{nav}</div></nav><main>{report(True)}</main></body></html>'
(DOCS/"index.html").write_text(page,encoding="utf-8")
# 首页采用 GitHub 可直接渲染的 HTML 子集；复用同一表格和图片。
preview=report(False)
preview=re.sub(r'<section id="[^"]+">\n|\n</section>','',preview)
path=ROOT/"README.md"
old=path.read_text(encoding="utf-8")
start="<!-- report:start -->"; end="<!-- report:end -->"
block=start+"\n\n"+f"## {title}\n\n{intro}\n\n[单文件 HTML](docs/index.html) 可通过文件页的下载按钮保存，浏览器打开即可离线阅读。\n\n"+preview+"\n\n"+end
if start in old:
    prefix,tail=old.split(start,1);_,suffix=tail.split(end,1);old=prefix+block+suffix
else:
    head,rest=old.split("\n",1);old=head+"\n\n"+block+"\n"+rest
path.write_text(old,encoding="utf-8")
