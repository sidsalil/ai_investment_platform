"""The one place a canonical ticker (BRK.B) becomes a Yahoo symbol (BRK-B)."""

import re

_VALID = re.compile(r"[A-Z0-9][A-Z0-9.\-]*")


def _to_yahoo_symbol(symbol: str) -> str:
    """'BRK.B' -> 'BRK-B'. Raises ValueError on anything that isn't an upper-case ticker."""
    if not isinstance(symbol, str) or not _VALID.fullmatch(symbol):
        raise ValueError(f"invalid ticker {symbol!r}; expected e.g. 'AAPL' or 'BRK.B'")
    return symbol.replace(".", "-")
