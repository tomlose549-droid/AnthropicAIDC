"""由历史输入和现行规则生成供网页与下载共用的年末测算。"""
import csv
import json
from decimal import Decimal
from pathlib import Path
from openpyxl import load_workbook

from cluster_parameters import WORKBOOK_NAME, chip_count, it_kw, it_mw, load_aws_sensitivity, load_parameters, source_id, trainium_mix
from h200_report import IRONWOOD_LIMIT, MID_IRONWOOD_MW, tpu_framework_mw
from pue_parameters import PROFILES, budget, conversion, boundary_text, export_tables, rounding_note, source_id as pue_source_id

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "研究底稿" / "01_历史测算"
OUT = BASE.parent / "信源与采用依据"
OUT.mkdir(exist_ok=True)
power_chips, power_sources = load_parameters(OUT / WORKBOOK_NAME)
parameters = {chip["ID"]: chip for chip in power_chips}
aws_facility_mw, aws_t2_share, aws_pue = load_aws_sensitivity(OUT / WORKBOOK_NAME)
aws_2026_it_mw = budget("新增 Trainium 混合批次", 2026, aws_facility_mw / aws_pue)
a, b = [load_workbook(next(BASE.glob(g)), read_only=True, data_only=True)
        for g in ("*v3_1.xlsx", "*v3.xlsx")]
sources = {}
for r in list(a["原始信源"].values)[4:]:
    if r[0] and str(r[10]).startswith("http"):
        sources[r[0]] = (r[1], r[2], r[3], r[5], r[10])
sources["AWSDEC"] = ("Amazon", "2026-12-01", "Trainium3SR and Trainium4", "Trainium / Claude models", "https://www.aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip")
sources["SEMI"] = ("SemiAnalysis", "2025", "Google TPUv7", "600k rented / 400k upfront，研究者估计", "https://newsletter.semianalysis.com/p/tpuv7-google-takes-a-swing-at-the")
sources["CIPHER"] = ("Cipher / SEC","2026-09-25","Barber Lake Lease Amendment","分厅交付窗口","https://www.sec.gov/Archives/edgar/data/1819989/000181998926000043/cifr-20260924.htm")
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
for code, ref in power_sources.items():
    sources[source_id(code)] = (ref["发布方"], ref["发布时间"], code, ref["可复核内容"], ref["原文 URL"])
ctsc = power_sources["CTSC"]
ctsc_id = source_id("CTSC")
ctsc_citation = json.loads((OUT / "原文摘录/采用批次引文.json").read_text(encoding="utf-8"))[ctsc_id]
sources[ctsc_id] = (ctsc["发布方"], ctsc_citation["date"], ctsc_citation["title"],
                    ctsc_citation["location"], ctsc["原文 URL"])

# 保留已核定的报告发布方、完整标题和页码，避免重建时退回工作簿简称。
sources["PWR-T3W"] = ("国金证券", "2026-06", "AIDC 行业中期策略：算力重塑电力边界，电源、液冷与现场能源共振升级",
                       "PDF 第 43 页，AI 芯片功耗对比图", power_sources["T3W"]["原文 URL"])

for profile in PROFILES.values():
    sources[profile["source_id"]] = (profile["publisher"], profile["period"], profile["basis"], "PUE参数表适用范围", profile["url"])


def add(y, metric, route, batch, value, grade, refs, decision):
    power_batch = {"NVIDIA 云合同": "Azure GPU 批次", "Helios 首批": "Helios MI455X 首批"}.get(batch, batch)
    pue_ref = pue_source_id(power_batch, y)
    if pue_ref:
        refs = " ".join(dict.fromkeys([*refs.split(), pue_ref]))
    elif batch == "TPU 容量扣除具名园区后的余额" and y in (2026, 2027):
        refs += " " + pue_source_id("2026 TPU 扩容批次", y)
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
    t2_kw = it_kw(parameters, "T2")
    both("AWS","Trainium2 基础批次",count,it_mw(count, t2_kw),
         "C" if y==2025 else "B" if y==2026 else "D","D",ref+" PWR-EPOCH2 PWR-SEMI2",
         ("Rainier 年内接近 50 万颗，取代表值，假定年底仍供客户使用。" if y==2025 else "2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。")
         +f"按每颗分摊 {t2_kw:.3f} kW 集群 IT 负载估算，覆盖 Rainier。")
    if y==2025:
        continue
    aws_mw = aws_2026_it_mw if y == 2026 else budget("新增 Trainium 混合批次", y, [1600, 2600, 3600, 4600][y-2027])
    aws_count, _ = trainium_mix(parameters, aws_mw, t2_share=aws_t2_share)
    aws_refs = "AWS01 PWR-CTSC PWR-EPOCH2 PWR-SEMI3 PWR-T3W"
    t3_kw = it_kw(parameters, "T3")
    t2_mw = aws_mw * aws_t2_share
    t3_mw = aws_mw - t2_mw
    if y == 2026:
        aws_refs += " PWR-PUE"
        boundary = f"项目将 CTSC 的 {aws_facility_mw:,.1f} MW 估计按整站功率处理，除以 AWS 2025 年平均 PUE {aws_pue}，得 {aws_mw:,.1f} IT MW。"
    elif y == 2027:
        boundary = boundary_text("新增 Trainium 混合批次", y)
    else:
        boundary = f"沿用该年研究分期的 {aws_mw:,.1f} IT MW。"
    aws_note = (
        boundary
        + f"Trainium2 按 {t2_mw:,.1f} IT MW ÷ {t2_kw:.3f} kW/颗，约 {chip_count(t2_mw, t2_kw):,} 颗。"
        + f"Trainium3 按 {t3_mw:,.1f} IT MW ÷ {t3_kw:.3f} kW/颗，约 {chip_count(t3_mw, t3_kw):,} 颗。"
        + "实际交付、客户归属和与基础百万颗的重叠待核。"
    )
    if y in (2026, 2027):
        aws_note += rounding_note(aws_count, chip_count(t2_mw, t2_kw), chip_count(t3_mw, t3_kw))
    both("AWS", "新增 Trainium 混合批次", aws_count, aws_mw, "D", "D", aws_refs, aws_note)
    ironwood_kw = it_kw(parameters, "I7")
    ironwood_mw = budget("2026 TPU 扩容批次", y, MID_IRONWOOD_MW)
    chips("Google","2026 TPU 扩容批次",min(chip_count(ironwood_mw, ironwood_kw), IRONWOOD_LIMIT),"D","G01 H02 SEMI PWR-IRONPOD",
          (boundary_text("2026 TPU 扩容批次", y) + f"中档约 {ironwood_mw:,.3f} IT MW ÷ {ironwood_kw:.3f} kW/颗，后续年度假定留用。百万颗为框架上限。具名托管园区与框架去重。" if y in (2026, 2027) else f"按项目确认的 IT 功率口径，中档约 {MID_IRONWOOD_MW:,} IT MW ÷ {ironwood_kw:.3f} kW/颗，后续年度假定留用。百万颗为框架上限。具名托管园区与框架去重。"))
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
        named+=Decimal(str(value))
        refs_for_net.update(refs.split())
    gnext=budget("新一代 TPU 框架", y, tpu_framework_mw(y))
    if gnext:
        tpu_kw = it_kw(parameters, "8I")
        chips("Google","新一代 TPU 框架",chip_count(gnext, tpu_kw),"D","G02 G03 G04 PWR-TOALPHA",
              (boundary_text("新一代 TPU 框架", y) + f"中档以 {gnext:,.3f} IT MW ÷ {tpu_kw:.4f} kW/颗估算。" if y == 2027 else f"按项目确认的 IT 功率口径，中档以 {gnext:,} IT MW ÷ {tpu_kw:.4f} kW/颗估算。2027 年假定先投 2.5 GW，2028 年起假定首个 5 GW 可用。"))
    google_total=ironwood_mw+gnext
    assert named<=google_total
    power("未映射框架","TPU 容量扣除具名园区后的余额",google_total-named,"D",
          " ".join(sorted({"G01","G03","SEMI"}|refs_for_net)) + " AVGOQ3 EPOCHGW" + (" AVGO8I" if gnext else ""),
          f"中档既有 Ironwood 约 {ironwood_mw:,.3f} IT MW + 新框架 {gnext:,} IT MW − 具名园区 {named:g} IT MW。按最大重叠假设扣减，场地与设备的实际对应关系待核。".replace("1,000.000", "1,000"))
    azrow=selected("Microsoft Azure 1GW",y)
    _,az=azrow
    az_mw = budget("Azure GPU 批次", y, az[6])
    az_boundary = boundary_text("Azure GPU 批次", y) if y in (2026, 2027) else "按项目确认的 IT 功率口径计入分期 200／600／1,000 MW，后续年度假定留用。"
    power("Azure","NVIDIA 云合同",az_mw,"D","H05 H02",az_boundary)
    gb300_kw = it_kw(parameters, "GB300")
    chips("NVIDIA","Azure GPU 批次",chip_count(az_mw, gb300_kw),"D","H05 H02 PWR-GB300D",
          (az_boundary + f"中档按 {az_mw:,.3f} IT MW 和 {gb300_kw:.3f} kW/颗折算 GB300 NVL72。采用含网络的参考设计，另计共享存储余量。" if y in (2026,2027) else f"中档按 {az_mw:,} IT MW 和 {gb300_kw:.3f} kW/颗折算 GB300 NVL72。采用含网络的参考设计，另计共享存储余量。"))
    if y<=2028:
        chips("NVIDIA","Colossus 1+2 早期合约",325000,"C" if y==2026 else "D","H03 H02","早期两园区约 32.5 万颗，假设 2026 年爬坡完成，2027–2028 年继续使用。")
        power("SpaceX","Colossus 1 客户份额",340,"C" if y==2026 else "D","H04 H02 H28","继续采用项目确认的一号园区 340 IT MW 估算。官方披露超过 300 MW，公告的功率边界和二号园区客户份额待核。")
    if y>=2027:
        mw=budget("Helios MI455X 首批", y, inputs["AMD1"][1][5+j])
        power("AMD","Helios 首批",mw,"D","H01 H02",(boundary_text("Helios MI455X 首批", y) + "假设独立于TPU和Azure NVIDIA负载。" if y==2027 else "按项目确认的 IT 功率口径，首批取 2027 年 500 IT MW、2028 年起 1,000 IT MW，假设独立于 TPU 和 Azure NVIDIA 负载。"))
        helios_rack_kw = it_kw(parameters, "MI") * 72
        chips("AMD","Helios MI455X 首批",int(mw*1000//helios_rack_kw)*72,"D","H01 H02 H38 PWR-HELIOS",
              boundary_text("Helios MI455X 首批", y) + f"每架 72 颗，按集群 IT 功率分摊 {helios_rack_kw:.1f} kW/架，向下取整架数。")
    mw=inputs["MON"][1][5+j]
    if mw:
        rubin_kw = it_kw(parameters, "R")
        both("NVIDIA","Monarch 专属 Rubin 批次",chip_count(mw, rubin_kw),mw,"D","D","H06 H07 PWR-RSTACK PWR-RD112",
             f"Aker 披露合同约 460 IT MW，项目沿用 2028 年先计 230 IT MW 的分期。按 {rubin_kw:.3f} kW/颗规划参数估算，假设独立于 Azure 合约。")
reject("SpaceX 扩约、2029–2030 年续用","芯片/容量","H02 H03 H04","待核终期客户颗数、二号园区专属 MW 和 2029–2030 年续用。主表采用 2026–2028 年早期合约颗数与一号园区 MW。")
reject("AWS 2027 年站点分期与协议释放","芯片/容量","AWS01","两项历史排期各为 600 MW，项目对应及独立性待核。主表保留混合批次的合同兑现情景。")
reject("AMD Helios 后续可选 1 GW","芯片/容量","H01 H02","协议上限与首批容量分别记录，待核后续批次的行权及交付。")
reject("早期 TPU、早期多云 Hopper、MI355X","芯片/容量","G01 H02 H35","有使用关系，客户数量及与后续批次的重叠待核。")
reject("Lake Mariner、Barber Lake、Abernathy TPU","芯片","G13 G19 SEMI G01 PWR-IRONPOD","独立供给的条件试算见专项核查。具名园区与 TPU 框架的设备和合同映射待核。")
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
registered = used | mapping["refs"].keys() | {source_id(code) for code in power_sources} | {p["source_id"] for p in PROFILES.values()}
write("信源索引.csv","信源ID|发布方|日期|标题|原文定位|URL",[[k,*sources[k]] for k in sorted(registered)])
write("待核与排除.csv","对象|指标|信源ID|处理理由",omitted)
export_tables([dict(zip("年末|指标|单位|路线|批次|采用值|等级|信源ID|采用与去重理由".split("|"), row)) for row in rows])

a.close()
b.close()
