# Anthropic and Amazon expand collaboration for up to 5 gigawatts of new compute

- 信源 ID AWS01、TR4、PWR-AWS01
- 发布方 Anthropic
- 日期 2026-04-20 · 2026.04 · 公告发布 2026-04-20
- 原文 <https://www.anthropic.com/news/anthropic-amazon-compute>
- 归档状态 出处与短摘
- 盘点登记日期 2026-12-06
- 项目使用 已进入模型或试算说明、已引用、已进入年度模型、待核或排除、底稿引用

## 信源支持

- 支持型号和扩容计划

## 关键数据与口径

- 新协议的两代 Trainium 年末上线计划接近 1 GW，功率边界未披露。
- 已在用 · 物理芯片数 大于 1000000 颗 · 公告当日 · 当日用于训练和服务 Claude 的 Trainium2 超过 100 万颗。不能将此值外推为年末存量或全年芯片小时。
- 已签约 · 容量 至多 5 GW · 新协议，跨年；各年的分配未知 · 新协议最高 5 GW，云端算力口径未披露具体电力边界。T3 为协议内的时间节点。
- 计划交付 · 容量 接近 1 GW · 截至 2026 年底 · 接近 1 GW 指 2026 年底前预计上线的两代 Trainium 合计容量；不可叠加至 T2。
- 已在用 · 客户在用芯片 大于 1000000 颗 · 2026-04-20 · 沿用第五步同一主张。与 Rainier 可能重叠；不是年末或全年平均值。
- 公告当日已用超过 100 万颗 Trainium2。新协议预计随后三个月扩容，年底前两代共上线近 1 GW。按 4 月在用量和后续增量区分，未披露净增颗数。
- 官方披露两代年底前近 1 GW 算力容量，未标明 IT、芯片或整站电力边界。

## 待补证据

- AWS 已用 Trainium2 与新增 Trainium2／3 · 12 月公告沿用超过 100 万颗的口径，缺年末分代清单、净增交付及替换量。900 MW 整站口径、实际 PUE 和等功率配比均待核。在原配比及交付假设下，仅 Trainium2 存在同型号重复的可能。 若该部分全部重叠且 Trainium3 如期交付，AWS 约 132.9 万颗，全平台约 256.0 万颗。这是重叠压力测试，实际交付仍可能低于该值。
- 2026 年紫色芯片三项目功率边界复核 · AWS没有原始资料确认900 MW为整站功率。Google官方1 GW也未定义电力边界，Epoch只是研究假设。Azure官方未披露200 MW，Gemini工作表自述推测。不能将这三项表述为官方已确认的年末IT容量。

## 原文与底稿定位

- HTML无固定页码；正文首段、第2段；Infrastructure at scale；Meeting record demand末段
- Anthropic · Anthropic and Amazon expand compute collaboration
- 正文首两段
- 新协议公告正文第 2 段
- 正文首段、Infrastructure at scale、Meeting record demand 末段
- 第 2 段、Infrastructure at scale 第 2 段、Meeting record demand 末段
- 首段，nearly 1GW total of Trainium2 and Trainium3 capacity

## 引用位置

- H200 折算与远期试算
- 芯片与集群功耗折算
- 2026 年 · Trainium2 基础批次 · 中档采用 1000000 颗。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2026 年 · Trainium2 基础批次 · 中档采用 1000.000 IT MW。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2026 年 · 新增 Trainium 混合批次 · 中档采用 723684 颗。项目将 CTSC 的 900.0 MW 估计按整站功率处理，除以 AWS 2025 年平均 PUE 1.14，得 789.5 IT MW。Trainium2 按 394.7 IT MW ÷ 1.000 kW/颗，约 394,737 颗。Trainium3 按 394.7 IT MW ÷ 1.200 kW/颗，约 328,947 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2026 年 · 新增 Trainium 混合批次 · 中档采用 789.474 IT MW。项目将 CTSC 的 900.0 MW 估计按整站功率处理，除以 AWS 2025 年平均 PUE 1.14，得 789.5 IT MW。Trainium2 按 394.7 IT MW ÷ 1.000 kW/颗，约 394,737 颗。Trainium3 按 394.7 IT MW ÷ 1.200 kW/颗，约 328,947 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2027 年 · Trainium2 基础批次 · 中档采用 1000000 颗。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2027 年 · Trainium2 基础批次 · 中档采用 1000.000 IT MW。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2027 年 · 新增 Trainium 混合批次 · 中档采用 1286550 颗。按园区整站情景采用1,600.0 MW，除以AWS PUE 1.14，得1,403.5 IT MW。PUE依据为Amazon的2025年全球及北美机群平均，非本批次园区实测。Trainium2 按 701.8 IT MW ÷ 1.000 kW/颗，约 701,754 颗。Trainium3 按 701.8 IT MW ÷ 1.200 kW/颗，约 584,795 颗。实际交付、客户归属和与基础百万颗的重叠待核。合计由未取整的分代数量相加后四舍五入，分代整数分别四舍五入，存在1颗尾差。
- 2027 年 · 新增 Trainium 混合批次 · 中档采用 1403.509 IT MW。按园区整站情景采用1,600.0 MW，除以AWS PUE 1.14，得1,403.5 IT MW。PUE依据为Amazon的2025年全球及北美机群平均，非本批次园区实测。Trainium2 按 701.8 IT MW ÷ 1.000 kW/颗，约 701,754 颗。Trainium3 按 701.8 IT MW ÷ 1.200 kW/颗，约 584,795 颗。实际交付、客户归属和与基础百万颗的重叠待核。合计由未取整的分代数量相加后四舍五入，分代整数分别四舍五入，存在1颗尾差。
- 2028 年 · Trainium2 基础批次 · 中档采用 1000000 颗。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2028 年 · Trainium2 基础批次 · 中档采用 1000.000 IT MW。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2028 年 · 新增 Trainium 混合批次 · 中档采用 2383333 颗。沿用该年研究分期的 2,600.0 IT MW。Trainium2 按 1,300.0 IT MW ÷ 1.000 kW/颗，约 1,300,000 颗。Trainium3 按 1,300.0 IT MW ÷ 1.200 kW/颗，约 1,083,333 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2028 年 · 新增 Trainium 混合批次 · 中档采用 2600.000 IT MW。沿用该年研究分期的 2,600.0 IT MW。Trainium2 按 1,300.0 IT MW ÷ 1.000 kW/颗，约 1,300,000 颗。Trainium3 按 1,300.0 IT MW ÷ 1.200 kW/颗，约 1,083,333 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2029 年 · Trainium2 基础批次 · 中档采用 1000000 颗。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2029 年 · Trainium2 基础批次 · 中档采用 1000.000 IT MW。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2029 年 · 新增 Trainium 混合批次 · 中档采用 3300000 颗。沿用该年研究分期的 3,600.0 IT MW。Trainium2 按 1,800.0 IT MW ÷ 1.000 kW/颗，约 1,800,000 颗。Trainium3 按 1,800.0 IT MW ÷ 1.200 kW/颗，约 1,500,000 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2029 年 · 新增 Trainium 混合批次 · 中档采用 3600.000 IT MW。沿用该年研究分期的 3,600.0 IT MW。Trainium2 按 1,800.0 IT MW ÷ 1.000 kW/颗，约 1,800,000 颗。Trainium3 按 1,800.0 IT MW ÷ 1.200 kW/颗，约 1,500,000 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2030 年 · Trainium2 基础批次 · 中档采用 1000000 颗。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2030 年 · Trainium2 基础批次 · 中档采用 1000.000 IT MW。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2030 年 · 新增 Trainium 混合批次 · 中档采用 4216667 颗。沿用该年研究分期的 4,600.0 IT MW。Trainium2 按 2,300.0 IT MW ÷ 1.000 kW/颗，约 2,300,000 颗。Trainium3 按 2,300.0 IT MW ÷ 1.200 kW/颗，约 1,916,667 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- 2030 年 · 新增 Trainium 混合批次 · 中档采用 4600.000 IT MW。沿用该年研究分期的 4,600.0 IT MW。Trainium2 按 2,300.0 IT MW ÷ 1.000 kW/颗，约 2,300,000 颗。Trainium3 按 2,300.0 IT MW ÷ 1.200 kW/颗，约 1,916,667 颗。实际交付、客户归属和与基础百万颗的重叠待核。
- AWS 2027 年站点分期与协议释放
- EV-T1 · Anthropic 使用 AWS
- EV-T2 · Anthropic 和 Amazon 新协议
- EV-T3 · AWS 新协议当年目标
- EV-T1 · AWS 客户在用量
- GitHub Pages 展示页
- 05_展示原型/第五步校核记录.md
- 06_年度实绩/第六步校核意见.md
- 05_展示原型/dist/index.html
- 历史测算引用
- 芯片与集群功耗折算.xlsx · 信源表 AWS01
- 2026 年 AWS 存量与扩容去重核查（2026-12-13）
- 2026 年紫色芯片三项目功率边界核查（2026-12-13）

## 其他入口

- <https://www.anthropic.com/news/anthropic-amazon-compute#:~:text=we%20currently%20use%20over%20one%20million%20Trainium2%20chips>
- <https://www.anthropic.com/news/anthropic-amazon-compute#:~:text=nearly%201GW%20total%20of%20Trainium2%20and%20Trainium3%20capacity%20coming%20online%20by%20the%20end%20of%202026>

## 引用短摘

> we currently use over one million Trainium2 chips
> nearly 1GW total of Trainium2 and Trainium3 capacity coming online by the end of 2026.
> The commitment …
