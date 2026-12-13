# Trainium3SR and Trainium4

- 信源 ID AWSDEC、T4DATE、PWR-AWSDEC
- 发布方 Amazon
- 日期 2026-12-01 · 公告发布 2026-12-01
- 原文 <https://www.aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip>
- 归档状态 出处与短摘
- 盘点登记日期 2026-12-06
- 项目使用 已进入模型或试算说明、已引用、已进入年度模型、底稿引用

## 信源支持

- 支持使用规模下限

## 关键数据与口径

- Claude 用逾 100 万颗 Trainium2。Trainium4 预计 2027 年下半年可用。
- 12 月仍采用超过 100 万颗的表述。链接回指旧文，不能当作独立年末清点，亦不能作为扣除新协议交付后的余额。

## 待补证据

- AWS 已用 Trainium2 与新增 Trainium2／3 · 12 月公告沿用超过 100 万颗的口径，缺年末分代清单、净增交付及替换量。900 MW 整站口径、实际 PUE 和等功率配比均待核。在原配比及交付假设下，仅 Trainium2 存在同型号重复的可能。 若该部分全部重叠且 Trainium3 如期交付，AWS 约 132.9 万颗，全平台约 256.0 万颗。这是重叠压力测试，实际交付仍可能低于该值。
- Trainium4、TPU 与 H200 折算 · 仍缺 Trainium4 绝对单颗同口径稠密 FP16、客户分配与系统功率。TPU7x 以 BF16 代理，TPU 8t／8i 采用 FP8÷2 情景估算。
- 集群 IT 功率与芯片数量换算 · 参考设计与客户实际部署仍有差异。AWS 900 MW 已按项目整站假设换算，具体园区 PUE、批次重叠及交付待核。Trainium4 缺同口径集群功耗，MW 换算待核。Colossus 早期案例与客户专属容量的覆盖范围不同。

## 原文与底稿定位

- Trainium / Claude models
- Amazon · Trainium4 供货时间
- Trainium4: ahead of early performance goals、From chatbots to robots
- From chatbots to robots 段，1 million Trainium2 chips 链接指向 2025 年 Rainier 文章

## 引用位置

- H200 折算与远期试算
- 芯片与集群功耗折算
- 2026 年 · Trainium2 基础批次 · 中档采用 1000000 颗。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2026 年 · Trainium2 基础批次 · 中档采用 1000.000 IT MW。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2027 年 · Trainium2 基础批次 · 中档采用 1000000 颗。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2027 年 · Trainium2 基础批次 · 中档采用 1000.000 IT MW。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2028 年 · Trainium2 基础批次 · 中档采用 1000000 颗。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2028 年 · Trainium2 基础批次 · 中档采用 1000.000 IT MW。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2029 年 · Trainium2 基础批次 · 中档采用 1000000 颗。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2029 年 · Trainium2 基础批次 · 中档采用 1000.000 IT MW。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2030 年 · Trainium2 基础批次 · 中档采用 1000000 颗。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- 2030 年 · Trainium2 基础批次 · 中档采用 1000.000 IT MW。2026年客户使用超过 100 万颗，取披露阈值，后续年假定留用。按每颗分摊 1.000 kW 集群 IT 负载估算，覆盖 Rainier。
- GitHub Pages 展示页
- 06_年度实绩/第六步校核意见.md
- 芯片与集群功耗折算.xlsx · 信源表 AWSDEC · 主页面「芯片与集群功耗参数」· Trainium4
- 2026 年 AWS 存量与扩容去重核查（2026-12-13）

## 引用短摘

> Anthropic's Claude models run on more than 1 million Trainium2 chips
> Trainium4 will be available in the second half of 2027.
