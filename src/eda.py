"""
eda.py
======
Reusable analysis + plotting helpers for the Task-2 exploratory data analysis.

Design notes
------------
* The dataset is a *sparse* time series (Findex runs only every ~3 years), so most
  helpers pivot observations into an annual panel indexed by calendar year.
* Every plotting helper takes an optional ``save`` path and returns the Matplotlib
  Axes/Figure so the notebook can both display and persist figures.
* Adult (15+) population is needed to turn operator "registered account" counts into
  per-adult rates. Ethiopia's 15+ population is ~72M (2024); this is a stated,
  clearly-caveated assumption used only for illustrative comparison.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.data_loader import get_observations, get_events, get_impact_links

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "reports" / "figures"

# Illustrative denominator for registered->rate conversions (see module docstring).
ADULT_POP_2024 = 72_000_000

# Consistent colours for the two forecast pillars.
PILLAR_COLORS = {
    "ACCESS": "#1b6ca8", "USAGE": "#e07b39", "GENDER": "#8e44ad",
    "AFFORDABILITY": "#27ae60", "DEPTH": "#c0392b", "QUALITY": "#16a085",
    "TRUST": "#7f8c8d",
}


def set_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams["figure.dpi"] = 110
    plt.rcParams["axes.titleweight"] = "bold"


def _save(fig, save):
    if save:
        FIG_DIR.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIG_DIR / save, bbox_inches="tight", dpi=130)


# --- panels ----------------------------------------------------------------

def obs_year(df: pd.DataFrame) -> pd.DataFrame:
    """Observations with an integer `year` column (national + gender='all')."""
    obs = get_observations(df).copy()
    obs["year"] = obs["observation_date_dt"].dt.year
    return obs


def annual_panel(df: pd.DataFrame, codes: list[str] | None = None,
                 gender: str = "all") -> pd.DataFrame:
    """Wide panel: rows = year, columns = indicator_code, values = value_numeric.

    Only national, ``gender``-level observations are used. Where an indicator has
    multiple points in a year they are averaged.
    """
    obs = obs_year(df)
    obs = obs[(obs["location"] == "national") & (obs["gender"] == gender)]
    if codes is not None:
        obs = obs[obs["indicator_code"].isin(codes)]
    panel = obs.pivot_table(index="year", columns="indicator_code",
                            values="value_numeric", aggfunc="mean")
    return panel.sort_index()


def series(df: pd.DataFrame, code: str, gender: str = "all") -> pd.Series:
    """A single indicator as a year-indexed Series."""
    obs = obs_year(df)
    s = obs[(obs["indicator_code"] == code) & (obs["gender"] == gender) &
            (obs["location"] == "national")]
    return s.set_index("year")["value_numeric"].sort_index()


def growth_table(s: pd.Series) -> pd.DataFrame:
    """Per-interval change: absolute pp, total %, and annualised (CAGR) %."""
    s = s.dropna().sort_index()
    rows = []
    yrs = s.index.tolist()
    for a, b in zip(yrs[:-1], yrs[1:]):
        va, vb = s[a], s[b]
        n = b - a
        cagr = ((vb / va) ** (1 / n) - 1) * 100 if va > 0 and n > 0 else np.nan
        rows.append({
            "from": a, "to": b, "years": n,
            "value_from": va, "value_to": vb,
            "abs_change_pp": round(vb - va, 2),
            "pct_change": round((vb - va) / va * 100, 1) if va else np.nan,
            "cagr_pct": round(cagr, 1),
        })
    return pd.DataFrame(rows)


# --- plots -----------------------------------------------------------------

def plot_record_overview(df: pd.DataFrame, save: str | None = None):
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    df["record_type"].value_counts().plot.bar(ax=axes[0], color="#34495e")
    axes[0].set_title("Records by record_type")
    piv = df[df["pillar"] != ""]["pillar"].value_counts()
    piv.plot.bar(ax=axes[1], color=[PILLAR_COLORS.get(p, "#95a5a6") for p in piv.index])
    axes[1].set_title("Records by pillar")
    df[df["source_type"] != ""]["source_type"].value_counts().plot.bar(ax=axes[2], color="#2980b9")
    axes[2].set_title("Records by source_type")
    for ax in axes:
        ax.set_xlabel("")
        ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_temporal_coverage(df: pd.DataFrame, save: str | None = None):
    obs = obs_year(df).dropna(subset=["year"])
    cov = obs.pivot_table(index="indicator_code", columns="year",
                          values="value_numeric", aggfunc="count")
    cov = cov.reindex(sorted(cov.columns), axis=1)
    fig, ax = plt.subplots(figsize=(12, 9))
    sns.heatmap(cov.notna(), cmap=["#f0f0f0", "#1b6ca8"], cbar=False,
                linewidths=0.5, linecolor="white", ax=ax)
    ax.set_title("Temporal coverage — which indicators have data in which years")
    ax.set_xlabel("Year")
    ax.set_ylabel("indicator_code")
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_confidence(df: pd.DataFrame, save: str | None = None):
    order = ["high", "medium", "low", "estimated"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    conf = df[df["confidence"] != ""]["confidence"].value_counts().reindex(order).dropna()
    colors = {"high": "#27ae60", "medium": "#f39c12", "low": "#e74c3c", "estimated": "#95a5a6"}
    conf.plot.bar(ax=axes[0], color=[colors[c] for c in conf.index])
    axes[0].set_title("Confidence distribution (all records)")
    axes[0].tick_params(axis="x", rotation=0)
    ct = (df[df["confidence"] != ""]
          .groupby(["record_type", "confidence"]).size().unstack(fill_value=0)
          .reindex(columns=order, fill_value=0))
    ct.plot.bar(stacked=True, ax=axes[1],
                color=[colors[c] for c in order])
    axes[1].set_title("Confidence by record_type")
    axes[1].tick_params(axis="x", rotation=45)
    axes[1].legend(title="confidence", fontsize=8)
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_access_trajectory(df: pd.DataFrame, save: str | None = None):
    s = series(df, "ACC_OWNERSHIP")
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.plot(s.index, s.values, "-o", color=PILLAR_COLORS["ACCESS"], lw=2.5, ms=9)
    for x, y in s.items():
        ax.annotate(f"{y:.0f}%", (x, y), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontweight="bold")
    # annotate pp change on each segment
    gt = growth_table(s)
    for _, r in gt.iterrows():
        xm = (r["from"] + r["to"]) / 2
        ym = (r["value_from"] + r["value_to"]) / 2
        ax.annotate(f"+{r['abs_change_pp']:.0f}pp", (xm, ym),
                    textcoords="offset points", xytext=(0, -18),
                    ha="center", color="#555", fontsize=9)
    ax.set_title("Ethiopia account ownership, 2011–2024 (Global Findex)")
    ax.set_ylabel("Adults with an account (%)")
    ax.set_xlabel("Year")
    ax.set_ylim(0, 60)
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_growth_rates(df: pd.DataFrame, save: str | None = None):
    gt = growth_table(series(df, "ACC_OWNERSHIP"))
    labels = [f"{int(a)}–{int(b)}" for a, b in zip(gt["from"], gt["to"])]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(labels, gt["abs_change_pp"], color=PILLAR_COLORS["ACCESS"])
    # highlight the slowdown interval
    for lab, bar in zip(labels, bars):
        if lab.endswith("2024"):
            bar.set_color("#e74c3c")
    ax.bar_label(bars, fmt="+%.0f pp")
    ax.set_title("Account-ownership change per inter-survey interval")
    ax.set_ylabel("Change (percentage points)")
    ax.set_xlabel("Findex interval")
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_gender(df: pd.DataFrame, save: str | None = None):
    male = series(df, "ACC_OWNERSHIP", gender="male")
    female = series(df, "ACC_OWNERSHIP", gender="female")
    gap = series(df, "GEN_GAP_ACC")
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    yrs = sorted(set(male.index) | set(female.index))
    x = np.arange(len(yrs))
    axes[0].bar(x - 0.2, [male.get(y, np.nan) for y in yrs], 0.4, label="Male", color="#2980b9")
    axes[0].bar(x + 0.2, [female.get(y, np.nan) for y in yrs], 0.4, label="Female", color="#e84393")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(yrs)
    axes[0].set_title("Account ownership by gender (2021)")
    axes[0].set_ylabel("%")
    axes[0].legend()
    axes[1].plot(gap.index, gap.values, "-o", color=PILLAR_COLORS["GENDER"], lw=2.5, ms=9)
    for xx, yy in gap.items():
        axes[1].annotate(f"{yy:.0f}pp", (xx, yy), textcoords="offset points", xytext=(0, 10), ha="center", fontweight="bold")
    axes[1].set_title("Account-ownership gender gap over time")
    axes[1].set_ylabel("Gap (pp, male − female)")
    axes[1].set_ylim(0, 25)
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_usage_trends(df: pd.DataFrame, save: str | None = None):
    mm = series(df, "ACC_MM_ACCOUNT")
    dp = series(df, "USG_DIGITAL_PAY")
    acc = series(df, "ACC_OWNERSHIP")
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.plot(acc.index, acc.values, "-o", label="Account ownership (Access)", color=PILLAR_COLORS["ACCESS"])
    ax.plot(dp.index, dp.values, "-s", label="Made/received digital payment (Usage)", color=PILLAR_COLORS["USAGE"])
    ax.plot(mm.index, mm.values, "-^", label="Mobile money account rate", color="#8e44ad")
    ax.set_title("Access vs Usage demand-side indicators (Findex)")
    ax.set_ylabel("% of adults")
    ax.set_xlabel("Year")
    ax.legend()
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_registered_vs_active(df: pd.DataFrame, save: str | None = None):
    """The core paradox: ~65M registered wallets vs ~7M Findex MM account holders."""
    telebirr = series(df, "USG_TELEBIRR_USERS").dropna().iloc[-1]
    mpesa = series(df, "USG_MPESA_USERS").dropna().iloc[-1]
    mpesa_active = series(df, "USG_MPESA_ACTIVE").dropna().iloc[-1]
    mm_rate = series(df, "ACC_MM_ACCOUNT").dropna().iloc[-1]
    dp_rate = series(df, "USG_DIGITAL_PAY").dropna().iloc[-1]
    findex_mm = mm_rate / 100 * ADULT_POP_2024
    findex_dp = dp_rate / 100 * ADULT_POP_2024
    labels = ["Telebirr\nregistered", "M-Pesa\nregistered", "M-Pesa\n90-day active",
              f"Findex MM\naccount ({mm_rate:.1f}%)", f"Findex digital\npay ({dp_rate:.0f}%)"]
    vals = [telebirr, mpesa, mpesa_active, findex_mm, findex_dp]
    colors = ["#e07b39", "#e07b39", "#d35400", "#1b6ca8", "#16a085"]
    fig, ax = plt.subplots(figsize=(11, 5.5))
    bars = ax.bar(labels, np.array(vals) / 1e6, color=colors)
    ax.bar_label(bars, fmt="%.1fM")
    ax.set_title("Registered wallets vs demand-side (Findex) reality — the activity gap")
    ax.set_ylabel("Adults / accounts (millions)")
    ax.text(0.5, 0.9, f"Adult (15+) denominator ≈ {ADULT_POP_2024/1e6:.0f}M (assumption)",
            transform=ax.transAxes, ha="center", fontsize=8, style="italic", color="#666")
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_infrastructure(df: pd.DataFrame, save: str | None = None):
    codes = ["ACC_4G_COV", "ACC_MOBILE_PEN", "ACC_INTERNET_PEN", "ACC_SMARTPHONE_PEN",
             "ACC_ELECTRICITY", "ACC_URBAN", "ACC_LITERACY"]
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    cov4g = series(df, "ACC_4G_COV")
    axes[0].plot(cov4g.index, cov4g.values, "-o", color="#1b6ca8", lw=2.5, ms=9)
    for x, y in cov4g.items():
        axes[0].annotate(f"{y:.0f}%", (x, y), textcoords="offset points", xytext=(0, 10), ha="center", fontweight="bold")
    axes[0].set_title("4G population coverage (rapid build-out)")
    axes[0].set_ylabel("%")
    axes[0].set_ylim(0, 100)
    latest = {}
    for c in codes:
        s = series(df, c).dropna()
        if len(s):
            latest[c] = s.iloc[-1]
    ls = pd.Series(latest).sort_values()
    axes[1].barh(ls.index, ls.values, color="#2980b9")
    for i, v in enumerate(ls.values):
        axes[1].text(v + 1, i, f"{v:.0f}", va="center", fontsize=9)
    axes[1].set_title("Latest enabler / infrastructure levels")
    axes[1].set_xlabel("% (or per-100k for density)")
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_event_timeline(df: pd.DataFrame, save: str | None = None):
    events = get_events(df).copy()
    events["date"] = pd.to_datetime(events["observation_date"], errors="coerce")
    events = events.dropna(subset=["date"]).sort_values("date")
    cat_color = {
        "product_launch": "#e07b39", "market_entry": "#c0392b", "policy": "#27ae60",
        "regulation": "#16a085", "infrastructure": "#1b6ca8", "partnership": "#8e44ad",
        "milestone": "#f1c40f", "pricing": "#7f8c8d",
    }
    fig, ax = plt.subplots(figsize=(13, 6))
    levels = np.tile([1, -1, 2, -2, 3, -3], len(events))[: len(events)]
    for (_, ev), lvl in zip(events.iterrows(), levels):
        c = cat_color.get(ev["category"], "#333")
        ax.plot([ev["date"], ev["date"]], [0, lvl], color=c, lw=1)
        ax.scatter(ev["date"], lvl, color=c, zorder=3)
        ax.annotate(f"{ev['indicator']}\n({ev['category']})", (ev["date"], lvl),
                    textcoords="offset points", xytext=(0, 8 if lvl > 0 else -20),
                    ha="center", fontsize=7.5)
    ax.axhline(0, color="k", lw=1)
    ax.set_title("Ethiopia financial-inclusion event timeline (cataloged events)")
    ax.get_yaxis().set_visible(False)
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_events_overlay(df: pd.DataFrame, save: str | None = None):
    acc = series(df, "ACC_OWNERSHIP")
    mm = series(df, "ACC_MM_ACCOUNT")
    key_events = {
        "Telebirr\nMay 2021": 2021.4, "Safaricom\nAug 2022": 2022.6,
        "M-Pesa\nAug 2023": 2023.6, "Fayda\n2024": 2024.0,
    }
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(acc.index, acc.values, "-o", label="Account ownership", color=PILLAR_COLORS["ACCESS"], lw=2.5)
    ax.plot(mm.index, mm.values, "-^", label="Mobile money account rate", color="#8e44ad", lw=2.5)
    for lab, x in key_events.items():
        ax.axvline(x, color="#c0392b", ls="--", alpha=0.5)
        ax.text(x, 52, lab, rotation=90, va="top", ha="right", fontsize=8, color="#c0392b")
    ax.set_title("Events overlaid on Access & mobile-money trends")
    ax.set_ylabel("% of adults")
    ax.set_xlabel("Year")
    ax.legend(loc="center left")
    fig.tight_layout()
    _save(fig, save)
    return fig


def correlation_matrix(df: pd.DataFrame, codes: list[str] | None = None) -> pd.DataFrame:
    """Correlation across indicators, forward-filled onto a yearly grid.

    With so few survey years this is *illustrative association*, not inference —
    forward-filling bridges the uneven cadence so slow-moving structural series can
    be compared. Always read alongside the coverage caveats.
    """
    if codes is None:
        codes = ["ACC_OWNERSHIP", "ACC_MM_ACCOUNT", "USG_DIGITAL_PAY", "ACC_4G_COV",
                 "USG_TELEBIRR_USERS", "USG_P2P_COUNT"]
    panel = annual_panel(df, codes)
    grid = panel.reindex(range(int(panel.index.min()), int(panel.index.max()) + 1))
    grid = grid.interpolate(method="index").ffill().bfill()
    return grid.corr()


def plot_correlation(df: pd.DataFrame, save: str | None = None):
    corr = correlation_matrix(df)
    fig, ax = plt.subplots(figsize=(8, 6.5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
                vmin=-1, vmax=1, square=True, linewidths=0.5, ax=ax)
    ax.set_title("Indicator correlation (interpolated annual grid — illustrative)")
    fig.tight_layout()
    _save(fig, save)
    return fig


def plot_impact_summary(df: pd.DataFrame, save: str | None = None):
    imp = get_impact_links(df).copy()
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    imp.groupby(["pillar", "impact_direction"]).size().unstack(fill_value=0).plot.bar(
        stacked=True, ax=axes[0], color={"increase": "#27ae60", "decrease": "#e74c3c"})
    axes[0].set_title("Impact links by pillar & direction")
    axes[0].tick_params(axis="x", rotation=0)
    mag_order = ["high", "medium", "low", "negligible"]
    imp["impact_magnitude"] = pd.Categorical(imp["impact_magnitude"], mag_order, ordered=True)
    imp.groupby(["relationship_type", "impact_magnitude"], observed=True).size().unstack(fill_value=0).plot.bar(
        stacked=True, ax=axes[1], colormap="viridis")
    axes[1].set_title("Impact links by relationship type & magnitude")
    axes[1].tick_params(axis="x", rotation=0)
    fig.tight_layout()
    _save(fig, save)
    return fig
