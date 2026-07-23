"""Generate notebooks/04_forecasting.ipynb (Task 4 forecasting).

Thin notebook: all logic lives in src/forecast.py (which builds on src/impact_model.py).
Each plot call also persists a PNG to reports/figures/. The written interpretation is
reports/forecasting_interpretation.md.
Run:  python scripts/build_forecast_notebook.py
"""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks" / "04_forecasting.ipynb"

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

cells = [
    md("# Task 4 — Forecasting Access & Usage (2025–2027)\n"
       "Ethiopia Financial Inclusion Forecasting · Selam Analytics\n\n"
       "**Targets**\n"
       "* **Access** — `ACC_OWNERSHIP`: % of adults with an account at a financial "
       "institution or mobile-money provider.\n"
       "* **Usage** — `USG_DIGITAL_PAY`: % of adults who made or received a digital payment.\n\n"
       "All logic lives in `src/forecast.py` (built on `src/impact_model.py`); figures are "
       "saved to `reports/figures/`; the written interpretation is in "
       "`reports/forecasting_interpretation.md`."),

    code("import sys; sys.path.insert(0, '..')\n"
         "import numpy as np, pandas as pd\n"
         "from src.data_loader import load_enriched_data\n"
         "import src.forecast as fc, src.impact_model as im\n"
         "pd.set_option('display.width', 200); pd.set_option('display.max_columns', None)\n"
         "df = load_enriched_data()\n"
         "YEARS = fc.FORECAST_YEARS; print('forecast years:', YEARS)"),

    md("## 1. The data we are forecasting from\n"
       "The series are **very sparse** — 4 Findex points for Access, 3 for Usage, over "
       "2014–2024. This is the single most important constraint and it drives every modelling "
       "choice below."),
    code("acc = fc.annual_series(df, 'ACC_OWNERSHIP'); usg = fc.annual_series(df, 'USG_DIGITAL_PAY')\n"
         "print('Access:', dict(acc.round(1)))\n"
         "print('Usage :', dict(usg.round(1)))"),

    md("## 2. Approach — three layers\n"
       "Given the sparse data we favour **parsimonious, transparent** models with **honest "
       "uncertainty** over high-parameter fits.\n\n"
       "1. **Trend regression** — linear, log-linear (exponential) and logistic (saturating).\n"
       "2. **Event-augmented** — the base trend multiplied by the *incremental* post-2024 "
       "event uplift from the Task-3 impact model (events layered **on top of** the trend).\n"
       "3. **Scenario analysis** — pessimistic / base / optimistic, each a documented recipe."),

    md("### 2.1 Trend regression\n"
       "Access **decelerates** (46→49 over 2021–24) → a saturating **logistic** curve is the "
       "most realistic base; linear over-shoots. Usage **accelerates** (20→35) → **linear** is "
       "the sober base and **log-linear** the bullish variant."),
    code("for code in ['ACC_OWNERSHIP','USG_DIGITAL_PAY']:\n"
         "    s = fc.annual_series(df, code)\n"
         "    comp = pd.concat({'linear': fc.linear_forecast(s)['mean'],\n"
         "                      'loglinear': fc.loglinear_forecast(s)['mean'],\n"
         "                      'logistic': fc.logistic_forecast(s)['mean']}, axis=1)\n"
         "    print(code); print(comp.round(1), '\\n')"),
    code("fc.plot_trend_comparison(df, 'ACC_OWNERSHIP', save='fig19_trend_compare_access.png');\n"
         "fc.plot_trend_comparison(df, 'USG_DIGITAL_PAY', save='fig20_trend_compare_usage.png');"),

    md("### 2.2 Event-augmented layer\n"
       "The multiplicative **event uplift factor** applies only the *incremental* event effect "
       "that materialises **after 2024** (so we don't double-count history already in the "
       "trend). 1.0 = no net new event effect."),
    code("for code in ['ACC_OWNERSHIP','USG_DIGITAL_PAY']:\n"
         "    print(code, '->', fc.event_uplift_factor(df, code).round(3).to_dict())"),

    md("**Which events drive the 2025–27 window?** (incremental contribution, 2024→2027)"),
    code("for code in ['ACC_OWNERSHIP','USG_DIGITAL_PAY']:\n"
         "    print('==', code, '==')\n"
         "    c = im.event_contributions(df, code, '2024-12-31', '2027-12-31')\n"
         "    print(c[['parent_id','event','signed_effect_pct','incremental_frac',\n"
         "             'contribution_pct','evidence_basis']].to_string(index=False), '\\n')"),

    md("## 3. Scenarios\n"
       "Built so that **pessimistic ≤ base ≤ optimistic by construction** — the base trend's "
       "increment above 2024 is scaled (0.6× / 1.0× / 1.4×) and the event scale varied "
       "(0.5 / 1.0 / 1.8). The 1.8× optimistic event scale reflects that `magnitude=high` is "
       "defined as *\">15%\"* (a floor) and that the big 2025 interoperability milestones "
       "(EthioPay, M-Pesa interop) could land within the window."),
    code("fc.build_scenarios(df, 'ACC_OWNERSHIP').round(1)"),
    code("fc.build_scenarios(df, 'USG_DIGITAL_PAY').round(1)"),

    md("## 4. Forecast table with confidence intervals\n"
       "`base` = trend + base events, with a **95% prediction interval**; plus the "
       "**scenario range** (pessimistic / optimistic). Note the Usage PI is enormous "
       "(clipped to [0,100]) because it is fitted on only **3 points** — the scenario range "
       "is the more informative uncertainty measure there."),
    code("acc_tbl = fc.forecast_table(df, 'ACC_OWNERSHIP'); usg_tbl = fc.forecast_table(df, 'USG_DIGITAL_PAY')\n"
         "combined = pd.concat({'ACC_OWNERSHIP': acc_tbl, 'USG_DIGITAL_PAY': usg_tbl}, axis=0)\n"
         "combined.index.names = ['indicator','year']\n"
         "combined"),
    code("# NFIS-II Access target check\n"
         "tgt = df[(df.record_type=='target') & (df.indicator_code=='ACC_OWNERSHIP')]['value_numeric'].iloc[0]\n"
         "opt27 = fc.build_scenarios(df,'ACC_OWNERSHIP').loc[2027,'optimistic']\n"
         "print(f'NFIS-II target: {tgt:.0f}% by 2025 | base 2027: {acc_tbl.loc[2027,\"base\"]:.0f}% | '\n"
         "      f'optimistic 2027: {opt27:.0f}% -> target reached ~2yrs late, only in the optimistic path')"),

    md("## 5. Scenario visualization (fan charts)"),
    code("fc.plot_forecast(df, 'ACC_OWNERSHIP', target=(2025, 70), save='fig17_forecast_access.png');"),
    code("fc.plot_forecast(df, 'USG_DIGITAL_PAY', save='fig18_forecast_usage.png');"),

    md("## 6. Interpretation (summary)\n"
       "Full write-up: `reports/forecasting_interpretation.md`.\n\n"
       "**What the model predicts (base, 2027):** Access ≈ **64%**, Usage ≈ **43%**. Access "
       "keeps decelerating; Usage keeps closing the gap from a lower base. The **NFIS-II 70% "
       "Access target (2025) is missed** — reached only ~2 years late and only in the "
       "optimistic path.\n\n"
       "**Largest-impact events (forecast window):** **Fayda digital ID** dominates Access "
       "(+7pp of event uplift, ramping through 2028); foreign-bank entry and the NFIS-II tail "
       "add little. Usage has **almost no direct-event lift** — its growth is trend/organic, a "
       "clear data gap (only one event links directly to `USG_DIGITAL_PAY`).\n\n"
       "**Key uncertainties:** (1) only 3–4 data points → prediction intervals are huge; "
       "(2) event magnitudes are conservative and mostly un-validated (Task-3 under-predicted "
       "the one testable case); (3) survey timing — Findex 2024 predates the 2025 interop "
       "milestones, so the next read could jump. Treat the **scenario range**, not the point "
       "forecast, as the real answer."),
]

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"},
}
OUT.parent.mkdir(parents=True, exist_ok=True)
nbf.write(nb, OUT)
print("wrote", OUT.relative_to(ROOT), "with", len(cells), "cells")
