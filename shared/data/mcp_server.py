"""yfinance data MCP server (P1-Build-1). Three tools over stdio.

    python -m shared.data.mcp_server

The tool docstrings below are the tool descriptions the model reads, and the type hints
become the input schema. Keep both accurate.
"""

import asyncio
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Literal

import pandas as pd
import yfinance as yf
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from shared.data import universe as uni
from shared.data.symbols import _to_yahoo_symbol

# Price cache: one Parquet file per (symbol, start, end), never refreshed. The research
# window ends in the past, so a frozen copy keeps results reproducible. Delete the folder
# to force a refetch.
CACHE_DIR = Path(__file__).parent / "cache"

# Output field -> yfinance column (auto_adjust=False gives both Close and Adj Close).
FIELDS = {"adj_close": "Adj Close", "raw_close": "Close", "volume": "Volume"}

# Unexpected exceptions reach the client as a generic message; ToolError text passes through.
mcp = FastMCP("yfinance-data", mask_error_details=True)

Universe = Literal["NASDAQ100", "SP500"]


def _check_date(name: str, value: str) -> None:
    # Round-trip check: rejects '2016-8-1' and '20160801', which fromisoformat alone accepts.
    try:
        ok = date.fromisoformat(value).isoformat() == value
    except (TypeError, ValueError):
        ok = False
    if not ok:
        raise ToolError(f"{name} must be a 'YYYY-MM-DD' date; got {value!r}")


def _yahoo_symbols(tickers: list[str]) -> dict[str, str]:
    """{ticker as requested: Yahoo symbol}. Raises ToolError on an empty list or bad ticker."""
    if not tickers:
        raise ToolError("tickers must be a non-empty list, e.g. ['AAPL', 'BRK.B']")
    try:
        return {t: _to_yahoo_symbol(t) for t in tickers}
    except ValueError as e:
        raise ToolError(str(e)) from None


def _download(symbols: list[str], start: str, end: str) -> dict[str, pd.DataFrame]:
    """Blocking yfinance call -> {symbol: frame with FIELDS columns}. Symbols with no data
    are left out.

    multi_level_index=True keeps (ticker, field) columns even for a single ticker.
    progress=False because a progress bar on stdout would corrupt the stdio JSON-RPC stream.
    """
    raw = yf.download(
        symbols, start=start, end=end, auto_adjust=False,
        group_by="ticker", multi_level_index=True, progress=False,
    )
    if raw is None or raw.empty:
        return {}
    raw.index = pd.DatetimeIndex(raw.index).tz_localize(None).normalize()
    out = {}
    for sym in symbols:
        if sym not in raw.columns.get_level_values(0):
            continue
        frame = raw[sym]
        if "Adj Close" not in frame.columns:
            raise ToolError("yfinance returned no 'Adj Close' column; its auto_adjust behaviour changed")
        frame = frame[list(FIELDS.values())].set_axis(list(FIELDS), axis=1).astype("float64")
        frame = frame.dropna(how="all")
        if not frame.empty:
            out[sym] = frame
    return out


@mcp.tool
async def get_price_history(tickers: list[str], start: str, end: str) -> dict[str, Any]:
    """Fetch daily historical prices for one or more US-listed equities.

    Returns, per ticker, adj_close (adjusted for splits and dividends; use this for return
    calculations), raw_close (the actual traded close; use for dollar transaction costs), and
    volume (raw share count, NOT split-adjusted), all parallel to one shared 'dates' array.
    Missing values are null.

    Dates must be 'YYYY-MM-DD'. start is inclusive, end is exclusive, start < end.
    Tickers may use the dotted share-class form (BRK.B); responses are keyed by exactly the
    strings you pass.

    Every requested ticker appears in every series and in 'coverage', even with no data
    (all-null arrays, observations = 0). Check 'coverage' for delisted or missing names;
    this tool does not raise for them. It raises only if no ticker has any data.
    """
    _check_date("start", start)
    _check_date("end", end)
    if start >= end:
        raise ToolError(f"start ({start}) must be before end ({end}); end is exclusive")
    requested = _yahoo_symbols(tickers)

    frames: dict[str, pd.DataFrame] = {}
    to_fetch = []
    for sym in dict.fromkeys(requested.values()):  # de-duplicated, order kept
        path = CACHE_DIR / f"{sym}_{start}_{end}.parquet"
        if path.is_file():
            frames[sym] = pd.read_parquet(path)
        else:
            to_fetch.append(sym)

    if to_fetch:
        try:
            fetched = await asyncio.to_thread(_download, to_fetch, start, end)
        except ToolError:
            raise
        except Exception as e:  # network error, rate limit, Yahoo down
            raise ToolError(f"yfinance download failed ({type(e).__name__}: {e}); retry later") from e
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        for sym, frame in fetched.items():
            frame.to_parquet(CACHE_DIR / f"{sym}_{start}_{end}.parquet")
        frames.update(fetched)

    if not frames:
        raise ToolError(f"no price data for any of {list(requested)} between {start} and {end}")

    # Shared index = every date on which any ticker traded.
    dates = pd.DatetimeIndex(sorted(set().union(*(f.index for f in frames.values()))))
    no_data = pd.DataFrame(columns=list(FIELDS), dtype="float64")
    result: dict[str, Any] = {"dates": [d.date().isoformat() for d in dates]}
    result.update({field: {} for field in FIELDS})
    result["coverage"] = {}
    for ticker, sym in requested.items():
        frame = frames.get(sym, no_data).reindex(dates)
        for field in FIELDS:
            result[field][ticker] = [None if pd.isna(v) else float(v) for v in frame[field]]
        observed = frame.index[frame["adj_close"].notna()]
        result["coverage"][ticker] = {
            "first": observed[0].date().isoformat() if len(observed) else None,
            "last": observed[-1].date().isoformat() if len(observed) else None,
            "observations": len(observed),
        }
    result["meta"] = {
        "source": "yfinance",
        "source_version": yf.__version__,
        "auto_adjust": False,
        "retrieved_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    return result


def _snapshot(universe: str) -> dict[str, Any]:
    try:
        return uni.load_snapshot(universe)
    except (ValueError, OSError) as e:  # unknown/unpinned universe, missing file
        raise ToolError(str(e)) from None


@mcp.tool
async def get_universe_constituents(universe: Universe) -> dict[str, Any]:
    """List the constituents of a named equity universe from a frozen, dated snapshot.

    universe: 'NASDAQ100' or 'SP500'. Returns ticker (dotted form, e.g. BRK.B), company
    name, and sector for each constituent, plus 'as_of' (the snapshot date: this is current
    membership applied retroactively, not point-in-time membership).

    Each index uses its own sector taxonomy, named in 'sector_taxonomy': ICB Industry for
    the NASDAQ-100, GICS Sector for the S&P 500. Labels are NOT comparable across the two.
    Names with no published sector have sector 'Unknown'.
    """
    return _snapshot(universe)


@mcp.tool
async def get_sector_classification(tickers: list[str], universe: Universe) -> dict[str, Any]:
    """Look up the sector of each ticker in one universe's frozen snapshot.

    Every requested ticker is returned, keyed exactly as passed. Tickers that are not in
    the universe get null. BRK.B and BRK-B are treated as the same security. The taxonomy
    (ICB Industry for NASDAQ100, GICS Sector for SP500) is named in 'sector_taxonomy'.
    """
    requested = _yahoo_symbols(tickers)
    snapshot = _snapshot(universe)
    by_symbol = {_to_yahoo_symbol(c["ticker"]): c["sector"] for c in snapshot["constituents"]}
    return {
        "universe": snapshot["universe"],
        "as_of": snapshot["as_of"],
        "sector_taxonomy": snapshot["sector_taxonomy"],
        "sectors": {t: by_symbol.get(sym) for t, sym in requested.items()},
    }


if __name__ == "__main__":
    mcp.run()  # stdio is the default transport
