# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.18.1
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # 01. A Tour of the Cleaned Earnings Events
#
# This notebook walks through the dataset that every table in the replication is built from:
# one row per earnings announcement, linking I/B/E/S (consensus and actual EPS), Capital IQ
# (the earnings call and its transcript) and CRSP identifiers. It shows how an announcement
# becomes an event, how many announcements each cleaning step removes, and how quickly
# transcripts become available, which limits what a model could have known before the open.

# %%
import sys
from pathlib import Path

import pandas as pd

# The notebook runs from different folders (src, _output, repo root): find the repo root.
root = next(
    p for p in [Path.cwd(), *Path.cwd().parents] if (p / "src" / "settings.py").exists()
)
sys.path.insert(0, str(root / "src"))

from clean_events import FUNNEL_FILE, OUTPUT_FILE
from create_tables import build_funnel_table, build_lag_table
from settings import FIRST_REPORTING_MONDAY

events = pd.read_parquet(OUTPUT_FILE)
funnel = pd.read_parquet(FUNNEL_FILE)
events.head()

# %% [markdown]
# ## What one row is
#
# Each row is a firm's earnings announcement for one fiscal quarter. `event_date` is the
# trading day on which the announcement moves the stock (paper Eq. 5): the call date if the
# call ends by 16:00 ET on a trading day, otherwise the next trading day. `session` records
# whether the call was before the open, during trading hours or after the close.

# %%
events.groupby(["season", "session"]).size().unstack()

# %% [markdown]
# ## Reporting weeks and the early/late split
#
# Week 1 starts on the anchor Monday in `settings.FIRST_REPORTING_MONDAY`. The anchor for
# 2025Q4 was inferred from the paper's Table 1, so it is a documented choice and not a
# measured fact. The early/late split is at the median announcement date, as in the paper.

# %%
print(FIRST_REPORTING_MONDAY)
events.groupby(["season", "week", "half"]).size().unstack("half")

# %% [markdown]
# ## How many announcements each step removes
#
# Every filter is counted. The largest drop is the match to a Capital IQ earnings call: many
# firms with analyst coverage hold no call, so they have no transcript for a model to read.

# %%
build_funnel_table(funnel)

# %% [markdown]
# ## How quickly do transcripts arrive?
#
# A prediction is only valid if it is made before the market could react. A pre-open call
# leaves a few hours before the open, so slow transcripts matter most there.

# %%
build_lag_table(events, "2025Q4")

# %% [markdown]
# ## Table 1: our events against the paper's
#
# `compute_table1` rebuilds the paper's Table 1 for 2025Q4 from the cleaned events. Panel A
# counts events by reporting week and Fama-French industry, Panel B gives weekly return and
# surprise statistics and the R2 of percentile-ranked returns on percentile-ranked surprise,
# and Panel C describes price, return, surprise, coverage and dispersion. Compare the totals
# with the paper's 1,849 events: ours is larger because I/B/E/S and Capital IQ cover more
# small firms than the paper's real-time feed.

# %%
from create_tables import (
    compute_table1,
    summarize_scorecard,
    table1_scorecard,
)

needed = {"price_pre", "surprise_pct", "ff12", "r_abn"}
season_events = events[events["season"] == "2025Q4"]
if needed <= set(events.columns):
    table1 = compute_table1(season_events)
    display(table1["panel_a"])
    display(table1["panel_b"].round(3))
    display(table1["panel_c"].round(3))
else:
    table1 = None
    print("Run `doit clean_events` with the CRSP and Compustat pulls to build Table 1.")

# %% [markdown]
# ## How close is the replication?
#
# The scorecard compares every Table 1 cell with the paper's, using the tolerances committed
# before any of our numbers existed (a 10 percent band on counts and statistics, 0.02 on R2).
# Read it by statistic family: the R2 cells match, the return, coverage and dispersion cells
# mostly match, and the event counts and surprise statistics do not, because they depend on
# the larger and smaller-priced sample.

# %%
if table1 is not None:
    display(summarize_scorecard(table1_scorecard(table1)).round(2))
