# Data Enrichment Log — Task 1

**Project:** Forecasting Financial Inclusion in Ethiopia · Selam Analytics
**Collected by:** Danait Hishe
**Collection date:** 2026-07-20
**Datasets:**
- `data/raw/ethiopia_fi_unified_data.csv` — starter (57 records)
- `data/processed/ethiopia_fi_enriched.csv` — starter + enrichment (87 records)

> **Task-2 addendum:** `REC_0050` (Account Ownership 14%, Findex 2011, high
> confidence) was added during EDA to complete the 2011–2024 Access trajectory,
> bringing the total to **30 enrichment records / 17 observations**.

All records are produced reproducibly by `scripts/generate_dataset.py`.

---

## 0. Note on the reconstructed starter impact_links

The challenge brief describes **14 `impact_link` records** in the starter set, but
the raw `impact_link` rows were **not included in the provided brief text** (only
observations, targets and events were pasted). To keep the starter faithful to the
documented 57-record structure (`observation=30, event=10, impact_link=14, target=3`),
the 14 impact_links (`IMP_0001`–`IMP_0014`) were **reconstructed** to follow the
schema and the two worked examples in `SCHEMA_DESIGN`. They are marked
`source_name = "Reconstructed (schema-faithful)"` and `confidence = medium`.
**If the original impact_link rows are available, drop them into
`scripts/generate_dataset.py` (the `starter_impacts` list) and regenerate.**

A `parent_id` column was added as the second column of the schema (it was implied by
the brief — "For new impact_links: fill parent_id linking to the event" — and used in
the `SCHEMA_DESIGN` examples, but absent from the pasted header). It is empty for all
non-impact_link rows.

---

## 1. Summary of additions (29 records)

| Type | Count | IDs |
|------|-------|-----|
| observation | 16 | `REC_0034`–`REC_0049` |
| event | 5 | `EVT_0011`–`EVT_0015` |
| impact_link | 8 | `IMP_0015`–`IMP_0022` |

Enrichment was guided by the **Additional Data Points Guide** (Sheets B/C/D):
direct-correlation supply indicators, indirect enabler proxies, and Ethiopia-specific
market nuances (P2P dominance, rare MM-only users, low credit penetration).

---

## 2. New observations

Every row carries `source_url`, `original_text` (where a direct quote exists),
`confidence`, `collected_by`, `collection_date`, and `notes` (why it matters).

### 2a. Usage forecast target series (highest priority)
The brief's **Usage** pillar target is *"made or received a digital payment"* — but the
starter had **no time series** for it. Added three points so Usage is forecastable.

| ID | Indicator | Value | Year | Source | Conf. | Why |
|----|-----------|-------|------|--------|-------|-----|
| REC_0034 | Made/Received Digital Payment (`USG_DIGITAL_PAY`) | 20% | 2021 | Global Findex 2021 | medium | 2021 baseline for the Usage target |
| REC_0035 | Made/Received Digital Payment | 35% | 2024 | Global Findex 2024 | medium | 2024 value (brief: "~35%") |
| REC_0036 | Made/Received Digital Payment | 12% | 2017 | Global Findex 2017 | low | Extends series to 2017 (approx) |
| REC_0037 | Received Wages into Account (`USG_WAGES_DIGITAL`) | 15% | 2024 | Global Findex 2024 | medium | Usage depth (brief: "~15%") |

### 2b. Indirect enabler proxies (Sheet C)
Structural drivers of Access/Usage — useful as regression features.

| ID | Indicator | Value | Year | Source | Conf. |
|----|-----------|-------|------|--------|-------|
| REC_0038 | Internet Penetration (`ACC_INTERNET_PEN`) | 19.4% | 2024 | DataReportal Digital 2024 | medium |
| REC_0039 | Smartphone Adoption (`ACC_SMARTPHONE_PEN`) | 30% | 2024 | GSMA Mobile Economy | low |
| REC_0040 | Electricity Access (`ACC_ELECTRICITY`) | 55% | 2022 | World Bank WDI | medium |
| REC_0041 | Urbanization Rate (`ACC_URBAN`) | 23% | 2023 | World Bank WDI | high |
| REC_0042 | Adult Literacy Rate (`ACC_LITERACY`) | 51.8% | 2017 | UNESCO UIS | low |

### 2c. Direct supply-side infrastructure (Sheet B)
| ID | Indicator | Value | Year | Source | Conf. |
|----|-----------|-------|------|--------|-------|
| REC_0043 | ATMs per 100k adults (`ACC_ATM_DENSITY`) | 1.9 | 2022 | IMF Financial Access Survey | low |
| REC_0044 | Bank branches per 100k adults (`ACC_BANK_BRANCH`) | 3.6 | 2022 | IMF Financial Access Survey | low |
| REC_0045 | Mobile Money Agents (`ACC_MM_AGENTS`) | 150,000 | 2024 | NBE / operator | low |

### 2d. Densified operator series (help sparse forecasting)
| ID | Indicator | Value | Year | Source | Conf. |
|----|-----------|-------|------|--------|-------|
| REC_0046 | Telebirr Users (`USG_TELEBIRR_USERS`) | 34.0M | 2023 | Ethio Telecom | medium |
| REC_0047 | Telebirr Users | 47.3M | 2024 | Ethio Telecom | medium |
| REC_0048 | 4G Coverage (`ACC_4G_COV`) | 56% | 2024 | Interpolated | estimated |

### 2e. Depth (Sheet D nuance — low credit penetration)
| ID | Indicator | Value | Year | Source | Conf. |
|----|-----------|-------|------|--------|-------|
| REC_0049 | Saved at a Financial Institution (`DEP_SAVED_FI`) | 26% | 2021 | Global Findex 2021 | low |

> **Confidence discipline:** figures I could tie to a specific published number are
> `high`/`medium`; approximate or dated figures are `low`; the interpolated 4G point
> is `estimated`. Low/estimated values should be re-verified before final modelling.

---

## 3. New events (pillar left empty — per schema)

| ID | Event | Category | Date | Why it matters |
|----|-------|----------|------|----------------|
| EVT_0011 | NBE E-Money Directive ONBD/01/2020 | regulation | 2020-04-01 | Legal precondition that let non-banks (Telebirr) issue e-money |
| EVT_0012 | National Digital Payments Strategy 2021–2024 | policy | 2021-01-01 | First national cashless roadmap |
| EVT_0013 | EthSwitch Interoperable Mobile Money Go-Live | infrastructure | 2023-06-01 | Enabled interoperable P2P → precursor to the ATM crossover |
| EVT_0014 | Telebirr Mela Microloan / Super App | product_launch | 2023-05-01 | Moves usage beyond payments into credit/savings (depth) |
| EVT_0015 | Banking Sector Opened to Foreign Banks | policy | 2024-12-17 | Competition & investment in access |

---

## 4. New impact_links

`relationship_type` ∈ {direct, indirect, enabling, constraining}; magnitudes and lags
follow `reference_codes.csv`. Two links attach to **existing** events, showing the
schema's one-event→many-effects design and adding a **negative (constraining)** effect.

| ID | Parent event | Pillar | Affects | Rel. | Dir. | Mag. | Lag (mo) | Basis |
|----|--------------|--------|---------|------|------|------|----------|-------|
| IMP_0015 | EVT_0011 (E-money dir.) | USAGE | USG_TELEBIRR_USERS | enabling | increase | high | 12 | literature |
| IMP_0016 | EVT_0011 | ACCESS | ACC_MM_ACCOUNT | enabling | increase | high | 18 | literature |
| IMP_0017 | EVT_0012 (NDPS) | USAGE | USG_DIGITAL_PAY | enabling | increase | medium | 24 | expert |
| IMP_0018 | EVT_0013 (Interop) | USAGE | USG_P2P_COUNT | direct | increase | high | 6 | empirical |
| IMP_0019 | EVT_0014 (Telebirr Mela) | DEPTH | DEP_BORROWED_FI | direct | increase | low | 6 | empirical |
| IMP_0020 | EVT_0015 (Foreign banks) | ACCESS | ACC_OWNERSHIP | enabling | increase | low | 36 | theoretical |
| IMP_0021 | **EVT_0004 (Fayda)** | ACCESS | ACC_MM_ACCOUNT | enabling | increase | medium | 12 | literature |
| IMP_0022 | **EVT_0010 (Safaricom price↑)** | USAGE | USG_MPESA_ACTIVE | constraining | **decrease** | low | 3 | theoretical |

---

## 5. Reproducibility & provenance

- Regenerate everything: `python scripts/generate_dataset.py`
- Every enrichment row is stamped `collected_by = "Danait Hishe"`, `collection_date = 2026-07-20`.
- Source URLs used: World Bank Global Findex, DataReportal, GSMA, IMF FAS, UNESCO UIS,
  NBE, Ethio Telecom, EthSwitch, ID.gov.et (see `source_url` per row).
- **Verification caveat:** `low`/`estimated` figures are best-available approximations
  entered to make the series modellable; confirm exact values against the cited primary
  source before the final submission.
