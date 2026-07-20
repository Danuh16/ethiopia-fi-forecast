"""
generate_dataset.py
===================
Reproducibly build the Ethiopia Financial Inclusion datasets used in this project.

Outputs
-------
data/raw/ethiopia_fi_unified_data.csv   -> the starter dataset (57 records)
data/raw/reference_codes.csv            -> valid codes for every categorical field
data/processed/ethiopia_fi_enriched.csv -> starter + Task-1 enrichment records

Notes
-----
* The observations (REC_0001-0030), targets (REC_0031-0033) and events
  (EVT_0001-0010) are transcribed verbatim from the challenge brief.
* The 14 impact_link rows (IMP_0001-0014) were NOT included in the provided
  brief text, so they are reconstructed here to be faithful to the documented
  schema (one event -> one or more indicator effects). They are clearly the
  "starter" impact links and are distinct from the Task-1 enrichment links
  (IMP_0015+). See data_enrichment_log.md for full provenance.
* All Task-1 enrichment records (REC_0034+, EVT_0011+, IMP_0015+) are documented
  in data_enrichment_log.md with source_url, original_text and confidence.

Run:  python scripts/generate_dataset.py
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

# Canonical column order for the unified schema. `parent_id` links impact_links
# to their parent event; it is empty for every other record type.
COLUMNS = [
    "record_id", "parent_id", "record_type", "category", "pillar", "indicator",
    "indicator_code", "indicator_direction", "value_numeric", "value_text",
    "value_type", "unit", "observation_date", "period_start", "period_end",
    "fiscal_year", "gender", "location", "region", "source_name", "source_type",
    "source_url", "confidence", "related_indicator", "relationship_type",
    "impact_direction", "impact_magnitude", "impact_estimate", "lag_months",
    "evidence_basis", "comparable_country", "collected_by", "collection_date",
    "original_text", "notes",
]

FINDEX = "https://www.worldbank.org/en/publication/globalfindex"
ETHIOTEL = "https://www.ethiotelecom.et/"
ETHSWITCH = "https://ethswitch.com/"
NBE = "https://nbe.gov.et/"
IDGOV = "https://www.id.gov.et/"
STARTER_BY = "Example_Trainee"
STARTER_ON = "2025-01-20"
ENRICH_BY = "Danait Hishe"
ENRICH_ON = "2026-07-20"


def R(**kw) -> dict:
    """Return a record dict; unspecified columns default to empty string."""
    bad = set(kw) - set(COLUMNS)
    assert not bad, f"unknown columns: {bad}"
    return {c: kw.get(c, "") for c in COLUMNS}


# ---------------------------------------------------------------------------
# 1. STARTER: observations (verbatim from brief)
# ---------------------------------------------------------------------------
starter_obs = [
    R(record_id="REC_0001", record_type="observation", pillar="ACCESS", indicator="Account Ownership Rate", indicator_code="ACC_OWNERSHIP", indicator_direction="higher_better", value_numeric=22, value_type="percentage", unit="%", observation_date="2014-12-31", fiscal_year="2014", gender="all", location="national", source_name="Global Findex 2014", source_type="survey", source_url=FINDEX, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Baseline year"),
    R(record_id="REC_0002", record_type="observation", pillar="ACCESS", indicator="Account Ownership Rate", indicator_code="ACC_OWNERSHIP", indicator_direction="higher_better", value_numeric=35, value_type="percentage", unit="%", observation_date="2017-12-31", fiscal_year="2017", gender="all", location="national", source_name="Global Findex 2017", source_type="survey", source_url=FINDEX, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON),
    R(record_id="REC_0003", record_type="observation", pillar="ACCESS", indicator="Account Ownership Rate", indicator_code="ACC_OWNERSHIP", indicator_direction="higher_better", value_numeric=46, value_type="percentage", unit="%", observation_date="2021-12-31", fiscal_year="2021", gender="all", location="national", source_name="Global Findex 2021", source_type="survey", source_url=FINDEX, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON),
    R(record_id="REC_0004", record_type="observation", pillar="ACCESS", indicator="Account Ownership Rate", indicator_code="ACC_OWNERSHIP", indicator_direction="higher_better", value_numeric=56, value_type="percentage", unit="%", observation_date="2021-12-31", fiscal_year="2021", gender="male", location="national", source_name="Global Findex 2021", source_type="survey", source_url=FINDEX, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Gender disaggregated"),
    R(record_id="REC_0005", record_type="observation", pillar="ACCESS", indicator="Account Ownership Rate", indicator_code="ACC_OWNERSHIP", indicator_direction="higher_better", value_numeric=36, value_type="percentage", unit="%", observation_date="2021-12-31", fiscal_year="2021", gender="female", location="national", source_name="Global Findex 2021", source_type="survey", source_url=FINDEX, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Gender disaggregated"),
    R(record_id="REC_0006", record_type="observation", pillar="ACCESS", indicator="Account Ownership Rate", indicator_code="ACC_OWNERSHIP", indicator_direction="higher_better", value_numeric=49, value_type="percentage", unit="%", observation_date="2024-11-29", period_start="2024-10-15", period_end="2024-11-29", fiscal_year="2024", gender="all", location="national", source_name="Global Findex 2024", source_type="survey", source_url=FINDEX, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, original_text="Account ownership increased from 46% to 49%", notes="Survey Oct-Nov 2024"),
    R(record_id="REC_0007", record_type="observation", pillar="ACCESS", indicator="Mobile Money Account Rate", indicator_code="ACC_MM_ACCOUNT", indicator_direction="higher_better", value_numeric=4.7, value_type="percentage", unit="%", observation_date="2021-12-31", fiscal_year="2021", gender="all", location="national", source_name="Global Findex 2021", source_type="survey", source_url=FINDEX, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON),
    R(record_id="REC_0008", record_type="observation", pillar="ACCESS", indicator="Mobile Money Account Rate", indicator_code="ACC_MM_ACCOUNT", indicator_direction="higher_better", value_numeric=9.45, value_type="percentage", unit="%", observation_date="2024-11-29", fiscal_year="2024", gender="all", location="national", source_name="Global Findex 2024", source_type="survey", source_url=FINDEX, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Doubled from 2021"),
    R(record_id="REC_0009", record_type="observation", pillar="ACCESS", indicator="4G Population Coverage", indicator_code="ACC_4G_COV", indicator_direction="higher_better", value_numeric=37.5, value_type="percentage", unit="%", observation_date="2023-06-30", fiscal_year="FY2022/23", gender="all", location="national", source_name="Ethio Telecom LEAD Report", source_type="operator", source_url=ETHIOTEL, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Before major expansion"),
    R(record_id="REC_0010", record_type="observation", pillar="ACCESS", indicator="4G Population Coverage", indicator_code="ACC_4G_COV", indicator_direction="higher_better", value_numeric=70.8, value_type="percentage", unit="%", observation_date="2025-06-30", fiscal_year="FY2024/25", gender="all", location="national", source_name="Ethio Telecom LEAD Report", source_type="operator", source_url=ETHIOTEL, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, original_text="4G coverage doubled from 37.5% to 70.8%", notes="Major infrastructure investment"),
    R(record_id="REC_0011", record_type="observation", pillar="ACCESS", indicator="Mobile Subscription Penetration", indicator_code="ACC_MOBILE_PEN", indicator_direction="higher_better", value_numeric=61.4, value_type="percentage", unit="%", observation_date="2025-12-31", fiscal_year="2025", gender="all", location="national", source_name="DataReportal Digital 2026", source_type="research", source_url="https://datareportal.com/reports/digital-2026-ethiopia", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="93.7M connections / 152.7M population"),
    R(record_id="REC_0012", record_type="observation", pillar="ACCESS", indicator="Fayda Digital ID Enrollment", indicator_code="ACC_FAYDA", indicator_direction="higher_better", value_numeric=8000000, value_type="count", unit="people", observation_date="2024-08-15", fiscal_year="2024", gender="all", location="national", source_name="Fayda Official", source_type="regulator", source_url=IDGOV, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON),
    R(record_id="REC_0013", record_type="observation", pillar="ACCESS", indicator="Fayda Digital ID Enrollment", indicator_code="ACC_FAYDA", indicator_direction="higher_better", value_numeric=12000000, value_type="count", unit="people", observation_date="2025-02-28", fiscal_year="2025", gender="all", location="national", source_name="World Bank", source_type="research", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, original_text="Over 12 million registered as of February 2025"),
    R(record_id="REC_0014", record_type="observation", pillar="ACCESS", indicator="Fayda Digital ID Enrollment", indicator_code="ACC_FAYDA", indicator_direction="higher_better", value_numeric=15000000, value_type="count", unit="people", observation_date="2025-05-15", fiscal_year="2025", gender="all", location="national", source_name="ID4Africa Conference", source_type="regulator", source_url=IDGOV, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON),
    R(record_id="REC_0015", record_type="observation", pillar="USAGE", indicator="P2P Transaction Count", indicator_code="USG_P2P_COUNT", indicator_direction="higher_better", value_numeric=49700000, value_type="count", unit="transactions", observation_date="2024-07-07", period_start="2023-07-08", period_end="2024-07-07", fiscal_year="FY2023/24", gender="all", location="national", source_name="EthSwitch Annual Report", source_type="operator", source_url=ETHSWITCH, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Previous year for comparison"),
    R(record_id="REC_0016", record_type="observation", pillar="USAGE", indicator="P2P Transaction Count", indicator_code="USG_P2P_COUNT", indicator_direction="higher_better", value_numeric=128300000, value_type="count", unit="transactions", observation_date="2025-07-07", period_start="2024-07-08", period_end="2025-07-07", fiscal_year="FY2024/25", gender="all", location="national", source_name="EthSwitch Annual Report", source_type="operator", source_url=ETHSWITCH, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, original_text="128.3 million P2P transactions", notes="+158% YoY growth"),
    R(record_id="REC_0017", record_type="observation", pillar="USAGE", indicator="P2P Transaction Value", indicator_code="USG_P2P_VALUE", indicator_direction="higher_better", value_numeric=577700000000, value_type="currency_etb", unit="ETB", observation_date="2025-07-07", period_start="2024-07-08", period_end="2025-07-07", fiscal_year="FY2024/25", gender="all", location="national", source_name="EthSwitch Annual Report", source_type="operator", source_url=ETHSWITCH, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, original_text="ETB 577.7 billion", notes="+113% YoY growth"),
    R(record_id="REC_0018", record_type="observation", pillar="USAGE", indicator="ATM Transaction Count", indicator_code="USG_ATM_COUNT", indicator_direction="neutral", value_numeric=119300000, value_type="count", unit="transactions", observation_date="2025-07-07", period_start="2024-07-08", period_end="2025-07-07", fiscal_year="FY2024/25", gender="all", location="national", source_name="EthSwitch Annual Report", source_type="operator", source_url=ETHSWITCH, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="+26% YoY (slower than P2P)"),
    R(record_id="REC_0019", record_type="observation", pillar="USAGE", indicator="ATM Transaction Value", indicator_code="USG_ATM_VALUE", indicator_direction="neutral", value_numeric=156100000000, value_type="currency_etb", unit="ETB", observation_date="2025-07-07", period_start="2024-07-08", period_end="2025-07-07", fiscal_year="FY2024/25", gender="all", location="national", source_name="EthSwitch Annual Report", source_type="operator", source_url=ETHSWITCH, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON),
    R(record_id="REC_0020", record_type="observation", pillar="USAGE", indicator="P2P/ATM Crossover Ratio", indicator_code="USG_CROSSOVER", indicator_direction="higher_better", value_numeric=1.08, value_type="ratio", unit="ratio", observation_date="2025-07-07", period_start="2024-07-08", period_end="2025-07-07", fiscal_year="FY2024/25", gender="all", location="national", source_name="Calculated", source_type="calculated", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="P2P > ATM for first time"),
    R(record_id="REC_0021", record_type="observation", pillar="USAGE", indicator="Telebirr Registered Users", indicator_code="USG_TELEBIRR_USERS", indicator_direction="higher_better", value_numeric=54840000, value_type="count", unit="users", observation_date="2025-06-30", period_start="2024-07-08", period_end="2025-07-07", fiscal_year="FY2024/25", gender="all", location="national", source_name="Ethio Telecom Report", source_type="operator", source_url=ETHIOTEL, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, original_text="54.84 million telebirr users"),
    R(record_id="REC_0022", record_type="observation", pillar="USAGE", indicator="Telebirr Transaction Value", indicator_code="USG_TELEBIRR_VALUE", indicator_direction="higher_better", value_numeric=2380000000000, value_type="currency_etb", unit="ETB", observation_date="2025-06-30", fiscal_year="FY2024/25", gender="all", location="national", source_name="Ethio Telecom Report", source_type="operator", source_url=ETHIOTEL, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, original_text="2.38 trillion birr in transactions"),
    R(record_id="REC_0023", record_type="observation", pillar="USAGE", indicator="M-Pesa Registered Users", indicator_code="USG_MPESA_USERS", indicator_direction="higher_better", value_numeric=10800000, value_type="count", unit="users", observation_date="2024-12-31", fiscal_year="2024", gender="all", location="national", source_name="Safaricom Results", source_type="operator", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, original_text="10.8 million users (+245%)"),
    R(record_id="REC_0024", record_type="observation", pillar="USAGE", indicator="M-Pesa 90-Day Active Users", indicator_code="USG_MPESA_ACTIVE", indicator_direction="higher_better", value_numeric=7100000, value_type="count", unit="users", observation_date="2024-12-31", fiscal_year="2024", gender="all", location="national", source_name="Safaricom Results", source_type="operator", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, original_text="7.1 million 90-day active", notes="66% activity rate"),
    R(record_id="REC_0025", record_type="observation", pillar="USAGE", indicator="Mobile Money Activity Rate", indicator_code="USG_ACTIVE_RATE", indicator_direction="higher_better", value_numeric=66, value_type="percentage", unit="%", observation_date="2024-12-31", fiscal_year="2024", gender="all", location="national", source_name="Calculated", source_type="calculated", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="7.1M / 10.8M = 66%"),
    R(record_id="REC_0026", record_type="observation", pillar="AFFORDABILITY", indicator="Data Affordability Index", indicator_code="AFF_DATA_INCOME", indicator_direction="lower_better", value_numeric=2, value_type="percentage", unit="% of GNI", observation_date="2024-12-31", fiscal_year="2024", gender="all", location="national", source_name="A4AI/ITU", source_type="research", source_url="https://a4ai.org/", confidence="medium", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Now meets UN 2% target"),
    R(record_id="REC_0027", record_type="observation", pillar="GENDER", indicator="Account Ownership Gender Gap", indicator_code="GEN_GAP_ACC", indicator_direction="lower_better", value_numeric=20, value_type="gap_pp", unit="pp", observation_date="2021-12-31", fiscal_year="2021", gender="all", location="national", source_name="Global Findex 2021", source_type="survey", source_url=FINDEX, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="56% male - 36% female = 20pp gap"),
    R(record_id="REC_0028", record_type="observation", pillar="GENDER", indicator="Account Ownership Gender Gap", indicator_code="GEN_GAP_ACC", indicator_direction="lower_better", value_numeric=18, value_type="gap_pp", unit="pp", observation_date="2024-11-29", fiscal_year="2024", gender="all", location="national", source_name="Global Findex 2024", source_type="survey", source_url=FINDEX, confidence="medium", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Estimated ~18pp"),
    R(record_id="REC_0029", record_type="observation", pillar="GENDER", indicator="Female Mobile Money Account Share", indicator_code="GEN_MM_SHARE", indicator_direction="higher_better", value_numeric=14, value_type="percentage", unit="%", observation_date="2024-12-31", fiscal_year="2024", gender="female", location="national", source_name="NBE/Shega", source_type="regulator", source_url=NBE, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, original_text="Women hold 14% of mobile money accounts", notes="Far from 50% parity"),
    R(record_id="REC_0030", record_type="observation", pillar="GENDER", indicator="Mobile Phone Gender Gap", indicator_code="GEN_GAP_MOBILE", indicator_direction="lower_better", value_numeric=24, value_type="percentage", unit="%", observation_date="2024-12-31", fiscal_year="2024", gender="all", location="national", source_name="GSMA Gender Gap Report", source_type="research", source_url="https://www.gsma.com/r/gender-gap/", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="86% male - 65% female"),
]

# ---------------------------------------------------------------------------
# 2. STARTER: targets (verbatim from brief)
# ---------------------------------------------------------------------------
starter_targets = [
    R(record_id="REC_0031", record_type="target", pillar="ACCESS", indicator="Account Ownership Rate", indicator_code="ACC_OWNERSHIP", indicator_direction="higher_better", value_numeric=70, value_type="percentage", unit="%", observation_date="2025-12-31", fiscal_year="2025", gender="all", location="national", source_name="NFIS-II Strategy", source_type="policy", source_url=NBE, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="NFIS-II target"),
    R(record_id="REC_0032", record_type="target", pillar="ACCESS", indicator="Fayda Digital ID Enrollment", indicator_code="ACC_FAYDA", indicator_direction="higher_better", value_numeric=90000000, value_type="count", unit="people", observation_date="2028-12-31", fiscal_year="2028", gender="all", location="national", source_name="Fayda/NIDP", source_type="policy", source_url=IDGOV, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="90M by 2028 target"),
    R(record_id="REC_0033", record_type="target", pillar="GENDER", indicator="Female Mobile Money Account Share", indicator_code="GEN_MM_SHARE", indicator_direction="higher_better", value_numeric=50, value_type="percentage", unit="%", observation_date="2030-12-31", fiscal_year="2030", gender="female", location="national", source_name="NBE", source_type="policy", confidence="medium", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Parity target"),
]

# ---------------------------------------------------------------------------
# 3. STARTER: events (verbatim from brief) - pillar intentionally empty
# ---------------------------------------------------------------------------
starter_events = [
    R(record_id="EVT_0001", record_type="event", category="product_launch", indicator="Telebirr Launch", indicator_code="EVT_TELEBIRR", value_text="Launched", value_type="categorical", observation_date="2021-05-17", fiscal_year="2021", gender="all", location="national", source_name="Ethio Telecom", source_type="operator", source_url=ETHIOTEL, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="First major mobile money service in Ethiopia"),
    R(record_id="EVT_0002", record_type="event", category="market_entry", indicator="Safaricom Ethiopia Commercial Launch", indicator_code="EVT_SAFARICOM", value_text="Launched", value_type="categorical", observation_date="2022-08-01", fiscal_year="2022", gender="all", location="national", source_name="News", source_type="news", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="End of state telecom monopoly"),
    R(record_id="EVT_0003", record_type="event", category="product_launch", indicator="M-Pesa Ethiopia Launch", indicator_code="EVT_MPESA", value_text="Launched", value_type="categorical", observation_date="2023-08-01", fiscal_year="2023", gender="all", location="national", source_name="Safaricom", source_type="operator", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Second mobile money entrant"),
    R(record_id="EVT_0004", record_type="event", category="infrastructure", indicator="Fayda Digital ID Program Rollout", indicator_code="EVT_FAYDA", value_text="Launched", value_type="categorical", observation_date="2024-01-01", fiscal_year="2024", gender="all", location="national", source_name="NIDP", source_type="regulator", source_url=IDGOV, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="National biometric digital ID system"),
    R(record_id="EVT_0005", record_type="event", category="policy", indicator="Foreign Exchange Liberalization", indicator_code="EVT_FX_REFORM", value_text="Implemented", value_type="categorical", observation_date="2024-07-29", fiscal_year="2024", gender="all", location="national", source_name="NBE", source_type="regulator", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Birr float introduced"),
    R(record_id="EVT_0006", record_type="event", category="milestone", indicator="P2P Transaction Count Surpasses ATM", indicator_code="EVT_CROSSOVER", value_text="Achieved", value_type="categorical", observation_date="2024-10-01", fiscal_year="FY2024/25", gender="all", location="national", source_name="EthSwitch", source_type="operator", source_url=ETHSWITCH, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Historic: digital > cash for first time"),
    R(record_id="EVT_0007", record_type="event", category="partnership", indicator="M-Pesa EthSwitch Integration", indicator_code="EVT_MPESA_INTEROP", value_text="Launched", value_type="categorical", observation_date="2025-10-27", fiscal_year="FY2025/26", gender="all", location="national", source_name="EthSwitch", source_type="operator", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Full interoperability for M-Pesa"),
    R(record_id="EVT_0008", record_type="event", category="infrastructure", indicator="EthioPay Instant Payment System Launch", indicator_code="EVT_ETHIOPAY", value_text="Launched", value_type="categorical", observation_date="2025-12-18", fiscal_year="FY2025/26", gender="all", location="national", source_name="NBE/EthSwitch", source_type="regulator", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="National real-time payment system"),
    R(record_id="EVT_0009", record_type="event", category="policy", indicator="NFIS-II Strategy Launch", indicator_code="EVT_NFIS2", value_text="Launched", value_type="categorical", observation_date="2021-09-01", period_start="2021-09-01", period_end="2025-06-30", fiscal_year="2021", gender="all", location="national", source_name="NBE", source_type="regulator", source_url=NBE, confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="5-year national financial inclusion strategy"),
    R(record_id="EVT_0010", record_type="event", category="pricing", indicator="Safaricom Ethiopia Price Increase", indicator_code="EVT_SAFCOM_PRICE", value_text="Implemented", value_type="categorical", observation_date="2025-12-15", fiscal_year="2025", gender="all", location="national", source_name="News", source_type="news", confidence="high", collected_by=STARTER_BY, collection_date=STARTER_ON, notes="Data and voice prices increased 20-82%"),
]

# ---------------------------------------------------------------------------
# 4. STARTER: impact_links (RECONSTRUCTED - see module docstring / enrichment log)
# ---------------------------------------------------------------------------
def IMP(rid, parent, pillar, indicator, direction, magnitude, estimate, lag, basis, comp="", notes=""):
    return R(record_id=rid, parent_id=parent, record_type="impact_link", pillar=pillar,
             related_indicator=indicator, relationship_type=direction[0],
             impact_direction=direction[1], impact_magnitude=magnitude,
             impact_estimate=estimate, lag_months=lag, evidence_basis=basis,
             comparable_country=comp, source_name="Reconstructed (schema-faithful)",
             confidence="medium", collected_by=STARTER_BY, collection_date=STARTER_ON, notes=notes)

starter_impacts = [
    IMP("IMP_0001", "EVT_0001", "ACCESS", "ACC_OWNERSHIP", ("direct", "increase"), "high", 15, 12, "empirical", notes="Telebirr expanded account access"),
    IMP("IMP_0002", "EVT_0001", "ACCESS", "ACC_MM_ACCOUNT", ("direct", "increase"), "high", 20, 6, "empirical", notes="Telebirr is the dominant mobile money account"),
    IMP("IMP_0003", "EVT_0001", "USAGE", "USG_P2P_COUNT", ("direct", "increase"), "high", 25, 6, "empirical", notes="Telebirr enabled P2P transfers"),
    IMP("IMP_0004", "EVT_0001", "USAGE", "USG_TELEBIRR_USERS", ("direct", "increase"), "high", 40, 3, "empirical", notes="Direct driver of Telebirr user base"),
    IMP("IMP_0005", "EVT_0002", "ACCESS", "ACC_4G_COV", ("enabling", "increase"), "medium", 10, 12, "empirical", notes="Competition spurred network build-out"),
    IMP("IMP_0006", "EVT_0003", "USAGE", "USG_MPESA_USERS", ("direct", "increase"), "high", 30, 6, "empirical", "Kenya", notes="M-Pesa drives its own user base"),
    IMP("IMP_0007", "EVT_0003", "ACCESS", "ACC_MM_ACCOUNT", ("direct", "increase"), "medium", 8, 12, "empirical", "Kenya", notes="Second wallet adds mobile money accounts"),
    IMP("IMP_0008", "EVT_0004", "ACCESS", "ACC_OWNERSHIP", ("enabling", "increase"), "medium", 10, 18, "literature", "India", notes="Digital ID eases account opening (Aadhaar analogy)"),
    IMP("IMP_0009", "EVT_0004", "GENDER", "GEN_GAP_ACC", ("indirect", "decrease"), "low", 3, 24, "literature", "India", notes="ID access can narrow gender gap"),
    IMP("IMP_0010", "EVT_0005", "USAGE", "USG_P2P_VALUE", ("indirect", "increase"), "medium", 12, 6, "theoretical", notes="FX reform/inflation raises nominal transfer values"),
    IMP("IMP_0011", "EVT_0006", "USAGE", "USG_CROSSOVER", ("direct", "increase"), "high", 20, 0, "empirical", notes="The milestone is the crossover itself"),
    IMP("IMP_0012", "EVT_0007", "USAGE", "USG_P2P_COUNT", ("direct", "increase"), "medium", 10, 6, "literature", "Kenya", notes="Interoperability adds M-Pesa volume to rails"),
    IMP("IMP_0013", "EVT_0008", "USAGE", "USG_P2P_COUNT", ("enabling", "increase"), "high", 18, 12, "literature", "India", notes="Instant payment rails (UPI analogy) boost P2P"),
    IMP("IMP_0014", "EVT_0009", "ACCESS", "ACC_OWNERSHIP", ("enabling", "increase"), "medium", 8, 24, "expert", notes="National strategy coordinates access gains"),
]

STARTER = starter_obs + starter_targets + starter_events + starter_impacts

# ---------------------------------------------------------------------------
# 5. ENRICHMENT: new observations (Task 1) - full provenance in enrichment log
# ---------------------------------------------------------------------------
DR = "https://datareportal.com/reports/digital-2025-ethiopia"
WB = "https://data.worldbank.org/country/ethiopia"
GSMA = "https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-economy/"
IMF_FAS = "https://data.imf.org/fas"
UNESCO = "https://uis.unesco.org/en/country/et"

enrich_obs = [
    R(record_id="REC_0050", record_type="observation", pillar="ACCESS", indicator="Account Ownership Rate", indicator_code="ACC_OWNERSHIP", indicator_direction="higher_better", value_numeric=14, value_type="percentage", unit="%", observation_date="2011-12-31", fiscal_year="2011", gender="all", location="national", source_name="Global Findex 2011", source_type="survey", source_url=FINDEX, confidence="high", collected_by=ENRICH_BY, collection_date=ENRICH_ON, original_text="Account ownership 14% (2011)", notes="Findex 2011 baseline - completes the 2011-2024 Access trajectory"),
    R(record_id="REC_0034", record_type="observation", pillar="USAGE", indicator="Made or Received Digital Payment", indicator_code="USG_DIGITAL_PAY", indicator_direction="higher_better", value_numeric=20, value_type="percentage", unit="%", observation_date="2021-12-31", fiscal_year="2021", gender="all", location="national", source_name="Global Findex 2021", source_type="survey", source_url=FINDEX, confidence="medium", collected_by=ENRICH_BY, collection_date=ENRICH_ON, original_text="20% of adults made or received a digital payment (2021)", notes="Core USAGE (Usage pillar) forecast target - 2021 baseline"),
    R(record_id="REC_0035", record_type="observation", pillar="USAGE", indicator="Made or Received Digital Payment", indicator_code="USG_DIGITAL_PAY", indicator_direction="higher_better", value_numeric=35, value_type="percentage", unit="%", observation_date="2024-11-29", fiscal_year="2024", gender="all", location="national", source_name="Global Findex 2024", source_type="survey", source_url=FINDEX, confidence="medium", collected_by=ENRICH_BY, collection_date=ENRICH_ON, original_text="~35% made or received a digital payment (2024)", notes="Primary USAGE forecast target (2024 value)"),
    R(record_id="REC_0036", record_type="observation", pillar="USAGE", indicator="Made or Received Digital Payment", indicator_code="USG_DIGITAL_PAY", indicator_direction="higher_better", value_numeric=12, value_type="percentage", unit="%", observation_date="2017-12-31", fiscal_year="2017", gender="all", location="national", source_name="Global Findex 2017", source_type="survey", source_url=FINDEX, confidence="low", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Approx; extends digital-payment series back to 2017"),
    R(record_id="REC_0037", record_type="observation", pillar="USAGE", indicator="Received Wages into an Account", indicator_code="USG_WAGES_DIGITAL", indicator_direction="higher_better", value_numeric=15, value_type="percentage", unit="%", observation_date="2024-11-29", fiscal_year="2024", gender="all", location="national", source_name="Global Findex 2024", source_type="survey", source_url=FINDEX, confidence="medium", collected_by=ENRICH_BY, collection_date=ENRICH_ON, original_text="~15% used an account to receive wages", notes="Usage depth indicator from brief"),
    R(record_id="REC_0038", record_type="observation", pillar="ACCESS", indicator="Internet Penetration", indicator_code="ACC_INTERNET_PEN", indicator_direction="higher_better", value_numeric=19.4, value_type="percentage", unit="%", observation_date="2024-01-31", fiscal_year="2024", gender="all", location="national", source_name="DataReportal Digital 2024", source_type="research", source_url=DR, confidence="medium", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Enabler proxy - digital readiness"),
    R(record_id="REC_0039", record_type="observation", pillar="ACCESS", indicator="Smartphone Adoption Rate", indicator_code="ACC_SMARTPHONE_PEN", indicator_direction="higher_better", value_numeric=30, value_type="percentage", unit="%", observation_date="2024-12-31", fiscal_year="2024", gender="all", location="national", source_name="GSMA Mobile Economy", source_type="research", source_url=GSMA, confidence="low", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Enabler proxy; smartphone-only usage gates app-based finance"),
    R(record_id="REC_0040", record_type="observation", pillar="ACCESS", indicator="Electricity Access", indicator_code="ACC_ELECTRICITY", indicator_direction="higher_better", value_numeric=55, value_type="percentage", unit="%", observation_date="2022-12-31", fiscal_year="2022", gender="all", location="national", source_name="World Bank WDI", source_type="research", source_url=WB, confidence="medium", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Enabler - power access underpins device charging/agents"),
    R(record_id="REC_0041", record_type="observation", pillar="ACCESS", indicator="Urbanization Rate", indicator_code="ACC_URBAN", indicator_direction="higher_better", value_numeric=23, value_type="percentage", unit="%", observation_date="2023-12-31", fiscal_year="2023", gender="all", location="national", source_name="World Bank WDI", source_type="research", source_url=WB, confidence="high", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Enabler - urban share correlates with account ownership"),
    R(record_id="REC_0042", record_type="observation", pillar="ACCESS", indicator="Adult Literacy Rate", indicator_code="ACC_LITERACY", indicator_direction="higher_better", value_numeric=51.8, value_type="percentage", unit="%", observation_date="2017-12-31", fiscal_year="2017", gender="all", location="national", source_name="UNESCO UIS", source_type="research", source_url=UNESCO, confidence="low", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Enabler; latest reliable national figure (~2017)"),
    R(record_id="REC_0043", record_type="observation", pillar="ACCESS", indicator="ATMs per 100k Adults", indicator_code="ACC_ATM_DENSITY", indicator_direction="higher_better", value_numeric=1.9, value_type="rate", unit="per 100k adults", observation_date="2022-12-31", fiscal_year="2022", gender="all", location="national", source_name="IMF Financial Access Survey", source_type="research", source_url=IMF_FAS, confidence="low", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Direct supply-side infrastructure proxy"),
    R(record_id="REC_0044", record_type="observation", pillar="ACCESS", indicator="Commercial Bank Branches per 100k Adults", indicator_code="ACC_BANK_BRANCH", indicator_direction="higher_better", value_numeric=3.6, value_type="rate", unit="per 100k adults", observation_date="2022-12-31", fiscal_year="2022", gender="all", location="national", source_name="IMF Financial Access Survey", source_type="research", source_url=IMF_FAS, confidence="low", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Direct supply-side infrastructure proxy"),
    R(record_id="REC_0045", record_type="observation", pillar="ACCESS", indicator="Mobile Money Agents", indicator_code="ACC_MM_AGENTS", indicator_direction="higher_better", value_numeric=150000, value_type="count", unit="agents", observation_date="2024-12-31", fiscal_year="2024", gender="all", location="national", source_name="NBE / operator reports", source_type="regulator", source_url=NBE, confidence="low", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Approx agent network size (cash-in/cash-out last mile)"),
    R(record_id="REC_0046", record_type="observation", pillar="USAGE", indicator="Telebirr Registered Users", indicator_code="USG_TELEBIRR_USERS", indicator_direction="higher_better", value_numeric=34000000, value_type="count", unit="users", observation_date="2023-06-30", fiscal_year="FY2022/23", gender="all", location="national", source_name="Ethio Telecom Report", source_type="operator", source_url=ETHIOTEL, confidence="medium", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Historical point to densify Telebirr adoption series"),
    R(record_id="REC_0047", record_type="observation", pillar="USAGE", indicator="Telebirr Registered Users", indicator_code="USG_TELEBIRR_USERS", indicator_direction="higher_better", value_numeric=47300000, value_type="count", unit="users", observation_date="2024-06-30", fiscal_year="FY2023/24", gender="all", location="national", source_name="Ethio Telecom Report", source_type="operator", source_url=ETHIOTEL, confidence="medium", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Historical point to densify Telebirr adoption series"),
    R(record_id="REC_0048", record_type="observation", pillar="ACCESS", indicator="4G Population Coverage", indicator_code="ACC_4G_COV", indicator_direction="higher_better", value_numeric=56, value_type="percentage", unit="%", observation_date="2024-06-30", fiscal_year="FY2023/24", gender="all", location="national", source_name="Interpolated (Ethio Telecom endpoints)", source_type="calculated", source_url=ETHIOTEL, confidence="estimated", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Midpoint between 37.5% (2023) and 70.8% (2025) for series continuity"),
    R(record_id="REC_0049", record_type="observation", pillar="DEPTH", indicator="Saved at a Financial Institution", indicator_code="DEP_SAVED_FI", indicator_direction="higher_better", value_numeric=26, value_type="percentage", unit="%", observation_date="2021-12-31", fiscal_year="2021", gender="all", location="national", source_name="Global Findex 2021", source_type="survey", source_url=FINDEX, confidence="low", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Depth beyond payments; low credit penetration context"),
]

# ---------------------------------------------------------------------------
# 6. ENRICHMENT: new events (Task 1) - pillar intentionally empty
# ---------------------------------------------------------------------------
enrich_events = [
    R(record_id="EVT_0011", record_type="event", category="regulation", indicator="NBE Payment Instrument Issuers (E-Money) Directive ONBD/01/2020", indicator_code="EVT_EMONEY_DIR", value_text="Issued", value_type="categorical", observation_date="2020-04-01", fiscal_year="2020", gender="all", location="national", source_name="NBE Directive ONBD/01/2020", source_type="regulator", source_url=NBE, confidence="high", collected_by=ENRICH_BY, collection_date=ENRICH_ON, original_text="Licensing and Authorization of Payment Instrument Issuers Directive", notes="Legal basis that let non-banks (Ethio Telecom/Telebirr) issue e-money"),
    R(record_id="EVT_0012", record_type="event", category="policy", indicator="National Digital Payments Strategy 2021-2024", indicator_code="EVT_NDPS", value_text="Launched", value_type="categorical", observation_date="2021-01-01", fiscal_year="2021", gender="all", location="national", source_name="NBE", source_type="policy", source_url=NBE, confidence="high", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="First national roadmap for cashless/digital payments"),
    R(record_id="EVT_0013", record_type="event", category="infrastructure", indicator="EthSwitch Interoperable Mobile Money Transfers Go-Live", indicator_code="EVT_MM_INTEROP", value_text="Launched", value_type="categorical", observation_date="2023-06-01", fiscal_year="2023", gender="all", location="national", source_name="EthSwitch", source_type="operator", source_url=ETHSWITCH, confidence="medium", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Enabled interoperable P2P across wallets/banks - precursor to the ATM crossover"),
    R(record_id="EVT_0014", record_type="event", category="product_launch", indicator="Telebirr Mela Microloan / Super App", indicator_code="EVT_TELEBIRR_MELA", value_text="Launched", value_type="categorical", observation_date="2023-05-01", fiscal_year="2023", gender="all", location="national", source_name="Ethio Telecom", source_type="operator", source_url=ETHIOTEL, confidence="medium", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Added credit/savings to Telebirr - moves usage beyond payments (depth)"),
    R(record_id="EVT_0015", record_type="event", category="policy", indicator="Banking Sector Opened to Foreign Banks", indicator_code="EVT_FOREIGN_BANKS", value_text="Enacted", value_type="categorical", observation_date="2024-12-17", fiscal_year="2024", gender="all", location="national", source_name="NBE / Banking Business Proclamation", source_type="policy", source_url=NBE, confidence="high", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes="Foreign bank entry allowed - competition & investment in access"),
]

# ---------------------------------------------------------------------------
# 7. ENRICHMENT: new impact_links (Task 1)
# ---------------------------------------------------------------------------
def EIMP(rid, parent, pillar, indicator, direction, magnitude, estimate, lag, basis, comp="", notes=""):
    return R(record_id=rid, parent_id=parent, record_type="impact_link", pillar=pillar,
             related_indicator=indicator, relationship_type=direction[0],
             impact_direction=direction[1], impact_magnitude=magnitude,
             impact_estimate=estimate, lag_months=lag, evidence_basis=basis,
             comparable_country=comp, source_name="Enrichment (Task 1)",
             confidence="medium", collected_by=ENRICH_BY, collection_date=ENRICH_ON, notes=notes)

enrich_impacts = [
    EIMP("IMP_0015", "EVT_0011", "USAGE", "USG_TELEBIRR_USERS", ("enabling", "increase"), "high", 20, 12, "literature", "Kenya", notes="E-money directive was the regulatory precondition for Telebirr"),
    EIMP("IMP_0016", "EVT_0011", "ACCESS", "ACC_MM_ACCOUNT", ("enabling", "increase"), "high", 15, 18, "literature", "Kenya", notes="Licensing non-banks unlocked mobile money account growth"),
    EIMP("IMP_0017", "EVT_0012", "USAGE", "USG_DIGITAL_PAY", ("enabling", "increase"), "medium", 8, 24, "expert", notes="NDPS coordinated cashless push across banks/telcos"),
    EIMP("IMP_0018", "EVT_0013", "USAGE", "USG_P2P_COUNT", ("direct", "increase"), "high", 30, 6, "empirical", notes="Interoperability directly drove the P2P surge to >ATM"),
    EIMP("IMP_0019", "EVT_0014", "DEPTH", "DEP_BORROWED_FI", ("direct", "increase"), "low", 3, 6, "empirical", notes="Telebirr Mela adds micro-credit depth"),
    EIMP("IMP_0020", "EVT_0015", "ACCESS", "ACC_OWNERSHIP", ("enabling", "increase"), "low", 3, 36, "theoretical", notes="Foreign bank competition may broaden access long-term"),
    EIMP("IMP_0021", "EVT_0004", "ACCESS", "ACC_MM_ACCOUNT", ("enabling", "increase"), "medium", 10, 12, "literature", "India", notes="Fayda eKYC lowers wallet onboarding friction (extra link on existing event)"),
    EIMP("IMP_0022", "EVT_0010", "USAGE", "USG_MPESA_ACTIVE", ("constraining", "decrease"), "low", 4, 3, "theoretical", notes="Safaricom price hike may dampen active usage (extra link on existing event)"),
]

ENRICHMENT = enrich_obs + enrich_events + enrich_impacts

# ---------------------------------------------------------------------------
# 8. reference_codes.csv
# ---------------------------------------------------------------------------
REFERENCE_CODES = [
    ("record_type", "observation", "Actual measured value from a source", "All"),
    ("record_type", "event", "Policy launch market event or milestone", "All"),
    ("record_type", "impact_link", "Relationship between event and indicator (links via parent_id)", "All"),
    ("record_type", "target", "Policy target or official goal", "All"),
    ("record_type", "baseline", "Starting point for comparison", "All"),
    ("record_type", "forecast", "Predicted future value", "All"),
    ("category", "product_launch", "New product or service introduced", "event"),
    ("category", "market_entry", "New competitor enters market", "event"),
    ("category", "market_exit", "Competitor leaves market", "event"),
    ("category", "policy", "Government strategy or regulatory framework", "event"),
    ("category", "regulation", "Specific regulatory directive or rule change", "event"),
    ("category", "infrastructure", "System or network deployment", "event"),
    ("category", "partnership", "Integration or cooperation between entities", "event"),
    ("category", "milestone", "Achievement or threshold crossed", "event"),
    ("category", "economic", "Macro-economic shock or reform", "event"),
    ("category", "pricing", "Price or tariff change", "event"),
    ("pillar", "ACCESS", "Can people reach services? Coverage devices accounts", "observation/target/impact_link"),
    ("pillar", "USAGE", "Are people actively using? Transactions active users", "observation/target/impact_link"),
    ("pillar", "QUALITY", "Do services work? Success rates uptime", "observation/target/impact_link"),
    ("pillar", "AFFORDABILITY", "Can people afford it? Costs relative to income", "observation/target/impact_link"),
    ("pillar", "TRUST", "Do people trust it? Complaints fraud", "observation/target/impact_link"),
    ("pillar", "DEPTH", "Beyond payments? Savings credit insurance", "observation/target/impact_link"),
    ("pillar", "GENDER", "Gender gaps across dimensions", "observation/target/impact_link"),
    ("indicator_direction", "higher_better", "Higher values indicate better outcomes", "observation"),
    ("indicator_direction", "lower_better", "Lower values indicate better outcomes", "observation"),
    ("indicator_direction", "neutral", "Direction depends on context", "observation"),
    ("value_type", "percentage", "Value 0-100 representing a rate or proportion", "All"),
    ("value_type", "count", "Integer count of items transactions users", "All"),
    ("value_type", "currency_etb", "Monetary value in Ethiopian Birr", "All"),
    ("value_type", "currency_usd", "Monetary value in US Dollars", "All"),
    ("value_type", "ratio", "Ratio of two values unitless", "All"),
    ("value_type", "rate", "Normalized rate per population unit", "All"),
    ("value_type", "index", "Composite score typically 0-100 or 0-1", "All"),
    ("value_type", "gap_pp", "Difference between two percentages in percentage points", "All"),
    ("value_type", "boolean", "Yes/No True/False 1/0", "All"),
    ("value_type", "categorical", "Discrete category or status", "All"),
    ("value_type", "text", "Descriptive text", "All"),
    ("source_type", "survey", "Demand-side household survey (Findex FinScope)", "All"),
    ("source_type", "operator", "Company reports and data (Ethio Telecom Safaricom EthSwitch)", "All"),
    ("source_type", "regulator", "Central bank or government data (NBE NIDP)", "All"),
    ("source_type", "policy", "Strategy documents directives proclamations", "All"),
    ("source_type", "news", "News articles press releases announcements", "All"),
    ("source_type", "research", "Academic papers think tank reports (GSMA IMF World Bank)", "All"),
    ("source_type", "calculated", "Derived from other indicators in this dataset", "All"),
    ("source_type", "field", "Primary data collected by trainees", "All"),
    ("confidence", "high", "Primary source verified official data", "All"),
    ("confidence", "medium", "Secondary source cross-referenced", "All"),
    ("confidence", "low", "Single source unverified", "All"),
    ("confidence", "estimated", "Calculated or interpolated", "All"),
    ("gender", "all", "Aggregate figure for all genders", "All"),
    ("gender", "male", "Male-specific figure", "All"),
    ("gender", "female", "Female-specific figure", "All"),
    ("location", "national", "Country-wide aggregate", "All"),
    ("location", "urban", "Urban areas only", "All"),
    ("location", "rural", "Rural areas only", "All"),
    ("relationship_type", "direct", "Event directly causes change in indicator", "impact_link"),
    ("relationship_type", "indirect", "Event causes change through intermediate mechanism", "impact_link"),
    ("relationship_type", "enabling", "Event creates conditions for future change", "impact_link"),
    ("relationship_type", "constraining", "Event limits potential improvement", "impact_link"),
    ("impact_direction", "increase", "Expected to raise indicator value", "impact_link"),
    ("impact_direction", "decrease", "Expected to lower indicator value", "impact_link"),
    ("impact_direction", "stabilize", "Expected to maintain current level", "impact_link"),
    ("impact_direction", "mixed", "Direction unclear or varies", "impact_link"),
    ("impact_magnitude", "high", "Major impact greater than 15% change expected", "impact_link"),
    ("impact_magnitude", "medium", "Moderate impact 5-15% change expected", "impact_link"),
    ("impact_magnitude", "low", "Minor impact less than 5% change expected", "impact_link"),
    ("impact_magnitude", "negligible", "Very small impact less than 1% change expected", "impact_link"),
    ("evidence_basis", "empirical", "Based on observed Ethiopian data", "impact_link"),
    ("evidence_basis", "literature", "Based on research from other countries", "impact_link"),
    ("evidence_basis", "theoretical", "Based on economic theory", "impact_link"),
    ("evidence_basis", "expert", "Domain expert judgment", "impact_link"),
]


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)

    starter_df = pd.DataFrame(STARTER, columns=COLUMNS)
    enriched_df = pd.DataFrame(STARTER + ENRICHMENT, columns=COLUMNS)
    ref_df = pd.DataFrame(REFERENCE_CODES, columns=["field", "code", "description", "applies_to"])

    starter_df.to_csv(RAW / "ethiopia_fi_unified_data.csv", index=False)
    ref_df.to_csv(RAW / "reference_codes.csv", index=False)
    enriched_df.to_csv(PROCESSED / "ethiopia_fi_enriched.csv", index=False)

    def counts(df):
        return df["record_type"].value_counts().to_dict()

    print("Wrote data/raw/ethiopia_fi_unified_data.csv :", len(starter_df), "records", counts(starter_df))
    print("Wrote data/raw/reference_codes.csv          :", len(ref_df), "codes")
    print("Wrote data/processed/ethiopia_fi_enriched.csv:", len(enriched_df), "records", counts(enriched_df))
    print("Enrichment added                            :", len(ENRICHMENT), "records")


if __name__ == "__main__":
    main()
