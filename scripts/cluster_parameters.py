"""读取芯片功耗工作簿，生成主页面参数表。"""
from decimal import Decimal, ROUND_HALF_UP
from html import escape
from urllib.parse import quote

from openpyxl import load_workbook

from stock_report import report_number


WORKBOOK_NAME = "芯片与集群功耗折算.xlsx"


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
        summary = workbook["结论与AWS"]
        aws_mw = Decimal(str(summary["C9"].value))
        trainium2_share = Decimal(str(summary["C10"].value))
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
    if aws_mw <= 0 or not 0 < trainium2_share < 1:
        raise ValueError("AWS 2026 新增功率和两代分配比例须为正值")
    by_id = {chip["ID"]: chip for chip in chips}
    aws_2026 = {}
    for id_, share in (("T2", trainium2_share), ("T3", 1 - trainium2_share)):
        chip = by_id[id_]
        rate = sum(Decimal(str(chip[key])) for key in
                   ("架内 kW/颗", "外部网络 kW/颗", "共享存储 kW/颗", "控制等 kW/颗"))
        if rate <= 0:
            raise ValueError(f"{id_} 的集群 IT 功耗须为正值")
        mw = aws_mw * share
        count = int((mw * 1000 / rate).to_integral_value(rounding=ROUND_HALF_UP))
        aws_2026[id_] = {"name": chip["芯片 / 形态"], "mw": mw, "kw": rate, "count": count}
    return chips, sources, aws_2026


def parameter_section(chips, project_specs, table, link, download_url, index_url, local_url=""):
    def number(value, places):
        return "待核" if value is None else report_number(value, places)

    def references(chip):
        links = " · ".join(link(code, index_url + "#" + quote(source_id(code))) for code in chip["codes"])
        note = escape(chip["采用与限制"])
        return f"<details><summary>查看依据</summary><p>{links}</p><p>{note}</p></details>"

    def peak(chip):
        spec = project_specs.get(chip["ID"])
        value, precision = chip["稠密 TFLOPS/颗"], chip["项目精度"]
        if spec is None or spec["tflops"] == value:
            return f"{escape(precision)} {number(value, 1)}"
        project_value = number(spec["tflops"], 2).rstrip("0").rstrip(".")
        return (f'{escape(spec["precision"])} {project_value}<br>'
                f'<small>工作簿参考 {escape(precision)} {number(value, 1)}</small>')

    rows = []
    for chip in chips:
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
            number(chip["中档 IT kW/颗"], 3),
            number(chip["10 万颗 IT MW"], 1),
            number(chip["30 万颗 IT MW"], 1),
            references(chip),
        ))
    headers = ["厂商", "芯片型号", "发布或供货时间", "每颗峰值（TFLOPS）",
               "单芯片功耗（W）", "集群 IT（kW/颗）", "10 万颗（IT MW）", "30 万颗（IT MW）", "信源"]
    local = f' data-local-workbook="{escape(local_url, quote=True)}"' if local_url else ""
    return (
        '<p>集群 IT 功耗包含计算架、跨架网络、共享存储和管理设备。10 万及 30 万颗按相同设计外推。'
        '算力以项目现行规格为准，注明稠密 FP16、BF16 或情景估算口径。各项功耗的出处和适用范围可展开查看。</p>',
        '<div class="cluster-table-scroll" role="region" aria-label="芯片与集群功耗参数表" tabindex="0">'
        + table(headers, rows) + "</div>",
        f'<p><a href="{escape(download_url, quote=True)}"{local}>查看芯片与集群功耗折算工作簿</a>'
        '，内含 2025–2030 年逐批试算、各型号的功耗构成及编制时采用的算力口径。</p>',
    )
