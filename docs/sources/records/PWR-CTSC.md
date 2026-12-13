# A US-China Net Assessment in AI Compute

- 信源 ID PWR-CTSC
- 发布方 Center for Technology & Statecraft
- 日期 2026-12-03 · 2026.12 · 2026-12
- 原文 <https://techstatecraft.org/compute/#:~:text=We%20estimate%20900%20MW%20total>
- 归档状态 出处与短摘
- 盘点登记日期 2026-12-07
- 项目使用 已引用、已进入年度模型

## 关键数据与口径

- 原始会议或公告入口。数字与摘录参见关联信源条目。
- 新增 Trainium 中档估 900 MW，两代各半功率。B300e 是算力当量。
- 报告以 2025 年末为基期，明确将近 1 GW 理解为新增，估计两代合计 900 MW。两代各半是功率假设。31.5 万 B300e 为等效算力，不能作为实物颗数。该估计源自 4 月公告，不能独立证实交付。
- 900 MW 是报告估计，附录 D 原句未明示整站口径。附录 A 的区域分配方法采用 IT MW，并在输入为 facility power 时除以 PUE，但不能将附录 A 的方法直接当作附录 D 的口径声明。项目目前按整站处理是既有情景假设。

## 待补证据

- AWS 已用 Trainium2 与新增 Trainium2／3 · 12 月公告沿用超过 100 万颗的口径，缺年末分代清单、净增交付及替换量。900 MW 整站口径、实际 PUE 和等功率配比均待核。在原配比及交付假设下，仅 Trainium2 存在同型号重复的可能。 若该部分全部重叠且 Trainium3 如期交付，AWS 约 132.9 万颗，全平台约 256.0 万颗。这是重叠压力测试，实际交付仍可能低于该值。
- 集群 IT 功率与芯片数量换算 · 参考设计与客户实际部署仍有差异。AWS 900 MW 已按项目整站假设换算，具体园区 PUE、批次重叠及交付待核。Trainium4 缺同口径集群功耗，MW 换算待核。Colossus 早期案例与客户专属容量的覆盖范围不同。
- 2026 年紫色芯片三项目功率边界复核 · AWS没有原始资料确认900 MW为整站功率。Google官方1 GW也未定义电力边界，Epoch只是研究假设。Azure官方未披露200 MW，Gemini工作表自述推测。不能将这三项表述为官方已确认的年末IT容量。

## 原文与底稿定位

- PDF 第 95 页底部，附录 D 的 Anthropic 小节，Amazon Trainium 条目
- 附录 D 开头及 PDF 第 95–96 页 Anthropic / Amazon Trainium
- 附录 D Amazon Trainium 条目，第 95–96 页；另对照附录 A Estimate for remaining regions

## 引用位置

- 浮框主来源，关联 CTSC-AZURE
- 芯片与集群功耗折算
- 2026 年 · 新增 Trainium 混合批次 · 中档采用 723684 颗。项目将 CTSC 的 900.0 MW 估计按整站功率处理，除以 AWS 2025 年平均 PUE 1.14，得 789.5 IT MW。Trainium2 按 394.7 IT MW ÷ 1.000 kW/颗，约 394,737 颗。Trainium3 按 394.7 IT MW ÷ 1.200 kW/颗，约 328,947 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2026 年 · 新增 Trainium 混合批次 · 中档采用 789.474 IT MW。项目将 CTSC 的 900.0 MW 估计按整站功率处理，除以 AWS 2025 年平均 PUE 1.14，得 789.5 IT MW。Trainium2 按 394.7 IT MW ÷ 1.000 kW/颗，约 394,737 颗。Trainium3 按 394.7 IT MW ÷ 1.200 kW/颗，约 328,947 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2027 年 · 新增 Trainium 混合批次 · 中档采用 1286550 颗。按园区整站情景采用1,600.0 MW，除以AWS PUE 1.14，得1,403.5 IT MW。PUE依据为Amazon的2025年全球及北美机群平均，非本批次园区实测。Trainium2 按 701.8 IT MW ÷ 1.000 kW/颗，约 701,754 颗。Trainium3 按 701.8 IT MW ÷ 1.200 kW/颗，约 584,795 颗。实际交付、客户归属和与基础百万颗的重叠待核。合计由未取整的分代数量相加后四舍五入，分代整数分别四舍五入，存在1颗尾差。
- 2027 年 · 新增 Trainium 混合批次 · 中档采用 1403.509 IT MW。按园区整站情景采用1,600.0 MW，除以AWS PUE 1.14，得1,403.5 IT MW。PUE依据为Amazon的2025年全球及北美机群平均，非本批次园区实测。Trainium2 按 701.8 IT MW ÷ 1.000 kW/颗，约 701,754 颗。Trainium3 按 701.8 IT MW ÷ 1.200 kW/颗，约 584,795 颗。实际交付、客户归属和与基础百万颗的重叠待核。合计由未取整的分代数量相加后四舍五入，分代整数分别四舍五入，存在1颗尾差。
- 2028 年 · 新增 Trainium 混合批次 · 中档采用 2383333 颗。沿用该年研究分期的 2,600.0 IT MW。Trainium2 按 1,300.0 IT MW ÷ 1.000 kW/颗，约 1,300,000 颗。Trainium3 按 1,300.0 IT MW ÷ 1.200 kW/颗，约 1,083,333 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2028 年 · 新增 Trainium 混合批次 · 中档采用 2600.000 IT MW。沿用该年研究分期的 2,600.0 IT MW。Trainium2 按 1,300.0 IT MW ÷ 1.000 kW/颗，约 1,300,000 颗。Trainium3 按 1,300.0 IT MW ÷ 1.200 kW/颗，约 1,083,333 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2029 年 · 新增 Trainium 混合批次 · 中档采用 3300000 颗。沿用该年研究分期的 3,600.0 IT MW。Trainium2 按 1,800.0 IT MW ÷ 1.000 kW/颗，约 1,800,000 颗。Trainium3 按 1,800.0 IT MW ÷ 1.200 kW/颗，约 1,500,000 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2029 年 · 新增 Trainium 混合批次 · 中档采用 3600.000 IT MW。沿用该年研究分期的 3,600.0 IT MW。Trainium2 按 1,800.0 IT MW ÷ 1.000 kW/颗，约 1,800,000 颗。Trainium3 按 1,800.0 IT MW ÷ 1.200 kW/颗，约 1,500,000 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2030 年 · 新增 Trainium 混合批次 · 中档采用 4216667 颗。沿用该年研究分期的 4,600.0 IT MW。Trainium2 按 2,300.0 IT MW ÷ 1.000 kW/颗，约 2,300,000 颗。Trainium3 按 2,300.0 IT MW ÷ 1.200 kW/颗，约 1,916,667 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2030 年 · 新增 Trainium 混合批次 · 中档采用 4600.000 IT MW。沿用该年研究分期的 4,600.0 IT MW。Trainium2 按 2,300.0 IT MW ÷ 1.000 kW/颗，约 2,300,000 颗。Trainium3 按 2,300.0 IT MW ÷ 1.200 kW/颗，约 1,916,667 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- GitHub Pages 展示页
- 芯片与集群功耗折算.xlsx · 信源表 CTSC
- 2026 年 AWS 存量与扩容去重核查（2026-12-13）
- 2026 年紫色芯片三项目功率边界核查（2026-12-13）

## 其他入口

- <https://techstatecraft.org/wp-content/uploads/2026/12/A-US-China-Net-Assessment-in-AI-Compute_Pilz-and-Khan_December-2026_2026-12-04_1348-ET.pdf#page=95>
- <https://techstatecraft.org/compute/>

## 引用短摘

> We estimate 900 MW total, split equally between the two chips.
> 1 GW of additional Trainium2 and Trainium3 by end-2026
