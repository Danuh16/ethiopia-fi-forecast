# Ethiopia Financial Inclusion Forecasting

A forecasting system that tracks Ethiopia's digital financial transformation and
projects the two core [Global Findex](https://www.worldbank.org/en/publication/globalfindex)
dimensions of financial inclusion:

- **Access** — Account Ownership Rate (`ACC_OWNERSHIP`)
- **Usage** — Made/Received a Digital Payment (`USG_DIGITAL_PAY`)

Built for *Selam Analytics* on behalf of a consortium of development finance
institutions, mobile money operators, and the National Bank of Ethiopia.

---

## Status

| Task | Description | State |
|------|-------------|-------|
| **Task 1** | Data exploration & enrichment | ✅ Done |
| **Task 2** | Exploratory data analysis | ✅ Done |
| Task 3+ | Modelling & forecasting (Access / Usage, 2025–2027) | ⬜ Upcoming |
| Task | Interactive dashboard | 🟡 Baseline in `dashboard/app.py` |

**Task 2 outputs:** `notebooks/02_eda.ipynb`, 13 figures in `reports/figures/`,
[`reports/eda_key_insights.md`](reports/eda_key_insights.md) (7 insights) and
[`reports/data_quality_assessment.md`](reports/data_quality_assessment.md).

## The unified data schema

One table, four record types (see `data/raw/reference_codes.csv`):

| `record_type` | `category` | `pillar` | Notes |
|---------------|-----------|----------|-------|
| `observation` | — | **yes** | a measured value |
| `target` | — | **yes** | an official goal |
| `event` | **yes** (product_launch, policy, …) | *empty* | pillar-neutral by design |
| `impact_link` | — | **yes** | joins an event → an indicator via `parent_id` |

**Key principle:** events are *not* pre-assigned to a pillar. Their effects are
modelled through `impact_link` records, so the data stays unbiased.

```python
from src.data_loader import load_enriched_data, events_affecting_pillar
df = load_enriched_data()
events_affecting_pillar(df, "ACCESS")   # what drives Access, joined to event details
```

## Datasets

| File | Records | Description |
|------|---------|-------------|
| `data/raw/ethiopia_fi_unified_data.csv` | 57 | Starter (30 obs, 10 events, 14 impact_links, 3 targets) |
| `data/raw/reference_codes.csv` | 71 | Valid codes for every categorical field |
| `data/processed/ethiopia_fi_enriched.csv` | 87 | Starter + 30 enrichment records |

Everything is produced reproducibly by `scripts/generate_dataset.py`.
Enrichment provenance is documented in [`data_enrichment_log.md`](data_enrichment_log.md).

> **Note:** the 14 starter `impact_link` rows were not present in the provided brief
> text and were reconstructed to match the documented schema — see the enrichment log.

## Project structure

```
ethiopia-fi-forecast/
├── .github/workflows/unittests.yml   # CI: regenerate data + run tests
├── data/
│   ├── raw/                          # starter dataset + reference codes
│   └── processed/                    # enriched, analysis-ready data
├── notebooks/01_data_exploration.ipynb
├── scripts/
│   ├── generate_dataset.py           # builds all CSVs (source of truth)
│   └── build_notebook.py             # regenerates the exploration notebook
├── src/data_loader.py                # load + explore helpers
├── dashboard/app.py                  # Streamlit dashboard (baseline)
├── tests/test_data_integrity.py      # schema-integrity tests
├── models/  reports/figures/         # (populated in later tasks)
├── requirements.txt
└── data_enrichment_log.md
```

## Quickstart

```bash
pip install -r requirements.txt

python scripts/generate_dataset.py     # (re)build data/raw + data/processed
python -m pytest tests/ -v             # 13 schema-integrity tests
python -m src.data_loader              # print dataset summaries
streamlit run dashboard/app.py         # explore interactively
```

## Enrichment at a glance (Task 1)

29 new records guided by the *Additional Data Points Guide*:

- **16 observations** — a `USG_DIGITAL_PAY` time series (the Usage forecast target),
  enabler proxies (internet, smartphone, electricity, urbanization, literacy),
  supply-side infrastructure (ATM/branch density, MM agents), denser Telebirr/4G
  series, and a depth indicator.
- **5 events** — NBE e-money directive, National Digital Payments Strategy,
  EthSwitch interoperability go-live, Telebirr Mela, foreign-bank opening.
- **8 impact_links** — including new links on existing events (Fayda eKYC; a
  **constraining/decrease** link for the Safaricom price hike).

See [`data_enrichment_log.md`](data_enrichment_log.md) for full sourcing and confidence.
