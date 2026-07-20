"""
Ethiopia Financial Inclusion - interactive dashboard.

Task-1 baseline: loads the enriched unified dataset and lets the user explore
observations, events, targets and impact_links. Forecasting views (Access /
Usage 2025-2027) are added in later tasks.

Run:  streamlit run dashboard/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Make `src` importable when Streamlit runs this file directly.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data_loader import (  # noqa: E402
    load_enriched_data,
    summarize_records,
    indicator_coverage,
    get_observations,
    events_affecting_pillar,
)

st.set_page_config(page_title="Ethiopia FI Forecast", layout="wide")


@st.cache_data
def _load() -> pd.DataFrame:
    return load_enriched_data()


df = _load()

st.title("🇪🇹 Ethiopia Financial Inclusion — Forecasting System")
st.caption("Task 1 baseline: unified dataset exploration (Access & Usage pillars)")

# --- sidebar ---------------------------------------------------------------
st.sidebar.header("Filters")
record_types = st.sidebar.multiselect(
    "Record type", sorted(df["record_type"].unique()),
    default=sorted(df["record_type"].unique()),
)
view = df[df["record_type"].isin(record_types)]

# --- overview --------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total records", len(df))
c2.metric("Observations", int((df["record_type"] == "observation").sum()))
c3.metric("Events", int((df["record_type"] == "event").sum()))
c4.metric("Impact links", int((df["record_type"] == "impact_link").sum()))

st.subheader("Record summary")
st.dataframe(summarize_records(df), use_container_width=True)

# --- core indicator time series -------------------------------------------
st.subheader("Core indicators over time")
obs = get_observations(df)
default_codes = ["ACC_OWNERSHIP", "USG_DIGITAL_PAY"]
codes = st.multiselect(
    "Indicator code", sorted(obs["indicator_code"].unique()),
    default=[c for c in default_codes if c in set(obs["indicator_code"])],
)
if codes:
    series = (
        obs[obs["indicator_code"].isin(codes)]
        .dropna(subset=["observation_date_dt"])
        .sort_values("observation_date_dt")
    )
    pivot = series.pivot_table(
        index="observation_date_dt", columns="indicator_code",
        values="value_numeric", aggfunc="mean",
    )
    st.line_chart(pivot)

# --- events affecting a pillar --------------------------------------------
st.subheader("Events driving a pillar (via impact_links)")
pillar = st.selectbox("Pillar", ["ACCESS", "USAGE", "GENDER", "DEPTH"])
linked = events_affecting_pillar(df, pillar)[
    ["indicator_event", "category_event", "observation_date_event",
     "related_indicator_impact", "impact_direction_impact", "impact_magnitude_impact",
     "lag_months_impact", "evidence_basis_impact"]
].rename(columns={
    "indicator_event": "event", "category_event": "category",
    "observation_date_event": "date", "related_indicator_impact": "indicator",
    "impact_direction_impact": "direction", "impact_magnitude_impact": "magnitude",
    "lag_months_impact": "lag_months", "evidence_basis_impact": "evidence",
})
st.dataframe(linked, use_container_width=True)

# --- indicator coverage & raw table ---------------------------------------
with st.expander("Indicator coverage"):
    st.dataframe(indicator_coverage(df), use_container_width=True)

with st.expander("Browse raw records"):
    st.dataframe(view, use_container_width=True)
