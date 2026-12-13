"""读取芯片功耗工作簿，生成主页面参数表。"""
from decimal import Decimal, ROUND_HALF_UP
from html import escape
from urllib.parse import quote

from openpyxl import load_workbook

from stock_report import report_number


WORKBOOK_NAME = "芯片与集群功耗折算.xlsx"
POWER_COLUMNS = {"low": "高功耗边界", "mid": "中档 IT kW/颗", "high": "低功耗边界"}
PARAMETER_SOURCE_IDS = {
    "H38", "TPU8IPOWER",
    "PWR-EPOCH2", "PWR-SEMI2", "PWR-SEMI3", "PWR-T3W", "PWR-IRONPOD",
    "PWR-TOALPHA", "PWR-TPUSPEC", "PWR-TPUW", "PWR-DGXH", "PWR-B200SPEC",
    "PWR-B300SPEC", "PWR-GB200R", "PWR-GB300D", "PWR-RSTACK", "PWR-RD112",
    "PWR-HELIOS", "PWR-MI355", "PWR-PUE",
}


def source_id(code):
    return "PWR-" + code.replace("规格 ", "SPEC-")


def read_table(sheet):
    rows = sheet.values
    for _ in range(5):
        next(rows)
    headers = next(rows)
    return [dict(zip(headers[1:], row[1:])) for row in rows if row[1]]


def load_parameters(path):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        chips = read_table(workbook["芯片功耗参数"])
        sources = {row["ID"]: row for row in read_table(workbook["信源"])}
    finally:
        workbook.close()

    for chip in chips:
        codes = chip["信源 ID"].split(" / ")
        spec = "规格 " + chip["ID"]
        if spec in sources:
            codes = [spec, *codes]
        unknown = set(codes) - sources.keys()
        if unknown:
            raise ValueError(f'{chip["芯片 / 形态"]} 缺少信源登记：{sorted(unknown)}')
        chip["codes"] = codes
    return chips, sources


def it_kw(parameters, chip, mode="mid"):
    value = parameters[chip][POWER_COLUMNS[mode]]
    if value is None or value <= 0:
        raise ValueError(f"{chip} 缺少 {mode} 档集群 IT 功率")
    return Decimal(str(value)).quantize(Decimal("0.000000000001")).normalize()


def chip_count(mw, kw):
    return int((Decimal(str(mw)) * 1000 / kw).to_integral_value(rounding=ROUND_HALF_UP))


def it_mw(count, kw):
    return Decimal(count) * kw / 1000


def trainium_mix(parameters, mw, mode="mid", t2_share=Decimal("0.5")):
    # 按 IT 功率分配，芯片占比由两代不同的集群功耗决定。
    total_kw = Decimal(str(mw)) * 1000
    t2 = total_kw * t2_share / it_kw(parameters, "T2", mode)
    t3 = total_kw * (1 - t2_share) / it_kw(parameters, "T3", mode)
    total = t2 + t3
    count = int(total.to_integral_value(rounding=ROUND_HALF_UP))
    t2_percent = t2 / total * 100
    return count, {"T2": t2_percent, "T3": 100 - t2_percent}


def load_aws_sensitivity(path):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        inputs = {row[1]: row[2] for row in workbook["结论与AWS"].values if len(row) > 2 and row[1]}
    finally:
        workbook.close()
    share = Decimal(str(inputs["Trainium2 功率份额"]))
    mw = Decimal(str(inputs["AWS 新增容量 MW"]))
    from pue_parameters import PROFILES
    pue = Decimal(PROFILES["aws"]["pue"])
    if not 0 < share < 1 or mw <= 0 or pue < 1:
        raise ValueError("AWS 集群功率、两代分配比例或 PUE 输入无效")
    return mw, share, pue


def parameter_evidence(chip, power_sources, excerpts, link, index_url):
    articles = []
    for code in chip["codes"]:
        if code.startswith("规格 "):
            continue
        source = power_sources[code]
        citation = excerpts.get(source_id(code), {})
        title = citation.get("title", source["发布方"] + " · " + code)
        address = citation.get("url", source["原文 URL"])
        location = citation.get("displayLocation") or (
            source["发布方"] + "（" + source["发布时间"] + "）")
        summary = source["可复核内容"]
        if citation.get("passages"):
            summary = citation["passages"][0]["text"].removeprefix("信源定位摘要 · ")
        articles.append(
            '<article>' + link(title, address) + f'<small>{escape(location)}</small>'
            f'<p>{escape(summary)}</p>' + link("信源资料索引", index_url + "#" + quote(source_id(code)))
            + '</article>')
    if chip["ID"] == "GB300":
        reference = Decimal(str(chip["架内 kW/颗"])) + Decimal(str(chip["外部网络 kW/颗"]))
        storage = report_number(chip["共享存储 kW/颗"], 3)
        adopted = report_number(chip["中档 IT kW/颗"], 3)
        articles.append(
            '<h4>集群 IT 功耗折算</h4>'
            + f'<p>施耐德 Reference Design 111 第4页的集群参考设计：7,536 kW ÷ 3,456颗GPU ≈ {report_number(reference, 3)} kW/颗，'
              '已含计算架及网络架。</p>'
            + f'<p>项目另加共享存储余量 {storage} kW/颗，合计约 {adopted} IT kW/颗。'
              f'折算公式：{report_number(reference, 3)} + {storage} ≈ {adopted} IT kW/颗；内部计算保留完整精度。</p>'
            + '<p>共享存储余量为项目假设；该值不是单GPU TDP，也不是Azure实际部署的实测值。</p>')
    if chip["ID"] == "I7":
        adopted = report_number(chip["中档 IT kW/颗"], 3)
        pod = report_number(chip["架内 kW/颗"], 3)
        network, storage, management = (
            report_number(chip[key], 3)
            for key in ("外部网络 kW/颗", "共享存储 kW/颗", "控制等 kW/颗"))
        epoch_url = "https://epoch.ai/data/ai-chip-owners-documentation/methodology"
        overhead_url = "https://epoch.ai/data-insights/gpus-power-usage-in-ai-data-centers"
        articles.append(
            '<article>' + link("AI chip owners documentation – Methodology", epoch_url)
            + '<small>Epoch AI 方法说明 · Google TPU 小节及脚注18（核查于2026-12-10）</small>'
            + link("方法说明·Google TPU 小节", epoch_url + "#:~:text=approximately%201%2C700%20watts%20of%20IT%20power%20per%20chip")
            + '<blockquote lang="en">approximately 1,700 watts of IT power per chip</blockquote>'
            + link("方法说明·脚注18", epoch_url + "#:~:text=Calculated%20as%20960%20watts")
            + '<blockquote lang="en">960 watts of thermal design power (TDP) per chip</blockquote>'
            + link("信源资料索引", index_url + "#EPOCHGW")
            + '</article><article>'
            + link("GPUs account for about 40% of power usage in AI data centers", overhead_url)
            + '<small>Epoch AI（2025-12-18）发布的数据研究 · Data 小节</small>'
            + '<p>研究区分芯片、服务器、全部 IT 设备与整站功率；IT 配套系数基于 GPU 服务器和参考架构，未给出 Ironwood 专属设备清单。</p>'
            + link("数据研究·IT 配套系数", overhead_url + "#:~:text=IT%20power%20overhead%20factor")
            + '</article>'
            + '<h4>功耗口径与采用值</h4>'
            + f'<p><strong>本项目中档继续采用 {adopted} IT kW/颗。</strong>这是每颗分摊集群 IT 功耗的项目估算，不是原厂单芯片 TDP。</p>'
            + f'<p>原厂 Pod 参照：Google 披露9,216颗、接近10 MW，按10,000 kW ÷ 9,216颗约为 {pod} kW/颗。'
              '原文未逐项拆分主机、网络及其他配套边界，不能直接认定为芯片 TDP 或完整数据中心 IT 功耗。</p>'
            + f'<p>项目分摊公式：Pod 参照 {pod} + 外部网络 {network} + 共享存储 {storage} + 管理节点 {management}'
              f' ≈ {adopted} IT kW/颗。后三项为项目假设，计算保留完整精度；是否与 Pod 已含设备重叠仍待核实。</p>'
            + '<p>单芯片参考：959 W 来自 Stanford CS149 课程材料，为第三方参考估值；本次核查的 Google Cloud 技术参数表未列出单颗 TDP。</p>'
            + '<p>Epoch 对照（未采用）：正文约为 1.700 IT kW/颗，脚注18按960 W × 1.7倍 IT 配套系数推导，算术结果为1.632 IT kW/颗。'
              '两者分别保留为正文近似值与脚注计算值；配套系数不是 PUE，也不是 Ironwood 原厂参数。上述对照值均不参与本项目年度数量及 H200 等效重算。</p>')
    return "".join(articles)


def parameter_section(chips, project_specs, power_sources, excerpts, table, link, download_url, index_url, local_url=""):
    def number(value, places):
        return "待核" if value is None else report_number(value, places)

    def references(chip):
        links = " · ".join(link(code, index_url + "#" + quote(source_id(code))) for code in chip["codes"])
        note = escape(chip["采用与限制"])
        articles = parameter_evidence(chip, power_sources, excerpts, link, index_url)
        return f"<details><summary>查看依据</summary><p>{links}</p>{articles}<p>{note}</p></details>"

    def peak(chip):
        spec = project_specs.get(chip["ID"])
        value, precision = chip["稠密 TFLOPS/颗"], chip["项目精度"]
        if spec is None or Decimal(str(spec["tflops"])) == Decimal(str(value)):
            places = 2 if precision == "FP8÷2 估算" else 1
            return f"{escape(precision)} {number(value, places)}"
        project_value = number(spec["tflops"], 2).rstrip("0").rstrip(".")
        return (f'{escape(spec["precision"])} {project_value}<br>'
                f'<small>工作簿参考 {escape(precision)} {number(value, 1)}</small>')

    rows = []
    parameters = {chip['ID']: chip for chip in chips}
    for chip in chips:
        kw = None if chip['中档 IT kW/颗'] is None else it_kw(parameters, chip['ID'])
        watts = chip["单芯片 kW"]
        power = "待核" if watts is None else number(Decimal(str(watts)) * 1000, 0)
        if watts is not None:
            power += f'<br><small>{escape(chip["单芯片功耗来源性质"])}</small>'
        rows.append((
            escape(chip["厂商"]),
            escape(chip["芯片 / 形态"]),
            escape(chip["发布时间或供货口径"]),
            peak(chip),
            power,
            number(kw, 3),
            number(it_mw(100_000, kw), 1) if kw is not None else "待核",
            number(it_mw(300_000, kw), 1) if kw is not None else "待核",
            references(chip),
        ))
    headers = ["厂商", "芯片型号", "发布或供货时间", "每颗峰值（TFLOPS）",
               "单芯片功耗（W）", "集群 IT（kW/颗）", "10 万颗（IT MW）", "30 万颗（IT MW）", "信源"]
    local = f' data-local-workbook="{escape(local_url, quote=True)}"' if local_url else ""
    return (
        '<p>集群 IT 功耗包含计算架、跨架网络、共享存储和管理设备。10 万及 30 万颗按相同设计外推。'
        '算力列使用项目折算口径。集群 IT 功率含服务器及共享 IT 设备。各项功耗的出处和适用范围可展开查看。</p>',
        '<div class="cluster-table-scroll" role="region" aria-label="芯片与集群功耗参数表" tabindex="0">'
        + table(headers, rows) + "</div>",
        f'<p><a href="{escape(download_url, quote=True)}"{local}>查看芯片与集群功耗折算工作簿</a>'
        '，内含 2025–2030 年的编制时试算和各型号的功耗构成。网页年度图表使用重新计算的年度采用明细。</p>',
    )
