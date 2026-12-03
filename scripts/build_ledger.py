"""从不可变基线与逐批采用规则生成公开来源、逐年采用记录与排除项。"""
import csv
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "研究底稿" / "01_基线"
OUT = BASE.parent / "信源与采用依据"
OUT.mkdir(exist_ok=True)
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
def add(y, metric, route, batch, value, grade, refs, locator, decision):
    used.update(refs.split())
    rows.append([y,metric,"颗" if metric=="芯片" else "IT MW",route,batch,round(value,3),grade,refs,locator,decision])

def reject(name, metric, refs, reason, locator):
    used.update(refs.split())
    omitted.append([name,metric,refs,locator,reason])

def selected(prefix,y):
    return next((v[y] for k,v in sites.items() if prefix in k and y in v),None)

for y in years:
    j=y-2025
    def chips(*args): add(y,"芯片",*args)
    def power(*args): add(y,"容量",*args)
    def both(route,batch,count,mw,chipgrade,mwgrade,refs,loc,why):
        chips(route,batch,count,chipgrade,refs,loc,why)
        power(route,batch,mw,mwgrade,refs,loc,why)
    count = 500000 if y==2025 else 1000000
    ref = "AWS03 AWS05" if y==2025 else "AWS01 AWSDEC"
    both("AWS","Trainium2 基础批次",count,count*1.2/1000,
         "C" if y==2025 else "B" if y==2026 else "D","D",ref,
         "甲·模型输入 F123:G123；乙·表5 E14",
         ("Rainier 年内接近 50 万颗，取代表值，假定年底仍供客户使用。" if y==2025 else "2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。")+"系统IT按每颗1.2 kW估算。覆盖Rainier，不再叠加站点。")
    if y==2025:
        continue
    aws_row=[10,18,30,42,54][j-1]
    aws_count=b.worksheets[1].cell(aws_row,4).value
    aws_mw=aws_count*1.25/1000
    both("AWS","新增 Trainium 混合批次",aws_count,aws_mw,"D","D","AWS01",
         f"乙·表1 D{aws_row}；表5 E15",
         "采用乙表新增代际批次与基础百万颗分开，按1.25 kW/颗。假设合同在本年按该比例兑现；不叠加Madison、云池或新协议上限。")
    chips("Google","2026 TPU 扩容批次",1000000,"D","G01 H02 SEMI","乙·表2 G17；表3 D11",
          "按协议上限取满并假设留用。托管园区和早期未分配TPU均不另加。")
    # 同一去重预算覆盖场地与可能部署在其中的设备。归类是模型分配，而非机型鉴定。
    named=0
    refs_for_net=set()
    for code,refs,grade in [("COR","G08","C"),("ROC","G08","C"),("JUS","G12 G13","C"),("RIV","G15","C"),("BAR","CIPHER G19 G24 SR2_05","D"),("ABE","G19 G20","D")]:
        index,r=inputs[code]
        value=r[5+j]
        if code=="BAR" and y==2026: value=51
        if not value: continue
        name=r[1]
        addr=f"甲·模型输入 {chr(70+j)}{index}"
        why="按具名合同和参考排期延续，假定交付后全年末可用。优先计场地，同时从未定位框架扣减同额。"
        if code in ("BAR","ABE"): why+="客户登记支持场址关系；全额客户份额为假设。"
        if code=="BAR" and y==2026:
            addr="甲·模型输入 G34"; refs+=" SR2_06"; why+="采用审慎排期首批51 MW，RFS不等于客户验收。"
        power("具名园区",name,value,grade,refs,addr,why)
        named+=value
        refs_for_net.update(refs.split())
    gnext=inputs["GO5"][1][5+j]
    if gnext:
        chips("Google","新一代 TPU 框架",round(gnext*1000/1.5),"D","G02 G03 G04",
              "甲·模型输入 H93:K93；乙·表5 E13","按甲参考排期、1.5 kW/颗、GW视为关键IT，四舍五入；此为2027年起的新协议。")
    gbase=1250
    google_total=gbase+gnext
    assert named<=google_total
    power("未映射框架","TPU 容量扣除具名园区后的余额",google_total-named,"D",
          " ".join(sorted({"G01","G03","SEMI"}|refs_for_net)),
          "乙·表2 G17；甲·模型输入 H93:K93；本年具名园区各行",
          f"既有1,250 MW（100 万颗，每颗 1.25 kW，1,000 kW = 1 MW）+ 新框架{gnext} MW − 具名园区{named:g} MW。最大重叠情景，只是去重预算，不证明列入的每座园区都装TPU。")
    azrow=selected("Microsoft Azure 1GW",y)
    idx,az=azrow
    power("Azure","NVIDIA 云合同",az[6],"D","H05 H02",f"乙·表2 G{idx}","沿用分期200/600/1000 MW及留用假设；GW边界按IT解释，仅计一次。")
    # 首批200 MW按GB200，其余部分按相同的2 kW/颗系统功率。
    chips("NVIDIA","Azure GPU 批次",round(az[6]*1000/2),"D","H05 H02",f"乙·表2 G{idx}；表5 E7:E8","采用的关键 IT 容量（MW）× 1,000（kW/MW）÷ 2（kW/颗）得到颗数，再除以 10,000 得到万颗。")
    if y<=2028:
        chips("NVIDIA","Colossus 1+2 早期合约",325000,"C" if y==2026 else "D","H03 H02","甲·原始信源 H03、H02；乙·表2 G13:G14","早期两园区约32.5万颗，2026假设爬坡完成，后续假设继续使用；替换单园区 23 万颗和扩约 38 万颗的估算。")
        power("SpaceX","Colossus 1 客户份额",340,"C" if y==2026 else "D","H04 H02 H28","甲·模型输入 G53:I53；项目台账 C1","按甲表单园区340 IT MW估计；官方披露超过300 MW但未给出IT口径。二号园区份额未量化。")
    if y>=2027:
        mw=inputs["AMD1"][1][5+j]
        power("AMD","Helios 首批",mw,"D","H01 H02","甲·模型输入 H108:K108","采用甲首批分期；按独立于TPU和Azure NVIDIA的负载处理，忽略可选第二批。")
        chips("AMD","Helios MI455X 首批",int(mw*1000*40//10440)*72,"D","H01 H02 H38","甲·芯片测算 E52/E68/E84/E100；模型输入 C7","按每10440 kW支持40架、每架72颗，先取整架数；外推参考机房配置。")
    mw=inputs["MON"][1][5+j]
    if mw:
        both("NVIDIA","Monarch 专属 Rubin 批次",round(mw*1000/3),mw,"D","D","H06 H07",f"甲·模型输入 {chr(70+j)}43；乙·表5 E9","约460 MW指专属批次；采用甲的 230 MW / 460 MW 分期。假设3 kW/颗；独立于Azure合约。")
reject("SpaceX 扩约、2029–2030续期","芯片/容量","H02 H03 H04","终期客户颗数、C2专属MW和2029年末存续未证。只采用2026–2028早期合约颗数与C1的MW。","甲·模型输入 C1/C2；乙·表2 Colossus 1/2")
reject("早期 TPU、早期多云 Hopper、MI355X","芯片/容量","G01 H02 H35","有使用关系，缺客户量化依据或无法与较晚披露去重。乙的15万、8万、2万颗不单列。","乙·表1 D6:D7、D15")
reject("Lake Mariner、Barber Lake、Abernathy TPU","芯片","G13 G19 SEMI G01","三个园区折算43.68万颗可能属于百万颗框架，全部不另加。","乙·表3 D11；表2 G11:G12、G15")
reject("Lake Mariner 客户 MW","容量","G13 G30","租约含其他客户，Fluidstack租约未坐实客户全额，保留在未映射余额内。","甲·项目台账 LAKE；乙·表2 G15")
reject("CoreWeave、Lambda、Beacon Point、Theseus、其他候选园区","芯片/容量","H02 H08 R01","服务关系、投资金额或园区建设不足以分配客户年度份额；不按合同金额反推数量。","甲·项目台账 LAM、CW；乙·表2、表5")
for keyword in ("Tydal","SYD1","EverWind","Western Downs"):
    name,v=next((k,v) for k,v in sites.items() if keyword in k)
    i,r=next(iter(v.values()))
    key=f"园区{i}"
    sources[key]=(name.split(" (")[0],"乙表收录","项目或报道","乙表2 第"+str(i)+"行来源，原文口径须核对",r[9])
    reject(name,"芯片/容量",key,"保留候选。乙表规模涉及预计交付；客户年末分期、关键IT边界或与设备池映射未完整核实。",f"乙·表2 G{i}")
def write(name,head,data):
    with (OUT/name).open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(head.split("|"))
        writer.writerows(data)
write("逐年采用明细.csv","年末|指标|单位|路线|批次|采用值|等级|信源ID|底稿定位|采用与去重理由",rows)
write("信源索引.csv","信源ID|发布方|日期|标题|原文定位|URL",[[k,*sources[k]] for k in sorted(used)])
write("待核与排除.csv","对象|指标|信源ID|处理理由|底稿定位",omitted)
a.close()
b.close()
