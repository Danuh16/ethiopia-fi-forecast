# Forecasting Access & Usage (2025–2027) — Interpretation

**Project:** Forecasting Financial Inclusion in Ethiopia · Selam Analytics
**Task:** 4 — Forecasting
**Code:** `src/forecast.py` (builds on `src/impact_model.py`) · **Notebook:** `notebooks/04_forecasting.ipynb`
**Author:** Danait Hishe

---

## 1. Targets

| Pillar | Indicator | Definition |
|--------|-----------|------------|
| **Access** | `ACC_OWNERSHIP` | % of adults (15+) with an account at a financial institution or mobile-money provider |
| **Usage** | `USG_DIGITAL_PAY` | % of adults who made or received a digital payment |

Observed history (national, all adults):

| Year | Access | Usage |
|------|-------:|------:|
| 2014 | 22% | — |
| 2017 | 35% | 12% |
| 2021 | 46% | 20% |
| 2024 | 49% | 35% |

Access is **decelerating** (only +3pp over 2021–24); Usage is **accelerating** (+15pp over the same window).

---

## 2. Approach

With only **4 Access / 3 Usage** data points, the priority is transparent, parsimonious
models and **honest uncertainty**. Three layers:

1. **Trend regression** — linear, log-linear (exponential) and logistic (saturating).
   Access → **logistic** base (it is approaching a ceiling); Usage → **linear** base with
   log-linear as the bullish variant.
2. **Event-augmented** — the base trend is multiplied by the *incremental* post-2024 event
   uplift from the Task-3 impact model, so events are layered **on top of** the trend and
   history is not double-counted.
3. **Scenario analysis** — pessimistic / base / optimistic, ordered by construction: the
   trend increment above 2024 is scaled **0.6× / 1.0× / 1.4×** and the event scale set to
   **0.5 / 1.0 / 1.8**. The 1.8× optimistic event scale reflects that `magnitude=high` is
   defined as *">15%"* (a floor) and that the 2025 interoperability milestones (EthioPay,
   M-Pesa interop) may land inside the window.

---

## 3. Forecast results

### Access — `ACC_OWNERSHIP` (%)

| Year | Base | 95% PI | Pessimistic | Optimistic |
|------|-----:|:------:|------------:|-----------:|
| 2025 | 57.0 | 33 – 75 | 53.4 | 61.6 |
| 2026 | 61.1 | 34 – 78 | 55.7 | 68.4 |
| 2027 | 64.3 | 35 – 82 | 57.4 | 73.5 |

### Usage — `USG_DIGITAL_PAY` (%)

| Year | Base | 95% PI | Pessimistic | Optimistic |
|------|-----:|:------:|------------:|-----------:|
| 2025 | 36.4 | 0 – 100 | 35.8 | 37.0 |
| 2026 | 39.7 | 0 – 100 | 37.8 | 41.6 |
| 2027 | 42.9 | 0 – 100 | 39.7 | 46.2 |

Figures: `fig17_forecast_access.png`, `fig18_forecast_usage.png` (fan charts);
`fig19/20_trend_compare_*.png` (trend-model comparison).

**What the model predicts (base case, 2027):** Access ≈ **64%**, Usage ≈ **43%**. Access
continues to decelerate as it approaches a ceiling; Usage keeps closing the gap on Access
from its lower base.

**The NFIS-II 70%-by-2025 Access target is missed.** The base case reaches only ~57% in
2025 and ~64% by 2027; even the **optimistic** path hits 70% only around **2027 — roughly
two years late.**

---

## 4. Which events have the largest potential impact?

Incremental event contribution to the **2024→2027** forecast window:

| Indicator | Dominant event(s) | Contribution | Evidence |
|-----------|-------------------|-------------:|----------|
| Access | **Fayda digital ID rollout** | **+7.0pp-equiv** | literature (India Aadhaar) |
| Access | Foreign-bank entry | +1.3 | theoretical |
| Access | NFIS-II tail | +1.1 | expert |
| Access | Telebirr launch | +0.0 (already realised) | empirical |
| Usage | National Digital Payments Strategy | +0.5 | expert |

**Takeaways**

* **Fayda digital ID is the single biggest forecastable lever for Access** — it ramps
  through 2028 and is where policy attention would move the needle most.
* **Telebirr's effect is already in the base** — its incremental future contribution is ~0.
* **Usage has almost no direct-event lift** (only one event links directly to
  `USG_DIGITAL_PAY`). Its growth is essentially trend/organic in this model — a genuine
  data gap, since the real usage drivers (interoperability, P2P rails) are linked in the
  data to *sub-indicators* (`USG_P2P_COUNT`) rather than to the headline usage metric.

---

## 5. Uncertainty & limitations

**Uncertainty is reported two ways** and they disagree in an instructive way:

* **Statistical prediction intervals** are *enormous* — Access ±~25pp, Usage effectively
  0–100% (the Usage model is fitted on **3 points**, leaving 1 residual degree of freedom).
  These are honest but almost uninformative.
* **Scenario ranges** are much tighter (Access ~57–74% by 2027; Usage ~40–46%) because they
  fix the model shape and vary only the drivers. **Treat the scenario range, not the point
  forecast or the raw PI, as the practical answer.**

**Limitations**

1. **Extreme data sparsity** — 3–4 points cannot distinguish linear vs logistic vs
   exponential with any confidence; the choice of base trend is a judgement, not a fit.
2. **Event magnitudes are conservative and largely un-validated** — Task-3 showed the impact
   estimates under-predicted the one testable case (mobile-money accounts), so the base
   event overlay is likely a *lower bound*; hence the wide optimistic event scale.
3. **Usage driver gap** — the headline usage metric has only one direct event link, so the
   event layer barely moves it; usage growth rests on the trend.
4. **Survey timing** — Findex 2024 (Nov 2024) predates the largest interoperability
   milestones (M-Pesa interop Oct 2025, EthioPay Dec 2025), so the *next* survey read could
   jump discontinuously above the base path.
5. **No structural breaks / shocks** — macro instability, FX stress, or conflict could
   invalidate any trend continuation; not modelled.

---

## 6. Recommendations

* **Report the scenario band, lead with the base case, and always show the target gap.**
  The honest headline is "Access ~57–74%, Usage ~40–46% by 2027; the 70% Access target
  slips ~2 years."
* **Prioritise Fayda-linked account opening** — it is the highest-leverage, best-evidenced
  driver in the forecast window for Access.
* **Close the usage-driver data gap** — link interoperability/P2P events to the headline
  `USG_DIGITAL_PAY` metric (or model usage via its P2P sub-indicators) before the next
  forecast round.
* **Re-fit as soon as Findex 2025+ lands** — one more data point will materially tighten
  these intervals and test the event overlay.

---

## 7. Reproducibility

```bash
python scripts/build_forecast_notebook.py     # (re)builds notebooks/04_forecasting.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/04_forecasting.ipynb
```

All forecast figures (`fig17`–`fig20`) are regenerated by the notebook / `src.forecast`
plotting helpers into `reports/figures/`.
