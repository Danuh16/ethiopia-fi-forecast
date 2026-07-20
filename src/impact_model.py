"""
impact_model.py
===============
Task 3 — Event Impact Modelling.

Turns the qualitative ``impact_link`` records (event → indicator, with a
*direction*, *magnitude*, *lag* and *evidence basis*) into a quantitative model
that can (a) rank which events drive which indicators and by how much
(the **association matrix**), and (b) project how an indicator's *level*
responds when those events fire over time.

Design decisions (see reports/impact_modeling_methodology.md for the full write-up)
----------------------------------------------------------------------------------
1. **Effect size.** Each link already carries a numeric ``impact_estimate`` (a
   percentage), consistent with the reference-code magnitude bands
   (high >15%, medium 5-15%, low <5%, negligible <1%). We use it directly, with
   a sign from ``impact_direction``. If it is missing we fall back to the
   mid-point of the magnitude band.

2. **Effects build gradually, they are not a step.** A policy or launch takes
   time to diffuse, so each event contributes a smooth **logistic adoption
   S-curve** ``f(t)`` that is 0 before the event, passes 50% of the full effect
   at ``lag_months``, and saturates at 1. ``relationship_type`` sets how spread
   out the ramp is: ``direct`` effects arrive sharply, ``enabling`` ones build
   slowly (they "create conditions for future change").

3. **Combining multiple events.** Effects on the same indicator compound
   multiplicatively:  I(t) = I0 · Π_e (1 + signed_e · Δf_e(t)).  Using the
   *incremental* realised fraction Δf between a baseline date and the target
   date avoids double-counting events whose ramp had already partly fired by the
   baseline.

The module is deliberately transparent and parameter-light so every number is
traceable back to a documented assumption.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data_loader import get_events, get_impact_links

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "reports" / "figures"

# --- parameters -------------------------------------------------------------

# Sign applied to the effect size.
DIRECTION_SIGN = {"increase": +1.0, "decrease": -1.0, "stabilize": 0.0, "mixed": 0.0}

# Fallback effect size (%) = mid-point of each magnitude band (reference_codes.csv).
MAGNITUDE_PCT = {"high": 20.0, "medium": 10.0, "low": 3.0, "negligible": 0.5}

# How wide the logistic ramp is, as a fraction of lag_months (half-width for the
# 0.5 -> ~0.9 transition). Smaller = sharper onset. ``direct`` events land fast;
# ``enabling`` events diffuse slowly.
REL_WIDTH = {"direct": 0.40, "indirect": 0.60, "enabling": 0.80, "constraining": 0.50}

# Colours reused from the EDA layer.
POS, NEG = "#1b6ca8", "#c0392b"


# --- effect size ------------------------------------------------------------

def signed_effect(row: pd.Series) -> float:
    """Signed full-effect size (%) for one impact_link row."""
    sign = DIRECTION_SIGN.get(row.get("impact_direction", ""), 0.0)
    est = pd.to_numeric(row.get("impact_estimate", ""), errors="coerce")
    if pd.isna(est):
        est = MAGNITUDE_PCT.get(row.get("impact_magnitude", ""), 0.0)
    return sign * float(est)


# --- temporal profile -------------------------------------------------------

def adoption_fraction(months_since: np.ndarray | float, lag_months: float,
                      rel_type: str) -> np.ndarray | float:
    """Logistic S-curve: fraction of the full effect realised ``months_since``
    the event. 0 before the event, 0.5 at ``lag_months``, saturating to 1.

    The transition width scales with the lag and the relationship type, so an
    ``enabling`` event with an 18-month lag ramps far more gently than a
    ``direct`` event with a 6-month lag.
    """
    m = np.asarray(months_since, dtype=float)
    lag = max(float(lag_months), 0.0)
    width = max(REL_WIDTH.get(rel_type, 0.6) * max(lag, 1.0), 1.0)
    k = np.log(9.0) / width                       # 0.5 -> 0.9 across `width` months
    f = 1.0 / (1.0 + np.exp(-k * (m - lag)))
    f = np.where(m <= 0.0, 0.0, f)                # nothing before the event
    return f if f.ndim else float(f)


# --- joined impact table ----------------------------------------------------

def impact_table(df: pd.DataFrame) -> pd.DataFrame:
    """impact_links joined to their parent event, with a signed effect column."""
    il = get_impact_links(df).copy()
    ev = get_events(df)[["record_id", "indicator", "category", "observation_date_dt"]]
    ev = ev.rename(columns={"indicator": "event_name", "category": "event_category",
                            "observation_date_dt": "event_date"})
    out = il.merge(ev, left_on="parent_id", right_on="record_id",
                   how="left", suffixes=("", "_ev"))
    out["signed_effect"] = out.apply(signed_effect, axis=1)
    out["lag_months"] = pd.to_numeric(out["lag_months"], errors="coerce").fillna(0)
    out["event_label"] = out["parent_id"] + " · " + out["event_name"].str.slice(0, 34)
    return out


# --- association matrix -----------------------------------------------------

def association_matrix(df: pd.DataFrame, indicators: list[str] | None = None
                       ) -> pd.DataFrame:
    """Event × indicator matrix of signed full effects (%).

    Rows = events, columns = indicators, values = the estimated long-run effect
    of that event on that indicator (positive = raises the indicator). This is
    the core "which events affect which indicators and by how much" deliverable.
    """
    t = impact_table(df)
    if indicators is not None:
        t = t[t["related_indicator"].isin(indicators)]
    mat = t.pivot_table(index="event_label", columns="related_indicator",
                        values="signed_effect", aggfunc="sum")
    # order rows by parent_id (EVT_0001 ..), columns by pillar-ish name
    mat = mat.reindex(sorted(mat.index, key=lambda s: s.split(" · ")[0]))
    return mat


def impact_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Readable per-link summary: event → indicator, direction, magnitude, lag."""
    t = impact_table(df)
    cols = ["parent_id", "event_name", "related_indicator", "relationship_type",
            "impact_direction", "impact_magnitude", "impact_estimate",
            "signed_effect", "lag_months", "evidence_basis", "comparable_country"]
    return t[cols].sort_values(["parent_id", "related_indicator"]).reset_index(drop=True)


# --- projecting an indicator's level ---------------------------------------

def _months_between(a: pd.Timestamp, b: pd.Timestamp) -> float:
    return (b - a).days / 30.4375


def event_contributions(df: pd.DataFrame, indicator_code: str,
                        baseline_date: str, target_date: str) -> pd.DataFrame:
    """Per-event *incremental* multiplicative contribution to ``indicator_code``
    between ``baseline_date`` and ``target_date``.

    contribution_e = signed_e/100 · (f_e(target) − f_e(baseline))
    so an event that had already fully fired before the baseline adds nothing.
    """
    b, tg = pd.Timestamp(baseline_date), pd.Timestamp(target_date)
    t = impact_table(df)
    t = t[t["related_indicator"] == indicator_code].dropna(subset=["event_date"])
    rows = []
    for _, r in t.iterrows():
        f_b = adoption_fraction(_months_between(r.event_date, b), r.lag_months, r.relationship_type)
        f_t = adoption_fraction(_months_between(r.event_date, tg), r.lag_months, r.relationship_type)
        delta = max(f_t - f_b, 0.0)
        rows.append({
            "parent_id": r.parent_id, "event": r.event_name,
            "signed_effect_pct": r.signed_effect,
            "realised_frac": round(f_t, 3), "incremental_frac": round(delta, 3),
            "contribution_pct": round(r.signed_effect * delta, 3),
            "evidence_basis": r.evidence_basis,
        })
    return pd.DataFrame(rows).sort_values("contribution_pct", key=abs, ascending=False)


def predict_level(df: pd.DataFrame, indicator_code: str, baseline_value: float,
                  baseline_date: str, target_date: str, scale: float = 1.0
                  ) -> tuple[float, pd.DataFrame]:
    """Project an indicator's level at ``target_date`` from ``baseline_value``.

    Returns (predicted_value, contributions_table). ``scale`` is an optional
    global calibration multiplier on all event effects (see validation).
    """
    contrib = event_contributions(df, indicator_code, baseline_date, target_date)
    factor = np.prod(1.0 + scale * contrib["contribution_pct"].to_numpy() / 100.0) if len(contrib) else 1.0
    return baseline_value * factor, contrib


def indicator_trajectory(df: pd.DataFrame, indicator_code: str,
                         baseline_value: float, baseline_date: str,
                         dates: pd.DatetimeIndex, scale: float = 1.0) -> pd.Series:
    """Full predicted level path across ``dates`` (multiplicative combination)."""
    vals = [predict_level(df, indicator_code, baseline_value, baseline_date,
                          d.strftime("%Y-%m-%d"), scale=scale)[0] for d in dates]
    return pd.Series(vals, index=dates, name=indicator_code)


# --- validation -------------------------------------------------------------

def validate_case(df: pd.DataFrame, indicator_code: str, baseline_value: float,
                  baseline_date: str, observed_value: float, observed_date: str
                  ) -> dict:
    """Compare predicted vs observed for one indicator; also report the
    full-effect (fully-saturated) prediction and the calibration ``scale`` that
    would close the gap."""
    pred, contrib = predict_level(df, indicator_code, baseline_value,
                                  baseline_date, observed_date)
    # "full effect" = every event fully saturated (ignore ramp timing)
    full_factor = np.prod(1.0 + contrib["signed_effect_pct"].to_numpy() / 100.0) if len(contrib) else 1.0
    full_pred = baseline_value * full_factor
    obs_factor = observed_value / baseline_value
    # scale needed on the time-phased contributions to hit the observed factor
    s = contrib["contribution_pct"].to_numpy() / 100.0
    denom = np.sum(np.log1p(s)) if len(s) and np.all(1 + s > 0) else np.nan
    scale_needed = np.log(obs_factor) / denom if denom and denom != 0 else np.nan
    return {
        "indicator": indicator_code,
        "baseline": baseline_value, "baseline_date": baseline_date,
        "observed": observed_value, "observed_date": observed_date,
        "predicted_timephased": round(pred, 3),
        "predicted_fulleffect": round(full_pred, 3),
        "error_pp": round(pred - observed_value, 3),
        "error_pct": round(100 * (pred - observed_value) / observed_value, 1),
        "scale_needed": round(float(scale_needed), 2) if scale_needed == scale_needed else None,
        "contributions": contrib,
    }


# --- plots ------------------------------------------------------------------

def _save(fig, save):
    if save:
        FIG_DIR.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIG_DIR / save, bbox_inches="tight", dpi=130)


def plot_association_matrix(df: pd.DataFrame, save: str | None = None):
    """Heatmap of the event × indicator association matrix (signed % effect)."""
    mat = association_matrix(df)
    fig, ax = plt.subplots(figsize=(11, 8))
    vmax = np.nanmax(np.abs(mat.values))
    im = ax.imshow(mat.values, cmap="RdBu_r", vmin=-vmax, vmax=vmax, aspect="auto")
    ax.set_xticks(range(mat.shape[1]))
    ax.set_xticklabels(mat.columns, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(mat.shape[0]))
    ax.set_yticklabels(mat.index, fontsize=8)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:+.0f}", ha="center", va="center", fontsize=7.5,
                        color="white" if abs(v) > vmax * 0.55 else "black")
    ax.set_title("Event → Indicator association matrix (estimated % effect)",
                 fontweight="bold")
    cb = fig.colorbar(im, ax=ax, shrink=0.7, pad=0.02)
    cb.set_label("signed effect (% change in indicator)")
    fig.tight_layout()
    _save(fig, save)
    return ax


def plot_effect_curves(df: pd.DataFrame, indicator_code: str,
                       horizon_months: int = 48, save: str | None = None):
    """Each event's realised-effect S-curve for one indicator, and their combined
    multiplicative uplift over a horizon starting at the earliest event."""
    t = impact_table(df)
    t = t[t["related_indicator"] == indicator_code].dropna(subset=["event_date"])
    if t.empty:
        raise ValueError(f"no impact links for {indicator_code}")
    start = t["event_date"].min()
    months = np.arange(0, horizon_months + 1)
    dates = [start + pd.DateOffset(months=int(m)) for m in months]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.2))
    combined = np.ones_like(months, dtype=float)
    for _, r in t.iterrows():
        offset = _months_between(start, r.event_date)
        frac = adoption_fraction(months - offset, r.lag_months, r.relationship_type)
        eff = r.signed_effect / 100.0 * frac
        combined *= (1.0 + eff)
        ax1.plot(months, 100 * eff, lw=2,
                 label=f"{r.parent_id} ({r.signed_effect:+.0f}%, {r.relationship_type}, lag {int(r.lag_months)}m)")
    ax1.axhline(0, color="grey", lw=0.8)
    ax1.set_title(f"Per-event realised effect on {indicator_code}", fontweight="bold")
    ax1.set_xlabel(f"months since first event ({start:%Y-%m})")
    ax1.set_ylabel("effect (% change)")
    ax1.legend(fontsize=7, loc="best")
    ax2.plot(months, 100 * (combined - 1), color=POS, lw=2.6)
    ax2.set_title("Combined multiplicative uplift", fontweight="bold")
    ax2.set_xlabel(f"months since first event ({start:%Y-%m})")
    ax2.set_ylabel("cumulative % change vs baseline")
    ax2.axhline(0, color="grey", lw=0.8)
    fig.tight_layout()
    _save(fig, save)
    return (ax1, ax2)


def plot_validation(result: dict, save: str | None = None):
    """Bar chart: baseline, predicted (time-phased & full), observed."""
    fig, ax = plt.subplots(figsize=(7, 4.2))
    labels = ["baseline\n" + result["baseline_date"][:7],
              "predicted\n(time-phased)", "predicted\n(full effect)",
              "observed\n" + result["observed_date"][:7]]
    vals = [result["baseline"], result["predicted_timephased"],
            result["predicted_fulleffect"], result["observed"]]
    colours = ["#95a5a6", POS, "#7fb3d5", "#27ae60"]
    bars = ax.bar(labels, vals, color=colours)
    ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
    ax.set_ylabel(f"{result['indicator']} (%)")
    ax.set_title(f"Validation: predicted vs observed — {result['indicator']}",
                 fontweight="bold")
    fig.tight_layout()
    _save(fig, save)
    return ax
