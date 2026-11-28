"""shared/data/symbols.py — the single Yahoo normalization site (decision #16)."""

import pytest

from shared.data.symbols import _to_yahoo_symbol


def test_to_yahoo_symbol_round_trip():
    assert _to_yahoo_symbol("BRK.B") == "BRK-B"
    assert _to_yahoo_symbol("BRK-B") == "BRK-B"
    assert _to_yahoo_symbol("AAPL") == "AAPL"


@pytest.mark.parametrize("bad", ["", "aapl", " AAPL", "BRK/B", None, 123])
def test_to_yahoo_symbol_rejects_malformed(bad):
    with pytest.raises(ValueError):
        _to_yahoo_symbol(bad)
