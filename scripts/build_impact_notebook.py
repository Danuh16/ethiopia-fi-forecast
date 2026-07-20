"""Generate notebooks/03_impact_modeling.ipynb (Task 3 event-impact modelling).

Thin notebook: all logic lives in src/impact_model.py so it is testable and
reusable. Each plot call also persists a PNG to reports/figures/. The full
methodology write-up is reports/impact_modeling_methodology.md.
Run:  python scripts/build_impact_notebook.py
"""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks" / "03_impact_modeling.ipynb"

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

cells = [
    md("# Task 3 — Event Impact Modelling\n"
       "Ethiopia Financial Inclusion Forecasting · Selam Analytics\n\n"
       "**Goal:** turn the qualitative `impact_link` records (event → indicator, with a "
       "*direction*, *magnitude*, *lag* and *evidence basis*) into a quantitative model that "
       "predicts how indicators move when events occur.\n\n"
       "All logic lives in `src/impact_model.py`; figures are saved to `reports/figures/`; "
       "the methodology, sources and assumptions are in "
       "`reports/impact_modeling_methodology.md`."),

    code("import sys; sys.path.insert(0, '..')\n"
         "import numpy as np, pandas as pd\n"
         "from src.data_loader import load_enriched_data\n"
         "import src.impact_model as im\n"
         "import src.eda as eda; eda.set_style()\n"
         "pd.set_option('display.max_columns', None); pd.set_option('display.width', 200)\n"
         "df = load_enriched_data()\n"
         "print(df.shape)"),

    md("## 1. Understand the impact data\n"
       "Load the `impact_link` records and **join them to their parent event** via "
       "`parent_id` to recover the event's name, category and date. Each link becomes a "
       "signed numeric effect: `signed_effect = sign(direction) × impact_estimate(%)`."),
    code("summary = im.impact_summary(df)\n"
         "print(f'{len(summary)} impact links across {summary.parent_id.nunique()} events')\n"
         "summary"),
    code("# Which events affect the most indicators, and net signed effect they carry\n"
         "summary.groupby(['parent_id','event_name']).agg(\n"
         "    n_indicators=('related_indicator','nunique'),\n"
         "    total_signed_effect=('signed_effect','sum')).sort_values('n_indicators', ascending=False)"),

    md("## 2. The event–indicator association matrix\n"
       "Rows = events, columns = indicators, values = the estimated long-run **% effect** of "
       "each event on each indicator (positive = raises it). This is the core "
       "*\"which events affect which indicators and by how much\"* deliverable."),
    code("mat = im.association_matrix(df)\n"
         "mat.round(0)"),
    code("im.plot_association_matrix(df, save='fig14_association_matrix.png');"),

    md("## 3. Representing an event's effect over time\n"
       "Effects **build gradually**, they are not a step. Each event contributes a logistic "
       "adoption **S-curve** `f(t)` that is 0 before the event, reaches 50% of the full effect "
       "at `lag_months`, and saturates at 1. `relationship_type` sets how spread-out the ramp "
       "is — `direct` effects land sharply, `enabling` ones diffuse slowly.\n\n"
       "Multiple events on the same indicator **compound multiplicatively**:\n\n"
       "$$I(t) = I_0 \\; \\prod_e \\left(1 + s_e \\cdot \\Delta f_e(t)\\right)$$\n\n"
       "where $s_e$ is the signed effect and $\\Delta f_e$ the *incremental* realised fraction."),
    code("# Illustrate the S-curve shape for the two relationship types on a 0-48m horizon\n"
         "m = np.arange(0, 49)\n"
         "pd.DataFrame({'months': m,\n"
         "    'direct (lag 6)':   im.adoption_fraction(m, 6, 'direct'),\n"
         "    'enabling (lag 18)':im.adoption_fraction(m, 18, 'enabling')}).set_index('months').plot(\n"
         "    title='Adoption S-curves: fraction of full effect realised', figsize=(7,3.6));"),
    code("# Per-event effect curves and their combined uplift for mobile-money accounts\n"
         "im.plot_effect_curves(df, 'ACC_MM_ACCOUNT', horizon_months=48,\n"
         "                      save='fig15_effect_curves_mm.png');"),

    md("## 4. Comparable-country evidence\n"
       "Where Ethiopian pre/post data is thin, effect sizes lean on documented analogues "
       "(the `evidence_basis` and `comparable_country` fields). The strongest anchors:\n\n"
       "| Ethiopian event | Analogue | What the analogue shows |\n"
       "|---|---|---|\n"
       "| Telebirr / M-Pesa launch | **Kenya M-Pesa** | mobile-money account ownership rose from ~0 to >50% within ~6 yrs of the 2007 launch |\n"
       "| NBE e-money directive | **Kenya** (2007 CBK approval) | non-bank e-money licensing was the precondition for that take-off |\n"
       "| Fayda digital ID | **India Aadhaar / PMJDY** | biometric ID + account drive lifted ownership ~35→80% (2011–2021) |\n"
       "| EthioPay instant payments | **India UPI** | instant-payment rails drove order-of-magnitude P2P growth |\n"
       "| M-Pesa EthSwitch interop | **Kenya** interoperability | interoperability raised transaction volumes materially |\n\n"
       "These sources justify the `literature`-based estimates for events that have not yet "
       "produced enough Ethiopian data."),
    code("# Links that rely on comparable-country / non-empirical evidence\n"
         "summary[summary.evidence_basis != 'empirical'][\n"
         "    ['parent_id','event_name','related_indicator','impact_direction',\n"
         "     'impact_estimate','evidence_basis','comparable_country']]"),

    md("## 5. Test the model against historical data\n"
       "**Case:** Telebirr launched May 2021; the mobile-money **account rate** went "
       "**4.7% (2021) → 9.45% (2024)** — roughly a *doubling* (+101%). Do the modelled event "
       "effects reproduce that?"),
    code("res = im.validate_case(df, 'ACC_MM_ACCOUNT',\n"
         "                       baseline_value=4.70, baseline_date='2021-12-31',\n"
         "                       observed_value=9.45, observed_date='2024-11-29')\n"
         "for k,v in res.items():\n"
         "    if k!='contributions': print(f'{k:>22}: {v}')\n"
         "res['contributions']"),
    code("im.plot_validation(res, save='fig16_validation_mm.png');"),

    md("### What the validation shows\n"
       "* **Direction: correct.** Every driver points the right way and the ranking is "
       "sensible (Telebirr + the e-money directive dominate).\n"
       "* **Magnitude: under-predicted.** Time-phased ≈ **5.8%** and even full-effect ≈ **7.7%** "
       "fall short of the observed **9.45%** — a **−39% / −18%** gap. Closing it needs a "
       "calibration `scale ≈ 3.4×` on the time-phased contributions.\n\n"
       "**Why the model under-shoots:**\n"
       "1. `impact_magnitude = high` is defined as *\">15% change\"* — an **open-ended lower "
       "bound**. A network-effects launch like Telebirr plausibly sits well above it.\n"
       "2. The multiplicative-relative form can't capture **organic S-curve growth from a low "
       "base**; 2021–24 was an explosive-adoption phase driven by agent roll-out and SIM "
       "bundling, not just discrete events.\n"
       "3. The Findex 2024 read (Nov 2024) **pre-dates** the biggest interop milestones "
       "(M-Pesa interop Oct 2025, EthioPay Dec 2025), so future reads should rise further."),

    md("## 6. Refine the estimates\n"
       "Two defensible refinements, both documented in the methodology doc:\n\n"
       "**(a) Lift the *empirical high* launch effects toward the top of their band.** For the "
       "`empirical` + `high` launch links, `>15%` is a floor; Ethiopian adoption was extreme, so "
       "we raise Telebirr→MM `20→32` and E-money→MM `15→22`. **(b)** report a calibrated `scale` "
       "for low-base emerging indicators, flagged as *uncertain*."),
    code("# (a) hand-refine the two dominant empirical/enabling launch effects, re-predict\n"
         "df_ref = df.copy()\n"
         "m = df_ref.record_type.eq('impact_link')\n"
         "df_ref.loc[m & df_ref.parent_id.eq('EVT_0001') & df_ref.related_indicator.eq('ACC_MM_ACCOUNT'), 'impact_estimate'] = '32'\n"
         "df_ref.loc[m & df_ref.parent_id.eq('EVT_0011') & df_ref.related_indicator.eq('ACC_MM_ACCOUNT'), 'impact_estimate'] = '22'\n"
         "res_ref = im.validate_case(df_ref, 'ACC_MM_ACCOUNT', 4.70,'2021-12-31', 9.45,'2024-11-29')\n"
         "print('refined  time-phased:', res_ref['predicted_timephased'],\n"
         "      '| full-effect:', res_ref['predicted_fulleffect'], '| observed: 9.45')"),
    code("# (b) calibrated scale reproduces the observed level exactly for this case\n"
         "pred_cal,_ = im.predict_level(df, 'ACC_MM_ACCOUNT', 4.70,'2021-12-31','2024-11-29',\n"
         "                              scale=res['scale_needed'])\n"
         "print(f\"calibrated (scale={res['scale_needed']}): {pred_cal:.2f}  vs observed 9.45\")"),

    md("### Confidence in the estimates\n"
       "| Estimate | Confidence | Basis |\n"
       "|---|---|---|\n"
       "| Telebirr, M-Pesa, EthSwitch → MM/P2P | **higher** | `empirical`, corroborated by observed Ethiopian jumps |\n"
       "| E-money directive, EthioPay, Fayda | **medium** | `literature`, Kenya/India analogues |\n"
       "| FX liberalisation, foreign-bank opening, NFIS-II | **lower** | `theoretical`/`expert`, no post data yet |\n"
       "| **Absolute magnitude of all effects** | **low** | one validation point; relative form under-shoots low-base indicators |\n\n"
       "We are **confident in the sign and the ranking**, **cautious about absolute magnitudes**."),

    md("## 7. Methodology, assumptions & limitations (summary)\n"
       "Full write-up: `reports/impact_modeling_methodology.md`.\n\n"
       "**Functional forms** — signed effect `s = sign(direction)·impact_estimate%`; logistic "
       "adoption `f(t)=1/(1+e^{-k(t-lag)})` (50% at the lag, width set by `relationship_type`); "
       "multiplicative compounding of incremental effects.\n\n"
       "**Key assumptions** — (1) `impact_estimate` bands are relative % changes; (2) events act "
       "independently and compound; (3) lag = time to half-effect; (4) effects saturate.\n\n"
       "**Limitations** — only *one* clean validation point; the relative form under-predicts "
       "explosive low-base adoption; magnitudes for future-dated events are un-testable; the "
       "matrix captures modelled *first-order* event effects, not organic trend. → In Task 4, "
       "event effects should be layered **on top of a base-trend forecast**, not used alone."),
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
