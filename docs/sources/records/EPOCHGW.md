# Epoch AI · AI chip owners documentation – Methodology

- 信源 ID EPOCHGW、EPOCHIT
- 发布方 Epoch AI
- 日期 发布时间待核
- 原文 <https://epoch.ai/data/ai-chip-owners-documentation/methodology>
- 归档状态 出处与短摘
- 盘点登记日期 2026-12-06
- 项目使用 已进入模型或试算说明、已进入年度模型、已引用

## 关键数据与口径

- 脚注明确把 1 GW 按数据中心 IT 功率理解，使用 assuming，属于研究假设。可支持项目采用 IT 口径，不能写成厂商确认。

## 待补证据

- Google Ironwood 百万颗框架 · 缺 Anthropic 年末验收颗数、客户 IT MW 和园区分配。季度供应链出货估算仍需与可用日期核对。
- 2026 年紫色芯片三项目功率边界复核 · AWS没有原始资料确认900 MW为整站功率。Google官方1 GW也未定义电力边界，Epoch只是研究假设。Azure官方未披露200 MW，Gemini工作表自述推测。不能将这三项表述为官方已确认的年末IT容量。

## 原文与底稿定位

- Epoch AI · AI chip owners documentation – Methodology
- AI chip owners documentation – Methodology
- Google TPU 小节及脚注18

## 引用位置

- H200 折算与远期试算
- 2026 年 · 2026 TPU 扩容批次 · 中档采用 748881 颗。按园区整站情景采用1,000.0 MW，暂按Google自营园区假设，除以Google自营 PUE 1.09，得917.4 IT MW。PUE依据为Google的2025年Google自营机群平均，非本批次园区实测。中档约 917.431 IT MW ÷ 1.225 kW/颗，后续年度假定留用。百万颗为框架上限。具名托管园区与框架去重。
- 2026 年 · TPU 容量扣除具名园区后的余额 · 中档采用 698.431 IT MW。中档既有 Ironwood 约 917.431 IT MW + 新框架 0 IT MW − 具名园区 219 IT MW。按最大重叠假设扣减，场地与设备的实际对应关系待核。
- 2027 年 · 2026 TPU 扩容批次 · 中档采用 748881 颗。按园区整站情景采用1,000.0 MW，暂按Google自营园区假设，除以Google自营 PUE 1.09，得917.4 IT MW。PUE依据为Google的2025年Google自营机群平均，非本批次园区实测。中档约 917.431 IT MW ÷ 1.225 kW/颗，后续年度假定留用。百万颗为框架上限。具名托管园区与框架去重。
- 2027 年 · TPU 容量扣除具名园区后的余额 · 中档采用 1957.409 IT MW。中档既有 Ironwood 约 917.431 IT MW + 新框架 2,293.577981651376146788990826 IT MW − 具名园区 1253.6 IT MW。按最大重叠假设扣减，场地与设备的实际对应关系待核。
- 2028 年 · 2026 TPU 扩容批次 · 中档采用 816280 颗。按项目确认的 IT 功率口径，中档约 1,000 IT MW ÷ 1.225 kW/颗，后续年度假定留用。百万颗为框架上限。具名托管园区与框架去重。
- 2028 年 · TPU 容量扣除具名园区后的余额 · 中档采用 3878.200 IT MW。中档既有 Ironwood 约 1,000 IT MW + 新框架 5,000 IT MW − 具名园区 2121.8 IT MW。按最大重叠假设扣减，场地与设备的实际对应关系待核。
- 2029 年 · 2026 TPU 扩容批次 · 中档采用 816280 颗。按项目确认的 IT 功率口径，中档约 1,000 IT MW ÷ 1.225 kW/颗，后续年度假定留用。百万颗为框架上限。具名托管园区与框架去重。
- 2029 年 · TPU 容量扣除具名园区后的余额 · 中档采用 3878.200 IT MW。中档既有 Ironwood 约 1,000 IT MW + 新框架 5,000 IT MW − 具名园区 2121.8 IT MW。按最大重叠假设扣减，场地与设备的实际对应关系待核。
- 2030 年 · 2026 TPU 扩容批次 · 中档采用 816280 颗。按项目确认的 IT 功率口径，中档约 1,000 IT MW ÷ 1.225 kW/颗，后续年度假定留用。百万颗为框架上限。具名托管园区与框架去重。
- 2030 年 · TPU 容量扣除具名园区后的余额 · 中档采用 3878.200 IT MW。中档既有 Ironwood 约 1,000 IT MW + 新框架 5,000 IT MW − 具名园区 2121.8 IT MW。按最大重叠假设扣减，场地与设备的实际对应关系待核。
- GitHub Pages 展示页
- 2026 年紫色芯片三项目功率边界核查（2026-12-13）

## 其他入口

- <https://epoch.ai/data/ai-chip-owners-documentation/methodology#:~:text=approximately%201%2C700%20watts%20of%20IT%20power%20per%20chip>
- <https://epoch.ai/data/ai-chip-owners-documentation/methodology#:~:text=Calculated%20as%20960%20watts>
- <https://epoch.ai/data/ai-chip-owners-documentation/methodology#:~:text=assuming%20that%20the%20%E2%80%9C1%20GW%E2%80%9D%20measures%20data%20center%20IT%20power%20rather%20than%20chip%20power%20or%20facility%20power>

## 引用短摘

> assuming that the “1 GW” measures data center IT power rather than chip power or facility power.
> roughly 600,000 TPUv7 chips, assuming approximately 1,700 watts …
