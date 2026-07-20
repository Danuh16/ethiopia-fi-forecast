# Task 2 — Key EDA Insights

**Project:** Forecasting Financial Inclusion in Ethiopia · Selam Analytics
**Author:** Danait Hishe · **Date:** 2026-07-20
**Source notebook:** `notebooks/02_eda.ipynb` · **Figures:** `reports/figures/`

Ethiopia's two Findex forecast targets behave very differently: **Access**
(account ownership) is decelerating toward saturation, while **Usage** (digital
payments) is accelerating. The insights below unpack why, with supporting evidence.

> Read alongside **Sheet D (Market Nuances)**: P2P is used for commerce (not just
> transfers), mobile-money-*only* users are rare (~0.5%), bank accounts are easily
> accessible, and credit penetration is very low. These shape every interpretation.

---

## Insight 1 — The "+3pp paradox" is mostly a *measurement* story, not a stalling market
**Evidence.** Account ownership rose only **46% → 49% (+3pp)** between 2021 and 2024
(`fig04`), yet operators registered ~**65.6M** wallets by 2025 (Telebirr 54.8M +
M-Pesa 10.8M). Findex counts only ~**6.8M** adults with a mobile-money account
(9.45% of ~72M adults) — a **~9–10× gap** between registrations and demand-side
account holders (`fig08`).

**Why.** (a) Most wallet sign-ups are *existing bank-account owners* — in Ethiopia
bank accounts are easily accessible (Sheet D), so a new wallet rarely creates a
*new* account owner. (b) Multi-SIM / duplicate registrations inflate operator
counts. (c) The 2014–2021 surge already captured the easy-to-reach; the residual
unbanked are rural, female, lower-literacy and off-grid — structurally harder.

**Implication.** Ownership is near a soft ceiling for the current playbook; the
growth engine has shifted from *access* to *usage intensity*.

## Insight 2 — Access is maturing while Usage is accelerating (diverging pillars)
**Evidence.** Account-ownership annualised growth collapsed across intervals —
**+8pp (2011–14) → +13pp (2014–17) → +11pp (2017–21) → +3pp (2021–24)**; CAGR fell
to **~2.1%/yr** (`fig05`). Over the same window Usage climbed: mobile-money account
rate **doubled 4.7% → 9.45%**, digital-payment adoption rose **20% → 35%**, and
EthSwitch P2P grew **+158% YoY** (49.7M → 128.3M transactions), overtaking ATM
withdrawals for the first time (crossover ratio **1.08**) (`fig07`).

**Implication.** Forecasting should treat Access and Usage with *different* models:
Access as a saturating (logistic-like) curve, Usage as an intervention-driven
growth series.

## Insight 3 — Infrastructure appears to *lead* inclusion outcomes
**Evidence.** 4G population coverage nearly doubled (**37.5% → 70.8%**) over
2023–2025 (`fig09`). On the interpolated annual grid, 4G coverage correlates
**0.74** with digital-payment adoption and **0.83** with mobile-money account rate;
mobile-money account rate and digital-payment adoption move almost in lockstep
(**0.95**) (`fig12`).

**Caveat.** With ~5 survey years these are *associations*, not causal estimates —
but the ordering (infrastructure rises, then usage rises) makes 4G/mobile
penetration strong **leading-indicator candidates** for the modelling phase.

## Insight 4 — The gender gap is wide and closing only slowly
**Evidence.** Account-ownership gap was **20pp** in 2021 (male 56% vs female 36%)
and an estimated **~18pp** in 2024 (`fig06`). Women hold only **14%** of
mobile-money accounts, and there is a **24pp** mobile-phone gender gap (86% male vs
65% female). Device access is a binding upstream constraint for women.

**Implication.** Absent gender-targeted interventions, the digital-usage boom risks
*widening* effective inclusion gaps; NBE's 50% female MM-account parity target
(2030) is far off the current trajectory.

## Insight 5 — Registration ≠ activity; the real usage signal is 90-day active + P2P
**Evidence.** M-Pesa reports **10.8M registered but only 7.1M 90-day active (66%)**
(`fig08`). Meanwhile *transactional* usage is unambiguous: P2P value +113% YoY
(ETB 577.7bn), Telebirr moved ETB 2.38tn, and P2P surpassed ATM.

**Implication.** "Registered users" is a misleading KPI. Usage models should anchor
on **active users, transaction counts/values, and Findex digital-payment rate**, not
cumulative registrations.

## Insight 6 — Bank rails still dominate; mobile money is a *usage* layer, not a new-access layer
**Evidence.** Mobile-money-only users are ~0.5% (Sheet D); mobile-money account rate
(9.45%) is small relative to total ownership (49%). The strong MM↔digital-payment
correlation (0.95) with weak MM↔ownership movement (+4.7pp MM vs +3pp ownership)
shows wallets are mostly *layered onto* people who already had accounts.

**Implication.** Digital-payment growth can keep rising even if headline ownership
barely moves — Access and Usage can (and do) decouple.

## Insight 7 — Events cluster right before the Findex 2024 measurement window
**Evidence.** The event timeline (`fig10`, `fig11`) shows the heaviest catalyst
cluster — M-Pesa interop (Oct 2025), EthioPay instant payments (Dec 2025), Safaricom
price hike (Dec 2025) — landing **after** the Findex 2024 survey (Oct–Nov 2024).
The 2024 survey therefore *cannot* reflect the 2025 interoperability step-change.

**Implication.** 2025–2027 forecasts must model these post-survey interventions
explicitly (via impact_links) rather than extrapolating the flat 2021–24 line.

---

## Hypotheses to test in the impact-modelling phase
1. **4G coverage / mobile penetration are leading indicators** of digital-payment
   adoption with a lag (impact_links suggest 6–12 months).
2. **Interoperability events** (EthSwitch 2023, M-Pesa interop 2025, EthioPay 2025)
   produce step-changes in P2P and digital-payment usage.
3. **Account ownership follows a saturating curve** — 2025–2027 gains will be small
   (single-digit pp) absent gender/rural-targeted interventions.
4. **The Telebirr launch (2021) inflected Usage, not Access** — modelling should
   attribute its effect mainly to `USG_*` indicators.
5. **Registration series overstate inclusion** and should be down-weighted vs
   active-user and demand-side (Findex) series.

See `reports/data_quality_assessment.md` for the limitations that bound these claims.
