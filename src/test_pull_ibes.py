"""Checks on the cached I/B/E/S snapshots (needs the WRDS pull)."""

import pytest
from pull_ibes import OUTPUT_FILE, load_ibes_quarterly
from tolerances import MAX_SHARE_REMOVED


@pytest.fixture(scope="module")
def snapshots():
    """The cached pull; skips until `doit pull_ibes` has run."""
    if not OUTPUT_FILE.exists():
        pytest.skip("ibes_statsum_quarterly.parquet not pulled yet")
    return load_ibes_quarterly()


@pytest.mark.wrds
def test_one_row_per_firm_quarter_snapshot(snapshots):
    """A firm-quarter has one row per snapshot date and actual currency, so merges cannot duplicate.

    Some ADRs carry two actuals on the same snapshot that differ only in currency (USD or local).
    """
    keys = ["ticker", "fpedats", "statpers", "curr_act"]
    assert not snapshots.duplicated(keys).any()


@pytest.mark.wrds
def test_most_firm_quarters_have_a_consensus_before_announcement(snapshots):
    """Surprise needs a consensus formed strictly before the announcement date."""
    keys = ["ticker", "fpedats"]
    prior = snapshots[snapshots["statpers"] < snapshots["anndats_act"]]
    share = len(prior.drop_duplicates(keys)) / len(snapshots.drop_duplicates(keys))
    assert share >= 1 - MAX_SHARE_REMOVED["no_consensus"]
