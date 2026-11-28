"""P1 research-window constants (decisions #41-#47).

These live here, not in shared/data/: the analysis window is a research-design fact, and
shared/data/ is the layer swapped for Polygon.io in P2 (decision #44).

Changing ANALYSIS_START or DATA_END after the holdout has been touched invalidates the
holdout and must increment variants_tested (decision #45).
"""

from datetime import date, timedelta

import pandas as pd

ANALYSIS_START = "2016-01-01"  # First signal date, first training fold
MAX_LOOKBACK_MONTHS = 24  # declared ceiling; any factor exceeding this trips the assert
BUFFER_MONTHS = 3  # mechanical: trading-day conversion, NaN holes, month alignment
FETCH_START = "2013-10-01"  # ANALYSIS_START_DATE - MAX_LOOKBACK_MONTHS - BUFFER_MONTHS
DATA_END = "2026-07-31"  # Need data till Jul 31. Yahoo finance end date is always -1 (see FETCH_END_EXCLUSIVE)

# ---------------------------------------------------------------------------------------
# Salil's notes on these parameters — moved verbatim from shared/utils/constants.py
# (2026-11-27). Names in the notes are the original ones: ANALYSIS_START_DATE is now
# ANALYSIS_START, PRICE_HIST_DATA_FETCH_START_DATE is now FETCH_START,
# PRICE_HIST_DATA_FETCH_END_DATE is now FETCH_END_EXCLUSIVE.
# ---------------------------------------------------------------------------------------

# max_lookback: the longest window any factor needs

# Not the longest window your current factors need. The longest window the project has declared as its ceiling. That distinction is the whole answer
# to your buffer question, so let me be precise about it below. For P1's actual scope:
# Factor	                    Window	        Notes
# 12-1 momentum (P1-Build-2)	13 months	    12 months of returns plus the 1-month skip that avoids short-term reversal
# Volatility                    Undecided       Common choices span 1, 3, 6, 12, and 24 months. Selection made for the project is 24 months
# Liquidity / dollar volume     1–3 months      Short

# Momentum needs 13; a 24-month vol window would need 24. So MAX_LOOKBACK_MONTHS = 24 as a declared project ceiling.

# 24 months of burn in before analysis. This date is essentially (ANALYSIS_START_DATE - MAX_LOOKBACK_PERIOD - BUFFER_PERIOD) aka
# ('2016-01-01' - 13 months - ???)
# [note 2026-11-27: resolved in notes §6g-vi — 24-month ceiling + 3-month buffer = 27 months -> 2013-10-01]

# What burn-in actually is?

# A rolling indicator can't produce a value until its window is full. A 20-day moving average has no value on day 1 — you need 20 days of prices first.
# Same as a trader's screen after a data outage: the indicators are blank until enough bars have refilled.

# Similarly a factor's first computable date is not the first date you have prices for. It's the first date you have enough prior prices for.
# Burn-in is the gap.
# ---------------------------------------------------------------------------------------


# yfinance treats `end` as exclusive, so the fetch end is the day after DATA_END.
FETCH_END_EXCLUSIVE = (date.fromisoformat(DATA_END) + timedelta(days=1)).isoformat()

# Import-time checks: an inconsistent edit to the constants above fails on import.
# ISO 'YYYY-MM-DD' strings compare chronologically, so plain string comparison works.
_required_fetch_start = (
    pd.Timestamp(ANALYSIS_START) - pd.DateOffset(months=MAX_LOOKBACK_MONTHS + BUFFER_MONTHS)
).date().isoformat()
assert FETCH_START <= _required_fetch_start, f"FETCH_START must be <= {_required_fetch_start}"
assert FETCH_START < ANALYSIS_START < DATA_END < date.today().isoformat(), "dates out of order"
assert FETCH_END_EXCLUSIVE.endswith("-01"), f"DATA_END {DATA_END} is not a month end"
