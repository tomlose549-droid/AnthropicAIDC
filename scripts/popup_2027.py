"""2027年主芯片浮框：延续已确认的引用及计算格式，保留原模型数量。"""
from decimal import Decimal
from pue_parameters import power_analysis

from cluster_parameters import chip_count, it_kw, trainium_mix
from h200_report import MID_IRONWOOD_MW, tpu_framework_mw
from stock_report import report_number, stock_number


def chip_2027_analysis(row, parameters, stock_rows, t2_share):
    assert (row["指标"], row["年末"]) == ("芯片", "2027")
    if revised := power_analysis(row, parameters, t2_share):
        return revised
    batch = row["批次"]
    count = int(row["采用值"])
    wan = stock_number("芯片", count)
    power = {(r["年末"], r["批次"]): Decimal(r["采用值"])
             for r in stock_rows if r["指标"] == "容量"}

    if batch == "Trainium2 基础批次":
        return {
            "summary": f"按2026年在用Trainium2芯片规模，假设2027年末留用{wan}万颗。",
            "formula": "依据Anthropic（2026-04-20）和Amazon（2026-12-01）官方公告披露的“超过100万颗Trainium2芯片”，"
                       f"取披露下限{wan}万颗，假设留用至2027年末。",
        }

    if batch == "新增 Trainium 混合批次":
        mw = power["2027", batch]
        t2_mw, t3_mw = mw * t2_share, mw * (1 - t2_share)
        t2_kw, t3_kw = (it_kw(parameters, model) for model in ("T2", "T3"))
        t2_count, t3_count = chip_count(t2_mw, t2_kw), chip_count(t3_mw, t3_kw)
        assert trainium_mix(parameters, mw, t2_share=t2_share)[0] == count
        split = (f"Trainium2/Trainium3各{report_number(t2_share * 100, 0)}%功率分配"
                 if t2_share == 1 - t2_share else
                 f"Trainium2 {report_number(t2_share * 100)}%、Trainium3 {report_number((1-t2_share) * 100)}%功率分配")
        return {
            "summary": f"2027年按项目分期假设采用{report_number(mw)} MW，按{split}，"
                       f"折算Trainium2约{stock_number('芯片', t2_count)}万颗，"
                       f"折算Trainium3约{stock_number('芯片', t3_count)}万颗，合计{wan}万颗。",
            "formula": f"按项目2027年分期假设，采用{report_number(mw)} IT MW。"
                       f"Trainium2按 {report_number(t2_mw)} IT MW ÷ {report_number(t2_kw, 3)} kW/颗，约 {t2_count:,} 颗。"
                       f"Trainium3按 {report_number(t3_mw)} IT MW ÷ {report_number(t3_kw, 3)} kW/颗，约 {t3_count:,} 颗。"
                       "与基础100.0万颗的重叠待核。",
        }

    if batch == "2026 TPU 扩容批次":
        mw, kw = MID_IRONWOOD_MW, it_kw(parameters, "I7")
        assert chip_count(mw, kw) == count
        return {
            "summary": f"总功率{report_number(mw)} IT MW，按TPU7x（Ironwood）技术参数，"
                       f"折算TPU7x（Ironwood）芯片约{wan}万颗，假设2027年末留用。",
            "formula": "将博通管理层发言实录中约1.0 GW的Ironwood部署规模，"
                       f"按Epoch AI的IT功率口径{report_number(mw)} MW。"
                       f"TPU7x（Ironwood）按 {report_number(mw)} IT MW ÷ {report_number(kw, 3)} kW/颗，"
                       f"约 {count:,} 颗，即{wan}万颗。假设该批芯片留用至2027年末。",
        }

    if batch == "新一代 TPU 框架":
        mw, kw = tpu_framework_mw(2027), it_kw(parameters, "8I")
        assert chip_count(mw, kw) == count
        return {
            "summary": f"2027年按项目分期假设采用{report_number(mw)} IT MW，"
                       f"按TPU 8i技术参数，折算TPU 8i芯片约{wan}万颗。",
            "formula": "博通管理层发言实录披露2027年5.0 GW的TPU 8i部署计划；项目按IT功率口径，"
                       f"假设2027年先投{report_number(mw)} IT MW、2028年起{report_number(tpu_framework_mw(2028))} IT MW。"
                       f"TPU 8i按 {report_number(mw)} IT MW ÷ {report_number(kw, 4)} kW/颗，"
                       f"约 {count:,} 颗，即{wan}万颗。",
        }

    if batch == "Azure GPU 批次":
        mw, kw = power["2027", "NVIDIA 云合同"], it_kw(parameters, "GB300")
        assert chip_count(mw, kw) == count
        return {
            "summary": f"2027年按项目分期假设采用{report_number(mw)} IT MW，"
                       f"按GB300 NVL72技术参数，折算GB300芯片约{wan}万颗。",
            "formula": f"按项目分期假设（2026年投产{report_number(power['2026', 'NVIDIA 云合同'], 0)}MW，"
                       f"2027年{report_number(mw, 0)}MW、2028年起{report_number(power['2028', 'NVIDIA 云合同'], 0)}MW），"
                       f"2027年采用{report_number(mw)} IT MW。"
                       f"GB300按 {report_number(mw)} IT MW ÷ {report_number(kw, 3)} kW/颗，"
                       f"约 {count:,} 颗，即{wan}万颗。",
        }

    if batch == "Colossus 1+2 早期合约":
        return {
            "summary": f"按SpaceX合约{wan}万颗NVIDIA GPU，假设2027年末留用，"
                       "型号采用GB300、GB200、H200和H100各按比例。",
            "formula": f"依据SpaceX（2026-06-11）招股书披露的{wan}万颗NVIDIA GPU，假设留用至2027年末。"
                       "按J.P. Morgan资料中的型号与比例，GB300占29.2%、GB200占9.2%、H200占15.4%、H100占46.2%。",
        }

    if batch == "Helios MI455X 首批":
        mw, per_rack = power["2027", "Helios 首批"], 72
        rack_kw = it_kw(parameters, "MI") * per_rack
        racks = int(mw * 1000 // rack_kw)
        assert racks * per_rack == count
        return {
            "summary": f"2027年按项目分期假设采用{report_number(mw)} IT MW，"
                       f"按Helios技术参数，折算MI455X芯片约{wan}万颗。",
            "formula": f"按项目分期假设（2027年{report_number(mw, 0)}MW，"
                       f"2028年起{report_number(power['2028', 'Helios 首批'], 0)}MW），2027年采用{report_number(mw)} IT MW。"
                       f"按Helios每架{per_rack}颗MI455X、每架分摊集群IT功耗{report_number(rack_kw)} kW，"
                       f"{report_number(mw)} IT MW ÷ {report_number(rack_kw)} kW/架，向下取整为{racks:,}架；"
                       f"{racks:,}架 × {per_rack}颗/架，合计 {count:,} 颗，即{wan}万颗。",
        }

    raise ValueError(f"未配置2027年批次说明：{batch}")
