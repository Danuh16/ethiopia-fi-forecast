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
| **Task 3** | Event-impact modelling (`src/impact_model.py`) | ✅ Done |
| **Task 4** | Forecasting Access & Usage 2025–2027 (`src/forecast.py`) | ✅ Done |
| **Task 5** | Interactive dashboard (`dashboard/app.py`) | ✅ Done |
| **Final report** | Blog-post report, PDF (`reports/Final_Report.pdf`) | ✅ Done |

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
| `data/processed/ethiopia_fi_enriched.csv` | 86 | Starter + 29 Task-1 enrichment records |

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
├── dashboard/app.py                  # Streamlit dashboard (Task 5, four pages)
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
streamlit run dashboard/app.py         # launch the interactive dashboard
python scripts/build_final_report.py   # rebuild reports/Final_Report.pdf
```

## Final report

The end-to-end story — executive summary, data & methodology, EDA insights,
event-impact model, forecasts with uncertainty, dashboard walkthrough
(with screenshots) and limitations — is written as a Medium-style blog post:

- **Markdown (Medium-ready):** [`reports/final_report.md`](reports/final_report.md)
- **PDF:** `reports/Final_Report.pdf` — regenerate with
  `python scripts/build_final_report.py` (needs `markdown` + `playwright`
  with Chromium: `playwright install chromium`)

## Dashboard (Task 5)

An interactive Streamlit app for exploring the data, event impacts and forecasts.

**Run it locally:**

```bash
pip install -r requirements.txt        # needs streamlit + plotly
streamlit run dashboard/app.py         # opens http://localhost:8501
```

Four pages (sidebar navigation), all charts interactive (Plotly — hover, zoom, pan):

| Page | What it shows |
|------|---------------|
| **Overview** | Metric cards (Access 49%, Usage 35%, mobile-money 9%, all with trend deltas), a **P2P/ATM crossover gauge** (1.08× — digital P2P overtook ATM cash in FY2024/25) and annualised growth-rate highlights across all multi-point indicators |
| **Trends** | Time-series explorer with indicator multiselect, **date-range slider**, event overlay markers, index-to-100 normalisation, and a **channel comparison** view (P2P vs ATM counts/values, Telebirr vs M-Pesa users) |
| **Forecasts** | Forecast charts with **95% prediction intervals**, a **trend-model selector** (logistic / linear / log-linear), event-overlay toggle, horizon slider (2027–2030), forecast table and projected milestones |
| **Inclusion Projections** | **Scenario selector** (pessimistic / base / optimistic), projections for both pillars with the scenario band, progress toward the **60% consortium target** (and NFIS-II 70%), and answers to the consortium's key questions |

Data download buttons (CSV) are available in the sidebar (full dataset), on
Trends (selected series), Forecasts (forecast table) and Projections (scenario
table).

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
