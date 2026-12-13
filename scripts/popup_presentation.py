"""浮框的批次简称和主信源。完整出处保留在原底稿。"""
import json
from html import escape

from cluster_parameters import chip_count, it_kw
from pue_parameters import power_analysis, source_id as pue_source_id
from stock_report import report_number, stock_number


CHIPS = {
    "Trainium2 基础批次": ("AWS 基础 · Trainium2", "AWSDEC", "项目 Rainier 与 AWS 其他供给，逐园区分配未披露。"),
    "新增 Trainium 混合批次": ("AWS 新增 · Trainium2／3", "AWS01", "具体园区未披露。"),
    "2026 TPU 扩容批次": ("Google 扩容 · TPU7x（Ironwood）", "AVGOQ3", "框架覆盖托管及云端安排，逐园区分配未披露。"),
    "新一代 TPU 框架": ("Google 新框架 · TPU 8i", "AVGO8I", "具名园区与合同额度存在可能重叠，逐园区分配未披露。"),
    "Azure GPU 批次": ("Azure · GB300", "AZGB300", "Azure 已披露运行型号，具体园区未披露。"),
    "Colossus 1+2 早期合约": ("SpaceX 早期合约 · NVIDIA 混合 GPU", "H03", "园区为 Colossus 1 和 Colossus 2。"),
    "Helios MI455X 首批": ("AMD 首批 · MI455X", "H01", "批次对应的具体园区未披露。"),
    "Monarch 专属 Rubin 批次": ("Nscale 专属批次 · Vera Rubin", "H06", "园区为 Monarch。"),
}

CAPACITY = {
    "Trainium2 基础批次": ("AWS Trainium2 基础容量", "AWSDEC"),
    "新增 Trainium 混合批次": ("AWS Trainium 新增容量", "AWS01"),
    "TPU 容量扣除具名园区后的余额": ("Google TPU 框架未分配容量", "AVGO8I"),
    "NVIDIA 云合同": ("Azure NVIDIA 云合同", "H05"),
    "Colossus 1 客户份额": ("Colossus 1 客户份额", "H28"),
    "Helios 首批": ("AMD Helios 首批容量", "H01"),
    "Monarch 专属 Rubin 批次": ("Monarch 专属容量", "H07"),
    "Corsicana": ("Corsicana", "G08"),
    "Rockdale": ("Rockdale", "G08"),
    "Justified Data Campus": ("Justified Data Campus", "G12"),
    "River Bend 首批": ("River Bend 首批", "G15"),
    "Barber Lake": ("Barber Lake", "G24"),
    "Abernathy": ("Abernathy", "G20"),
}


def chip_batch_sources(batch, refs, year=None):
    """只列当前批次的直接依据；长期框架和合同背景另列。"""
    if batch == "2026 TPU 扩容批次":
        return ["AVGOQ3", "G01", pue_source_id(batch, year) or "EPOCHIT"]
    if batch == "Azure GPU 批次":
        return ["AZGB300", "FOUNDRY", *(["CTSC-AZURE"] if str(year) == "2026" else []), *([pue_source_id(batch, year)] if pue_source_id(batch, year) else [])]
    return list(refs)


def azure_2026_analysis(row, power_parameters, stock_rows):
    """物理芯片和H200浮框共用的2026年Azure数量摘要与折算公式。"""
    if (row["指标"], row["年末"], row["批次"]) != ("芯片", "2026", "Azure GPU 批次"):
        return None
    return power_analysis(row, power_parameters)


class PopupPresentation:
    def __init__(self, path, sources):
        metadata = json.loads(path.read_text(encoding="utf-8"))
        self.sources = {
            key: {"month": "年月未注明", "url": sources[key]["url"], **entry}
            for key, entry in metadata.items()
        }

    def stock_item(self, row):
        batch = row["批次"]
        year = row["年末"]
        if row["指标"] == "芯片":
            label, primary, site = CHIPS[batch]
        else:
            label, primary = CAPACITY[batch]
            site = ""
        if batch == "Trainium2 基础批次" and year == "2025":
            primary = "AWS03"
            if site:
                site = "该年采用 Rainier 项目规模。"
        if batch == "Trainium2 基础批次" and year == "2026" and row["指标"] == "芯片":
            primary = "AWS01"
        if batch == "Barber Lake" and year == "2026":
            primary = "SR2_06"
        if batch == "TPU 容量扣除具名园区后的余额" and year == "2026":
            primary = "AVGOQ3"
        return label, primary, site

    def source_line(self, key, link):
        source = self.sources[key]
        if source.get("announcement"):
            return f'<span class="popup-source">{link(source["announcement"], source["url"])}</span>'
        text = f'{source["month"]} · {source["publisher"]} · '
        return f'<span class="popup-source">{escape(text)}{link(source["label"], source["url"])}</span>'
