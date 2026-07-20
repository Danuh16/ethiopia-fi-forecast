"""Generate notebooks/02_eda.ipynb (Task 2 exploratory data analysis).

The notebook is thin: all analysis/plots live in src/eda.py so they are testable
and reusable. Each plot call also persists a PNG to reports/figures/.
Run:  python scripts/build_eda_notebook.py
"""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks" / "02_eda.ipynb"

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

cells = [
    md("# Task 2 — Exploratory Data Analysis\n"
       "Ethiopia Financial Inclusion Forecasting · Selam Analytics\n\n"
       "Goal: understand patterns and factors influencing financial inclusion. "
       "All plots are produced by `src/eda.py` and saved to `reports/figures/`. "
       "Key findings are written up in `reports/eda_key_insights.md` and limitations "
       "in `reports/data_quality_assessment.md`."),

    code("import sys; sys.path.insert(0, '..')\n"
         "import pandas as pd\n"
         "from src.data_loader import (load_enriched_data, summarize_records,\n"
         "    indicator_coverage, get_observations, get_events, get_impact_links)\n"
         "import src.eda as eda\n"
         "eda.set_style()\n"
         "pd.set_option('display.max_columns', None)\n"
         "df = load_enriched_data()\n"
         "print(df.shape)"),

    md("## 1. Dataset overview\n"
       "Counts by `record_type`, `pillar`, `source_type`; temporal coverage; "
       "confidence (data quality); and coverage gaps."),
    code("summarize_records(df)"),
    code("df[df['source_type']!=''].groupby(['record_type','source_type']).size().unstack(fill_value=0)"),
    code("eda.plot_record_overview(df, save='fig01_record_overview.png');"),
    md("### Temporal coverage — which indicators have data in which years"),
    code("eda.plot_temporal_coverage(df, save='fig02_temporal_coverage.png');"),
    md("### Data quality — confidence distribution"),
    code("eda.plot_confidence(df, save='fig03_confidence.png');"),
    md("### Coverage gaps — indicators with only one data point"),
    code("cov = indicator_coverage(df)\n"
         "sparse = cov[cov['n_points']<=1].sort_values('pillar')\n"
         "print(f'{len(sparse)} of {len(cov)} indicators have <=1 point')\n"
         "sparse"),

    md("## 2. Access analysis\n"
       "Account-ownership trajectory (2011–2024), growth rates, gender gap, and the "
       "2021→2024 slowdown."),
    code("acc = eda.series(df, 'ACC_OWNERSHIP')\n"
         "acc"),
    code("eda.growth_table(acc)"),
    code("eda.plot_access_trajectory(df, save='fig04_access_trajectory.png');"),
    code("eda.plot_growth_rates(df, save='fig05_access_growth_rates.png');"),
    md("### Gender gap (male vs female, 2021) and its evolution\n"
       "Urban/rural ownership is **not available** in this dataset (a documented gap)."),
    code("eda.plot_gender(df, save='fig06_gender_gap.png');"),
    md("### The 2021→2024 slowdown\n"
       "Ownership rose only **+3pp** (46%→49%) even though ~65M mobile-money wallets "
       "were opened. Candidate explanations (tested in the modelling phase):\n"
       "* **Registration ≠ new account holders** — most wallet sign-ups are existing "
       "bank-account owners (bank accounts are easily accessible in Ethiopia, Sheet D), "
       "so they don't move the *ownership* headline.\n"
       "* **Multi-homing / duplicate SIMs** inflate operator counts vs unique adults.\n"
       "* **Base effect** — the 2014–2021 surge captured the easier-to-reach; the "
       "remaining unbanked are rural, female, lower-literacy, off-grid.\n"
       "* **Survey timing** — Findex 2024 (Oct–Nov 2024) predates the biggest interop "
       "milestones (EthioPay Dec 2025, M-Pesa interop Oct 2025)."),

    md("## 3. Usage (digital payments) analysis\n"
       "Mobile-money penetration, digital-payment adoption, and the registered-vs-active gap."),
    code("eda.plot_usage_trends(df, save='fig07_usage_trends.png');"),
    md("### Registered vs active — the activity gap\n"
       "Operator 'registered users' dwarf demand-side (Findex) reality."),
    code("eda.plot_registered_vs_active(df, save='fig08_registered_vs_active.png');"),
    code("# The gap in numbers\n"
         "telebirr = eda.series(df,'USG_TELEBIRR_USERS').dropna().iloc[-1]\n"
         "mpesa = eda.series(df,'USG_MPESA_USERS').dropna().iloc[-1]\n"
         "findex_mm = eda.series(df,'ACC_MM_ACCOUNT').dropna().iloc[-1]/100*eda.ADULT_POP_2024\n"
         "print(f'Registered wallets (Telebirr+M-Pesa): {(telebirr+mpesa)/1e6:.1f}M')\n"
         "print(f'Findex adults with a mobile-money account: {findex_mm/1e6:.1f}M')\n"
         "print(f'Ratio registered:Findex ~= {(telebirr+mpesa)/findex_mm:.1f}x')"),

    md("## 4. Infrastructure & enablers\n"
       "4G build-out, mobile penetration, and enabler levels; potential leading indicators."),
    code("eda.plot_infrastructure(df, save='fig09_infrastructure.png');"),

    md("## 5. Event timeline & visual analysis"),
    code("eda.plot_event_timeline(df, save='fig10_event_timeline.png');"),
    md("### Events overlaid on Access & mobile-money trends"),
    code("eda.plot_events_overlay(df, save='fig11_events_overlay.png');"),

    md("## 6. Correlation analysis\n"
       "Association across indicators on an interpolated annual grid. With only ~5 "
       "survey years this is **illustrative**, not inferential."),
    code("eda.correlation_matrix(df).round(2)"),
    code("eda.plot_correlation(df, save='fig12_correlation.png');"),
    md("### What the existing impact_links tell us"),
    code("eda.plot_impact_summary(df, save='fig13_impact_links.png');"),
    code("get_impact_links(df).groupby(['pillar','impact_direction']).size()"),

    md("## 7. Key insights (summary)\n"
       "Full write-up with evidence in `reports/eda_key_insights.md`.\n\n"
       "1. **The +3pp paradox is a measurement story** — ~65M registered wallets vs "
       "~7M Findex mobile-money account holders; registration overstates inclusion.\n"
       "2. **Access is maturing; Usage is accelerating** — ownership CAGR fell to ~2%/yr "
       "(2021–24) while digital payments rose 20%→35% and P2P grew +158% YoY.\n"
       "3. **Infrastructure leads outcomes** — 4G nearly doubled (37.5%→70.8%) and "
       "correlates strongly with mobile-money & digital-payment growth.\n"
       "4. **The gender gap is wide but slowly narrowing** — 20pp (2021) → ~18pp (2024); "
       "women hold only 14% of mobile-money accounts.\n"
       "5. **Bank rails still dominate** — mobile-money-only users are rare (~0.5%, "
       "Sheet D); the story is digital *usage* on top of existing accounts, not new access.\n\n"
       "**Hypotheses for the modelling phase:** infrastructure (4G) and interoperability "
       "events are the strongest intervention candidates for Usage; Access is near "
       "saturation for the easy-to-reach and will need gender/rural-targeted drivers."),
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
