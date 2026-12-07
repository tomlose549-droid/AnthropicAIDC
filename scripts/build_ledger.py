"""由历史输入和现行规则生成供网页与下载共用的年末测算。"""
import csv
import json
from pathlib import Path
from openpyxl import load_workbook

from cluster_parameters import WORKBOOK_NAME, load_parameters, source_id
from h200_report import IRONWOOD_COUNTS, MID_IRONWOOD_MW, TPU_POWER, chips_from_mw, tpu_framework_mw
from stock_report import report_number

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "研究底稿" / "01_历史测算"
OUT = BASE.parent / "信源与采用依据"
OUT.mkdir(exist_ok=True)
a, b = [load_workbook(next(BASE.glob(g)), read_only=True, data_only=True)
        for g in ("*v3_1.xlsx", "*v3.xlsx")]
_, power_sources, aws_2026 = load_parameters(OUT / WORKBOOK_NAME)
ctsc = power_sources["CTSC"]
ctsc_id = source_id("CTSC")
sources = {}
for r in list(a["原始信源"].values)[4:]:
    if r[0] and str(r[10]).startswith("http"):
        sources[r[0]] = (r[1], r[2], r[3], r[5], r[10])
sources["AWSDEC"] = ("Amazon", "2026-12-01", "Trainium3SR and Trainium4", "Trainium / Claude models", "https://www.aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip")
sources["SEMI"] = ("SemiAnalysis", "2025", "Google TPUv7", "600k rented / 400k upfront，研究者估计", "https://newsletter.semianalysis.com/p/tpuv7-google-takes-a-swing-at-the")
sources["CIPHER"] = ("Cipher / SEC","2026-09-25","Barber Lake Lease Amendment","分厅交付窗口","https://www.sec.gov/Archives/edgar/data/1819989/000181998926000043/cifr-20260924.htm")
sources[ctsc_id] = (ctsc["发布方"], "2026-12", "A US-China Net Assessment in AI Compute",
                    "Anthropic 小节的 Amazon Trainium 条目", ctsc["原文 URL"])
inputs = {r[0]:(i,r) for i,r in enumerate(a["模型输入"].values,1) if r[2]=="当前采用"}
sites = {}
for i,r in enumerate(b.worksheets[2].values,1):
    if isinstance(r[6],(int,float)):
        sites.setdefault(r[2],{})[int(r[0])] = (i,r)
years = range(2025,2031)
rows, omitted = [], []
used = set()
mapping = json.loads((OUT / "H200折算/规格与批次映射.json").read_text(encoding="utf-8"))
rules = {r["batch"]: r for r in mapping["rules"]}
for key, ref in mapping["refs"].items():
    sources[key] = (ref["title"].split(" · ")[0], "", ref["title"], ref["title"], ref["url"])

def add(y, metric, route, batch, value, grade, refs, decision):
    if metric == "芯片":
        rule = rules[batch]
        rule = rule | rule.get("by_year", {}).get(str(y), {})
        refs = " ".join(dict.fromkeys([*refs.split(), *rule["refs"]]))
    used.update(refs.split())
    rows.append([y,metric,"颗" if metric=="芯片" else "IT MW",route,batch,round(value,3),grade,refs,decision])

def reject(name, metric, refs, reason):
    used.update(refs.split())
    omitted.append([name,metric,refs,reason])

def selected(prefix,y):
    return next((v[y] for k,v in sites.items() if prefix in k and y in v),None)

for y in years:
    j=y-2025
    def chips(*args): add(y,"芯片",*args)
    def power(*args): add(y,"容量",*args)
    def both(route,batch,count,mw,chipgrade,mwgrade,refs,why):
        chips(route,batch,count,chipgrade,refs,why)
        power(route,batch,mw,mwgrade,refs,why)
    count = 500000 if y==2025 else 1000000
    ref = "AWS03 AWS05" if y==2025 else "AWS01 AWSDEC"
    both("AWS","Trainium2 基础批次",count,count*1.2/1000,
         "C" if y==2025 else "B" if y==2026 else "D","D",ref,
         ("Rainier 年内接近 50 万颗，取代表值，假定年底仍供客户使用。" if y==2025 else "2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。")+"系统IT按每颗1.2 kW估算。覆盖Rainier，不再叠加站点。")
    if y==2025:
        continue
    if y == 2026:
        aws_count = sum(part["count"] for part in aws_2026.values())
        aws_mw = sum(part["mw"] for part in aws_2026.values())
        detail = "。".join(
            f'{part["name"]} 按 {part["mw"]:,.0f} MW ÷ {part["kw"]:.2f} kW/颗折合 {part["count"]:,} 颗'
            for part in aws_2026.values()
        )
        aws_note = (
            f'Center for Technology & Statecraft（2026 年 12 月）中档估计 {aws_mw:,.0f} MW。'
            f'暂按集群 IT 功率折算。{detail}。两代合计约 {report_number(aws_count / 10000)} 万颗。'
            '中档汇总假设新增批次可单列。实际交付、功率口径及与基础百万颗的重叠待核。'
        )
        aws_refs = f"AWS01 {ctsc_id}"
    else:
        aws_row = [18, 30, 42, 54][y - 2027]
        aws_count = b.worksheets[1].cell(aws_row, 4).value
        aws_mw = aws_count * 1.25 / 1000
        aws_note = (
            f'新增代际批次与基础百万颗分别计入。年末分期按 {aws_mw:,.0f} IT MW、1.25 kW/颗测算。'
            '站点、云池及新协议上限不再叠加。'
        )
        aws_refs = "AWS01"
    both("AWS", "新增 Trainium 混合批次", aws_count, aws_mw, "D", "D", aws_refs, aws_note)
    chips("Google","2026 TPU 扩容批次",IRONWOOD_COUNTS["mid"],"D","G01 H02 SEMI",
          f"中档按约 {MID_IRONWOOD_MW:,} IT MW ÷ 约 1.7 kW/颗取整，后续年度假定留用。百万颗为协议上限。托管园区和早期未分配 TPU 均不另加。")
    # 同一去重预算覆盖场地与可能部署在其中的设备。归类是模型分配，而非机型鉴定。
    named=0
    refs_for_net=set()
    for code,refs,grade in [("COR","G08","C"),("ROC","G08","C"),("JUS","G12 G13","C"),("RIV","G15","C"),("BAR","CIPHER G19 G24 SR2_05","D"),("ABE","G19 G20","D")]:
        _,r=inputs[code]
        value=r[5+j]
        if code=="BAR" and y==2026: value=51
        if not value: continue
        name=r[1]
        why="按具名合同和参考排期延续，假定交付后全年末可用。优先计场地，同时从未定位框架扣减同额。"
        if code in ("BAR","ABE"): why+="客户登记支持场址关系；全额客户份额为假设。"
        if code=="BAR" and y==2026:
            refs+=" SR2_06"; why+="采用首批 51 MW 排期，客户验收容量待披露。"
        power("具名园区",name,value,grade,refs,why)
        named+=value
        refs_for_net.update(refs.split())
    gnext=tpu_framework_mw(y)
    if gnext:
        chips("Google","新一代 TPU 框架",chips_from_mw(gnext, TPU_POWER["mid"]),"D","G02 G03 G04",
              f"中档按 {gnext:,} IT MW ÷ {TPU_POWER['mid']} kW/颗估算。2027 年假定先投 2.5 GW，2028 年起假定首个 5 GW 可用。")
    google_total=MID_IRONWOOD_MW+gnext
    assert named<=google_total
    power("未映射框架","TPU 容量扣除具名园区后的余额",google_total-named,"D",
          " ".join(sorted({"G01","G03","SEMI"}|refs_for_net)) + " AVGOQ3 EPOCHGW" + (" AVGO8I" if gnext else ""),
          f"中档既有 Ironwood 约 {MID_IRONWOOD_MW:,} IT MW + 新框架 {gnext:,} IT MW − 具名园区 {named:g} IT MW。按最大重叠假设扣减，场地与设备的实际对应关系待核。")
    azrow=selected("Microsoft Azure 1GW",y)
    _,az=azrow
    power("Azure","NVIDIA 云合同",az[6],"D","H05 H02","沿用分期 200／600／1,000 MW 及留用假设，按关键 IT 容量计一次。")
    chips("NVIDIA","Azure GPU 批次",round(az[6]*1000/2),"D","H05 H02",
          f"中档按 {az[6]:,} IT MW 和 2 kW/颗折算为 GB300 中的单颗 GPU。")
    if y<=2028:
        chips("NVIDIA","Colossus 1+2 早期合约",325000,"C" if y==2026 else "D","H03 H02","早期两园区约 32.5 万颗，假设 2026 年爬坡完成，2027–2028 年继续使用。")
        power("SpaceX","Colossus 1 客户份额",340,"C" if y==2026 else "D","H04 H02 H28","按一号园区 340 IT MW 估计。官方披露超过 300 MW，功率边界和二号园区客户份额待核。")
    if y>=2027:
        mw=inputs["AMD1"][1][5+j]
        power("AMD","Helios 首批",mw,"D","H01 H02","首批按 2027 年 500 MW、2028 年起 1,000 MW 估计，假设独立于 TPU 和 Azure NVIDIA 负载。")
        chips("AMD","Helios MI455X 首批",int(mw*1000*40//10440)*72,"D","H01 H02 H38","按每 10,440 kW 支持 40 架、每架 72 颗测算，先取整架数。")
    mw=inputs["MON"][1][5+j]
    if mw:
        both("NVIDIA","Monarch 专属 Rubin 批次",round(mw*1000/3),mw,"D","D","H06 H07","专属批次按 230／460 MW 分期和 3 kW/颗估算，假设独立于 Azure 合约。")
reject("SpaceX 扩约、2029–2030 年续用","芯片/容量","H02 H03 H04","待核终期客户颗数、二号园区专属 MW 和 2029–2030 年续用。主表采用 2026–2028 年早期合约颗数与一号园区 MW。")
reject("AWS 2027 年站点分期与协议释放","芯片/容量","AWS01","两项历史排期各为 600 MW，项目对应及独立性待核。主表保留混合批次的合同兑现情景。")
reject("AMD Helios 后续可选 1 GW","芯片/容量","H01 H02","协议上限与首批容量分别记录，待核后续批次的行权及交付。")
reject("早期 TPU、早期多云 Hopper、MI355X","芯片/容量","G01 H02 H35","有使用关系，客户数量及与后续批次的重叠待核。")
reject("Lake Mariner、Barber Lake、Abernathy TPU","芯片","G13 G19 SEMI G01","三个园区折算的 43.68 万颗可能已包含在 TPU 框架内，待核设备和合同映射。")
reject("Lake Mariner 客户 MW","容量","G13 G30","租约含其他客户，Anthropic 份额待核，容量保留在未映射余额内。")
reject("CoreWeave、Lambda、Beacon Point、Theseus、其他候选园区","芯片/容量","H02 H08 R01","服务关系、投资金额或园区建设不足以分配客户年度份额。")
for keyword in ("Tydal","SYD1","EverWind","Western Downs"):
    name,v=next((k,v) for k,v in sites.items() if keyword in k)
    i,r=next(iter(v.values()))
    key=f"园区{i}"
    sources[key]=(name.split(" (")[0],"","项目或报道","候选园区公开披露",r[9])
    reject(name,"芯片/容量",key,"保留候选。客户年末分期、关键 IT 边界或与设备池映射待核。")
def write(name,head,data):
    with (OUT/name).open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(head.split("|"))
        writer.writerows(data)
write("逐年采用明细.csv","年末|指标|单位|路线|批次|采用值|等级|信源ID|采用与去重理由",rows)
write("信源索引.csv","信源ID|发布方|日期|标题|原文定位|URL",[[k,*sources[k]] for k in sorted(used | mapping["refs"].keys())])
write("待核与排除.csv","对象|指标|信源ID|处理理由",omitted)
a.close()
b.close()
