# Broadcom TPU compute shipments doubled from Q2 to Q3 2026, reaching 2 million H100-equivalents

作者 Venkat Somala、Josh You／Epoch AI
原文 <https://epoch.ai/data-insights/tpu-production-doubling>
许可 <https://creativecommons.org/licenses/by/4.0/>
归档 2026-12-06，网页正文转写为 Markdown。

Data Insight

Nov. 4, 2026

# Broadcom TPU compute shipments doubled from Q2 to Q3 2026, reaching 2 million H100-equivalents

By [Venkat Somala](/about/team/venkat-somala) and [Josh You](/about/team/josh-you)

We estimate Broadcom TPU compute shipments doubled from fiscal Q2 to Q3 2026 (May to early August), reaching the equivalent of nearly 2 million Nvidia H100 GPUs.
This is a sharp increase from the previous three quarters, when shipments grew between 2% and 22% per quarter.

Estimated TPU compute shipments by Broadcom fiscal quarter and chip (H100e)

| Broadcom fiscal quarter | Total (H100e) | Total 90% CI lower bound (H100e) | Total 90% CI upper bound (H100e) | TPU v8i (H100e) | TPU v8i 90% CI lower bound (H100e) | TPU v8i 90% CI upper bound (H100e) | TPU v7 (H100e) | TPU v7 90% CI lower bound (H100e) | TPU v7 90% CI upper bound (H100e) | TPU v6e (H100e) | TPU v6e 90% CI lower bound (H100e) | TPU v6e 90% CI upper bound (H100e) | TPU v5p (H100e) | TPU v5p 90% CI lower bound (H100e) | TPU v5p 90% CI upper bound (H100e) | TPU v5e (H100e) | TPU v5e 90% CI lower bound (H100e) | TPU v5e 90% CI upper bound (H100e) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q1 FY25 | 326,753 | 268,792 | 394,947 | 0 | 0 | 0 | 0 | 0 | 0 | 217,981 | 157,994 | 290,467 | 54,515 | 36,386 | 75,701 | 52,504 | 34,383 | 75,696 |
| Q2 FY25 | 514,633 | 409,852 | 631,582 | 0 | 0 | 0 | 0 | 0 | 0 | 475,309 | 361,482 | 607,301 | 39,223 | 11,774 | 65,979 | 0 | 0 | 0 |
| Q3 FY25 | 696,508 | 550,599 | 846,033 | 0 | 0 | 0 | 0 | 0 | 0 | 696,508 | 550,599 | 846,033 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q4 FY25 | 851,340 | 709,914 | 992,507 | 0 | 0 | 0 | 188,968 | 87,777 | 290,382 | 659,245 | 498,865 | 842,247 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q1 FY26 | 872,392 | 750,293 | 999,493 | 0 | 0 | 0 | 653,610 | 506,022 | 841,138 | 214,267 | 50,700 | 352,570 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q2 FY26 | 961,591 | 787,610 | 1,148,842 | 0 | 0 | 0 | 851,491 | 674,056 | 1,052,559 | 107,474 | 0 | 207,630 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q3 FY26 | 1,965,979 | 1,567,748 | 2,350,392 | 213,870 | 65,128 | 365,376 | 1,752,773 | 1,348,407 | 2,128,374 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Enable JavaScript to see an interactive visualization.

Broadcom currently oversees virtually all TPU production, although MediaTek is expected to ramp its production of TPUs by the end of 2026 and into 2027.
Broadcom TPU unit volumes increased by about 65% quarter over quarter to roughly 800,000 chips, while compute output doubled.
This reflects a shift in the TPU production mix toward more powerful chips.
Estimates for 2026 cover shipments to both Anthropic and Google.

Epoch's work is free to use, distribute, and reproduce provided the source and authors are credited under the Creative Commons BY license.

## Learn more about this graph

Google designs custom AI accelerators called Tensor Processing Units (TPUs) and partners with Broadcom, a major chip designer, to bring them to production.
Google designs the high-level TPU architecture, while Broadcom handles physical design and supply logistics, including procuring memory and working with TSMC on fabrication.

Using estimates from the [AI Chip Sales hub](/data/ai-chip-sales), we show quarterly TPU shipments in H100-equivalents for each Broadcom fiscal quarter from Q1 2025 to Q3 2026.
We estimate that compute shipments roughly doubled from fiscal Q2 to Q3 2026, driven by an increase in unit volumes as well as a shift towards TPU v7.
TPU v6e accounted for most TPU compute through fiscal Q4 2025, but TPU v7 now makes up the vast majority of shipments and delivers about 2.5× the performance of the v6e.
TPU v8i also entered production in fiscal Q3 2026 and delivers about 2.2× the performance of the v7.

### Data

The [AI Chip Sales hub](/data/ai-chip-sales) estimates TPU volumes from Broadcom’s reported AI semiconductor revenue.
In fiscal Q3 2026, Broadcom reported $16.7 billion in AI semiconductor revenue, and CEO Hock Tan said on the [earnings call](https://www.fool.com/earnings/call-transcripts/2026/09/09/broadcom-avgo-q3-2026-earnings-call-transcript/) that custom accelerators made up 73% of it, about $12.2 billion.
Accounting for uncertainty, our median estimate places 92% of that XPU revenue as TPUs.
We model the TPU mix as being mostly TPU v7.
Broadcom also began shipping TPU v8i in the quarter, and we estimate it made up about 11% of TPU compute for the quarter.
We convert TPU revenue into chip volumes using an estimated per-chip price based on a bill-of-materials cost model.
These derived volumes include TPUs shipped to Anthropic as well as to Google.
For more details, see our [AI Chip Sales documentation](/data/ai-chip-sales-documentation/methodology#google).

### Analysis

**Racks vs Chips**

Our analysis assumes that Broadcom’s TPU revenue comes from selling TPU packages rather than complete racks.
This has been the case for Broadcom’s TPU shipments to Google.
However, in Q3 2026, Broadcom also started shipping TPUs for Anthropic.
Initial [analysis](https://newsletter.semianalysis.com/p/tpuv7-google-takes-a-swing-at-the) of the deal in late 2025 suggested Broadcom deliverables would be in the form of racks.

If Broadcom booked revenue on finished racks – which would also include CPUs, system memory, networking, power and cooling, and more – its revenue per TPU would be about twice our chip price.
SemiAnalysis [estimated](https://newsletter.semianalysis.com/p/tpuv7-google-takes-a-swing-at-the) that 400,000 Ironwood TPUs for Anthropic were worth about $10 billion in finished racks, or about $25,000 per TPU, compared with our median TPU v7 price in Q3 of ~$13,000.
Dividing rack revenue by a chip price would roughly double the unit count for that revenue.
If 25% of Q3 TPU revenue had been booked at rack value, a chips-only estimate would then be about 14% too high.
If half had been booked at rack value, our volume estimates would be about 30% too high.

Broadcom’s statements in 2025 suggested rack sales.
In September 2025, Broadcom said its fourth XPU customer had placed “over $10 billion of orders of AI racks based on our XPUs.”
In December 2025, it [named that customer as Anthropic](https://www.fool.com/earnings/call-transcripts/2025/12/12/broadcom-avgo-q4-2025-earnings-call-transcript/) and called the deal “a real system sale.”
The CFO added that Broadcom would be “passing through more components that are not ours,” which would lower its gross margin.

However, Broadcom leadership later gave statements that suggest they are selling only chips.
Instead of producing the racks directly, Broadcom could be partnering with a third party to take the TPU chips and networking components and assemble them into racks.

* **Broadcom CEO said chips only:** On the [fiscal Q2 2026 call](https://www.fool.com/earnings/call-transcripts/2026/06/03/broadcom-avgo-q2-2026-earnings-transcript/) in June, an analyst asked about Broadcom’s production of racks versus chips and how that affects their gross margins.
  CEO Hock Tan answered, “No racks. It is all a chip business only. We only [do] chips. Only chips.”
  The CFO added, “We’re in the chip business only.”
* **The rack seller is a separate party:** Broadcom’s [Q3](https://www.sec.gov/Archives/edgar/data/1730168/000173016826000080/avgo-20260802.htm) and [Q2 10-Q](https://investors.broadcom.com/static-files/f6369ec9-58c2-4697-9ad9-be2ae658352b) details that in June 2026 Broadcom arranged for a financial partner, Apollo, to take on “certain agreements to purchase AI racks based on custom AI accelerators designed by us.”
  Apollo also took on the related lease agreements with the customer, and Broadcom backstops up to about $29 billion of the lease obligations.
  The wording suggests Broadcom was originally set to buy the racks from their manufacturer and lease them to Anthropic, and then handed off both roles to Apollo.
  That leaves Broadcom as the chip supplier and guarantor rather than a seller of racks.
  Broadcom also listed “reselling the AI racks back to the seller” as a risk-mitigation option, implying the seller is a different company.
* **Shipments went mostly to Asia:** Broadcom notes revenue when the title transfers and reports it by shipment location.
  Subtracting VMware license revenue from Q3 hardware revenue leaves $20.8 billion, of which $19.9 billion shipped to Asia Pacific, where TPU racks are assembled.
  Americas hardware revenue was only $0.46 billion, down from $0.73 billion in Q2.
  If Broadcom produced and sold the racks themselves, the rack deliveries to US data centers would then raise the Americas figure beyond the reported figure.
* **Margins:** In September, management attributed gross margin pressure to the growing share of XPUs and their “increasing memory content.”
  It no longer mentioned the rack pass-through described in December.
* **Growth came through Broadcom’s usual chip channel:** In [Broadcom’s 10-Q](https://investors.broadcom.com/static-files/96641754-401f-4090-a4ab-210728c83a28) filing, they note that sales to one distributor rose from 42% of Broadcom’s revenue in Q2 to 50% in Q3, an increase of roughly $5.5 billion.
  This roughly matches the ~$5.5 billion increase in XPU revenue, which is consistent with the TPUs for Anthropic being sold through the same channel as Broadcom’s other chips.

Our central case assumes that the revenue that Broadcom books in its XPU segment is from sales of TPU chips rather than racks.
However, we are still uncertain about this.
Broadcom’s filings still describe its products as including “in some cases, racks.”
In September, Hock Tan [said](https://www.fool.com/earnings/call-transcripts/2026/09/09/broadcom-avgo-q3-2026-earnings-call-transcript/) customers request capacity “in the form of chips or in some cases, even in the form of racks.”
Broadcom does not disclose revenue from Anthropic.

The effect size of Broadcom selling Anthropic racks rather than chips on our volume estimates depends on Anthropic’s share of TPU revenue.
We estimate this by assuming that all TPU revenue before Q3 came from Google and extending Google’s recent spending trend.
Over the previous four quarters, our estimate of Broadcom’s TPU revenue grew 12–26% per quarter.
Applying that growth to Q2 implies Google spent roughly $6.0–6.8 billion in Q3.
Subtracting this from our Q3 TPU revenue estimate of about $11.2 billion leaves around $4.4 - $5.2 billion, or around 40% of TPU revenue driven by Anthropic.
We use a range of 30–50% to allow for uncertainty in both Q3 revenue and Google’s growth.

Broadcom also [said](https://www.fool.com/earnings/call-transcripts/2026/06/03/broadcom-avgo-q2-2026-earnings-transcript/) it would deliver 1 GW of TPU compute to Anthropic in 2026, which roughly bounds the number of chips Anthropic receives in total.
The main uncertainty is therefore timing: how much was delivered in Q3 rather than later in the year.
A share near the top of our range would mean Q3 was front-loaded.
A share near the bottom would mean deliveries are weighted toward later quarters.

In our modeling, we treat Anthropic’s TPUs as chip sales rather than rack sales in the central case, and assign a 25% probability that this revenue was booked at rack value.
For Q3 FY26, this lowers the median estimate from 2.05 million to 1.97 million H100e.
If later disclosures show otherwise, our Q3 volumes would be revised downward.
If Anthropic accounted for 40% of Broadcom’s Q3 TPU revenue and that revenue was for racks at about $25,000 per TPU, then Anthropic would have received about 180,000 TPU v7s rather than the 340,000 we estimate from chip prices.
Total Q3 FY26 shipments would then be about 1.67 million H100e, which is 15% below our current median.

Even if TPUs for Anthropic are sold as chips, Broadcom may charge a different price for them than the TPUs sold to Google.
For example, Broadcom could charge Anthropic a premium per chip and pay Google a per-chip fee for its TPU IP.
If that fee were booked in Broadcom’s cost of revenue, Broadcom’s gross profit per chip would be unchanged, but its gross margin percentage would fall.
However, we haven’t found such a fee in Broadcom’s or Alphabet’s filings.
SemiAnalysis’s estimated $25,000 per TPU v7 in finished racks also leaves little room for a large premium on the chip itself.
A higher chip price for Anthropic would overcount Anthropic’s units in the same way rack sales would.
We apply the same price distribution to both.

### Limitations

We convert chip computing capabilities into H100 equivalents (H100e) based on their relative FLOP/s specifications, specifically their maximum 8-bit specification.
However, different chips have different strengths and weaknesses (e.g., memory capacities and bandwidths, software stability).
Depending on the use case, the H100e of a chip can be more or less effective than the H100e implied by its peak performance specs.
Conversions are thus approximate, and are most accurate for model training, which is typically compute rather than bandwidth-bottlenecked.

Our unit estimates also depend on how Broadcom books revenue on TPUs for Anthropic.
Rack-level revenue would mean our estimates overcount units, as we detailed above.

## Download this data

Estimated TPU compute shipments by Broadcom fiscal quarter and chip (H100e)

CSV, Updated Nov. 4, 2026

## Explore this data

AI chip sales

AI chip sales data.

## Related topics

[Chips](/topics/chips)[Leading companies](/topics/leading-companies)[Scaling](/topics/scaling)
