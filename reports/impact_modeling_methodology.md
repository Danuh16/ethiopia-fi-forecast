# Event Impact Modelling — Methodology

**Project:** Forecasting Financial Inclusion in Ethiopia · Selam Analytics
**Task:** 3 — Event Impact Modelling
**Code:** `src/impact_model.py` · **Notebook:** `notebooks/03_impact_modeling.ipynb`
**Author:** Danait Hishe

This document explains how the qualitative `impact_link` records are turned into a
quantitative model, the sources behind every effect estimate, the validation
against historical data, and the assumptions and limitations of the approach.

---

## 1. Objective & inputs

Each `impact_link` row connects an **event** (via `parent_id`) to an **indicator**
it affects and describes that relationship with four fields:

| Field | Meaning | Values |
|-------|---------|--------|
| `impact_direction` | which way the indicator moves | increase / decrease / stabilize / mixed |
| `impact_magnitude` | size band of the change | high `>15%` · medium `5–15%` · low `<5%` · negligible `<1%` |
| `impact_estimate` | **numeric** point estimate (%) within the band | e.g. 20, 8, 3 |
| `lag_months` | time until the effect materialises | 0–36 |
| `evidence_basis` | how the estimate was derived | empirical / literature / theoretical / expert |

The enriched dataset has **22 impact links across 15 events**. The magnitude bands
are relative *percentage changes* in the indicator (per `reference_codes.csv`).

---

## 2. Methodology & functional forms

### 2.1 Effect size (the association value)

For each link we compute a single **signed effect**:

```
signed_effect (%) = sign(impact_direction) × impact_estimate
                    (fallback: mid-point of the magnitude band if estimate missing)
```

`increase → +1`, `decrease → −1`, `stabilize/mixed → 0`. Fallback mid-points:
high = 20, medium = 10, low = 3, negligible = 0.5.

### 2.2 Effects build gradually — a logistic adoption curve

An event's effect is **not** a step change; a launch or policy diffuses over time.
Each event contributes a smooth **logistic S-curve** giving the *fraction of the full
effect realised* `t` months after the event:

```
f(t) = 1 / (1 + exp(−k · (t − lag)))          for t > 0,   f(t)=0 for t ≤ 0
k    = ln(9) / width
width = REL_WIDTH[relationship_type] × max(lag, 1)
```

* `f = 0` before the event, `f = 0.5` exactly at `lag_months`, saturating to `1`.
* `relationship_type` sets how *spread out* the ramp is via `REL_WIDTH`
  (`direct 0.40`, `indirect 0.60`, `enabling 0.80`, `constraining 0.50`):
  **direct** effects land sharply; **enabling** effects ("create conditions for
  future change") diffuse slowly over a longer window.

This answers the two guiding questions directly: effects happen **gradually**, and
their speed depends on the **relationship type** and **lag**.

### 2.3 Combining multiple events

Several events can hit the same indicator. They **compound multiplicatively** on the
indicator level, using the *incremental* realised fraction between a baseline date
`t₀` and the target date `t`:

```
I(t) = I₀ · Π_e ( 1 + s_e · Δf_e )        Δf_e = max( f_e(t) − f_e(t₀), 0 )
```

Using the *increment* `Δf` (not `f` itself) means an event that had already fully
fired before the baseline adds nothing — this avoids double-counting the history
already embedded in `I₀`. Multiplicative (vs additive) combination is the natural
choice for growth-type indicators and keeps effects proportional to the current level.

### 2.4 The association matrix

`association_matrix()` pivots the signed effects into the required **matrix**:

* **Rows** = events (`EVT_0001 …`)
* **Columns** = indicators (`ACC_OWNERSHIP`, `ACC_MM_ACCOUNT`, `USG_DIGITAL_PAY`, …)
* **Values** = signed long-run % effect (positive = raises the indicator)

See `reports/figures/fig14_association_matrix.png`. Reading a column tells you every
event that drives an indicator and their relative pull; reading a row tells you an
event's full footprint (e.g. Telebirr touches four indicators: MM account +20,
ownership +15, P2P count +25, Telebirr users +40).

---

## 3. Sources for the impact estimates

Estimates are graded by `evidence_basis`:

| Basis | Meaning | Example links | Confidence |
|-------|---------|---------------|-----------|
| `empirical` | observed Ethiopian pre/post movement | Telebirr, M-Pesa, EthSwitch interop → MM/P2P | **higher** |
| `literature` | documented impact in a comparable country | E-money directive, Fayda, EthioPay, M-Pesa interop | medium |
| `theoretical` | economic theory, no post data yet | FX liberalisation, foreign-bank opening, Safaricom price hike | lower |
| `expert` | domain-expert judgement | NFIS-II strategy, National Digital Payments Strategy | lower |

### Comparable-country anchors (for thin Ethiopian data)

| Ethiopian event | Analogue | Documented impact used as the anchor |
|---|---|---|
| Telebirr / M-Pesa launch | **Kenya M-Pesa** (2007) | mobile-money account ownership went ~0 → >50% within ~6 years |
| NBE e-money directive ONBD/01/2020 | **Kenya** CBK 2007 approval | non-bank e-money licensing was the precondition for take-off |
| Fayda digital ID | **India Aadhaar + PMJDY** | biometric ID + account push lifted ownership ~35% → 80% (2011–2021) |
| EthioPay instant payments | **India UPI** | instant-payment rails drove order-of-magnitude P2P growth |
| M-Pesa ↔ EthSwitch interoperability | **Kenya** interoperability | interoperability materially raised transaction volumes |

The `comparable_country` column records `Kenya` / `India` on the relevant links, and
per-row `source_url` / `source_name` (in the dataset) carry the specific citation.

---

## 4. Validation — predicted vs observed

**Test case (given in the brief):** Telebirr launched **May 2021**; the mobile-money
**account rate** rose **4.7% (2021) → 9.45% (2024)** — roughly a *doubling* (+101%).

Events the model attributes to `ACC_MM_ACCOUNT`: Telebirr (`+20`, direct, lag 6),
NBE e-money directive (`+15`, enabling, lag 18), M-Pesa (`+8`, direct, lag 12),
Fayda (`+10`, enabling, lag 12).

| Prediction | Value | vs observed 9.45% |
|---|---|---|
| Time-phased (S-curves, Nov-2024) | **5.77%** | −38.9% |
| Full-effect (all events saturated) | **7.71%** | −18.4% |
| Calibrated (`scale ≈ 3.4×`) | **9.08%** | ≈ on target |

**Findings**

* **Sign & ranking: correct.** All four drivers point the right way; Telebirr and the
  e-money directive dominate, which matches the real narrative.
* **Absolute magnitude: under-predicted.** Even fully saturated, the modelled events
  explain only ~+3 pp of the observed +4.75 pp.

**Why the model under-shoots**

1. `impact_magnitude = high` is *">15%"* — an **open-ended lower bound**. A
   network-effects launch like Telebirr plausibly sits far above 20%.
2. The relative-multiplicative form cannot reproduce **organic S-curve growth from a
   low base**; 2021–24 was an explosive-adoption phase (agent roll-out, SIM bundling)
   not reducible to discrete events.
3. The Findex-2024 read (Nov 2024) **pre-dates** the biggest interoperability
   milestones (M-Pesa interop Oct 2025, EthioPay Dec 2025), so later reads should rise.

---

## 5. Refinement of estimates

Two documented adjustments (see notebook §6):

**(a) Lift the *empirical + high* launch effects toward the top of their band.**
`>15%` is a floor and Ethiopian adoption was extreme, so Telebirr→MM `20 → 32` and
e-money→MM `15 → 22`. Refined **full-effect prediction = 8.99%** (−5% vs observed) —
the gap largely closes without distorting the other links.

**(b) Report a calibration `scale` for low-base emerging indicators.** A global
`scale ≈ 3.4×` on the time-phased contributions reproduces the observed level. This
is retained as an explicit, **uncertain** calibration knob rather than baked into the
per-link estimates, because it rests on a single data point.

**Confidence summary**

| What | Confidence |
|---|---|
| Direction (sign) of every effect | **high** |
| Relative ranking of drivers per indicator | **high** |
| Absolute magnitude of empirical launch effects | medium |
| Absolute magnitude of literature/theoretical effects | low |
| Predicted *levels* for low-base indicators | low (needs a trend model) |

We are **confident in sign and ranking, cautious about absolute magnitudes.**

---

## 6. Assumptions & limitations

**Assumptions**

1. `impact_estimate` bands are *relative* % changes in the indicator level.
2. Events act **independently** and their effects **compound** (no interaction terms).
3. `lag_months` = time to **half** the full effect; effects **saturate** (S-curve).
4. Effects are **permanent** once realised (no decay) — reasonable for structural
   inclusion metrics, weaker for hype-driven usage spikes.
5. The `impact_estimate` point values (and reconstructed starter links) are analyst
   judgements, not fitted coefficients.

**Limitations**

* **One clean validation point.** Only mobile-money accounts have a usable pre/post
  pair; every other magnitude is essentially un-tested.
* **Under-prediction on low-base indicators**, as shown above — the relative form
  misses explosive early adoption.
* **Future-dated events** (EthioPay 2025, foreign-bank opening) cannot be validated at
  all yet.
* **First-order only.** The matrix models direct event→indicator effects, not
  organic trend, feedback loops, or macro shocks.

**Recommendation for Task 4 (forecasting).** Use the association matrix as a **driver
overlay on top of a base-trend forecast**, not as a standalone predictor: let the
trend model carry the organic S-curve and let events add/subtract calibrated shocks
with the lags encoded here. Keep the `scale` factor as a tunable, clearly-flagged
uncertainty.

---

## 7. Reproducibility

```bash
python scripts/build_impact_notebook.py     # (re)builds notebooks/03_impact_modeling.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_impact_modeling.ipynb
```

All figures (`fig14`–`fig16`) are regenerated by the notebook / `src.impact_model`
plotting helpers into `reports/figures/`.
