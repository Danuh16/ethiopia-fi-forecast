"""Generate notebooks/01_data_exploration.ipynb from a linear cell list.

Keeping the notebook under version control as generated code avoids committing
bulky execution outputs and merge-conflict-prone JSON. Run:
    python scripts/build_notebook.py
"""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks" / "01_data_exploration.ipynb"

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

cells = [
    md("# Task 1 — Data Exploration & Enrichment\n"
       "Ethiopia Financial Inclusion Forecasting · Selam Analytics\n\n"
       "This notebook: (1) loads the three datasets, (2) explores the unified "
       "schema, (3) profiles observations/events/impact_links/targets, and "
       "(4) documents the enrichment. Full provenance lives in "
       "`../data_enrichment_log.md`."),

    code("import sys; sys.path.insert(0, '..')\n"
         "import pandas as pd\n"
         "from src.data_loader import (\n"
         "    load_unified_data, load_reference_codes, load_enriched_data,\n"
         "    summarize_records, indicator_coverage,\n"
         "    get_observations, get_events, get_impact_links, events_affecting_pillar,\n"
         ")\n"
         "pd.set_option('display.max_columns', None)"),

    md("## 1. Load all three datasets"),
    code("raw = load_unified_data()\n"
         "ref = load_reference_codes()\n"
         "enriched = load_enriched_data()\n"
         "print('starter :', raw.shape)\n"
         "print('refcodes:', ref.shape)\n"
         "print('enriched:', enriched.shape)"),

    md("## 2. Understand the schema\n"
       "One table, four record types. `record_type` tells you how to read a row. "
       "Events are pillar-neutral; their effects live in `impact_link` rows joined "
       "via `parent_id`."),
    code("summarize_records(raw)"),
    code("# Reference codes define the valid vocabulary for every categorical field\n"
         "ref.groupby('field')['code'].apply(list)"),

    md("## 3. Explore the starter data"),
    code("# Records by record_type / pillar\n"
         "raw.groupby(['record_type', 'pillar']).size()"),
    code("# Temporal range of observations\n"
         "obs = get_observations(raw)\n"
         "print('obs date range:', obs['observation_date_dt'].min().date(), '->', obs['observation_date_dt'].max().date())"),
    code("# Unique indicators and their coverage (n points, year span)\n"
         "indicator_coverage(raw)"),
    code("# Cataloged events and their dates\n"
         "get_events(raw)[['record_id','category','indicator','observation_date']]"),
    code("# Impact links: which events affect which indicators\n"
         "get_impact_links(raw)[['record_id','parent_id','pillar','related_indicator',\n"
         "                       'relationship_type','impact_direction','impact_magnitude','lag_months','evidence_basis']]"),

    md("### The core query pattern — *What affects ACCESS?*"),
    code("# Both slices share the schema, so merged columns carry _event / _impact suffixes\n"
         "events_affecting_pillar(raw, 'ACCESS')[\n"
         "    ['indicator_event','category_event','related_indicator_impact',\n"
         "     'impact_direction_impact','impact_magnitude_impact','lag_months_impact']\n"
         "].rename(columns={'indicator_event':'event','category_event':'category'})"),

    md("### The two forecast targets\n"
       "**Access** = Account Ownership (`ACC_OWNERSHIP`); **Usage** = Made/received "
       "a digital payment (`USG_DIGITAL_PAY`)."),
    code("for code in ['ACC_OWNERSHIP', 'USG_DIGITAL_PAY']:\n"
         "    s = get_observations(enriched)\n"
         "    s = s[(s['indicator_code']==code) & (s['gender']=='all')].sort_values('observation_date_dt')\n"
         "    print(code)\n"
         "    print(s[['observation_date','value_numeric','confidence']].to_string(index=False), '\\n')"),

    md("## 4. Enrichment — what was added\n"
       "29 records: 16 observations (Usage digital-payment series, enabler proxies, "
       "denser Telebirr/4G series, depth), 5 events (e-money directive, NDPS, EthSwitch "
       "interoperability, Telebirr Mela, foreign-bank opening) and 8 impact_links "
       "(including new links on existing events EVT_0004 and EVT_0010)."),
    code("new_ids = set(enriched['record_id']) - set(raw['record_id'])\n"
         "added = enriched[enriched['record_id'].isin(new_ids)]\n"
         "added.groupby('record_type').size()"),
    code("added[added['record_type']=='observation'][['record_id','pillar','indicator_code','value_numeric','confidence','source_name']]"),
    code("added[added['record_type']=='event'][['record_id','category','indicator','observation_date']]"),
    code("added[added['record_type']=='impact_link'][['record_id','parent_id','pillar','related_indicator','impact_direction','impact_magnitude','notes']]"),

    md("## 5. Coverage after enrichment"),
    code("summarize_records(enriched)"),
    code("indicator_coverage(enriched)"),

    md("---\n"
       "**Next (Task 2+):** intervention-regression / time-series models for Access "
       "and Usage using events (via impact_links) as intervention features, then "
       "forecast 2025-2027 with confidence bounds."),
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
