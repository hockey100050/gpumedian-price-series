<!-- Pulled from https://gpumedian.com/methodology/ -->

Benchmark Methodology

# How we compute the daily price in plain English.

One trusted daily price for GPU compute. Here is exactly how we make it. Read the five steps in 60 seconds. The formal spec, formulas, and provider weights are in the auditor section below.

Version 1.0 · Published December 10, 2026 · Administrator: Dylan Zucker, Founder · PDF version

- Scrape 7 marketplaces. Every 60 seconds we pull H100, H200, B200, B300, L40S, and consumer GPU rental prices from CoreWeave, RunPod, Vast.ai, Lambda Labs, Together AI, Hyperstack, and Crusoe Cloud. Each observation keeps a timestamp, source URL, and raw payload for the audit log.
- Filter stale and junk. Drop observations older than 24 hours, phantom listings that lasted under 15 minutes on open marketplaces, and any single-provider outlier that breaks a 3-sigma bound against its own history. Winsorize the remainder at the 5th and 95th percentiles.
- Quality-adjust by SLA, uptime, and network tier. Each provider gets a multiplier in [0,1] combining four factors: published SLA (40%), inter-GPU network bandwidth (30%), 30-day observed uptime (20%), and support tier (10%). Enterprise with InfiniBand and a real SLA rates near 1.0; community marketplaces rate near 0.2.
- Take the median per chip. For each GPU model, collapse each provider to a single per-provider median (so one provider cannot swamp with many listings), then take the weighted median across providers using the weights in the auditor section. No single provider may contribute more than 50% of the settle.
- Publish at 05:00 UTC. The daily settle is published at 05:00 UTC with a WITHHELD flag if it fails the publication gate (minimum 3 live-market providers, 5 observations, concentration cap). Provisional for 24 hours; final thereafter.
Full change log at /methodology/changelog/ .

**For auditors: formal specification, formulas, and provider weights**

Supersedes: ComputeIndex Methodology v0.3 · Next review: March 10, 2027

### 1. Scope

GPUMedian publishes reference prices for Nvidia and AMD data-center and consumer graphics processing unit rental compute across published marketplaces. This document specifies the methodology by which each published series is computed.

Published series covered by this methodology:

- GPUM-H100 Raw Settle : the weighted median of on-demand prices observed across LIVE_MARKET providers, computed daily at 05:00 UTC.
- GPUM-H100 Quality-Adjusted : the Raw Settle adjusted by a provider quality multiplier. See Section 5.
- GPUM-H200, GPUM-B200, GPUM-B300, GPUM-L40S : as above, per GPU model.
- GPUM-Consumer (RTX 5090, 4090, 3090, A6000) : as above, consumer tier.
- GPUM-H100 Hourly : a rolling 60-minute weighted median published every hour at :00 US Eastern.
- GPUM-H100 Cheapest-Available : the single lowest observation among LIVE_MARKET providers in the settle window.
Scope Exclusions

This benchmark is not designed for credit scoring, tax assessments, or regulatory capital calculations. It publishes posted rental prices observed on marketplace pages and APIs; it does not reflect executed transactions, which no listed marketplace discloses publicly.

### 2. Observation Collection

### 2.1 Listed Marketplaces

| Provider | Source | Cadence | Classification |
| --- | --- | --- | --- |
| CoreWeave | www.coreweave.com/pricing | 60 seconds | LIVE_MARKET_SPOT |
| RunPod | www.runpod.io API | 60 seconds | LIVE_MARKET |
| Vast.ai | console.vast.ai API | 60 seconds | LIVE_MARKET |
| Lambda Labs | lambdalabs.com/service/gpu-cloud | 15 minutes | REFERENCE_CATALOG |
| Together AI | www.together.ai/pricing | 15 minutes | REFERENCE_CATALOG |
| Hyperstack | www.hyperstack.cloud/pricing | 15 minutes | REFERENCE_CATALOG |
| Crusoe Cloud | crusoe.ai/cloud | 15 minutes | REFERENCE_CATALOG |

### 2.2 Observation Schema

```
ts_utc            ISO-8601 UTC timestamp of observation
provider          lower-case provider identifier
gpu_model         H100, H200, B200, B300, L40S, RTX 5090, etc.
form_factor       SXM, PCIe
tier              spot, ondemand, community_ondemand, preemptible
price_per_hr_usd  decimal, USD per GPU-hour
availability      instant, queue, contact_sales
source_url        exact URL from which the observation was collected
raw_json          raw response payload for audit
```

### 2.3 Observation Retention

Raw observations are retained for seven years. Production storage is single-copy SQLite as of the effective date; migration to append-only storage with cryptographic chain-of-custody is scheduled for Q1 2027.

### 3. Classification and Provider Weights

### 3.1 Provider Classification

- LIVE_MARKET : a true marketplace where any buyer can transact at the listed price without sales negotiation. Current: RunPod, Vast.ai.
- LIVE_MARKET_SPOT : spot tier is instantly allocatable; on-demand tier is sales-led. Current: CoreWeave.
- REFERENCE_CATALOG : pricing page lists rates but allocatable capacity typically requires sales contact. Current: Lambda, Together, Hyperstack, Crusoe.

### 3.2 Provider Weights

Datacenter H100 weights (effective v1.0):

| Provider | Weight | Classification | Derivation |
| --- | --- | --- | --- |
| CoreWeave | 0.30 | LIVE_MARKET_SPOT | Public CoreWeave Inc. (CRWV) revenue disclosures; largest independent GPU cloud |
| Lambda Labs | 0.22 | REFERENCE_CATALOG | Press-reported capacity, Series C funding round estimates |
| Together AI | 0.17 | REFERENCE_CATALOG | Public pricing page capacity and seed funding scale |
| RunPod | 0.13 | LIVE_MARKET | Observed instance count on pricing page |
| Hyperstack | 0.10 | REFERENCE_CATALOG | Press capacity announcements |
| Vast.ai | 0.08 | LIVE_MARKET | Observed offer count via API |

Weight Derivation Honesty

These weights are derived from public estimates rather than disclosed transaction volumes, which no marketplace publishes. Weights are reviewed quarterly and adjusted in the subsequent methodology revision. Material weight changes receive 90-day public notice per the Governance Document.

### 4. Raw Settle Computation

### 4.1 Per-Provider Median Collapse

For each observed provider in the settle window, collapse all observations in the trailing 24 hours into a single per-provider median price. This prevents a single provider with many listings from dominating the final weighted median.

### 4.2 Winsorization

Across all provider medians for the GPU model, winsorize at the 5th and 95th percentiles.

### 4.3 Weighted Median

Compute the weighted median of the winsorized provider medians using the provider weights from Section 3.2.

### 4.4 Publication Gate

- At least three LIVE_MARKET or LIVE_MARKET_SPOT providers contributed observations
- At least five distinct observations in total
- No single provider contributed more than 50% of the weighted settle after winsorization
- No provider exceeded a 3-sigma deviation from its own historical median without explicit continued-capacity verification
If any condition fails, the settle is published with status WITHHELD .

### 5. Quality-Adjusted Settle

### 5.1 Quality Factor Weights

Each factor is in [0, 1]. M is floored at 0.2.

### 5.2 Quality Factor Definitions

- SLA : derived from the provider's publicly posted Service Level Agreement.
- Network : inter-GPU bandwidth and InfiniBand availability (iperf3 benchmark pipeline, Q4 2026).
- Uptime : 30-day rolling observed availability via synthetic monitor (first window concludes January 8, 2027).
- Support : tier of support available (enterprise phone = 1.0, community forum = 0.3).

### 5.3 Per-Provider Quality Scores (v1.0 Effective)

| Provider | SLA | Network | Uptime | Support | M |
| --- | --- | --- | --- | --- | --- |
| CoreWeave | 0.50* | 1.00 | 0.80** | 1.00 | 0.76 |
| Crusoe Cloud | 0.80 | 0.75 | 0.80** | 0.75 | 0.78 |
| Lambda Labs | 0.00*** | 0.85 | 0.80** | 0.80 | 0.50 |
| Hyperstack | 0.00*** | 0.70 | 0.80** | 0.70 | 0.44 |
| Together AI | 0.00*** | 0.60 | 0.80** | 0.60 | 0.40 |
| RunPod | 0.00*** | 0.20 | 0.80** | 0.40 | 0.26 |
| Vast.ai | 0.00*** | 0.10 | 0.80** | 0.20 | 0.21 |

* CoreWeave SLA behind login. ** Uptime score default until January 8, 2027. *** No public SLA page located.

### 5.4 Quality-Adjusted Settle Computation

- For each provider, compute an adjusted price: adj_price i = raw_price i / M i
- Take the unweighted median of the adjusted prices across providers.
- Publish as GPUM-H100 Quality-Adjusted .

### 6. Hourly H100 Spot Series

For each LIVE_MARKET provider that offers an H100 spot tier (CoreWeave, RunPod, Vast.ai, Together), compute the median of observations in the trailing 60 minutes. Take the weighted median using Section 3.2 weights. Published hourly at :00 US Eastern on business hours.

Naming Clarification

Sometimes called an "H100 Hourly TWAP" in marketing copy. More precisely, it is a weighted median of 60-minute provider medians, not a strict time-weighted average. Manipulation-resistant against short bursts of extreme prices.

### 7. Publication, Finality, and Corrections

All published settles are provisional for 24 hours. After 24 hours, the settle is final . Material errors discovered after finality are addressed by supplemental records : a published record of the correction that does not change the historical settle but documents the issue. Settles that fail the publication gate are published with status WITHHELD .

### 8. Manipulation Resistance

Controls satisfying CFTC Appendix C to Part 38 Section (b)(1)(ii) for U.S. DCM listing:

- Publication gate : minimum provider participation and offer count.
- Concentration cap : no single provider exceeds 50% of a weighted settle.
- Winsorization : 5th/95th percentile truncation.
- Per-provider median collapse : prevents listing spam from dominating.
- Phantom listing controls : minimum 15-minute duration; 30-day host history on open marketplaces.
- Audit trail : complete observation log retained and reproducible.
- Personal trading restrictions : Founder and Zucker Capital LLC subject to the Personal Trading Policy ( Independence ).

### Appendix A: Provider Quality Score Citations

- Crusoe Cloud 99.5% uptime : crusoecloud.com/legal/sla (extracted December 2026)
- CoreWeave : SLA behind docs.coreweave.com login
- RunPod, Vast.ai, Lambda, Together, Hyperstack : no public SLA page located
Uptime scores will replace the current default (0.80) with 30-day rolling observed availability beginning January 8, 2027.

### Appendix B: Version History

| Version | Effective | Change Summary |
| --- | --- | --- |
| v1.0 | 2026-12-10 | Full rewrite under GPUMedian brand. Publication gate formalized. Phantom listing controls documented. CFTC manipulation-resistance controls specified. |
| v0.3 | 2026-12-08 | Prior methodology published as "ComputeIndex." Classification and provider weight tables introduced. Superseded by v1.0. |
| v0.2 | 2026-12-02 | Quality-adjusted index scaffold. Superseded. |
| v0.1 | 2026-11-30 | Initial raw-settle methodology. Superseded. |

Full change log at /methodology/changelog/ .

Dylan Zucker, Founder · GPUMedian

December 10, 2026 · Next scheduled review: January 10, 2027

Questions or formal disputes: [email protected] . This methodology is published as a self-attestation. Counterparties relying on any published series for contract settlement should conduct independent validation.
