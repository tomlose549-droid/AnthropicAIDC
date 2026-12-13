# Trainium3算力口径与Rubin制程复核

日期：2026-12-14。

## Trainium3采用值

用户明确指定：按原厂单颗FP8精确峰值2,517÷2＝1,258.5 TFLOPS，作为FP16等效情景估算；不是原厂FP16实测或直接规格。原厂直接BF16/FP16/TF32为671 TFLOPS，保留为对照。

- 旧H200系数：671÷990＝0.6777777778。
- 新H200系数：1,258.5÷990＝1.2712121212。
- 系数增加87.56%；每颗Trainium3增加0.5934343434颗H200等效。
- Trainium3从直接FP16主图移到情景图。年度低、中、高档按各档实际Trainium3数量重算；严格折算不增加情景数据。年度总览及远期替换试算使用相同系数。
- 物理芯片数、功耗参数、IT MW、PUE不因这次算力口径调整而改变。
- Trainium4的原厂“9倍BF16”仍用原厂Trainium3 BF16基数671，保持6,039 TFLOPS。替换试算净增量改用6,039－1,258.5；不把FP8÷2情景值代入原厂BF16倍率。

[原厂架构表](https://awsdocs-neuron.readthedocs-hosted.com/en/v2.34.0/about-neuron/arch/neuron-hardware/trainium3.html)：Trainium3 chip components → Compute；performance improvements → Compute。

## Rubin制程补充依据

1. [SemiAnalysis，2025-03-19](https://newsletter.semianalysis.com/p/nvidia-gtc-2025-built-for-reasoning-vera-rubin-kyber-cpo-dynamo-inference-jensen-math-feynman)：Rubin Specifications段明确将计算芯粒列为TSMC 3nm；对细分版本使用定制3NP或标准N3P的表述。属于第三方研究，不升级为原厂确认。
2. [凯基《2027年AI晶片展望》，2026-09-15，第4页图7](https://www.kgi.com.hk/zh-hk/-/media/files/kgishk/research-reports/tw-reports/semiconductor-sector-_20260915_en.pdf#page=4)：Vera Rubin／VR200列标N3P，作为第三方交叉核查。未将该表其他参数引入模型。
3. [NVIDIA官方公告，2026-11-17](https://nvidianews.nvidia.com/news/nvidia-expands-commitments-with-supply-chain-partners-to-support-ai-infrastructure-buildout)：Next-Generation Technologies for Agentic AI段提到Vera Rubin NVL72、Vera CPU和5nm、3nm、CoWoS。它是平台级旁证，没有逐一映射单GPU芯粒节点。
4. [Hot Chips 2026官方会议议程](https://hc2026.hotchips.org/program/)可核实2026-08-24的NVIDIA Rubin GPU演讲及NVIDIA讲者。公开页不含制程规格，未取得可核查制程的原始幻灯片，不能作为节点确认。

结论：保留3nm（第三方），不宣称原厂已明确单GPU节点，也不将Rubin Ultra、Rubin HPC或其他平台芯片的参数移用于当前Rubin NVL72单GPU。

凯基PDF定位已渲染核验：阅读器第4页、印刷第4页、零基索引3、共8页。SHA256：`6e6f603a811ce114fd737b37dd03567d67ca3e3022fbd96d23bdc95eca5427b8`。
