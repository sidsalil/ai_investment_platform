"""modules/p1_factor_research/config.py — research-window constants (decisions #41-#46).

The import-time asserts in config.py are the real guard; importing the module runs them.
"""

import modules.p1_factor_research.config as config


def test_config_values_and_derived_fetch_end():
    assert config.FETCH_START == "2013-10-01"
    assert config.ANALYSIS_START == "2016-01-01"
    assert config.DATA_END == "2026-07-31"
    assert config.FETCH_END_EXCLUSIVE == "2026-08-01"  # yfinance end is exclusive
