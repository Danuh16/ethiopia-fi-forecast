"""
forecast.py
===========
Task 4 — Forecasting Access & Usage (2025–2027).

Forecasts the two headline financial-inclusion pillars:
  * ACC_OWNERSHIP  — Account Ownership Rate (Access)
  * USG_DIGITAL_PAY — Made/Received a Digital Payment (Usage)

The data is *very* sparse (4 Findex points for Access, 3 for Usage over 2014–2024),
so the emphasis is on **transparent, parsimonious** models with **honest uncertainty**
rather than high-parameter fits. Three layers, following the Task-3 recommendation to
use events as a *driver overlay on top of a base trend*:

  1. Trend regression        — linear, log-linear (exponential) and logistic (saturating)
  2. Event-augmented         — trend × incremental post-2024 event uplift (src.impact_model)
  3. Scenario analysis       — pessimistic / base / optimistic, each a documented recipe

Uncertainty is reported two ways: (a) regression **prediction intervals** (t-based, tiny
n → deliberately wide) and (b) the **scenario range**.

Depends only on ``src.data_loader`` and ``src.impact_model`` (both on main).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import optimize, stats

from src.data_loader import get_observations
import src.impact_model as im

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "reports" / "figures"

TARGETS = {
    "ACC_OWNERSHIP": "Account Ownership Rate (Access)",
    "USG_DIGITAL_PAY": "Made/Received Digital Payment (Usage)",
}
FORECAST_YEARS = [2025, 2026, 2027]
LAST_OBS_YEAR = 2024

# Colours
C_HIST, C_BASE, C_OPT, C_PESS, C_TGT = "#1b3a5b", "#1b6ca8", "#27ae60", "#c0392b", "#e9a13b"


# --- data -------------------------------------------------------------------

def annual_series(df: pd.DataFrame, code: str) -> pd.Series:
    """National, gender='all' observations for ``code`` as year -> value."""
    o = get_observations(df)
    o = o[(o.indicator_code == code) & (o.gender == "all") & (o.location == "national")]
    o = o.assign(year=o["observation_date_dt"].dt.year)
    return o.groupby("year")["value_numeric"].mean().sort_index()


# --- trend models -----------------------------------------------------------

def _lin_pi(x, y, x0, alpha=0.05):
    """OLS fit of y~x with prediction interval at points x0 (t-based, small n)."""
    x, y, x0 = np.asarray(x, float), np.asarray(y, float), np.asarray(x0, float)
    n = len(x)
    b, a = np.polyfit(x, y, 1)                 # slope, intercept
    yhat = a + b * x
    dof = max(n - 2, 1)
    s2 = np.sum((y - yhat) ** 2) / dof
    xbar = x.mean()
    Sxx = np.sum((x - xbar) ** 2)
    y0 = a + b * x0
    se = np.sqrt(s2 * (1 + 1 / n + (x0 - xbar) ** 2 / Sxx))
    t = stats.t.ppf(1 - alpha / 2, dof)
    return y0, y0 - t * se, y0 + t * se, (a, b)


def _logit(p):
    """% (0-100) -> log-odds, clipped off the exact bounds for numerical safety."""
    p = np.clip(np.asarray(p, float) / 100.0, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def _expit(z):
    """log-odds -> % (0-100)."""
    return 100.0 / (1.0 + np.exp(-np.asarray(z, float)))


def rate_pi(series: pd.Series, years=FORECAST_YEARS, center=None,
            alpha=0.05) -> pd.DataFrame:
    """Bounded 95% prediction interval for a rate that lives in [0, 100].

    The OLS prediction-interval half-width is computed in **logit (log-odds)
    space**, so back-transforming keeps the band inside [0, 100] and lets it be
    asymmetric near the bounds. A raw-percentage interval instead spills past
    0/100 for very sparse series — Usage has only n=3 points (dof=1, t≈12.7), so
    its raw 95% PI is ±77pp and clamps to a useless flat 0–100 band. In logit
    space the band stays deliberately wide for tiny n (honest about the data)
    but is never degenerate.

    ``center`` (year->value of the displayed trend line) recentres the band on
    that line so it brackets the plotted forecast; without it the logit-linear
    fit's own mean is used. The point forecast (``mean``) is unaffected.
    """
    x = np.asarray(series.index, float)
    z = _logit(series.values)
    b, a = np.polyfit(x, z, 1)
    zhat = a + b * x
    n = len(x)
    dof = max(n - 2, 1)
    s2 = np.sum((z - zhat) ** 2) / dof
    xbar = x.mean()
    Sxx = np.sum((x - xbar) ** 2)
    yrs = np.asarray(list(years), float)
    se = np.sqrt(s2 * (1 + 1 / n + (yrs - xbar) ** 2 / Sxx))
    half = stats.t.ppf(1 - alpha / 2, dof) * se
    zc = _logit(center) if center is not None else (a + b * yrs)
    return pd.DataFrame({"lo95": _expit(zc - half), "hi95": _expit(zc + half)},
                        index=list(years))


def linear_forecast(series: pd.Series, years=FORECAST_YEARS) -> pd.DataFrame:
    """Linear trend continuation with a bounded 95% prediction interval.

    The mean is a plain linear-in-time fit; the PI is computed in logit space
    (see ``rate_pi``) so it respects the [0, 100] rate bounds instead of
    clamping flat for sparse series."""
    mean, _, _, (a, b) = _lin_pi(series.index, series.values, years)
    pi = rate_pi(series, years, center=mean)
    return pd.DataFrame({"year": list(years), "mean": mean,
                         "lo95": pi["lo95"].values,
                         "hi95": pi["hi95"].values}).set_index("year")


def loglinear_forecast(series: pd.Series, years=FORECAST_YEARS) -> pd.DataFrame:
    """Exponential trend: mean from log(y)~year; bounded PI via ``rate_pi``."""
    mean_log, _, _, _ = _lin_pi(series.index, np.log(series.values), years)
    mean = np.exp(mean_log)
    pi = rate_pi(series, years, center=mean)
    return pd.DataFrame({"year": list(years), "mean": mean,
                         "lo95": pi["lo95"].values,
                         "hi95": pi["hi95"].values}).set_index("year")


def logistic_forecast(series: pd.Series, years=FORECAST_YEARS,
                      ceiling: float | None = None) -> pd.DataFrame:
    """Saturating logistic trend y = L/(1+exp(-k(t-t0))). ``ceiling`` L is fixed
    (defaults to a plausible cap above the last value); k, t0 fitted. No analytic
    PI for the nonlinear fit — uncertainty is carried by the scenario range."""
    x = np.asarray(series.index, float)
    y = np.asarray(series.values, float)
    L = ceiling if ceiling is not None else min(100.0, max(y[-1] * 1.6, y[-1] + 15))

    def f(t, k, t0):
        return L / (1 + np.exp(-k * (t - t0)))

    try:
        p, _ = optimize.curve_fit(f, x, y, p0=[0.2, x.mean()], maxfev=10000)
        pred = f(np.asarray(years, float), *p)
    except Exception:
        pred = np.full(len(years), y[-1])
    return pd.DataFrame({"year": years, "mean": pred, "ceiling": L}).set_index("year")


# --- event overlay ----------------------------------------------------------

def event_uplift_factor(df: pd.DataFrame, code: str, years=FORECAST_YEARS,
                        base_year: int = LAST_OBS_YEAR, scale: float = 1.0) -> pd.Series:
    """Multiplicative event uplift for ``code`` from `base_year` to each year,
    counting only the *incremental* event effect that materialises after the
    baseline (via src.impact_model). 1.0 = no net event effect."""
    base_date = f"{base_year}-12-31"
    facs = {}
    for yr in years:
        pred, _ = im.predict_level(df, code, baseline_value=1.0,
                                   baseline_date=base_date,
                                   target_date=f"{yr}-12-31", scale=scale)
        facs[yr] = pred          # since baseline_value=1.0, pred == the factor
    return pd.Series(facs, name="event_factor")


def event_augmented(df: pd.DataFrame, code: str, base_trend: pd.Series,
                    years=FORECAST_YEARS, scale: float = 1.0) -> pd.DataFrame:
    """base_trend (year->value) × incremental post-2024 event uplift."""
    fac = event_uplift_factor(df, code, years, scale=scale)
    out = pd.DataFrame({"trend": base_trend.reindex(years).values,
                        "event_factor": fac.values}, index=years)
    out["with_events"] = out["trend"] * out["event_factor"]
    return out


# --- scenarios --------------------------------------------------------------

def build_scenarios(df: pd.DataFrame, code: str, years=FORECAST_YEARS) -> pd.DataFrame:
    """Pessimistic / base / optimistic paths, each a documented recipe combining a
    trend variant with an event-effect scale. Returns year-indexed DataFrame plus a
    ``base_pi`` frame of the base model's prediction interval.

    Scenarios are built so that pessimistic <= base <= optimistic *by construction*:
    the base trend's increment above the last observed value is scaled down/up, and the
    event-effect scale is varied.

      * base        — full-history trend (Access: logistic/saturating; Usage: linear) +
                      base events (scale 1.0)
      * pessimistic — 0.6x of the base trend's increment + weak events (scale 0.5)
                      (adoption stalls, interop milestones under-deliver)
      * optimistic  — 1.4x of the base trend's increment + strong events (scale 1.8,
                      reflecting `high`=">15%" being a floor and the 2025 interoperability
                      milestones landing)
    """
    s = annual_series(df, code)
    last = s.loc[LAST_OBS_YEAR]
    years = list(years)

    # base (pre-event) trend per indicator's dynamics
    if code == "ACC_OWNERSHIP":
        base_trend = logistic_forecast(s, years)["mean"]      # decelerating
    else:
        base_trend = linear_forecast(s, years)["mean"]        # accelerating -> linear

    delta = base_trend - last                                 # increment above last obs
    pess_trend = last + 0.6 * delta
    opt_trend = last + 1.4 * delta

    pess = event_augmented(df, code, pess_trend, years, scale=0.5)["with_events"]
    base = event_augmented(df, code, base_trend, years, scale=1.0)["with_events"]
    opt = event_augmented(df, code, opt_trend, years, scale=1.8)["with_events"]

    out = pd.DataFrame({"pessimistic": pess, "base": base, "optimistic": opt}, index=years)
    out = out.clip(lower=0.0, upper=100.0)                     # rates live in [0, 100]
    # base model's 95% prediction interval, computed in logit space so it is
    # bounded to [0,100] by construction and recentred on the base trend line
    base_pi = rate_pi(s, years, center=base_trend.values)
    out["base_lo95"] = base_pi["lo95"].values
    out["base_hi95"] = base_pi["hi95"].values
    out.attrs["last_obs"] = (LAST_OBS_YEAR, last)
    return out


def logistic_pi_proxy(series: pd.Series, years=FORECAST_YEARS) -> pd.DataFrame:
    """Uncertainty band for the logistic base: the nonlinear fit has no closed-form
    PI, so we borrow the logit-space prediction interval (see ``rate_pi``) and
    recentre it on the logistic mean — a documented approximation that stays
    bounded to [0, 100]."""
    log = logistic_forecast(series, years)["mean"]
    return rate_pi(series, years, center=log.values)


def forecast_table(df: pd.DataFrame, code: str, years=FORECAST_YEARS) -> pd.DataFrame:
    """Tidy forecast table: base + 95% PI + scenarios, per year."""
    sc = build_scenarios(df, code, years)
    tbl = sc[["base", "base_lo95", "base_hi95", "pessimistic", "optimistic"]].copy()
    tbl.columns = ["base", "base_lo95", "base_hi95", "pessimistic", "optimistic"]
    return tbl.round(1)


# --- plotting ---------------------------------------------------------------

def _save(fig, save):
    if save:
        FIG_DIR.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIG_DIR / save, bbox_inches="tight", dpi=130)


def plot_forecast(df: pd.DataFrame, code: str, years=FORECAST_YEARS,
                  target: tuple | None = None, save: str | None = None):
    """History + base forecast with PI band + scenario envelope (fan chart)."""
    s = annual_series(df, code)
    sc = build_scenarios(df, code, years)
    ly, lv = LAST_OBS_YEAR, s.loc[LAST_OBS_YEAR]
    xf = [ly] + list(years)

    def pre(v):  # prepend the last observed point so lines connect to history
        return [lv] + list(v)

    fig, ax = plt.subplots(figsize=(8.4, 5))
    ax.plot(s.index, s.values, "-o", color=C_HIST, lw=2.6, ms=8, label="observed (Findex)", zorder=5)
    # scenario envelope
    ax.fill_between(xf, pre(sc["pessimistic"]), pre(sc["optimistic"]),
                    color=C_BASE, alpha=0.12, label="scenario range (pess–opt)")
    # base 95% PI
    ax.fill_between(xf, pre(sc["base_lo95"]), pre(sc["base_hi95"]),
                    color=C_BASE, alpha=0.22, label="base 95% prediction interval")
    ax.plot(xf, pre(sc["base"]), "-o", color=C_BASE, lw=2.4, ms=6, label="base (trend + events)")
    ax.plot(xf, pre(sc["optimistic"]), "--", color=C_OPT, lw=1.8, label="optimistic")
    ax.plot(xf, pre(sc["pessimistic"]), "--", color=C_PESS, lw=1.8, label="pessimistic")
    if target:
        ax.scatter([target[0]], [target[1]], marker="*", s=340, color=C_TGT,
                   edgecolor="white", zorder=6, label=f"NFIS-II target ({target[1]:.0f}%)")
    ax.axvline(ly, color="grey", ls=":", lw=1)
    ax.set_title(f"Forecast to 2027 — {TARGETS[code]}", fontweight="bold")
    ax.set_xlabel("year"); ax.set_ylabel("% of adults (15+)")
    ax.set_ylim(0, max(75, sc["optimistic"].max() + 8))
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    _save(fig, save)
    return ax


def plot_trend_comparison(df: pd.DataFrame, code: str, years=FORECAST_YEARS,
                          save: str | None = None):
    """Compare the three trend fits (linear / log-linear / logistic) on one axis."""
    s = annual_series(df, code)
    lin = linear_forecast(s, years); llg = loglinear_forecast(s, years)
    lgs = logistic_forecast(s, years)
    xf = [LAST_OBS_YEAR] + list(years); lv = s.loc[LAST_OBS_YEAR]
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.plot(s.index, s.values, "-o", color=C_HIST, lw=2.6, ms=8, label="observed")
    ax.plot(xf, [lv] + list(lin["mean"]), "--s", color="#1b6ca8", label="linear")
    ax.plot(xf, [lv] + list(llg["mean"]), "--^", color="#8e44ad", label="log-linear")
    ax.plot(xf, [lv] + list(lgs["mean"]), "--D", color="#27ae60", label="logistic")
    ax.set_title(f"Trend-model comparison — {code}", fontweight="bold")
    ax.set_xlabel("year"); ax.set_ylabel("% of adults")
    ax.legend(fontsize=8.5); fig.tight_layout()
    _save(fig, save)
    return ax
