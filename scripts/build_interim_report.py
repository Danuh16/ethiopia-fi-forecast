"""
build_interim_report.py
=======================
Generates the Task-1 Interim Report as a PDF, together with the supporting EDA
figures it embeds. Run from the repo root:

    python scripts/build_interim_report.py

Outputs:
    reports/figures/*.png        EDA visualisations
    reports/Interim_Report.pdf   the interim report
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Image,
    Table, TableStyle, PageBreak, HRFlowable, KeepTogether,
)

from src.data_loader import (
    load_unified_data, load_enriched_data, get_events, get_impact_links,
    get_observations, indicator_coverage,
)

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "reports" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
PDF_PATH = ROOT / "reports" / "Interim_Report.pdf"

# --- brand palette ---------------------------------------------------------
NAVY = "#1b3a5b"
TEAL = "#2a9d8f"
AMBER = "#e9a13b"
CORAL = "#e76f51"
GREY = "#6c757d"
LIGHT = "#eef2f5"

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "axes.edgecolor": "#888888",
})


def _series(df, code, record_type="observation"):
    s = df[(df.indicator_code == code) & (df.record_type == record_type)].copy()
    s["year"] = s["observation_date_dt"].dt.year + s["observation_date_dt"].dt.dayofyear / 365.0
    return s.sort_values("observation_date_dt")


def _target(df, code):
    t = df[(df.indicator_code == code) & (df.record_type == "target")]
    if len(t):
        r = t.iloc[0]
        return r["observation_date_dt"].year, r["value_numeric"]
    return None


# ---------------------------------------------------------------------------
# Figure builders — each returns the saved path
# ---------------------------------------------------------------------------

def fig_headline(df):
    """Access vs Usage headline trajectories with official targets."""
    acc = _series(df, "ACC_OWNERSHIP")
    acc = acc[acc.gender == "all"]
    usg = _series(df, "USG_DIGITAL_PAY")
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ax.plot(acc.year, acc.value_numeric, "-o", color=NAVY, lw=2.4, ms=7,
            label="Account ownership (Access)")
    ax.plot(usg.year, usg.value_numeric, "-o", color=TEAL, lw=2.4, ms=7,
            label="Made/received digital payment (Usage)")
    # target
    t = _target(df, "ACC_OWNERSHIP")
    if t:
        ax.scatter([t[0]], [t[1]], marker="*", s=320, color=CORAL, zorder=5,
                   edgecolor="white", label="NFIS-II 2025 target (70%)")
        ax.annotate("gap to target", xy=(t[0], t[1]), xytext=(2021.3, 64),
                    color=CORAL, fontsize=9, fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color=CORAL))
    for _, r in acc.iterrows():
        ax.annotate(f"{r.value_numeric:.0f}", (r.year, r.value_numeric),
                    textcoords="offset points", xytext=(0, 8), ha="center",
                    fontsize=8, color=NAVY)
    for _, r in usg.iterrows():
        ax.annotate(f"{r.value_numeric:.0f}", (r.year, r.value_numeric),
                    textcoords="offset points", xytext=(0, -14), ha="center",
                    fontsize=8, color=TEAL)
    ax.set_ylabel("% of adults (15+)")
    ax.set_xlabel("Year")
    ax.set_title("Ethiopia's two headline financial-inclusion pillars, 2014–2025")
    ax.set_ylim(0, 78)
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    fig.tight_layout()
    p = FIG_DIR / "fig1_headline_pillars.png"
    fig.savefig(p); plt.close(fig)
    return p


def fig_enrichment(raw, enr):
    """Starter vs enriched composition by record type."""
    order = ["observation", "impact_link", "event", "target"]
    rc = raw.record_type.value_counts()
    ec = enr.record_type.value_counts()
    raw_v = [rc.get(o, 0) for o in order]
    enr_v = [ec.get(o, 0) for o in order]
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    x = np.arange(len(order))
    w = 0.38
    b1 = ax.bar(x - w / 2, raw_v, w, label=f"Starter (n={len(raw)})", color=GREY)
    b2 = ax.bar(x + w / 2, enr_v, w, label=f"Enriched (n={len(enr)})", color=TEAL)
    for b in (b1, b2):
        ax.bar_label(b, padding=2, fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels([o.replace("_", "\n") for o in order])
    ax.set_ylabel("Number of records")
    ax.set_title("Dataset enrichment: +29 records (57 → 86)")
    ax.legend(frameon=False)
    fig.tight_layout()
    p = FIG_DIR / "fig2_enrichment.png"
    fig.savefig(p); plt.close(fig)
    return p


def fig_gender(df):
    """Gender gap in account ownership."""
    acc = _series(df, "ACC_OWNERSHIP")
    male = acc[acc.gender == "male"]
    female = acc[acc.gender == "female"]
    gap = _series(df, "GEN_GAP_ACC")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.8))
    # left: male vs female 2021
    if len(male) and len(female):
        vals = [male.value_numeric.iloc[0], female.value_numeric.iloc[0]]
        bars = ax1.bar(["Male", "Female"], vals, color=[NAVY, AMBER])
        ax1.bar_label(bars, fmt="%.0f%%", padding=3)
        ax1.set_title("Account ownership by sex, 2021")
        ax1.set_ylabel("% of adults")
        ax1.set_ylim(0, 65)
    # right: gap trend
    ax2.plot(gap.year, gap.value_numeric, "-o", color=CORAL, lw=2.4, ms=8)
    for _, r in gap.iterrows():
        ax2.annotate(f"{r.value_numeric:.0f}pp", (r.year, r.value_numeric),
                     textcoords="offset points", xytext=(0, 8), ha="center",
                     fontsize=9, color=CORAL)
    ax2.set_title("Gender gap in ownership")
    ax2.set_ylabel("percentage points")
    ax2.set_ylim(0, 25)
    ax2.set_xticks([2021, 2024])
    fig.suptitle("A persistent gender gap", fontweight="bold", y=1.02)
    fig.tight_layout()
    p = FIG_DIR / "fig3_gender.png"
    fig.savefig(p, bbox_inches="tight"); plt.close(fig)
    return p


def fig_adoption(df):
    """Rapid rails growth: Telebirr users, MM account rate, Fayda enrolment."""
    tb = _series(df, "USG_TELEBIRR_USERS")
    mm = _series(df, "ACC_MM_ACCOUNT")
    fy = _series(df, "ACC_FAYDA")
    fig, axes = plt.subplots(1, 3, figsize=(7.8, 3.4))
    axes[0].plot(tb.year, tb.value_numeric / 1e6, "-o", color=TEAL, lw=2.2, ms=6)
    axes[0].set_title("Telebirr users (M)")
    axes[0].set_ylim(0, 60)
    axes[1].plot(mm.year, mm.value_numeric, "-o", color=NAVY, lw=2.2, ms=6)
    axes[1].set_title("Mobile-money acct rate (%)")
    axes[1].set_ylim(0, 12)
    axes[2].plot(fy.year, fy.value_numeric / 1e6, "-o", color=AMBER, lw=2.2, ms=6)
    axes[2].set_title("Fayda digital-ID (M)")
    axes[2].set_ylim(0, 18)
    from matplotlib.ticker import MaxNLocator
    for ax in axes:
        ax.set_xlabel("Year")
        ax.margins(x=0.15)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=4))
    fig.suptitle("The digital rails are expanding fast (2021–2025)",
                 fontweight="bold", y=1.03)
    fig.tight_layout()
    p = FIG_DIR / "fig4_adoption.png"
    fig.savefig(p, bbox_inches="tight"); plt.close(fig)
    return p


def fig_impact(df):
    """Event → indicator relationships: pillar × relationship_type heatmap +
    direction split."""
    il = get_impact_links(df)
    piv = pd.crosstab(il.pillar, il.relationship_type)
    rel_order = [c for c in ["direct", "enabling", "indirect", "constraining"]
                 if c in piv.columns]
    piv = piv.reindex(columns=rel_order).reindex(
        index=["ACCESS", "USAGE", "GENDER", "DEPTH"]).fillna(0)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.8, 3.6),
                                   gridspec_kw={"width_ratios": [1.6, 1]})
    im = ax1.imshow(piv.values, cmap="YlGnBu", aspect="auto")
    ax1.set_xticks(range(len(piv.columns)))
    ax1.set_xticklabels(piv.columns, rotation=30, ha="right", fontsize=8.5)
    ax1.set_yticks(range(len(piv.index)))
    ax1.set_yticklabels(piv.index, fontsize=8.5)
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v = int(piv.values[i, j])
            if v:
                ax1.text(j, i, v, ha="center", va="center",
                         color="white" if v > piv.values.max() / 2 else "black",
                         fontweight="bold", fontsize=9)
    ax1.set_title("Impact links: pillar × relationship")
    # direction pie
    dc = il.impact_direction.value_counts()
    ax2.pie(dc.values, labels=[f"{k}\n({v})" for k, v in dc.items()],
            colors=[TEAL, CORAL], autopct="", startangle=90,
            wedgeprops=dict(width=0.45, edgecolor="white"))
    ax2.set_title("Impact direction")
    fig.suptitle("22 event→indicator links skew positive & to Usage/Access",
                 fontweight="bold", y=1.02)
    fig.tight_layout()
    p = FIG_DIR / "fig5_impact_links.png"
    fig.savefig(p, bbox_inches="tight"); plt.close(fig)
    return p


def fig_coverage(df):
    """Data sparsity: points per indicator + confidence mix."""
    cov = indicator_coverage(df).sort_values("n_points")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.8, 4.2),
                                   gridspec_kw={"width_ratios": [1.5, 1]})
    colours = [CORAL if n == 1 else (AMBER if n == 2 else TEAL)
               for n in cov.n_points]
    ax1.barh(cov.indicator_code, cov.n_points, color=colours)
    ax1.set_xlabel("data points in series")
    ax1.set_title("Series length by indicator")
    ax1.tick_params(axis="y", labelsize=6.2)
    ax1.axvline(3, color=GREY, ls="--", lw=1)
    ax1.text(3.1, 0.5, "min. for a trend", color=GREY, fontsize=7.5, rotation=90)
    # confidence mix among observations
    obs = get_observations(df)
    cc = obs.confidence.value_counts().reindex(
        ["high", "medium", "low", "estimated"]).fillna(0)
    cmap = {"high": TEAL, "medium": AMBER, "low": CORAL, "estimated": GREY}
    bars = ax2.bar(cc.index, cc.values, color=[cmap[k] for k in cc.index])
    ax2.bar_label(bars, fmt="%d", padding=2, fontsize=8)
    ax2.set_title("Observation confidence")
    ax2.set_ylabel("# observations")
    ax2.tick_params(axis="x", labelsize=8, rotation=20)
    n1 = int((cov.n_points == 1).sum())
    fig.suptitle(f"Coverage is thin: {n1}/{len(cov)} indicators are single-point",
                 fontweight="bold", y=1.0)
    fig.tight_layout()
    p = FIG_DIR / "fig6_coverage.png"
    fig.savefig(p, bbox_inches="tight"); plt.close(fig)
    return p


# ---------------------------------------------------------------------------
# PDF assembly
# ---------------------------------------------------------------------------

def build_pdf(figs, stats):
    styles = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=styles["Normal"], fontSize=9.5,
                          leading=14, alignment=TA_JUSTIFY, spaceAfter=6)
    h1 = ParagraphStyle("h1", parent=styles["Heading1"], textColor=colors.HexColor(NAVY),
                        fontSize=15, spaceBefore=10, spaceAfter=6)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], textColor=colors.HexColor(TEAL),
                        fontSize=11.5, spaceBefore=8, spaceAfter=4)
    title = ParagraphStyle("title", parent=styles["Title"],
                           textColor=colors.HexColor(NAVY), fontSize=22, leading=26)
    sub = ParagraphStyle("sub", parent=styles["Normal"], fontSize=11,
                         textColor=colors.HexColor(GREY), alignment=TA_CENTER)
    cap = ParagraphStyle("cap", parent=styles["Normal"], fontSize=8,
                         textColor=colors.HexColor(GREY), alignment=TA_CENTER,
                         spaceBefore=2, spaceAfter=10, fontName="Helvetica-Oblique")
    insight = ParagraphStyle("insight", parent=body, leftIndent=8, spaceAfter=4)

    def img(path, w=15.5 * cm):
        ir = plt.imread(str(path))
        h, wd = ir.shape[0], ir.shape[1]
        return Image(str(path), width=w, height=w * h / wd)

    def caption(t):
        return Paragraph(t, cap)

    def bullet(label, txt):
        return Paragraph(f"<b><font color='{NAVY}'>{label}</font></b> &nbsp;{txt}", insight)

    story = []

    # --- header band via page decoration handled in onPage; title block ---
    story.append(Spacer(1, 6))
    story.append(Paragraph("Forecasting Financial Inclusion in Ethiopia", title))
    story.append(Spacer(1, 2))
    story.append(Paragraph("Task&nbsp;1 &mdash; Interim Report: Data Enrichment &amp; Exploratory Analysis", sub))
    story.append(Spacer(1, 6))
    meta = Table([["Prepared by", "Danait Hishe · Selam Analytics"],
                  ["Date", "20 July 2026"],
                  ["Dataset", f"{stats['enr_n']} records (starter {stats['raw_n']} + {stats['add_n']} enrichment)"],
                  ["Scope", "Access (account ownership) & Usage (digital payments), 2014–2025"]],
                 colWidths=[3.2 * cm, 12.3 * cm])
    meta.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor(LIGHT)),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor(NAVY)),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("LINEBELOW", (0, 0), (-1, -2), 0.5, colors.white),
    ]))
    story.append(meta)
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1.2, color=colors.HexColor(TEAL)))

    # --- Executive summary ---
    story.append(Paragraph("Executive summary", h1))
    story.append(Paragraph(
        "Ethiopia's account ownership rose from 22% of adults (2014) to 49% (2024), but momentum has "
        "stalled just as the digital layer accelerates: mobile-money accounts doubled to 9.5%, Telebirr "
        "registered users passed 54&nbsp;million, and digital-payment usage nearly tripled to 35%. The "
        "headline picture is a maturing <b>Access</b> pillar whose 70% NFIS-II 2025 target now looks out "
        "of reach, running alongside a fast-growing but lower-base <b>Usage</b> pillar. This report documents "
        "the 29 enrichment records added to make both pillars forecastable, six EDA findings, the "
        "event&ndash;indicator structure that will feed the driver model, and the data limitations that shape "
        "Task&nbsp;2.", body))

    # --- 1. Enrichment ---
    story.append(Paragraph("1.&nbsp;&nbsp;Data enrichment summary", h1))
    story.append(Paragraph(
        "The starter dataset packs four record types into one unified table &mdash; "
        "<i>observations</i>, <i>events</i>, <i>impact_links</i> and <i>targets</i>. Its critical gap was the "
        "<b>Usage</b> pillar: the forecast target (“made or received a digital payment”) had no time "
        "series at all. Enrichment added 29 records to close that gap and to supply structural drivers.", body))
    cell = ParagraphStyle("cell", parent=body, fontSize=8.2, leading=11,
                          alignment=TA_LEFT, spaceAfter=0)
    hcell = ParagraphStyle("hcell", parent=cell, textColor=colors.white,
                           fontName="Helvetica-Bold")
    etab = Table([
        [Paragraph("Type", hcell), Paragraph("Added", hcell), Paragraph("What &amp; why", hcell)],
        [Paragraph("<b>observation</b>", cell), Paragraph("16", cell),
         Paragraph("A Usage time series (12→20→35%), enabler proxies (internet, smartphone, electricity, "
                   "urbanisation, literacy), supply-side density (ATM/branch/MM-agents), denser Telebirr &amp; 4G "
                   "series, and a savings-depth point.", cell)],
        [Paragraph("<b>event</b>", cell), Paragraph("5", cell),
         Paragraph("NBE e-money directive, National Digital Payments Strategy, EthSwitch interoperability go-live, "
                   "Telebirr Mela super-app, foreign-bank opening.", cell)],
        [Paragraph("<b>impact_link</b>", cell), Paragraph("8", cell),
         Paragraph("New event→indicator links, incl. Fayda eKYC and a rare <b>constraining/decrease</b> link for "
                   "the Safaricom price hike.", cell)],
    ], colWidths=[2.6 * cm, 1.3 * cm, 11.6 * cm])
    etab.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(LIGHT)]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
    ]))
    story.append(etab)
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Every enrichment row is stamped with source URL, confidence and a note on why it matters; figures "
        "tied to a published number are <font color='%s'><b>high/medium</b></font> confidence, approximate or "
        "dated ones <font color='%s'><b>low</b></font>, and the single interpolated 4G point "
        "<b>estimated</b>. Events are deliberately left pillar-neutral &mdash; their effects flow only through "
        "impact_links &mdash; so the data stays unbiased for modelling." % (TEAL, CORAL), body))
    story.append(img(figs["enrich"]))
    story.append(caption("Fig 1 — Enrichment lifted the set from 57 to 86 records, most heavily on the "
                         "observation and impact_link layers."))

    story.append(PageBreak())

    # --- 2. EDA insights ---
    story.append(Paragraph("2.&nbsp;&nbsp;Key insights from exploratory analysis", h1))

    story.append(Paragraph("Insight 1 — Access has doubled since 2014 but stalled, and the 2025 target is out of reach", h2))
    story.append(bullet("", "Account ownership climbed 22% → 35% → 46% → <b>49%</b> (2014–2024), yet added just "
                        "3&nbsp;pp between 2021 and 2024. The NFIS-II target of <b>70% by end-2025</b> would require "
                        "+21&nbsp;pp in a single year &mdash; a discontinuity nothing in the trend supports."))
    story.append(img(figs["headline"]))
    story.append(caption("Fig 2 — The two headline pillars and the NFIS-II 2025 Access target."))

    story.append(Paragraph("Insight 2 — Usage is closing the gap with Access", h2))
    story.append(bullet("", "Digital-payment usage nearly tripled, 12% → 20% → <b>35%</b> (2017–2024), growing far "
                        "faster than account ownership. The Access→Usage gap narrowed from ~23&nbsp;pp to ~14&nbsp;pp: "
                        "Ethiopians who have accounts are increasingly transacting on them, so Usage is the more dynamic "
                        "pillar to forecast."))

    story.append(Paragraph("Insight 3 — The digital rails are expanding explosively", h2))
    story.append(bullet("", "Telebirr registered users grew 34M → 47M → <b>54.8M</b> (2023–2025); mobile-money account "
                        "rate doubled 4.7% → <b>9.5%</b> (2021–2024); and Fayda digital-ID enrolment went 8M → <b>15M</b> "
                        "in nine months, toward a 90M-by-2028 target. These supply-side rails are leading indicators for "
                        "both pillars."))
    story.append(img(figs["adoption"]))
    story.append(caption("Fig 3 — Registration and infrastructure metrics are rising much faster than the "
                         "survey-based headline rates."))

    story.append(PageBreak())

    story.append(Paragraph("Insight 4 — A wide, only slowly-narrowing gender gap", h2))
    story.append(bullet("", "In 2021 male ownership (56%) led female (36%) by <b>20&nbsp;pp</b>; by 2024 the gap had "
                        "narrowed only to <b>18&nbsp;pp</b>. Against a 2030 parity target for female mobile-money share, "
                        "gender is a structural constraint the model must carry, not a rounding effect."))
    story.append(img(figs["gender"]))
    story.append(caption("Fig 4 — Ownership by sex (2021) and the gender-gap trajectory."))

    story.append(Paragraph("Insight 5 — Mobile money has overtaken legacy channels", h2))
    story.append(bullet("", "P2P transaction count surpassed ATM volumes in late-2024 (a logged milestone event), and the "
                        "M-Pesa/Telebirr duopoly now anchors usage. Ethiopia's pattern is P2P-dominant with a low-but-rising "
                        "account base &mdash; the classic mobile-money leapfrog."))

    story.append(Paragraph("Insight 6 — Coverage is thin and uneven", h2))
    story.append(bullet("", f"Of {stats['n_ind']} observation indicators, <b>{stats['n_single']}</b> have only a single data "
                        "point and cannot be trended alone; only the handful of Findex-based series reach 3+ points. "
                        f"{stats['n_lowconf']} of {stats['n_obs']} observations are low/estimated confidence. This directly "
                        "constrains model choice in Task&nbsp;2."))
    story.append(img(figs["coverage"]))
    story.append(caption("Fig 5 — Series length per indicator (red = single-point) and observation-confidence mix."))

    story.append(PageBreak())

    # --- 3. Event-indicator ---
    story.append(Paragraph("3.&nbsp;&nbsp;Preliminary observations on event&ndash;indicator relationships", h1))
    story.append(Paragraph(
        "Events are stored pillar-neutral and connect to indicators through <b>impact_link</b> records "
        "(<font face='Courier'>parent_id</font> → event). The enriched set holds <b>22 links across 15 events</b>. "
        "Early patterns:", body))
    for label, txt in [
        ("Overwhelmingly positive.",
         "20 of 22 links point to an <b>increase</b>; the lone genuine negative is the Safaricom price hike "
         "constraining M-Pesa active users. The reform environment is a tailwind, which risks an optimism bias "
         "the model should not simply extrapolate."),
        ("Concentrated on Usage & Access.",
         "Usage carries 11 links and Access 9, with Gender and Depth one each &mdash; matching where the policy and "
         "product action has been."),
        ("Direct + enabling dominate.",
         "10 links are <i>direct</i> and 9 <i>enabling</i>; only 2 <i>indirect</i> and 1 <i>constraining</i>. High-magnitude "
         "links tend to rest on <i>empirical</i> evidence, uncertain ones on <i>theoretical</i>/<i>expert</i> judgement."),
        ("Lags matter.",
         "Estimated lags span 0–36 months (clustered 6–24). Effects are not instantaneous, so Task&nbsp;2 should test "
         "lead/lag event features rather than contemporaneous dummies."),
        ("Causal chains are visible.",
         "The 2020 NBE e-money directive (a regulatory enabler) precedes the 2021 Telebirr launch, which in turn drives "
         "four downstream indicators &mdash; a clean regulation→product→adoption chain."),
    ]:
        story.append(bullet(label, txt))
    story.append(img(figs["impact"]))
    story.append(caption("Fig 6 — Impact links by pillar × relationship type, and the increase/decrease split."))

    # --- 4. Limitations ---
    story.append(Paragraph("4.&nbsp;&nbsp;Data limitations identified", h1))
    lim = [
        ("Sparse & single-point series", f"{stats['n_single']} of {stats['n_ind']} indicators have one observation; "
         "most enabler proxies are point-in-time snapshots, not series &mdash; unusable for univariate trending."),
        ("Short, irregular headline series", "The core Findex series carry only 3–6 points at uneven intervals "
         "(2014, 2017, 2021, 2024), leaving little to fit or validate a time-series model on."),
        ("Mixed confidence", f"{stats['n_lowconf']} of {stats['n_obs']} observations are low/estimated (e.g. smartphone "
         "adoption, ATM density, the interpolated 4G point); these should be re-verified before final modelling."),
        ("Reconstructed impact_links", "The 14 starter impact_links were not in the provided brief text and were "
         "rebuilt to be schema-faithful (marked <i>medium</i> confidence). Original values would override them."),
        ("Qualitative impact estimates", "Impact magnitudes and lags are analyst/literature judgements, not quantities "
         "estimated from this data &mdash; useful as priors, not as fitted coefficients."),
        ("Definitional ambiguity", "2021 shows three ACC_OWNERSHIP values (46% all / 56% male / 36% female); series must "
         "be filtered by the gender/location split to avoid double-counting."),
        ("Small N & tail-heavy dates", f"Only {stats['enr_n']} records overall, and several observations are dated into "
         "2025, so the very recent trend rests on few, sometimes estimated, points."),
    ]
    ltab_rows = [[Paragraph(f"<b>{a}</b>", body), Paragraph(b, body)] for a, b in lim]
    ltab = Table(ltab_rows, colWidths=[4.3 * cm, 11.2 * cm])
    ltab.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor(LIGHT)]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.HexColor("#dddddd")),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(ltab)
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor(GREY)))
    story.append(Paragraph(
        "<b>Implication for Task&nbsp;2.</b> Thin, irregular series push toward parsimonious, driver-aware models "
        "(e.g. regression on structural enablers with lagged event features and scenario overlays) over "
        "high-parameter pure time-series methods, with confidence-weighting to down-rank low/estimated inputs.",
        ParagraphStyle("impl", parent=body, backColor=colors.HexColor("#fbf4e6"),
                       borderPadding=8, spaceBefore=4)))

    # --- page furniture ---
    def on_page(canvas, doc):
        canvas.saveState()
        # top band
        canvas.setFillColor(colors.HexColor(NAVY))
        canvas.rect(0, A4[1] - 12 * mm, A4[0], 12 * mm, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(15 * mm, A4[1] - 8 * mm, "SELAM ANALYTICS")
        canvas.setFont("Helvetica", 7.5)
        canvas.drawRightString(A4[0] - 15 * mm, A4[1] - 8 * mm,
                               "Ethiopia Financial Inclusion · Task 1 Interim Report")
        # footer
        canvas.setFillColor(colors.HexColor(GREY))
        canvas.setFont("Helvetica", 7.5)
        canvas.drawString(15 * mm, 10 * mm, "Generated by scripts/build_interim_report.py")
        canvas.drawRightString(A4[0] - 15 * mm, 10 * mm, f"Page {doc.page}")
        canvas.setStrokeColor(colors.HexColor("#dddddd"))
        canvas.line(15 * mm, 13 * mm, A4[0] - 15 * mm, 13 * mm)
        canvas.restoreState()

    doc = BaseDocTemplate(str(PDF_PATH), pagesize=A4,
                          leftMargin=15 * mm, rightMargin=15 * mm,
                          topMargin=18 * mm, bottomMargin=16 * mm,
                          title="Ethiopia FI — Task 1 Interim Report",
                          author="Danait Hishe")
    frame = Frame(doc.leftMargin, doc.bottomMargin,
                  doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=on_page)])
    doc.build(story)
    return PDF_PATH


def main():
    raw = load_unified_data()
    enr = load_enriched_data()
    cov = indicator_coverage(enr)
    obs = get_observations(enr)
    stats = {
        "raw_n": len(raw), "enr_n": len(enr), "add_n": len(enr) - len(raw),
        "n_ind": len(cov), "n_single": int((cov.n_points == 1).sum()),
        "n_obs": len(obs),
        "n_lowconf": int(obs.confidence.isin(["low", "estimated"]).sum()),
    }
    figs = {
        "headline": fig_headline(enr),
        "enrich": fig_enrichment(raw, enr),
        "gender": fig_gender(enr),
        "adoption": fig_adoption(enr),
        "impact": fig_impact(enr),
        "coverage": fig_coverage(enr),
    }
    path = build_pdf(figs, stats)
    print("Figures written to", FIG_DIR)
    print("PDF written to", path)


if __name__ == "__main__":
    main()
