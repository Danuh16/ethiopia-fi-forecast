"""
Schema-integrity tests for the Ethiopia FI unified dataset.

These guard the invariants that make the unified schema usable for modelling:
  * every record type carries the columns it is supposed to (and only those),
  * events stay pillar-neutral while observations/targets/impact_links do not,
  * every impact_link points at a real parent event,
  * categorical fields only use values defined in reference_codes.csv.
"""
from __future__ import annotations

import pandas as pd
import pytest

from src.data_loader import (
    load_unified_data,
    load_enriched_data,
    load_reference_codes,
    get_events,
    get_impact_links,
    events_affecting_pillar,
)

RAW_EXPECTED = {"observation": 30, "event": 10, "impact_link": 14, "target": 3}


@pytest.fixture(scope="module")
def raw():
    return load_unified_data()


@pytest.fixture(scope="module")
def enriched():
    return load_enriched_data()


@pytest.fixture(scope="module")
def ref():
    return load_reference_codes()


def test_all_datasets_load(raw, enriched, ref):
    assert len(raw) == 57
    assert len(enriched) == 86
    assert len(ref) > 0


def test_raw_record_type_counts(raw):
    assert raw["record_type"].value_counts().to_dict() == RAW_EXPECTED


def test_record_ids_unique(enriched):
    assert enriched["record_id"].is_unique


def test_events_are_pillar_neutral(enriched):
    """Events must NOT be pre-assigned a pillar (key design principle)."""
    events = get_events(enriched)
    assert (events["pillar"] == "").all()
    # ...but they must carry a category.
    assert (events["category"] != "").all()


def test_observations_have_pillar_and_value(enriched):
    obs = enriched[enriched["record_type"] == "observation"]
    assert (obs["pillar"] != "").all()
    assert obs["value_numeric"].notna().all()
    assert (obs["category"] == "").all()  # observations have no category


def test_impact_links_reference_real_events(enriched):
    impacts = get_impact_links(enriched)
    event_ids = set(get_events(enriched)["record_id"])
    assert (impacts["parent_id"] != "").all()
    orphans = set(impacts["parent_id"]) - event_ids
    assert not orphans, f"impact_links with no parent event: {orphans}"


def test_impact_links_have_pillar_and_direction(enriched):
    impacts = get_impact_links(enriched)
    assert (impacts["pillar"] != "").all()
    assert (impacts["impact_direction"] != "").all()
    assert (impacts["related_indicator"] != "").all()


@pytest.mark.parametrize("field", ["record_type", "confidence", "pillar", "category"])
def test_categorical_values_are_valid(enriched, ref, field):
    valid = set(ref[ref["field"] == field]["code"])
    used = {v for v in enriched[field].unique() if v}
    unknown = used - valid
    assert not unknown, f"{field} has values not in reference_codes: {unknown}"


def test_query_pattern_access_events(enriched):
    """The documented ACCESS query must return joined event details."""
    access = events_affecting_pillar(enriched, "ACCESS")
    assert len(access) > 0
    assert access["indicator_event"].notna().all()  # every impact joined an event


def test_enriched_superset_of_raw(raw, enriched):
    assert set(raw["record_id"]).issubset(set(enriched["record_id"]))
