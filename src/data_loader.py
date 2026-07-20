"""
data_loader.py
==============
Loading and exploration helpers for the Ethiopia Financial Inclusion unified
dataset. Everything here operates on the single unified schema described in
``data/raw/reference_codes.csv``.

The unified schema packs four record types into one table, distinguished by the
``record_type`` column:

    observation  -> a measured value (has pillar + indicator_code + value_numeric)
    event        -> a policy/launch/milestone (has category, pillar is empty)
    impact_link  -> event -> indicator relationship (has parent_id + pillar)
    target       -> an official goal (has pillar + indicator_code + value_numeric)

Typical use::

    from src.data_loader import load_enriched_data, summarize_records
    df = load_enriched_data()
    print(summarize_records(df))
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd

# Resolve paths relative to the repo root so imports work from anywhere.
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

UNIFIED_PATH = RAW_DIR / "ethiopia_fi_unified_data.csv"
REFERENCE_PATH = RAW_DIR / "reference_codes.csv"
ENRICHED_PATH = PROCESSED_DIR / "ethiopia_fi_enriched.csv"

# Columns that should be parsed as dates when present.
_DATE_COLS = ["observation_date", "period_start", "period_end", "collection_date"]


def _read(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run `python scripts/generate_dataset.py` first."
        )
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    # value_numeric is the one genuinely numeric column; coerce it.
    if "value_numeric" in df.columns:
        df["value_numeric"] = pd.to_numeric(df["value_numeric"], errors="coerce")
    for col in _DATE_COLS:
        if col in df.columns:
            df[col + "_dt"] = pd.to_datetime(df[col], errors="coerce")
    return df


def load_unified_data() -> pd.DataFrame:
    """Load the raw starter dataset (57 records)."""
    return _read(UNIFIED_PATH)


def load_reference_codes() -> pd.DataFrame:
    """Load the reference codes lookup table."""
    return _read(REFERENCE_PATH)


def load_enriched_data() -> pd.DataFrame:
    """Load the enriched dataset (starter + Task-1 additions)."""
    return _read(ENRICHED_PATH)


# --- record-type slices ----------------------------------------------------

def get_observations(df: pd.DataFrame, pillar: str | None = None) -> pd.DataFrame:
    out = df[df["record_type"] == "observation"].copy()
    if pillar is not None:
        out = out[out["pillar"] == pillar]
    return out


def get_events(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["record_type"] == "event"].copy()


def get_impact_links(df: pd.DataFrame, pillar: str | None = None) -> pd.DataFrame:
    out = df[df["record_type"] == "impact_link"].copy()
    if pillar is not None:
        out = out[out["pillar"] == pillar]
    return out


def events_affecting_pillar(df: pd.DataFrame, pillar: str) -> pd.DataFrame:
    """Return events joined to their impact_links for a given pillar.

    Demonstrates the core query pattern: impact_links carry the pillar, and
    ``parent_id`` joins them back to the (pillar-neutral) events.
    """
    impacts = get_impact_links(df, pillar=pillar)
    events = get_events(df)
    return impacts.merge(
        events,
        left_on="parent_id",
        right_on="record_id",
        suffixes=("_impact", "_event"),
        how="left",
    )


# --- summaries -------------------------------------------------------------

def summarize_records(df: pd.DataFrame) -> pd.DataFrame:
    """Counts by record_type, with pillar/confidence breakdown."""
    rows = []
    for rt, grp in df.groupby("record_type"):
        rows.append(
            {
                "record_type": rt,
                "count": len(grp),
                "pillars": ", ".join(sorted(p for p in grp["pillar"].unique() if p)),
                "confidence": dict(grp["confidence"].value_counts()),
            }
        )
    return pd.DataFrame(rows).sort_values("count", ascending=False, ignore_index=True)


def indicator_coverage(df: pd.DataFrame) -> pd.DataFrame:
    """For each observation indicator_code: pillar, n points, year range."""
    obs = get_observations(df)
    rows = []
    for code, grp in obs.groupby("indicator_code"):
        years = grp["observation_date_dt"].dt.year.dropna()
        rows.append(
            {
                "indicator_code": code,
                "indicator": grp["indicator"].iloc[0],
                "pillar": grp["pillar"].iloc[0],
                "n_points": len(grp),
                "first_year": int(years.min()) if len(years) else None,
                "last_year": int(years.max()) if len(years) else None,
            }
        )
    return pd.DataFrame(rows).sort_values(
        ["pillar", "n_points"], ascending=[True, False], ignore_index=True
    )


if __name__ == "__main__":
    raw = load_unified_data()
    enr = load_enriched_data()
    print("RAW starter:", len(raw), "records")
    print(summarize_records(raw).to_string(index=False))
    print("\nENRICHED:", len(enr), "records")
    print(summarize_records(enr).to_string(index=False))
    print("\nIndicator coverage (enriched):")
    print(indicator_coverage(enr).to_string(index=False))
