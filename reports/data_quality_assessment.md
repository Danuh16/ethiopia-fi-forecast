# Task 2 — Data Quality Assessment & Limitations

**Project:** Forecasting Financial Inclusion in Ethiopia · Selam Analytics
**Author:** Danait Hishe · **Date:** 2026-07-20
**Basis:** `data/processed/ethiopia_fi_enriched.csv` (87 records) · `notebooks/02_eda.ipynb`

This document catalogues the limitations that bound the EDA conclusions and the
forecasting that follows. The overriding constraint is **data sparsity**: Findex
runs only every ~3 years, so the core targets have **5 points each at most**.

---

## 1. Confidence profile (`fig03`)

| record_type | high | medium | low | estimated |
|-------------|-----:|-------:|----:|----------:|
| observation | 30 | 9 | 7 | 1 |
| event | 13 | 2 | 0 | 0 |
| impact_link | 0 | 22 | 0 | 0 |
| target | 2 | 1 | 0 | 0 |

- **Observations** are mostly `high` (30/47) — the Findex/EthSwitch/Ethio Telecom
  backbone is reliable. The **8 `low`/`estimated`** points are enrichment proxies
  (smartphone adoption, ATM/branch density, MM agents, literacy, interpolated 4G,
  savings) and should be **treated as indicative** and re-verified before final use.
- **All 22 impact_links are `medium`** — they are modelled/expert relationships, not
  measurements. Notably **the 14 starter impact_links were reconstructed** (the raw
  rows were absent from the brief text; see `data_enrichment_log.md`), so their exact
  magnitudes/lags are assumptions, not ground truth.

## 2. Sparsity & coverage gaps (`fig02`)

- **22 of 30 indicators have a single data point** — they provide *cross-sectional
  context* only and cannot be trended or used as time-varying model features.
- The two forecast targets are thin: `ACC_OWNERSHIP` has **5 points (2011–2024)**;
  `USG_DIGITAL_PAY` has **3 points (2017, 2021, 2024)**.
- Observation years are irregular: {2011, 2014, 2017, 2021, 2022, 2023, 2024, 2025}
  — survey years (Findex) and fiscal years (operator) **do not align**, complicating
  any joined annual panel.

## 3. Disaggregation gaps

- **Gender:** only **3** gender-specific observations exist, and account ownership is
  disaggregated by gender in **2021 only** — so the gender gap "trend" (`fig06`) rests
  on 2021 actuals plus a single estimated 2024 gap. Cannot yet model gender dynamics.
- **Urban vs rural:** **0** sub-national/rural observations. The brief asks for an
  urban–rural comparison; **it is not answerable** with the current data — a priority
  enrichment target (Findex microdata / FinScope).
- **Regional:** no `region`-level records at all.

## 4. Structural / methodological caveats

1. **Registration vs demand-side mismatch.** Operator "registered users" and Findex
   "account ownership/usage" measure different things (supply vs demand, cumulative vs
   past-12-months, accounts vs unique adults). Mixing them naïvely overstates inclusion
   by ~9–10× (`fig08`). Models must keep these series in separate roles.
2. **Denominator ambiguity.** Per-adult rates use an assumed 15+ population of ~72M
   (2024). The starter's own figure (152.7M "population") is a *total*-population
   number and is inconsistent with adult-based rates — any per-capita comparison is
   therefore approximate.
3. **Correlations are illustrative, not inferential** (`fig12`). They are computed on
   an interpolated annual grid from ~5 real survey years; with n this small, high
   coefficients (e.g. MM↔digital-pay 0.95) mostly reflect shared upward trends, not
   established causation. **No significance can be claimed.**
4. **Event effects are visual/associational.** Overlays (`fig11`) suggest timing
   relationships (e.g. Telebirr 2021 → usage) but cannot isolate causal impact from
   confounders (FX reform, 4G build-out) with this sample.
5. **Look-ahead on targets.** The Findex 2024 survey (Oct–Nov 2024) predates the 2025
   interoperability events; the flat 2021–24 Access line should **not** be extrapolated
   naïvely into 2025–2027.

## 5. How these limitations shape the modelling phase

| Limitation | Consequence for forecasting |
|------------|-----------------------------|
| ≤5 target points | Avoid data-hungry models; prefer parametric/curve fits (logistic for Access) + intervention terms; report **wide confidence bounds**. |
| Reconstructed impact_links | Treat magnitudes/lags as **priors** to sensitivity-test, not fixed inputs. |
| Single-point indicators | Use as static covariates / scenario levers, not time-series features. |
| No urban/rural, thin gender | Forecast **national aggregates only**; flag disaggregated forecasts as out-of-scope pending enrichment. |
| Registration ≠ Findex | Anchor Usage on active-user/transaction + Findex series; down-weight cumulative registrations. |
| Denominator ambiguity | Keep operator counts in absolute terms; convert to rates only with explicit, caveated assumptions. |

## 6. Priority data to acquire (biggest analytical unlock)

1. **Urban/rural and regional** account-ownership & usage (Findex microdata / FinScope) —
   removes the single largest coverage gap.
2. **The original 14 impact_link rows** — replace reconstructions with ground truth.
3. **Gender disaggregation for 2014/2017/2024** — enables a real gender-gap trend.
4. **Quarterly/annual operator active-user + agent-network series** — turns
   single-point supply indicators into usable leading indicators.
5. **Verified values** for the `low`/`estimated` enrichment proxies.
