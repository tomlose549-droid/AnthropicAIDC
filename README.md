# AnthropicAIDC

<!-- report:start -->

## Anthropic 芯片与算力中心

资料截止 2026-12-01。年度实绩覆盖 2025–2026 年，模型对照延伸至 2030 年。

[单文件 HTML](docs/index.html) 可通过文件页的下载按钮保存，浏览器打开即可离线阅读。

<h2>公开披露的年度实绩</h2>
<p>每年列示已核实的事件和年内时点。2025 年缺少全公司年末盘点，2026 年的年末晚于本版截止日。两年均缺完整的新增实装颗数和客户验收 MW。</p>
<table><thead><tr><th scope="col">年度</th><th scope="col">已核实事件</th><th scope="col">可量化的时点记录</th></tr></thead><tbody>
<tr><td>2025</td><td>Rainier 已上线并已有客户使用；Google TPU 已在用；云服务商按批交付。</td><td>接近 50 万颗 Trainium2，单个集群，2025 年 10 月。</td></tr>
<tr><td>2026</td><td>AWS 客户在用芯片已量化；Broadcom 租赁 TPU 部分上线；Barber Lake 记录为园区进度。</td><td>2026-04-20 客户在用 Trainium2 超过 100 万颗；另有 Rainier 集群快照，重叠未知。</td></tr>
</tbody></table>
<p>数据与限制见 <a href="https://github.com/tomlose549-droid/AnthropicAIDC/blob/main/%E7%A0%94%E7%A9%B6%E5%BA%95%E7%A8%BF/06_%E5%B9%B4%E5%BA%A6%E5%AE%9E%E7%BB%A9/%E5%B9%B4%E5%BA%A6%E5%AE%9E%E7%BB%A9%E8%A1%A8.csv">年度实绩表</a>、<a href="https://github.com/tomlose549-droid/AnthropicAIDC/blob/main/%E7%A0%94%E7%A9%B6%E5%BA%95%E7%A8%BF/06_%E5%B9%B4%E5%BA%A6%E5%AE%9E%E7%BB%A9/%E5%AE%9E%E7%BB%A9%E8%AF%81%E6%8D%AE.csv">实绩证据</a>。</p>

<h2>2025–2030 年芯片模型</h2>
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

<h2>2025–2030 年园区容量模型</h2>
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

<h2>园区交付时间线</h2>
<img src="docs/figures/timeline.png" alt="Barber Lake 和 Corsicana 的预计窗口，具体日期与单位见下表。" width="100%">
<table><thead><tr><th scope="col">项目</th><th scope="col">记录口径</th><th scope="col">披露窗口</th><th scope="col">一手来源</th></tr></thead><tbody>
<tr><td>Barber Lake 初始交期</td><td>原交付期限</td><td>原预计到 2026 年 9 月交付</td><td><a href="https://www.globenewswire.com/news-release/2025/09/25/3156107/0/en/Cipher-Mining-Signs-168-MW-10-Year-AI-Hosting-Agreement-with-Fluidstack.html">EV-C0</a></td></tr>
<tr><td>Barber Lake 分厅修订</td><td>预计逐厅交付</td><td>2026-Q4 至 2027-Q1</td><td><a href="https://www.sec.gov/Archives/edgar/data/1819989/000181998926000043/cifr-20260924.htm">EV-B1</a></td></tr>
<tr><td>Corsicana 第一期</td><td>400 MW · 目标起租</td><td>2027-06-28 至 2027-09-11</td><td><a href="https://www.sec.gov/Archives/edgar/data/1167419/000110465926122417/riot-20260930x10q.htm">EV-R1</a></td></tr>
<tr><td>Corsicana 第二期</td><td>200 MW · 目标起租</td><td>2027-12-24 至 2028-01-28</td><td><a href="https://www.sec.gov/Archives/edgar/data/1167419/000110465926122417/riot-20260930x10q.htm">EV-R2</a></td></tr>
<tr><td>Corsicana 第三期</td><td>310 MW · 目标起租</td><td>2028-07-30 至 2028-07-30</td><td><a href="https://www.sec.gov/Archives/edgar/data/1167419/000110465926122417/riot-20260930x10q.htm">EV-R3</a></td></tr>
</tbody></table>
<p>Barber Lake 初始合同 168 MW，追加 39 MW 后合计 207 MW 关键 IT。Riot 三期 400、200、310 MW 合计 910 MW。第二期跨年，各年交付量待证。上述合同文件未点名终端实验室。</p>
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
