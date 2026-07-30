# Forecasting Financial Inclusion in Ethiopia: Digital Payments Just Overtook Cash — What Happens Next?

*How we turned 86 messy records, 15 policy events and 4 survey points into a forecast, an event-impact model and an interactive dashboard — and what they say about Ethiopia's 70% account-ownership target.*

**Danait Hishe · Selam Analytics · July 2026**

---

## Executive summary

Ethiopia is in the middle of one of Africa's fastest digital-finance transformations. Account ownership more than doubled from **22% (2014) to 49% (2024)**, Telebirr went from launch to **~55 million registered users** in four years, and in FY2024/25 the country crossed a symbolic threshold: **digital P2P transfers overtook ATM cash withdrawals** on the national switch (128.3M vs 119.3M transactions — a crossover ratio of 1.08).

We built a forecasting system for the two headline Findex pillars — **Access** (account ownership) and **Usage** (made/received a digital payment) — for a consortium of development-finance institutions, mobile-money operators and the National Bank of Ethiopia. The headline findings:

- **Base case 2027: Access ≈ 64%, Usage ≈ 43%**, with practical scenario ranges of **57–74%** and **40–46%** respectively.
- **The NFIS-II target of 70% account ownership by 2025 will be missed.** The base case reaches ~57% in 2025; even the optimistic path touches 70% only around **2027 — roughly two years late**. The consortium's 60% threshold is reached around **2026** in the base case.
- **Access is decelerating** (+3pp over 2021–24) **while Usage is accelerating** (+15pp) — the growth story has shifted from opening accounts to using them.
- **The Fayda digital ID rollout is the single largest forecastable lever for Access** (~+7pp-equivalent through 2027–28), far ahead of foreign-bank entry or the NFIS-II tail. Telebirr's boost is already baked into the 2024 baseline.
- With only 3–4 survey points per pillar, statistical prediction intervals are honest but enormous; **the scenario range, not the point forecast, is the practical answer**.

Everything — data pipeline, models, notebooks, dashboard — is reproducible from a single GitHub repository.

---

## The data: one unified schema for observations, events and impacts

Financial-inclusion data is scattered across Findex survey waves, central-bank reports, operator disclosures and telecom statistics — different units, cadences and confidence levels. We packed everything into **one unified table with four record types**:

| `record_type` | What it is | Example |
|---|---|---|
| `observation` | a measured value | Account ownership 49% (Findex 2024) |
| `event` | a policy/launch/milestone | Telebirr launch, May 2021 |
| `impact_link` | event → indicator relationship | Telebirr → +20% mobile-money accounts |
| `target` | an official goal | NFIS-II: 70% ownership |

The key design principle: **events are pillar-neutral**. A policy launch is not pre-assigned to Access or Usage; its effects flow through explicit `impact_link` records carrying direction, magnitude band, a numeric estimate, a lag in months and an evidence basis (empirical / literature / theoretical / expert). This keeps the raw data unbiased and makes every modelling assumption inspectable.

Task 1 enriched the 57-record starter set to **86 records**: a `USG_DIGITAL_PAY` time series (the Usage forecast target), enabler proxies (internet 19.4%, 4G coverage 37.5→70.8%, smartphone adoption, electricity, literacy), supply-side infrastructure (150k mobile-money agents, ATM/branch density), five additional events (NBE e-money directive, EthSwitch interoperability go-live, foreign-bank opening…) and eight additional impact links — every one sourced and confidence-graded in an enrichment log.

**Methodology in three layers:**

1. **Exploratory analysis** of the enriched dataset (Task 1)
2. **Event-impact model** — turning qualitative impact links into quantitative, time-phased effects (Task 3)
3. **Forecasting** — trend regression with the event model layered on top, wrapped in scenarios (Task 4), delivered through a **Streamlit dashboard** (Task 5)

---

## Key insights from exploratory analysis

![Headline pillars](figures/fig1_headline_pillars.png)
*Access more than doubled since 2014, but the growth engine is shifting to Usage.*

**1. Access is decelerating; Usage is accelerating.** Account ownership gained only +3pp between 2021 and 2024 (46→49%), while digital-payment usage jumped +15pp (20→35%). The frontier has moved from *getting* accounts to *using* them.

**2. The cash crossover already happened.** EthSwitch data shows P2P transfers grew **+158% year-on-year** to 128.3M in FY2024/25, overtaking ATM withdrawals (119.3M, +26%). By value the gap is wider: ETB 577.7bn moved P2P against 156.1bn withdrawn at ATMs.

![Adoption](figures/fig4_adoption.png)
*Telebirr reached ~55M registered users in four years; M-Pesa's 7.1M 90-day-active base is still a fraction of its 10.8M registrations.*

**3. Mobile money is the growth engine — but activity lags registration.** The mobile-money account rate doubled (4.7% → 9.45%, 2021–24), yet only ~66% of wallets are active and the headline ownership rate barely moved — many "new" wallets belong to people who already had bank accounts.

**4. The gender gap is closing far too slowly.** The account-ownership gender gap narrowed just 2pp in three years (20pp → 18pp), and women hold only 14% of mobile-money accounts — parity (the NBE's 50% target) is nowhere in sight at this pace.

**5. The enablers are running ahead of inclusion.** 4G population coverage nearly doubled (37.5% → 70.8%, 2023–25) and Fayda digital-ID enrollment reached ~15M on its way to a 90M-by-2028 target — infrastructure capacity is being built faster than financial usage is filling it.

---

## The event-impact model: from qualitative links to quantitative effects

The 22 impact links across 15 events encode *what affects what* — the model's job is to say *how much, and when*.

**Effect size.** Each link becomes a signed effect: `sign(direction) × impact_estimate`, with magnitude-band midpoints as fallback (high = 20%, medium = 10%, low = 3%).

**Effects build gradually.** A launch or policy doesn't move an indicator overnight. Each event contributes a **logistic S-curve** of realised effect over time: zero before the event, 50% at `lag_months`, saturating to 100%. The ramp's width depends on the relationship type — *direct* effects land sharply, *enabling* effects (like a digital-ID system) diffuse over years.

**Effects compound multiplicatively**, using only the *incremental* fraction realised after the baseline date — so an event that fully fired before 2024 (like Telebirr's launch) adds nothing to the forecast window and history is never double-counted.

![Association matrix](figures/fig14_association_matrix.png)
*The event × indicator association matrix: reading a column shows everything that drives an indicator; a row shows an event's full footprint.*

**Validation against the one testable case.** Telebirr launched May 2021; mobile-money accounts doubled (4.7% → 9.45%) by 2024. The model gets the **sign and ranking of every driver right**, but under-predicts the magnitude (time-phased prediction 5.77%, full-effect 7.71% vs observed 9.45%):

![Validation](figures/fig16_validation_mm.png)
*Predicted vs observed for mobile-money accounts: right direction and ranking, conservative magnitude.*

Why the under-shoot? The "high" magnitude band is defined as *">15%"* — an open-ended floor — and a relative-multiplicative model can't reproduce explosive organic adoption from a near-zero base. We documented two refinements (lifting empirical launch effects toward the top of their band closes most of the gap) and kept a global calibration scale as an explicit, uncertain knob. The takeaway carried into forecasting: **treat event effects as a conservative overlay on a base trend, confident in sign and ranking, cautious on magnitude.**

---

## Forecasts: Access and Usage, 2025–2027

With only **4 Access and 3 Usage data points** over 13 years, the priority is parsimonious models and honest uncertainty. Three layers:

1. **Trend regression** — linear, log-linear and logistic fits. Access gets a **logistic (saturating)** base — it is visibly approaching a ceiling; Usage gets a **linear** base with log-linear as the bullish variant.
2. **Event augmentation** — the base trend is multiplied by the incremental post-2024 event uplift from the impact model.
3. **Scenarios** — pessimistic / base / optimistic, built by scaling the trend increment (0.6× / 1.0× / 1.4×) and the event effect (0.5 / 1.0 / 1.8). The wide optimistic event scale reflects the ">15%" floor and the 2025 interoperability milestones (M-Pesa×EthSwitch, EthioPay) landing inside the window.

**Access — account ownership (% of adults):**

| Year | Base | 95% PI | Pessimistic | Optimistic |
|------|-----:|:------:|------------:|-----------:|
| 2025 | 57.0 | 28–78 | 53.4 | 61.6 |
| 2026 | 61.1 | 29–81 | 55.7 | 68.4 |
| 2027 | 64.3 | 29–83 | 57.4 | 73.5 |

**Usage — digital payments (% of adults):**

| Year | Base | 95% PI | Pessimistic | Optimistic |
|------|-----:|:------:|------------:|-----------:|
| 2025 | 36.4 | 4–89 | 35.8 | 37.0 |
| 2026 | 39.7 | 3–92 | 37.8 | 41.6 |
| 2027 | 42.9 | 3–95 | 39.7 | 46.2 |

![Access forecast](figures/fig17_forecast_access.png)
*Access fan chart: the star marks the NFIS-II 70% target — missed by ~2 years even on the optimistic path.*

![Usage forecast](figures/fig18_forecast_usage.png)
*Usage keeps closing the gap on Access from below; its statistical interval is honest but nearly uninformative (fitted on 3 points).*

**Two kinds of uncertainty, deliberately shown side by side.** The regression prediction intervals are computed in **logit (log-odds) space** so they stay bounded to the physical 0–100% range instead of spilling past it — but with only 3–4 points they are still enormous (Access ~28–83%, Usage ~4–95% by 2027) because that is what the data honestly support. The scenario ranges are much tighter (Access 57–74%, Usage 40–46% by 2027) because they fix the model shape and vary only the drivers. **The scenario band is the practical answer; the PI is the health warning.**

**Which events matter most?** Decomposing the 2024→2027 event overlay for Access: **Fayda digital ID ≈ +7.0pp-equivalent** (anchored on India's Aadhaar+PMJDY experience), foreign-bank entry +1.3, NFIS-II tail +1.1, Telebirr ≈ 0 (already realised). Usage has almost no direct event lift — a genuine data gap, since the real usage drivers (interoperability, P2P rails) link to sub-indicators rather than the headline metric. And crucially, Findex 2024 was fielded *before* the October–December 2025 interoperability milestones — the next survey read could jump above every path shown here.

---

## The dashboard: exploring data, impacts and forecasts interactively

Everything above is packaged into a four-page **Streamlit dashboard** (`streamlit run dashboard/app.py`) with six interactive Plotly visualisations and CSV download buttons throughout.

![Dashboard — Overview](figures/dash_overview.png)
*Overview: headline metric cards with trend deltas, the P2P/ATM crossover gauge, and annualised growth-rate highlights across every multi-point indicator.*

**Overview** answers "where does Ethiopia stand?" at a glance — Access 49%, Usage 35%, mobile-money 9%, and the crossover gauge showing 1.08×.

![Dashboard — Trends](figures/dash_trends.png)
*Trends: multi-indicator time series with a date-range slider, hoverable event markers and a channel-comparison view (P2P vs ATM, Telebirr vs M-Pesa).*

**Trends** lets stakeholders overlay any indicators, window the date range, normalise mixed units to an index, and see exactly which policy events sit under every kink in the curves.

![Dashboard — Forecasts](figures/dash_forecasts.png)
*Forecasts: model selector (logistic / linear / log-linear), event-overlay toggle, 95% prediction band, forecast table with download, and projected milestones.*

**Forecasts** exposes the modelling choices instead of hiding them — switch trend models, toggle the event overlay, extend the horizon to 2030, and see which events drive the numbers.

![Dashboard — Inclusion Projections](figures/dash_projections.png)
*Inclusion Projections: scenario selector, both pillars against the 60% consortium and 70% NFIS-II target lines, a progress bullet-gauge, and the consortium's key questions answered inline.*

**Inclusion Projections** is the decision page: pick a scenario, read off when 60% and 70% arrive, and expand the consortium Q&A — with every milestone year computed live from the model, not hard-coded.

---

## Limitations and future work

**Limitations — stated plainly:**

1. **Extreme data sparsity.** 3–4 Findex points cannot statistically distinguish linear from logistic from exponential growth; the base-trend choice is a documented judgement, not a fit.
2. **Event magnitudes are largely unvalidated.** Only one event–indicator pair (Telebirr → mobile-money accounts) has a clean pre/post test, and there the model *under*-predicted — so the event overlay is likely a lower bound.
3. **The Usage driver gap.** The headline usage metric has only one direct event link; its forecast is essentially trend continuation.
4. **Survey-timing blind spot.** Findex 2024 predates the biggest interoperability milestones; the next read could shift discontinuously.
5. **No structural-break modelling.** Macro instability, FX stress or conflict could invalidate any trend continuation — flagged, not modelled.

**Future work:**

- **Re-fit the moment Findex 2025+ lands** — one more point materially tightens every interval and delivers a second validation case for the event model.
- **Model Usage through its sub-indicators** (P2P counts/values, wallet activity) and link the interoperability events to the headline metric.
- **Bayesian treatment of event effects** — the magnitude bands and evidence grades are natural priors; posterior updating would replace the ad-hoc calibration scale.
- **Gender-disaggregated forecasts** — the 18pp gap and the NBE parity target deserve their own model, not a footnote.
- **Automated data refresh** from NBE/EthSwitch releases feeding the dashboard.

---

## Reproducibility

The full project — unified dataset, enrichment log, notebooks (exploration, impact modelling, forecasting), `src/` modules, tests, CI and the dashboard — lives in one repository:

```bash
pip install -r requirements.txt
python scripts/generate_dataset.py      # rebuild all data
python -m pytest tests/ -v              # schema-integrity tests
streamlit run dashboard/app.py          # the dashboard
python scripts/build_final_report.py    # this report as PDF
```

*Danait Hishe — Selam Analytics. Built as part of the 10 Academy AIM programme (Week 11).*
