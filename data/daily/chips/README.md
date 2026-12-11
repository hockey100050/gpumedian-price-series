# Per-chip daily settles have moved

The per-chip daily CSVs that used to live in this directory (`h100.csv`, `h200.csv`, `b200.csv`, `b300.csv`, `l40s.csv`, `rtx_4090.csv`, `rtx_5090.csv`, `rtx_3090.csv`, `rtx_a6000.csv`) are no longer published here.

They are now available **behind the free GPUMedian API**:

- Endpoint: `https://gpumedian.com/api/`
- Demo key (10 requests / minute, no sign-up): see the API docs
- Full daily history per chip, same quality-adjusted settle methodology

The headline **Composite Index** (TDP-weighted across all tracked chips) is still published in this repo at [`../composite.csv`](../composite.csv), with roughly a 90-day lag.

Real-time intraday prices (5-minute and hourly) and per-provider raw quotes remain a paid subscription.

See the [repo root README](../../../README.md) for details.
