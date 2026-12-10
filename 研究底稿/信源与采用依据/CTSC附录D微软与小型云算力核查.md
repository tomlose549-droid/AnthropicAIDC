# CTSC附录D：微软与小型云算力核查

核查日期：2026-12-10。核查对象为Center for Technology & Statecraft于2026-12-03发布的《A US-China Net Assessment in AI Compute》。

[报告网页](https://techstatecraft.org/compute/) · [PDF第96页](https://techstatecraft.org/wp-content/uploads/2026/12/A-US-China-Net-Assessment-in-AI-Compute_Pilz-and-Khan_December-2026_2026-12-04_1348-ET.pdf#page=96)。原有归档入口：[PWR-CTSC](https://tomlose549-droid.github.io/AnthropicAIDC/sources/index.html#PWR-CTSC)。

附录D第92页说明，估计对象为2026年末可获取的自有或租用算力，单位为B300e；第96页Anthropic小节的Microsoft and smaller clouds条目给出以下中档估计。

| 供应方 | 2026年末估计（万颗B300等效） | 依据与性质 |
| --- | ---: | --- |
| Microsoft | 6.0 | 根据合同年均支出、GB300租价及部署延迟推测年末上线比例 |
| CoreWeave | 1.5 | 根据合同规模、期限与2026年内交付节奏估计 |
| Lambda | 2.0 | 考虑较大合同从2027年交付，对另一部分合同估计2026年末少量上线 |
| 合计 | 9.5 | Microsoft加CoreWeave和Lambda；不能全部归入Azure |

CTSC先按年均约67亿美元、每GPU小时约4美元推算约19.0万颗B300e的完整合同规模，再因协议自2026年11月开始及微软报告延迟，估计当年末约6.0万颗B300e可用。6.0万与9.5万是研究者中档估计；文中高档另计微软与小型云合计16.5万颗B300e。

报告第3页脚注3将主要B300e定义为8-bit算力当量：给定芯片FP8（没有FP8时采用INT8等后备精度）的性能除以B300的5,000 TFLOPS。另有带宽和FP4口径，应区分。这不是实际GPU颗数，也不同于本项目FP16/BF16折合H200的口径。

建议：把微软6.0万颗B300e作为2026年末等效规模的中档候选或对照，依据比从长期1.0 GW框架自行分期为200.0 IT MW更直接，但仍是第三方估计。现有9.0万颗GB300是项目200.0 IT MW分期及集群功耗换算，缺直接数量披露；本次不自动改量。若采用CTSC，先确认芯片型号配比及等效指标，另行复算物理颗数和H200等效，不能直接写成6.0万颗GB300。

小型云的3.5万颗B300e需按CoreWeave和Lambda分列，核对是否已计入其他供应商或托管安排后才能累加。9.5万合计不可放在Azure单一柱段内。

合同版本差异：CTSC使用修订S-1中微软最低449亿美元；本项目最新[424B4原文印刷第179页](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm#:~:text=we%20entered%20into%20an%20agreement%20with%20Microsoft)列最低472亿美元、最高492亿美元。CTSC估计应保留其原始版本和假设，不能当作最新官方交付实绩；更新年均支出也不能单独确认年末上线比例。

本次展示调整：H05移入长期框架说明；H02移入合同背景说明；FOUNDRY保留在Azure批次作为GB300型号与上线的辅助依据。未调整任何批次数量、功率或年度总量。
