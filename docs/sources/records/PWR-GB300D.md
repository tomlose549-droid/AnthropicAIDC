# EcoStruxure Reference Design 111 — 7,536 kW Liquid-Cooled AI Clusters (NVIDIA GB300)

- 信源 ID PWR-GB300D
- 发布方 Schneider Electric
- 日期 RD111 / 访问于 2026-12-07 · 读取 2026-12-07
- 原文 <https://download.se.com/files?p_Doc_Ref=RD111DSR0&p_File_Name=RD111DSR3-GB300.pdf&p_enDocType=Application+Notes#page=4>
- 归档状态 出处与短摘
- 盘点登记日期 2026-12-07
- 项目使用 已引用、已进入年度模型

## 关键数据与口径

- p4：7,536 kW IT、48 × 142 kW AI 架、48 × 15 kW 网络架。共享存储功率未单列。

## 原文与底稿定位

- PDF 第 4 页，IT Space Attributes，48 个计算架、48 个网络架

## 引用位置

- 芯片与集群功耗折算
- 2026 年 · Azure GPU 批次 · 中档采用 76636 颗。按园区整站情景采用200.0 MW，除以Azure PUE 1.17，得170.9 IT MW。PUE依据为Microsoft的FY25全球自有受控机群平均，非本批次园区实测。中档按 170.940 IT MW 和 2.231 kW/颗折算 GB300 NVL72。采用含网络的参考设计，另计共享存储余量。
- 2027 年 · Azure GPU 批次 · 中档采用 229907 颗。按园区整站情景采用600.0 MW，除以Azure PUE 1.17，得512.8 IT MW。PUE依据为Microsoft的FY25全球自有受控机群平均，非本批次园区实测。中档按 512.821 IT MW 和 2.231 kW/颗折算 GB300 NVL72。采用含网络的参考设计，另计共享存储余量。
- 2028 年 · Azure GPU 批次 · 中档采用 448319 颗。中档按 1,000 IT MW 和 2.231 kW/颗折算 GB300 NVL72。采用含网络的参考设计，另计共享存储余量。
- 2029 年 · Azure GPU 批次 · 中档采用 448319 颗。中档按 1,000 IT MW 和 2.231 kW/颗折算 GB300 NVL72。采用含网络的参考设计，另计共享存储余量。
- 2030 年 · Azure GPU 批次 · 中档采用 448319 颗。中档按 1,000 IT MW 和 2.231 kW/颗折算 GB300 NVL72。采用含网络的参考设计，另计共享存储余量。
- GitHub Pages 展示页
- 芯片与集群功耗折算.xlsx · 信源表 GB300D · 主页面「芯片与集群功耗参数」· GB300 NVL72 单 GPU、Instinct MI355X
