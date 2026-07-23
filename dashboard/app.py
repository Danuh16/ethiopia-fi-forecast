"""
Ethiopia Financial Inclusion — interactive dashboard (Task 5).

Four pages, selectable from the sidebar:

  1. Overview               — headline metric cards, P2P/ATM crossover indicator,
                              growth-rate highlights
  2. Trends                 — interactive time series with date-range selector,
                              event overlay and channel comparison
  3. Forecasts              — trend-model selection, forecast chart with 95%
                              prediction intervals, forecast table + download
  4. Inclusion Projections  — scenario explorer (pessimistic/base/optimistic),
                              progress toward the 60% consortium target and the
                              70% NFIS-II target, consortium Q&A

Built on the Task-3 impact model (`src.impact_model`) and the Task-4
forecasting layer (`src.forecast`).

Run:  streamlit run dashboard/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Make `src` importable when Streamlit runs this file directly.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data_loader import (  # noqa: E402
    load_enriched_data,
    get_observations,
    get_events,
    events_affecting_pillar,
    indicator_coverage,
)
from src.forecast import (  # noqa: E402
    TARGETS,
    annual_series,
    linear_forecast,
    loglinear_forecast,
    logistic_forecast,
    logistic_pi_proxy,
    event_augmented,
    build_scenarios,
)
from src.impact_model import event_contributions  # noqa: E402

st.set_page_config(page_title="Ethiopia FI Forecast", page_icon="🇪🇹", layout="wide")

C_HIST, C_BASE, C_OPT, C_PESS, C_TGT = "#1b3a5b", "#1b6ca8", "#27ae60", "#c0392b", "#e9a13b"
CONSORTIUM_TARGET = 60.0   # consortium's headline Access threshold (%)
NFIS_TARGET = 70.0         # NFIS-II official Access target (%)


# --- cached data access -----------------------------------------------------

@st.cache_data
def load() -> pd.DataFrame:
    return load_enriched_data()


@st.cache_data
def scenarios(code: str, last_year: int) -> pd.DataFrame:
    return build_scenarios(load(), code, years=list(range(2025, last_year + 1)))


def series(code: str) -> pd.Series:
    return annual_series(load(), code)


def crossing_year(path: pd.Series, threshold: float) -> float | None:
    """First (interpolated) year the year-indexed ``path`` reaches ``threshold``."""
    ys, vs = list(path.index), list(path.values)
    for (y0, v0), (y1, v1) in zip(zip(ys, vs), zip(ys[1:], vs[1:])):
        if v0 < threshold <= v1:
            return y0 + (threshold - v0) / (v1 - v0) * (y1 - y0)
    return None


def with_anchor(path: pd.Series, code: str) -> pd.Series:
    """Prepend the last observed (2024) value so paths connect to history."""
    s = series(code)
    return pd.concat([pd.Series({s.index[-1]: s.iloc[-1]}), path]).sort_index()


def download_button(df: pd.DataFrame, label: str, fname: str):
    st.download_button(label, df.to_csv().encode(), file_name=fname, mime="text/csv")


df = load()
obs = get_observations(df)
obs = obs.assign(year=obs["observation_date_dt"].dt.year)


# --- sidebar / navigation ---------------------------------------------------

st.sidebar.title("🇪🇹 Ethiopia FI Forecast")
page = st.sidebar.radio(
    "Page", ["Overview", "Trends", "Forecasts", "Inclusion Projections"])
st.sidebar.markdown("---")
st.sidebar.caption(
    "Selam Analytics · forecasting Ethiopia's financial-inclusion pillars "
    "(Access & Usage) to 2027 from the unified Findex/NBE/EthSwitch dataset.")
with st.sidebar.expander("Download data"):
    download_button(df, "Full enriched dataset (CSV)", "ethiopia_fi_enriched.csv")
    download_button(indicator_coverage(df), "Indicator coverage (CSV)",
                    "indicator_coverage.csv")


# ===========================================================================
# 1. OVERVIEW
# ===========================================================================

def latest_two(code: str) -> tuple[float, float | None, int]:
    """(latest value, previous value or None, latest year) for an indicator."""
    s = series(code)
    prev = s.iloc[-2] if len(s) > 1 else None
    return s.iloc[-1], prev, int(s.index[-1])


def page_overview():
    st.title("Overview — where Ethiopia stands")
    st.caption("Latest observed values (national, all adults) with change vs. "
               "the previous survey/report round.")

    acc, acc_prev, acc_y = latest_two("ACC_OWNERSHIP")
    usg, usg_prev, usg_y = latest_two("USG_DIGITAL_PAY")
    mm, mm_prev, mm_y = latest_two("ACC_MM_ACCOUNT")
    xr, _, xr_y = latest_two("USG_CROSSOVER")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"Account ownership ({acc_y})", f"{acc:.0f}%",
              f"{acc - acc_prev:+.0f}pp since 2021")
    c2.metric(f"Digital payment usage ({usg_y})", f"{usg:.0f}%",
              f"{usg - usg_prev:+.0f}pp since 2021")
    c3.metric(f"Mobile-money accounts ({mm_y})", f"{mm:.0f}%",
              f"{mm - mm_prev:+.0f}pp since 2021")
    c4.metric(f"P2P/ATM crossover (FY24/25)", f"{xr:.2f}×",
              "P2P > ATM — first time", delta_color="normal")

    st.markdown(
        f"**The headline story:** Access is decelerating (+{acc - acc_prev:.0f}pp "
        f"over 2021–24) while Usage is accelerating (+{usg - usg_prev:.0f}pp). "
        "Digital P2P transfers overtook ATM cash withdrawals for the first time in "
        "FY2024/25 — the crossover the consortium asked about has already happened "
        "on the interbank switch.")

    left, right = st.columns([1, 1.4])

    # -- crossover gauge
    with left:
        st.subheader("P2P/ATM crossover ratio")
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=xr,
            delta={"reference": 1.0, "valueformat": ".2f"},
            number={"suffix": "×"},
            gauge={
                "axis": {"range": [0, 2]},
                "bar": {"color": C_BASE},
                "steps": [{"range": [0, 1], "color": "#f5d0c5"},
                          {"range": [1, 2], "color": "#d3ecd8"}],
                "threshold": {"line": {"color": C_PESS, "width": 3}, "value": 1.0},
            },
            title={"text": "P2P count ÷ ATM count (EthSwitch, FY2024/25)"},
        ))
        fig.update_layout(height=300, margin=dict(t=60, b=10, l=30, r=30))
        st.plotly_chart(fig, width="stretch")
        st.caption(">1.0 means digital person-to-person transfers now outnumber "
                   "ATM cash withdrawals: 128.3M vs 119.3M transactions.")

    # -- growth highlights (annualised growth for every multi-point indicator)
    with right:
        st.subheader("Growth-rate highlights")
        rows = []
        for code, grp in obs[(obs.gender == "all") & (obs.location == "national")
                             ].groupby("indicator_code"):
            s = grp.groupby("year")["value_numeric"].mean().sort_index()
            if len(s) < 2 or s.iloc[-2] <= 0:
                continue
            years_gap = s.index[-1] - s.index[-2]
            cagr = ((s.iloc[-1] / s.iloc[-2]) ** (1 / max(years_gap, 1)) - 1) * 100
            rows.append({"indicator": grp["indicator"].iloc[0], "code": code,
                         "growth": cagr, "window": f"{s.index[-2]}→{s.index[-1]}"})
        g = pd.DataFrame(rows).sort_values("growth")
        fig = go.Figure(go.Bar(
            x=g["growth"], y=g["indicator"], orientation="h",
            marker_color=[C_OPT if v >= 0 else C_PESS for v in g["growth"]],
            customdata=g["window"],
            hovertemplate="%{y}: %{x:.1f}%/yr (%{customdata})<extra></extra>"))
        fig.update_layout(height=380, xaxis_title="annualised growth, latest window (%/yr)",
                          margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig, width="stretch")
        st.caption("P2P transactions (+158%/yr) and Fayda ID enrollment are the "
                   "fastest movers; the headline Access rate grows ~2%/yr.")


# ===========================================================================
# 2. TRENDS
# ===========================================================================

def page_trends():
    st.title("Trends — explore the time series")

    codes_avail = sorted(obs["indicator_code"].unique())
    c1, c2 = st.columns([2, 1])
    codes = c1.multiselect("Indicators", codes_avail,
                           default=["ACC_OWNERSHIP", "USG_DIGITAL_PAY",
                                    "ACC_MM_ACCOUNT"])
    yr_min, yr_max = int(obs["year"].min()), int(obs["year"].max())
    y0, y1 = c2.slider("Date range", yr_min, yr_max, (yr_min, yr_max))
    ec1, ec2 = st.columns(2)
    show_events = ec1.checkbox("Overlay events", value=True)
    normalize = ec2.checkbox("Index to 100 at first observation "
                             "(compare indicators with different units)")

    sel = obs[(obs["indicator_code"].isin(codes)) & (obs.gender == "all")
              & (obs.location == "national")
              & obs["year"].between(y0, y1)]

    fig = go.Figure()
    for code, grp in sel.groupby("indicator_code"):
        s = grp.groupby("year")["value_numeric"].mean().sort_index()
        v = s / s.iloc[0] * 100 if normalize and s.iloc[0] else s
        fig.add_trace(go.Scatter(
            x=v.index, y=v.values, mode="lines+markers", name=code,
            marker=dict(size=9),
            hovertemplate=f"{code} · %{{x}}: %{{y:,.1f}}<extra></extra>"))
    if show_events:
        ev = get_events(df).dropna(subset=["observation_date_dt"])
        ev = ev.assign(year=ev["observation_date_dt"].dt.year)
        ev = ev[ev["year"].between(y0, y1)]
        for _, e in ev.iterrows():
            fig.add_vline(x=e["year"] + e["observation_date_dt"].dayofyear / 366,
                          line=dict(color="grey", width=1, dash="dot"), opacity=0.5)
        fig.add_trace(go.Scatter(
            x=ev["year"] + ev["observation_date_dt"].dt.dayofyear / 366,
            y=[0] * len(ev), mode="markers", name="events",
            marker=dict(symbol="triangle-up", size=11, color=C_TGT),
            text=ev["indicator"], hovertemplate="%{text}<extra>event</extra>"))
    fig.update_layout(height=430, xaxis_title="year",
                      yaxis_title="index (first obs = 100)" if normalize
                      else "value (% of adults unless noted)",
                      legend=dict(orientation="h", y=1.12),
                      margin=dict(t=10, b=10))
    st.plotly_chart(fig, width="stretch")
    st.caption("Hover the orange triangles for event names (Telebirr launch, "
               "FX float, M-Pesa interop …). Mixed units? Tick 'Index to 100'.")

    download_button(
        sel[["indicator_code", "indicator", "year", "value_numeric", "unit",
             "source_name", "confidence"]].sort_values(["indicator_code", "year"]),
        "Download selected series (CSV)", "selected_series.csv")

    # -- channel comparison --------------------------------------------------
    st.subheader("Channel comparison")
    view = st.radio("View", ["Transaction counts (P2P vs ATM)",
                             "Transaction values (P2P vs ATM)",
                             "Wallet users (Telebirr vs M-Pesa)"],
                    horizontal=True, label_visibility="collapsed")

    def fy_bars(codes_units: dict[str, str], scale: float, unit_lbl: str):
        fig = go.Figure()
        for code, label in codes_units.items():
            grp = obs[obs["indicator_code"] == code]
            fig.add_trace(go.Bar(
                x=grp["fiscal_year"].replace("", "latest"),
                y=grp["value_numeric"] / scale, name=label,
                hovertemplate=f"{label} · %{{x}}: %{{y:,.1f}} {unit_lbl}<extra></extra>"))
        fig.update_layout(barmode="group", height=360, yaxis_title=unit_lbl,
                          margin=dict(t=10, b=10))
        st.plotly_chart(fig, width="stretch")

    if view.startswith("Transaction counts"):
        fy_bars({"USG_P2P_COUNT": "P2P transfers", "USG_ATM_COUNT": "ATM withdrawals"},
                1e6, "million transactions")
        st.caption("P2P grew +158% YoY to 128.3M and overtook ATM (119.3M, +26% "
                   "YoY) in FY2024/25 — the crossover milestone (Oct 2024).")
    elif view.startswith("Transaction values"):
        fy_bars({"USG_P2P_VALUE": "P2P value", "USG_ATM_VALUE": "ATM value"},
                1e9, "ETB billions")
        st.caption("By value the gap is wider still: ETB 577.7bn moved P2P vs "
                   "156.1bn withdrawn at ATMs in FY2024/25.")
    else:
        fig = go.Figure()
        tb = series("USG_TELEBIRR_USERS") / 1e6
        fig.add_trace(go.Scatter(x=tb.index, y=tb.values, mode="lines+markers",
                                 name="Telebirr registered", marker=dict(size=10)))
        for code, label in [("USG_MPESA_USERS", "M-Pesa registered"),
                            ("USG_MPESA_ACTIVE", "M-Pesa 90-day active")]:
            s = series(code) / 1e6
            fig.add_trace(go.Bar(x=s.index, y=s.values, name=label, width=0.35))
        fig.update_layout(height=360, yaxis_title="users (millions)",
                          margin=dict(t=10, b=10))
        st.plotly_chart(fig, width="stretch")
        st.caption("Telebirr dominates registrations; M-Pesa's active base is "
                   "still a fraction of its registered users.")


# ===========================================================================
# 3. FORECASTS
# ===========================================================================

MODELS = ["Logistic (saturating)", "Linear", "Log-linear (exponential)"]


def model_forecast(code: str, model: str, years: list[int]) -> pd.DataFrame:
    """Mean + 95% PI for the chosen trend model (PI proxy for logistic)."""
    s = series(code)
    if model == "Linear":
        return linear_forecast(s, years)
    if model.startswith("Log-linear"):
        return loglinear_forecast(s, years)
    out = logistic_forecast(s, years)[["mean"]].copy()
    pi = logistic_pi_proxy(s, years)
    out["lo95"], out["hi95"] = pi["lo95"], pi["hi95"]
    return out


def page_forecasts():
    st.title("Forecasts — Access & Usage to 2027+")

    c1, c2, c3 = st.columns([1.4, 1.4, 1])
    code = c1.selectbox("Target", list(TARGETS), format_func=TARGETS.get)
    default_model = 0 if code == "ACC_OWNERSHIP" else 1
    model = c2.selectbox("Trend model", MODELS, index=default_model,
                         help="Task 4 uses logistic for Access (decelerating) "
                              "and linear for Usage (accelerating).")
    horizon = c3.slider("Horizon", 2027, 2030, 2027)
    add_events = st.checkbox(
        "Add event overlay (Task-3 impact model: Fayda ID, interoperability, "
        "foreign-bank entry …)", value=True)

    years = list(range(2025, horizon + 1))
    fc = model_forecast(code, model, years)
    fc["lo95"], fc["hi95"] = fc["lo95"].clip(0, 100), fc["hi95"].clip(0, 100)
    ev = event_augmented(df, code, fc["mean"], years)
    path = ev["with_events"] if add_events else fc["mean"]
    s = series(code)

    fig = go.Figure()
    ax, ay = [s.index[-1]] + years, [s.iloc[-1]]
    fig.add_trace(go.Scatter(x=ax, y=ay + list(fc["hi95"]), mode="lines",
                             line=dict(width=0), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=ax, y=ay + list(fc["lo95"]), mode="lines",
                             line=dict(width=0), fill="tonexty",
                             fillcolor="rgba(27,108,168,0.18)",
                             name="95% prediction interval"))
    fig.add_trace(go.Scatter(x=s.index, y=s.values, mode="lines+markers",
                             name="observed (Findex)", line=dict(color=C_HIST, width=3),
                             marker=dict(size=10)))
    fig.add_trace(go.Scatter(x=ax, y=ay + list(fc["mean"]), mode="lines+markers",
                             name=f"{model} trend", line=dict(color=C_BASE, dash="dash")))
    if add_events:
        fig.add_trace(go.Scatter(x=ax, y=ay + list(ev["with_events"]),
                                 mode="lines+markers", name="trend + events",
                                 line=dict(color=C_OPT, width=3)))
    if code == "ACC_OWNERSHIP":
        fig.add_hline(y=NFIS_TARGET, line=dict(color=C_TGT, dash="dot"),
                      annotation_text="NFIS-II 70%")
    fig.update_layout(height=460, xaxis_title="year", yaxis_title="% of adults (15+)",
                      legend=dict(orientation="h", y=1.1), margin=dict(t=10, b=10))
    st.plotly_chart(fig, width="stretch")

    # -- forecast table + download
    tbl = pd.DataFrame({
        "trend mean": fc["mean"], "lo95": fc["lo95"], "hi95": fc["hi95"],
        "event factor": ev["event_factor"], "trend + events": ev["with_events"],
    }).round(1)
    st.subheader("Forecast table (95% prediction interval)")
    st.dataframe(tbl, width="stretch")
    download_button(tbl, "Download forecast table (CSV)",
                    f"forecast_{code}_{model.split()[0].lower()}.csv")
    st.caption("Intervals are t-based regression prediction intervals — honest "
               "but very wide with 3–4 data points (Usage's PI spans most of "
               "0–100%). Treat the Task-4 scenario range (next page) as the "
               "practical uncertainty band.")

    # -- projected milestones
    st.subheader("Key projected milestones")
    thresholds = [50, 60, 70] if code == "ACC_OWNERSHIP" else [40, 50]
    full = with_anchor(pd.Series(path.values, index=years), code)
    rows = []
    for t in thresholds:
        yr = crossing_year(full, t)
        rows.append({"milestone": f"{t}% of adults",
                     "projected": f"~{yr:.0f}" if yr else f"not by {horizon}"})
    st.table(pd.DataFrame(rows).set_index("milestone"))

    with st.expander("Which events drive this forecast? (largest first)"):
        contrib = event_contributions(df, code, "2024-12-31", f"{horizon}-12-31")
        if len(contrib):
            st.dataframe(contrib.set_index("event")[
                ["signed_effect_pct", "incremental_frac", "contribution_pct",
                 "evidence_basis"]], width="stretch")
            st.caption("`contribution_pct` = incremental effect landing after the "
                       "Nov-2024 Findex baseline. Fayda digital ID dominates the "
                       "Access outlook; Telebirr's effect is already in the base.")
        else:
            st.info("No direct event links for this indicator — its growth is "
                    "carried by the trend (a documented data gap).")


# ===========================================================================
# 4. INCLUSION PROJECTIONS
# ===========================================================================

QA = [
    ("Will Ethiopia reach 60% account ownership, and when?",
     "**Base case: yes, around {y60_base}** (Access ≈61% in 2026). The optimistic "
     "path gets there in {y60_opt}; in the pessimistic path (adoption stalls, "
     "interop under-delivers) 60% arrives only by {y60_pess}. Reaching 60% by "
     "2027 is therefore *likely but not guaranteed* — it depends chiefly on the "
     "Fayda-ID account-opening pipeline."),
    ("Will the NFIS-II 70% target be met?",
     "**Not on time.** The target was set for 2025; the base case reaches ~57% "
     "that year and ~64% by 2027. Even the optimistic scenario touches 70% only "
     "around {y70_opt} — roughly two years late."),
    ("What is driving growth — and which future events matter most?",
     "The Task-3 impact model attributes the largest *future* Access uplift to "
     "the **Fayda digital-ID rollout (~+7pp-equivalent through 2027–28)**, far "
     "ahead of foreign-bank entry (+1.3) and the NFIS-II tail (+1.1). Telebirr's "
     "boost is already in the 2024 baseline. For Usage, growth is mostly organic "
     "trend: the 2025 interoperability milestones (M-Pesa×EthSwitch, EthioPay) "
     "land *after* the Findex-2024 read and could push the next survey above "
     "these paths."),
    ("Is digital payment displacing cash?",
     "The crossover has already happened on the switch: P2P transfers overtook "
     "ATM withdrawals in FY2024/25 (ratio 1.08, P2P +158% YoY vs ATM +26%). At "
     "the population level, digital-payment usage rises from 35% (2024) to "
     "~40–46% by 2027 across scenarios — converging toward, but not yet "
     "overtaking, account ownership."),
    ("How much should we trust these numbers?",
     "Modestly. Findex gives only 3–4 points per pillar, so statistical 95% "
     "intervals are extremely wide (Usage's spans most of 0–100%). The scenario "
     "band — which fixes the model shape and varies drivers — is the practical "
     "range: **Access ≈57–74%, Usage ≈40–46% by 2027**. Task-3 validation showed "
     "event effects were *under*-predicted in the one testable case, so the base "
     "case skews conservative. Re-fit when Findex 2025+ lands."),
]


def page_projections():
    st.title("Inclusion projections — scenarios & targets")

    c1, c2 = st.columns([1.6, 1])
    scen = c1.radio("Scenario", ["pessimistic", "base", "optimistic"], index=1,
                    horizontal=True,
                    help="Trend increment ×0.6/1.0/1.4 and event scale "
                         "0.5/1.0/1.8 (see Task-4 interpretation).")
    horizon = c2.slider("Horizon", 2027, 2030, 2028)

    sc_acc = scenarios("ACC_OWNERSHIP", horizon)
    sc_usg = scenarios("USG_DIGITAL_PAY", horizon)
    acc_path = with_anchor(sc_acc[scen], "ACC_OWNERSHIP")
    usg_path = with_anchor(sc_usg[scen], "USG_DIGITAL_PAY")

    y60 = crossing_year(acc_path, CONSORTIUM_TARGET)
    y70 = crossing_year(acc_path, NFIS_TARGET)
    m1, m2, m3 = st.columns(3)
    m1.metric(f"Access in {horizon} ({scen})", f"{acc_path.iloc[-1]:.0f}%",
              f"{acc_path.iloc[-1] - acc_path.iloc[0]:+.0f}pp vs 2024")
    m2.metric("Reaches 60% (consortium target)",
              f"~{y60:.0f}" if y60 else f"after {horizon}")
    m3.metric("Reaches 70% (NFIS-II target)",
              f"~{y70:.0f}" if y70 else f"after {horizon}")

    # -- projection chart with target lines
    fig = go.Figure()
    for code, sc, color, label in [
            ("ACC_OWNERSHIP", sc_acc, C_BASE, "Access — account ownership"),
            ("USG_DIGITAL_PAY", sc_usg, "#8e44ad", "Usage — digital payments")]:
        h = series(code)
        p = with_anchor(sc[scen], code)
        band_x = list(p.index) + list(p.index[::-1])
        band_y = (list(with_anchor(sc["optimistic"], code).values)
                  + list(with_anchor(sc["pessimistic"], code).values[::-1]))
        fig.add_trace(go.Scatter(x=band_x, y=band_y, fill="toself", mode="lines",
                                 line=dict(width=0), fillcolor=color,
                                 opacity=0.12, name=f"{label} (scenario range)",
                                 hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=h.index, y=h.values, mode="lines+markers",
                                 line=dict(color=color, width=3),
                                 marker=dict(size=9), name=f"{label} — observed"))
        fig.add_trace(go.Scatter(x=p.index, y=p.values, mode="lines+markers",
                                 line=dict(color=color, dash="dash"),
                                 name=f"{label} — {scen}"))
    fig.add_hline(y=CONSORTIUM_TARGET, line=dict(color=C_TGT, width=2),
                  annotation_text="60% consortium target")
    fig.add_hline(y=NFIS_TARGET, line=dict(color=C_PESS, dash="dot"),
                  annotation_text="70% NFIS-II target")
    fig.update_layout(height=480, xaxis_title="year", yaxis_title="% of adults (15+)",
                      legend=dict(orientation="h", y=-0.18), margin=dict(t=10, b=10))
    st.plotly_chart(fig, width="stretch")

    # -- progress bullet toward 60%
    st.subheader("Progress toward the 60% Access target")
    acc_now = series("ACC_OWNERSHIP").iloc[-1]
    proj = acc_path.iloc[-1]
    fig = go.Figure(go.Indicator(
        mode="number+gauge+delta", value=proj,
        delta={"reference": CONSORTIUM_TARGET, "suffix": "pp vs target"},
        number={"suffix": f"% by {horizon}"},
        gauge={
            "shape": "bullet", "axis": {"range": [0, 100]},
            "bar": {"color": C_BASE, "thickness": 0.5},
            "steps": [{"range": [0, acc_now], "color": "#c9d7e4"}],
            "threshold": {"line": {"color": C_TGT, "width": 4},
                          "value": CONSORTIUM_TARGET},
        }))
    fig.update_layout(height=140, margin=dict(t=30, b=20, l=30, r=30))
    st.plotly_chart(fig, width="stretch")
    st.caption(f"Grey = observed 2024 level ({acc_now:.0f}%). Blue = projected "
               f"{scen} path by {horizon}. Orange line = 60% target.")

    # -- scenario table + download
    tbl = pd.concat({"Access": sc_acc.round(1), "Usage": sc_usg.round(1)}, axis=1)
    with st.expander("Scenario table (all paths, both pillars)"):
        st.dataframe(tbl, width="stretch")
    download_button(tbl, "Download scenario projections (CSV)",
                    "inclusion_projections.csv")

    # -- consortium Q&A
    st.subheader("The consortium's key questions")
    ext = scenarios("ACC_OWNERSHIP", 2030)
    subs = {
        "y60_base": f"{crossing_year(with_anchor(ext['base'], 'ACC_OWNERSHIP'), 60) or 2030:.0f}",
        "y60_opt": f"{crossing_year(with_anchor(ext['optimistic'], 'ACC_OWNERSHIP'), 60) or 2030:.0f}",
        "y60_pess": f"{crossing_year(with_anchor(ext['pessimistic'], 'ACC_OWNERSHIP'), 60) or 2030:.0f}",
        "y70_opt": f"{crossing_year(with_anchor(ext['optimistic'], 'ACC_OWNERSHIP'), 70) or 2030:.0f}",
    }
    for q, a in QA:
        with st.expander(q):
            st.markdown(a.format(**subs))

    with st.expander("Events behind the pillars (impact links)"):
        pillar = st.selectbox("Pillar", ["ACCESS", "USAGE", "GENDER", "DEPTH"])
        linked = events_affecting_pillar(df, pillar)[
            ["indicator_event", "category_event", "observation_date_event",
             "related_indicator_impact", "impact_direction_impact",
             "impact_magnitude_impact", "evidence_basis_impact"]]
        linked.columns = ["event", "category", "date", "indicator", "direction",
                          "magnitude", "evidence"]
        st.dataframe(linked, width="stretch")


# --- router -----------------------------------------------------------------

{"Overview": page_overview,
 "Trends": page_trends,
 "Forecasts": page_forecasts,
 "Inclusion Projections": page_projections}[page]()
