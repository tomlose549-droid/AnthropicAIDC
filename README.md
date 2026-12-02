# AnthropicAIDC

<!-- report:start -->

## Anthropic 芯片与算力中心

工作簿截止 2026-12-01，公开材料复核至 2026-12-03。逐年查看可核实的规模和年末可用量情景。

展示页入口文件为 docs/index.html，图表图片位于 docs/figures/。

<h2>各年末的总体规模</h2>
<p>统计对象为 12 月 31 日可供 Anthropic 训练或提供服务的物理加速芯片，以及可归属该客户的园区额定关键 IT 容量（MW）。云端租用与直接部署均在研究范围内。一个批次只计一次。实际运行小时和利用率可另行补充。</p>
<table><thead><tr><th scope="col">年末</th><th scope="col">全公司可核实总量（颗 / MW）</th><th scope="col">模型估计的总体规模（颗）</th><th scope="col">模型估计的总体容量（IT MW）</th></tr></thead><tbody>
<tr><td>2025</td><td>年末盘点未披露</td><td>730,000</td><td>862</td></tr>
<tr><td>2026</td><td>年末未到</td><td>3,486,800</td><td>4,522</td></tr>
<tr><td>2027</td><td>年末未到</td><td>6,163,233</td><td>9,122</td></tr>
<tr><td>2028</td><td>年末未到</td><td>8,301,233</td><td>12,935</td></tr>
<tr><td>2029</td><td>年末未到</td><td>10,084,567</td><td>15,885</td></tr>
<tr><td>2030</td><td>年末未到</td><td>11,371,234</td><td>17,857</td></tr>
</tbody></table>
<p>右两列取 Gemini 原表的广覆盖情景，以便逐年比较；2025 年为回溯估算。它假定合同按模型排期兑现、已纳入批次持续可用，并按机型系统功率折算部分颗数。各年度均未取得覆盖全部供应商的客户年末实数。2026 年仅改变三园区与 Google TPU 的重叠假设，模型即变动 436,800 颗，详见专项核查。</p>
<p>每年列示已核实的事件和年内时点。2025 年缺少全公司年末盘点，2026 年的年末晚于本版截止日。两年均缺完整的新增实装颗数和客户验收 MW。</p>
<table><thead><tr><th scope="col">年度</th><th scope="col">已核实事件</th><th scope="col">可量化的时点记录</th></tr></thead><tbody>
<tr><td>2025</td><td>Rainier 已上线并已有客户使用；Google TPU 已在用；云服务商按批交付。</td><td>接近 50 万颗 Trainium2，单个集群，2025 年 10 月。</td></tr>
<tr><td>2026</td><td>AWS 客户在用芯片已量化；Broadcom 租赁 TPU 部分上线；Barber Lake 记录为园区进度。</td><td>2026-04-20 客户在用 Trainium2 超过 100 万颗；另有 Rainier 集群快照，重叠未知。</td></tr>
</tbody></table>
<p>数据与限制见 <a href="https://github.com/tomlose549-droid/AnthropicAIDC/blob/main/%E7%A0%94%E7%A9%B6%E5%BA%95%E7%A8%BF/06_%E5%B9%B4%E5%BA%A6%E5%AE%9E%E7%BB%A9/%E5%B9%B4%E5%BA%A6%E5%AE%9E%E7%BB%A9%E8%A1%A8.csv">年度实绩表</a>、<a href="https://github.com/tomlose549-droid/AnthropicAIDC/blob/main/%E7%A0%94%E7%A9%B6%E5%BA%95%E7%A8%BF/06_%E5%B9%B4%E5%BA%A6%E5%AE%9E%E7%BB%A9/%E5%AE%9E%E7%BB%A9%E8%AF%81%E6%8D%AE.csv">实绩证据</a>。</p>

<h2>2025–2030 年芯片模型</h2>
<h3>主图 · 已披露的芯片数量与使用状态</h3>
<img src="docs/figures/chips-facts.png" alt="各时点及芯片家族的数量和使用状态，文字见下表。" width="100%">
<table><thead><tr><th scope="col">观察期与对象</th><th scope="col">原文支持的规模</th><th scope="col">适用范围</th></tr></thead><tbody>
<tr><td>2025.10  ·  AWS Rainier</td><td>接近 50 万颗 Trainium2</td><td>集群已上线，Anthropic 已使用；客户年末分配量未知。</td></tr>
<tr><td>2026.04 / 12  ·  Amazon</td><td>超过 100 万颗 Trainium2</td><td>训练和服务 Claude 的时点数量，12 月初由 Amazon 再次披露。</td></tr>
<tr><td>2026.05–06  ·  SpaceX</td><td>约 32.5 万颗 NVIDIA GPU</td><td>两座园区早期协议包含的数量；5 月单园区披露已包含在该范围。</td></tr>
<tr><td>2026.11  ·  招股书</td><td>Google TPU 部分上线，AMD GPU 已使用</td><td>公司披露四类芯片架构，TPU 与 AMD 客户可用颗数未披露。</td></tr>
</tbody></table>
<p>原文　<a href="https://ir.aboutamazon.com/news-release/news-release-details/2025/Amazon-com-Announces-Third-Quarter-Results/">Rainier</a> · <a href="https://www.aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip">Amazon 12 月更新</a> · <a href="https://www.sec.gov/Archives/edgar/data/1181412/000162828026042639/spaceexplorationtechnologi.htm">SpaceX 招股书</a> · <a href="https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm">Anthropic 招股书</a></p>
<h3>情景图 · 年末可用物理芯片</h3>
<p>两份 AI 工作簿的原始情景并列展示。ChatGPT 按默认参考排期小计可量化批次，Gemini 给出基准情景的期末规模。批次覆盖变化也会改变小计，因此不能从柱高之差推断实际装机或退役。</p>
<img src="docs/figures/chips.png" alt="两份原始模型逐年芯片量，单位万颗。精确值列于下表。" width="100%">
<table><thead><tr><th scope="col">年度</th><th scope="col">ChatGPT 已量化批次（颗）</th><th scope="col">Gemini 期末模型（颗）</th></tr></thead><tbody>
<tr><td>2025</td><td>500,000</td><td>730,000</td></tr>
<tr><td>2026</td><td>1,230,000</td><td>3,486,800</td></tr>
<tr><td>2027</td><td>367,880</td><td>6,163,233</td></tr>
<tr><td>2028</td><td>505,832</td><td>8,301,233</td></tr>
<tr><td>2029</td><td>275,832</td><td>10,084,567</td></tr>
<tr><td>2030</td><td>275,832</td><td>11,371,234</td></tr>
</tbody></table>
<h3>Gemini 情景按芯片家族拆分（颗）</h3>
<table><thead><tr><th scope="col">年末</th><th scope="col">AWS Trainium</th><th scope="col">Google TPU</th><th scope="col">NVIDIA GPU</th><th scope="col">AMD GPU</th></tr></thead><tbody>
<tr><td>2025</td><td>500,000</td><td>150,000</td><td>80,000</td><td>未列入</td></tr>
<tr><td>2026</td><td>1,320,000</td><td>1,586,800</td><td>560,000</td><td>20,000</td></tr>
<tr><td>2027</td><td>2,280,000</td><td>2,509,067</td><td>1,020,833</td><td>353,333</td></tr>
<tr><td>2028</td><td>3,080,000</td><td>3,309,734</td><td>1,391,499</td><td>520,000</td></tr>
<tr><td>2029</td><td>3,880,000</td><td>3,976,401</td><td>1,541,499</td><td>686,667</td></tr>
<tr><td>2030</td><td>4,680,000</td><td>4,643,068</td><td>1,361,499</td><td>686,667</td></tr>
</tbody></table>
<p>2027 年 ChatGPT 小计减少 862,120 颗，其中 100 万颗 Trainium2 因后续年份缺披露而移出小计。Gemini 延续既有批次，并按交付排期和系统功率推算新增芯片。两列不能作为预测区间的两个端点。</p>

<h2>2025–2030 年园区容量模型</h2>
<h3>主图 · 已披露的园区额定容量及状态</h3>
<img src="docs/figures/capacity-facts.png" alt="四项容量或运营披露，合同与运行状态见下表。" width="100%">
<table><thead><tr><th scope="col">披露期与对象</th><th scope="col">容量或状态</th><th scope="col">边界与交付条件</th></tr></thead><tbody>
<tr><td>2026.05  ·  Colossus 1</td><td>超过 300 MW</td><td>协议拟于一个月内开放的容量；原文未明确关键 IT 功率边界。</td></tr>
<tr><td>2026.11  ·  Lake Mariner</td><td>378 MW 关键 IT 已签给 Fluidstack</td><td>包括已投运和建设中的机房，Anthropic 可用份额未知。</td></tr>
<tr><td>2026.11  ·  Corsicana</td><td>910 MW 关键 IT 已签约</td><td>Riot 点名 Anthropic；计划自 2027 年分块交付。</td></tr>
<tr><td>2026.11  ·  Anthropic Direct</td><td>首个设施已投运</td><td>公司确认运营状态；该披露未量化园区额定 MW。</td></tr>
</tbody></table>
<p>原文　<a href="https://www.anthropic.com/news/higher-limits-spacex">Colossus 1</a> · <a href="https://www.sec.gov/Archives/edgar/data/1083301/000162828026071306/terawulfq32026investorpr.htm">Lake Mariner</a> · <a href="https://www.sec.gov/Archives/edgar/data/1167419/000110465926122417/riot-20260930x10q.htm">Corsicana</a> · <a href="https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm">Anthropic Direct</a></p>
<h3>情景图 · 年末关键 IT 容量</h3>
<p>功率单位为关键 IT 兆瓦。ChatGPT 只列七个具名合同；Gemini 还计入框架安排。两列覆盖范围不同，应分别阅读。2025 年的零表示该模型组取零。</p>
<img src="docs/figures/capacity.png" alt="两个覆盖范围的年度容量模型，单位 IT MW。数值列于下表。" width="100%">
<table><thead><tr><th scope="col">年度</th><th scope="col">ChatGPT 七个具名合同（IT MW）</th><th scope="col">Gemini 园区及框架（IT MW）</th></tr></thead><tbody>
<tr><td>2025</td><td>0</td><td>862</td></tr>
<tr><td>2026</td><td>336</td><td>4,522</td></tr>
<tr><td>2027</td><td>1,253.6</td><td>9,122</td></tr>
<tr><td>2028</td><td>2,351.8</td><td>12,935</td></tr>
<tr><td>2029</td><td>2,581.8</td><td>15,885</td></tr>
<tr><td>2030</td><td>2,581.8</td><td>17,857</td></tr>
</tbody></table>
<p>两图数据取自 <a href="https://github.com/tomlose549-droid/AnthropicAIDC/blob/main/%E7%A0%94%E7%A9%B6%E5%BA%95%E7%A8%BF/02_%E4%BD%93%E6%A3%80/%E5%BA%95%E7%A8%BF%E4%BD%93%E6%A3%80%E4%B8%8E%E5%B7%AE%E5%BC%82%E6%B8%85%E5%8D%95.xlsx">底稿体检与差异清单</a> 的“年度复算”表，第 5、7、25、28 行。图中芯片数换算为万颗，表内保留原始颗数。</p>

<h2>Google TPU 与 SpaceX 的交付核查</h2>
<h3>Google TPU · 三个园区能否另外计入？</h3>
<table><thead><tr><th scope="col">园区</th><th scope="col">Gemini 2026 年输入</th><th scope="col">客户与交付证据</th></tr></thead><tbody>
<tr><td>Abernathy</td><td>168 MW</td><td><a href="https://comptroller.texas.gov/taxes/data-centers/data-center-lists.php">得州登记</a>列 Anthropic 为使用方，登记生效于 2026-01-20。未列 TPU 批次或验收容量。</td></tr>
<tr><td>Barber Lake</td><td>168 MW</td><td><a href="https://comptroller.texas.gov/taxes/data-centers/data-center-lists.php">得州登记</a>列 Anthropic 为使用方，登记生效于 2025-11-07。<a href="https://www.sec.gov/Archives/edgar/data/1819989/000181998926000043/cifr-20260924.htm">Cipher 租约修订</a>显示逐厅交付预计跨 2026Q4 至 2027Q1。</td></tr>
<tr><td>Lake Mariner</td><td>210 MW</td><td><a href="https://www.sec.gov/Archives/edgar/data/1083301/000162828026071306/terawulfq32026investorpr.htm">业主三季报材料</a>列 Fluidstack 合同 378 MW，另有 Core42。<a href="https://arstechnica.com/ai/2026/09/the-ai-data-center-boom-is-causing-new-accountability-problems/">Ars 的实地调查</a>支持 Anthropic 与该址有关，逐厅份额与设备序列待证。</td></tr>
</tbody></table>
<p><a href="https://www.googlecloudpresscorner.com/2025-10-23-Anthropic-to-Expand-Use-of-Google-Cloud-TPUs-and-Services">Google Cloud 公告</a>给出的上限为 100 万颗。<a href="https://newsletter.semianalysis.com/p/tpuv7-google-takes-a-swing-at-the">SemiAnalysis 的原始研究</a>估计约 60 万颗走云租用、40 万颗走直接采购。<a href="https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm">Anthropic 招股书</a>确认直接租赁的 TPU 部分已上线，未把批次对应到上述三个园区。研究判断为存在实质重叠风险，重叠颗数待证。</p>
<p>仅改变重叠假设，固定其余 Gemini 输入。三园区 546 MW 按 1.25 kW/颗折合 436,800 颗。假设这些全部已含在百万框架，2026 年全公司情景为 3,050,000 颗；假设全部独立则为 3,486,800 颗。两个数都保留框架取满、园区按时交付等假设。功率重复须另核同一设施和功率边界。</p>
<h3>SpaceX · 客户协议与交付时间</h3>
<table><thead><tr><th scope="col">披露</th><th scope="col">可核实的规模或日期</th><th scope="col">研究采用</th></tr></thead><tbody>
<tr><td><a href="https://www.anthropic.com/news/higher-limits-spacex">Anthropic · 5 月 6 日</a></td><td>Colossus 1 超过 22 万颗 NVIDIA GPU、超过 300 MW，预计一个月内开放。</td><td>一号园区协议规模。</td></tr>
<tr><td><a href="https://www.sec.gov/Archives/edgar/data/1181412/000162828026042639/spaceexplorationtechnologi.htm">SpaceX · 6 月招股书</a></td><td>两园区早期协议约 32.5 万颗 GPU，5–6 月逐步提供容量。</td><td>已涵盖一号园区，不再另加 22 万颗。</td></tr>
<tr><td><a href="https://www.sec.gov/Archives/edgar/data/1181412/000162828026066482/spaceexplorationtechnologi.htm">SpaceX · 三季度业绩</a></td><td>9 月 30 日公司铭牌算力达 1.7 GW。</td><td>涉及多个客户与自用，无法分配给 Anthropic。</td></tr>
<tr><td><a href="https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm">Anthropic · 11 月最终招股书</a></td><td>5–10 月签订及修订数份协议。全部交付后约 31 亿美元/月，预计 12 月达到。</td><td>扩约后实际颗数和最终交付日待证。Gemini 的 38 万颗仅进入情景。</td></tr>
</tbody></table>
<p>2025 年末还有独立的规模参照。<a href="https://epoch.ai/data/ai-chip-users-documentation/methodology">Epoch AI 方法说明</a>引述竞争方 OpenAI 对 Anthropic 的约 1.4 GW 估计，并讨论其不确定性。该估计的功率边界与 Gemini 的 862 IT MW 未对齐，仅供对照。</p>

<h2>园区交付时间线</h2>
<h3>主图 · 已发生的项目进展</h3>
<img src="docs/figures/timeline-facts.png" alt="Barber Lake 租户入场和设备部署、Corsicana 租约生效。" width="100%">
<table><thead><tr><th scope="col">披露期与项目</th><th scope="col">已发生的里程碑</th><th scope="col">可核实范围</th></tr></thead><tbody>
<tr><td>2026.08  ·  Barber Lake</td><td>租户部分入场</td><td>现场部署网络机架，客户已验收的关键 IT MW 待披露。</td></tr>
<tr><td>2026.11  ·  Barber Lake</td><td>租户在部署计算设备</td><td>Cipher 三季度项目更新；首批 HPC 交付仍列在计划内。</td></tr>
<tr><td>2026.11  ·  Corsicana</td><td>租约已生效</td><td>Riot 向 SEC 具名披露，项目仍处于分期交付之前。</td></tr>
</tbody></table>
<h3>情景图 · 合同列示的目标窗口</h3>
<img src="docs/figures/timeline.png" alt="Barber Lake 和 Corsicana 的预计窗口，具体日期与单位见下表。" width="100%">
<table><thead><tr><th scope="col">项目</th><th scope="col">记录口径</th><th scope="col">披露窗口</th><th scope="col">一手来源</th></tr></thead><tbody>
<tr><td>Barber Lake 初始交期</td><td>原交付期限</td><td>原预计到 2026 年 9 月交付</td><td><a href="https://www.globenewswire.com/news-release/2025/09/25/3156107/0/en/Cipher-Mining-Signs-168-MW-10-Year-AI-Hosting-Agreement-with-Fluidstack.html">EV-C0</a></td></tr>
<tr><td>Barber Lake 分厅修订</td><td>预计逐厅交付</td><td>2026-Q4 至 2027-Q1</td><td><a href="https://www.sec.gov/Archives/edgar/data/1819989/000181998926000043/cifr-20260924.htm">EV-B1</a></td></tr>
<tr><td>Corsicana 第一期</td><td>400 MW · 目标起租</td><td>2027-06-28 至 2027-09-11</td><td><a href="https://www.sec.gov/Archives/edgar/data/1167419/000110465926122417/riot-20260930x10q.htm">EV-R1</a></td></tr>
<tr><td>Corsicana 第二期</td><td>200 MW · 目标起租</td><td>2027-12-24 至 2028-01-28</td><td><a href="https://www.sec.gov/Archives/edgar/data/1167419/000110465926122417/riot-20260930x10q.htm">EV-R2</a></td></tr>
<tr><td>Corsicana 第三期</td><td>310 MW · 目标起租</td><td>2028-07-30 至 2028-07-30</td><td><a href="https://www.sec.gov/Archives/edgar/data/1167419/000110465926122417/riot-20260930x10q.htm">EV-R3</a></td></tr>
</tbody></table>
<p>Barber Lake 初始合同 168 MW，追加 39 MW 后合计 207 MW 关键 IT。Riot 三期 400、200、310 MW 合计 910 MW，第二期跨年。<a href="https://www.sec.gov/Archives/edgar/data/1167419/000110465926122417/riot-20260930x10q.htm">Riot 季报</a>已点名 Anthropic。</p>
<p>合同依据　<a href="https://www.globenewswire.com/news-release/2025/09/25/3156107/0/en/Cipher-Mining-Signs-168-MW-10-Year-AI-Hosting-Agreement-with-Fluidstack.html">EV-C1</a> · <a href="https://investors.cipherdigital.com/news-releases/news-release-details/cipher-mining-signs-additional-56-mw-10-year-ai-hosting/">Barber Lake 追加合同</a> · <a href="https://www.sec.gov/Archives/edgar/data/1167419/000110465926122417/riot-20260930x10q.htm">EV-R0</a></p>

<h2>实绩记录与出处</h2>
<p>时点数量保留“接近”“至少”“超过”等限定词。相同集群的多次披露、集群与客户总体均有重叠可能。</p>
<table><thead><tr><th scope="col">观察年度</th><th scope="col">披露日期</th><th scope="col">对象</th><th scope="col">已证实的状态或数量</th><th scope="col">证据</th></tr></thead><tbody>
<tr><td>2025</td><td>2025-10-23</td><td>Google TPU</td><td>已在用</td><td><a href="https://www.anthropic.com/news/expanding-our-use-of-google-cloud-tpus-and-services">EV6-01</a></td></tr>
<tr><td>2025</td><td>2025-10-29</td><td>Project Rainier</td><td>已上线并有客户使用 · 接近 500,000 颗</td><td><a href="https://www.aboutamazon.com/news/aws/aws-project-rainier-ai-trainium-chips-compute-cluster">EV6-02</a></td></tr>
<tr><td>2025</td><td>2026-11-19</td><td>云服务商承诺算力</td><td>年内分批交付</td><td><a href="https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm">EV6-03</a></td></tr>
<tr><td>2026</td><td>2026-02-05</td><td>Project Rainier</td><td>已上线并有客户使用 · 至少 500,000 颗</td><td><a href="https://www.aboutamazon.com/news/company-news/amazon-earnings-q4-2025-report">EV6-04</a></td></tr>
<tr><td>2026</td><td>2026-04-20</td><td>AWS 客户在用量</td><td>已在用 · 大于 1,000,000 颗</td><td><a href="https://www.anthropic.com/news/anthropic-amazon-compute">EV-T1</a></td></tr>
<tr><td>2026</td><td>2026-08-04</td><td>Barber Lake</td><td>部分占用并部署网络机架</td><td><a href="https://investors.cipherdigital.com/news-releases/news-release-details/cipher-digital-provides-second-quarter-2026-business-update">EV6-05</a></td></tr>
<tr><td>2026</td><td>2026-11-19</td><td>云服务商承诺算力</td><td>期内交付</td><td><a href="https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm">EV6-06</a></td></tr>
<tr><td>2026</td><td>2026-11-02</td><td>Barber Lake</td><td>租户正在部署算力设备</td><td><a href="https://www.sec.gov/Archives/edgar/data/1819989/000181998926000047/cipherdigital_businessup.htm">EV6-07</a></td></tr>
<tr><td>2026</td><td>2026-11-19</td><td>Broadcom 设备租赁</td><td>部分上线</td><td><a href="https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm">EV6-08</a></td></tr>
</tbody></table>
<p>第五步的 <a href="https://github.com/tomlose549-droid/AnthropicAIDC/blob/main/%E7%A0%94%E7%A9%B6%E5%BA%95%E7%A8%BF/05_%E5%B1%95%E7%A4%BA%E5%8E%9F%E5%9E%8B/dist/claims.csv">逐条披露口径</a> 与第六步的 <a href="https://github.com/tomlose549-droid/AnthropicAIDC/blob/main/%E7%A0%94%E7%A9%B6%E5%BA%95%E7%A8%BF/06_%E5%B9%B4%E5%BA%A6%E5%AE%9E%E7%BB%A9/%E7%AC%AC%E5%85%AD%E6%AD%A5%E6%A0%A1%E6%A0%B8%E6%84%8F%E8%A7%81.md">校核意见</a> 保留了补注及待补证事项。</p>

<p>制图方法参考　<a href="https://doi.org/10.48550/arXiv.2609.00065">Kassis 等，Scientific Agent Skills（2026）</a></p>

<!-- report:end -->

基于公开披露研究 Anthropic 的芯片使用、算力合同与园区交付进度。首批年度记录覆盖 2025 年至 2026 年 12 月 1 日。两份 AI 研究底稿涵盖 2025–2030 年，读表时请区分已发生的事件与预测。

## 从这里开始

| 资料 | 内容 |
| --- | --- |
| [年度实绩表](研究底稿/06_年度实绩/年度实绩表.csv) | 按年度查看已证实的事件、年内快照与尚缺的总量。 |
| [实绩证据](研究底稿/06_年度实绩/实绩证据.csv) | 按证据编号回查原文、观察期、数量限定和统计边界。 |
| [第六步校核意见](研究底稿/06_年度实绩/第六步校核意见.md) | 查阅逐项判断、资料缺口和待补录建议。 |
| [HTML 原型](研究底稿/05_展示原型/dist/index.html) · [原型数据](研究底稿/05_展示原型/dist/claims.csv) | 第五步的芯片快照和园区时间线。下载仓库后，在浏览器打开 `index.html`，同目录保留 `claims.csv` 即可使用下载按钮。 |

## 研究底稿

1. [基线与原始工作簿](研究底稿/01_基线/)
2. [底稿体检与差异清单](研究底稿/02_体检/)
3. [字段规范](研究底稿/03_字段规范/)
4. [独立试填、差异裁定与 v1.1 模板](研究底稿/04_独立试填/)
5. [展示原型及校核记录](研究底稿/05_展示原型/)
6. [年度实绩与证据](研究底稿/06_年度实绩/)

年度表保留原文中的近似数和上下界。空值表示在该观察范围内缺少可采用的数值，或尚未到达期末。集群规模、客户在用量和合同容量各有统计边界。
