"""年度图、表与明细共享同一批已采用记录。"""
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from html import escape
from math import ceil, cos, sin, pi, hypot
from PIL import Image, ImageDraw
from chip_chart_style import CHIP_PALETTE, paint_chip_segment

GRADES = {"A": ("直接核实", CHIP_PALETTE["A"]), "B": ("较强依据", CHIP_PALETTE["B"]),
          "C": ("有据测算", CHIP_PALETTE["C"]), "D": ("情景推测", CHIP_PALETTE["D"])}
CHIP_GRADES = {grade: (label, CHIP_PALETTE[grade]) for grade, (label, _) in GRADES.items()}
CHIP_LEGEND = {"B": ("在用规模", CHIP_PALETTE["B"]),
               "D": ("新增规模", CHIP_PALETTE["D"])}

DISPLAY_UNITS = {"芯片": "万颗", "容量": "IT MW"}


def legend_frame(image, box, radius=9):
    """E2's light grey one-pixel outline, smoothed like the approved preview."""
    scale = 4
    height = ceil(box[3]) + 3
    layer = Image.new("RGBA", (image.width * scale, height * scale))
    draw = ImageDraw.Draw(layer)
    left, top, right, bottom = box
    points = []
    for cx, cy, start in ((right-radius, top+radius, -90),
                           (right-radius, bottom-radius, 0),
                           (left+radius, bottom-radius, 90),
                           (left+radius, top+radius, 180)):
        points.extend((cx+radius*cos((start+i*90/40)*pi/180),
                       cy+radius*sin((start+i*90/40)*pi/180)) for i in range(41))
    points.append(points[0])
    distance = 0
    for (x0,y0),(x1,y1) in zip(points,points[1:]):
        length = hypot(x1-x0,y1-y0)
        offset = 0
        while offset < length:
            phase = distance % 13
            step = min(length-offset, (8 if phase < 8 else 13)-phase)
            if step < 1e-7:
                distance += 1e-6
                continue
            if phase < 8:
                a, b = offset/length, (offset+step)/length
                draw.line(tuple(v * scale for v in (
                    x0+(x1-x0)*a, y0+(y1-y0)*a,
                    x0+(x1-x0)*b, y0+(y1-y0)*b)), fill="#cbd0d5", width=scale)
            offset += step
            distance += step
    layer = layer.resize((image.width, height), Image.Resampling.LANCZOS)
    image.paste(layer, (0, 0), layer)

def display_value(metric, raw):
    value = Decimal(raw)
    return value / 10000 if metric == "芯片" else value

def report_number(value, places=1):
    rounded = Decimal(str(value)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return f"{rounded:,.{places}f}"


def stock_number(metric, raw, places=1):
    return report_number(display_value(metric, raw), places)

class YearEndStock:
    def __init__(self, rows, sources):
        self.rows = rows
        self.sources = {r["信源ID"]:r for r in sources}
        self.years = sorted({int(r["年末"]) for r in rows})
        self.values = defaultdict(lambda: Decimal(0))
        self.segments = {}
        seen = set()
        for row in rows:
            key = (row["指标"], int(row["年末"]), row["路线"], row["批次"])
            grade = row["等级"]
            amount = Decimal(row["采用值"])
            assert row["单位"] == {"芯片":"颗", "容量":"IT MW"}[key[0]]
            assert key[0] != "芯片" or amount == amount.to_integral_value()
            assert key not in seen and grade in GRADES and amount>0
            assert all(self.sources[k]["URL"].startswith("http") for k in row["信源ID"].split())
            seen.add(key)
            self.values[key[:2]+(grade,)]+=amount

    def split(self, metric, year):
        return [self.values[metric, year, grade] for grade in GRADES]

    def chip_2027_display_groups(self):
        """按2026年的展示顺序归组留用批次，纯新增在前、含既有规模在后。"""
        previous = [r for r in self.rows if (r["指标"], r["年末"]) == ("芯片", "2026")]
        current = [r for r in self.rows if (r["指标"], r["年末"]) == ("芯片", "2027")]
        identity = lambda r: (r["路线"], r["批次"])
        previous_by_id = {identity(r): r for r in previous}
        current_by_id = {identity(r): r for r in current}
        # 2026年绿色(B+C)在前，紫色(D)在后；组内沿用原有项目顺序。
        previous = sorted(previous, key=lambda r: 0 if r["等级"] in ("B", "C") else 1)
        retained = [current_by_id[identity(r)] for r in previous
                    if identity(r) in current_by_id
                    and Decimal(r["采用值"]) == Decimal(current_by_id[identity(r)]["采用值"])]
        retained_ids = {identity(r) for r in retained}
        new = [r for r in current if identity(r) not in previous_by_id]
        changed = [r for r in current if identity(r) in previous_by_id and identity(r) not in retained_ids]
        assert len(retained) + len(new) + len(changed) == len(current)
        return retained, new + changed

    def display_split(self, metric, year):
        values = self.split(metric, year)
        if metric == "芯片" and year in (2025, 2026):
            values[1] += values[2]
            values[2] = Decimal(0)
        if metric == "芯片" and year == 2027:
            retained, _ = self.chip_2027_display_groups()
            retained_total = sum((Decimal(r["采用值"]) for r in retained), Decimal(0))
            assert all(r["等级"] == "D" for r in retained)
            values[1] += retained_total
            values[3] -= retained_total
        return values

    def chart(self, metric, path, image_module, draw_module, text, include_legend=True):
        compact = metric == "芯片"
        chart_grades = CHIP_GRADES if compact else GRADES
        chart_top = 144 if include_legend else 90
        height = chart_top + 450 if compact else 650
        image=image_module.new("RGB",(1480,height),"white")
        self.segments[metric] = []
        draw=draw_module.Draw(image)
        unit = DISPLAY_UNITS[metric]
        if compact and include_legend:
            half_height = 48 * .86 / 2
            legend_frame(image, (1016,42-half_height,1420,42+half_height))
            text(draw,(1032,42),"图例",20,color="#667b85")
            x = 1108
            for label,color in CHIP_LEGEND.values():
                paint_chip_segment(image, (x,35,x+14,49), color)
                caption = label
                text(draw,(x+24,42),caption,20,color="#445b66")
                x += 192
        elif not compact:
            text(draw,(54,51),f"年末可用{metric} · 按采用值的证据等级",38)
            for n,(g,(label,color)) in enumerate(GRADES.items()):
                x=57+n*330
                paint_chip_segment(image, (x,98,x+22,120), color)
                text(draw,(x+35,110),f"{g}  {label}",23)
        totals=[float(display_value(metric,sum(self.split(metric,y)))) for y in self.years]
        step=250 if metric=="芯片" else 4000
        ceiling=ceil(max(totals)/step)*step
        left,right,top,bottom=140,1420,chart_top if compact else 200,chart_top+335 if compact else 535
        def ypos(v):return bottom-(bottom-top)*v/ceiling
        text(draw,(54,top-40),unit,22)
        for tick in range(0,ceiling+1,step):
            y=ypos(tick)
            draw.line((left,y,right,y),fill="#d3dfe3",width=2)
            text(draw,(left-12,y),report_number(tick),20,anchor="rm")
        for i,year in enumerate(self.years):
            x=left+(i+.5)*(right-left)/len(self.years)
            total=0
            for val,(grade,(_,color)) in zip(self.display_split(metric,year),chart_grades.items()):
                if val:
                    upper=total+float(display_value(metric,val))
                    box = (x-44,ypos(upper),x+44,ypos(total))
                    paint_chip_segment(image, box, color)
                    self.segments[metric].append((year, grade, val,
                        (x-44)/image.width, ypos(upper)/image.height,
                        88/image.width, (ypos(total)-ypos(upper))/image.height))
                    total=upper
            label=stock_number(metric,sum(self.split(metric,year)),places=1)
            text(draw,(x,ypos(total)-9),label,21,anchor="mb")
            text(draw,(x,bottom+33),year,22,anchor="mm")
        text(draw,(54,bottom+76),"柱顶为已纳入批次的综合估计。图下可核对批次和信源。",21)
        image.save(path)

    def section(self, metric, figure, table, link):
        unit=DISPLAY_UNITS[metric]
        prefix="chips" if metric=="芯片" else "capacity"
        headers=["年末",*[f"{g} {v[0]}" for g,v in GRADES.items()],"A+B",f"合计（{unit}）"]
        summary=[]
        details=[]
        families=[]
        for y in self.years:
            anchor=f"{prefix}-{y}"
            vals=self.display_split(metric,y)
            summary.append([link(y,"#"+anchor),*[stock_number(metric,v,places=1) for v in [*vals,sum(vals[:2]),sum(vals)]]])
            rows=[r for r in self.rows if int(r["年末"])==y and r["指标"]==metric]
            body=[]
            for r in rows:
                cites=" · ".join(link(k,self.sources[k]["URL"]) for k in r["信源ID"].split())
                body.append([escape(r["批次"]),r["等级"],stock_number(metric,r["采用值"],places=1),escape(r["采用与去重理由"]),cites])
            details.append(f'<details id="{anchor}"><summary>{y} 年 · {len(rows)} 个采用批次</summary>'+table(["项目 / 批次","等级",unit,"采用及去重依据","出处"],body)+'</details>')
            if metric=="芯片":
                vals_by_family=[]
                for family in ("AWS","Google","NVIDIA","AMD"):
                    counts=[int(r["采用值"]) for r in rows if r["路线"]==family]
                    vals_by_family.append(stock_number(metric,sum(counts),places=1) if counts else "未计入")
                families.append([y,*vals_by_family])
        blocks=[figure(prefix+".png",f"{metric}年度四色堆叠柱图，数值见下表"),table(headers,summary)]
        if families:
            blocks+=["<h3>各芯片家族（万颗）</h3>",table(["年末","AWS Trainium","Google TPU","NVIDIA GPU","AMD GPU"],families)]
        return blocks+["<h3>逐年采用明细与信源</h3>",*details]
