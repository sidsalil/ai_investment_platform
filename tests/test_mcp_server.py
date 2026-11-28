"""shared/data/mcp_server.py: the three tools, called directly and through an MCP client."""

import json

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

import shared.data.mcp_server as srv
from shared.data import universe as uni

START, END = "2016-08-01", "2016-09-01"


# ------------------------------------------------------------------ get_price_history: inputs

@pytest.mark.parametrize("bad", ["08/01/2016", "20160801", "2016-8-1", "2016-02-30", None])
async def test_bad_date_raises_naming_field(yahoo, bad):
    with pytest.raises(ToolError, match="start must be"):
        await srv.get_price_history(["AAPL"], bad, END)


@pytest.mark.parametrize("start, end", [(END, START), (START, START)])
async def test_start_not_before_end_raises(yahoo, start, end):
    with pytest.raises(ToolError, match="must be before end"):
        await srv.get_price_history(["AAPL"], start, end)


@pytest.mark.parametrize("tickers", [[], ["aapl"], ["BRK/B"]])
async def test_bad_tickers_raise(yahoo, tickers):
    with pytest.raises(ToolError):
        await srv.get_price_history(tickers, START, END)


# ------------------------------------------------------------------ get_price_history: payload

async def test_payload_is_json_and_aligned_to_dates(yahoo):
    out = await srv.get_price_history(["AAPL", "MSFT"], START, END)
    json.dumps(out, allow_nan=False)  # no NaN, no Timestamps
    assert out["dates"][0] == START and out["dates"][-1] == "2016-08-31"
    for field in ("adj_close", "raw_close", "volume"):
        assert set(out[field]) == {"AAPL", "MSFT"}
        assert all(len(v) == len(out["dates"]) for v in out[field].values())
    assert out["adj_close"]["AAPL"][0] == pytest.approx(98.0)  # not rounded
    assert out["meta"]["auto_adjust"] is False


async def test_download_arguments(yahoo):
    await srv.get_price_history(["AAPL"], START, END)
    call = yahoo.calls[0]
    assert call["auto_adjust"] is False
    assert call["multi_level_index"] is True  # else a one-ticker request has flat columns
    assert call["progress"] is False  # a progress bar would corrupt stdio JSON-RPC
    assert (call["start"], call["end"]) == (START, END)


async def test_keyed_by_caller_strings_and_normalized_for_yahoo(yahoo):
    out = await srv.get_price_history(["BRK.B", "BRK-B"], START, END)
    assert yahoo.calls[0]["tickers"] == ["BRK-B"]  # fetched once, Yahoo form
    assert set(out["adj_close"]) == {"BRK.B", "BRK-B"}
    assert out["adj_close"]["BRK.B"] == out["adj_close"]["BRK-B"]


async def test_missing_and_delisted_tickers_reported_in_coverage(yahoo):
    yahoo.delisted["FTR"] = "2016-08-15"
    out = await srv.get_price_history(["AAPL", "FTR", "NOPE"], START, END)
    assert out["coverage"]["NOPE"] == {"first": None, "last": None, "observations": 0}
    assert all(v is None for v in out["adj_close"]["NOPE"])
    assert out["coverage"]["FTR"]["last"] == "2016-08-12"
    assert out["coverage"]["AAPL"]["observations"] == len(out["dates"])


async def test_no_data_for_any_ticker_raises(yahoo):
    with pytest.raises(ToolError, match="no price data"):
        await srv.get_price_history(["NOPE"], START, END)


async def test_upstream_exception_becomes_toolerror(yahoo):
    yahoo.raise_exc = ConnectionError("rate limited")
    with pytest.raises(ToolError, match="rate limited"):
        await srv.get_price_history(["AAPL"], START, END)


async def test_missing_adj_close_column_raises(yahoo):  # yfinance auto_adjust semantics changed
    yahoo.drop_adj_close = True
    with pytest.raises(ToolError, match="Adj Close"):
        await srv.get_price_history(["AAPL"], START, END)


# ------------------------------------------------------------------ get_price_history: cache

async def test_second_call_is_served_from_cache(yahoo):
    first = await srv.get_price_history(["AAPL"], START, END)
    second = await srv.get_price_history(["AAPL"], START, END)
    assert len(yahoo.calls) == 1
    assert first["adj_close"] == second["adj_close"]


async def test_cache_only_fetches_uncached_symbols(yahoo):
    await srv.get_price_history(["AAPL"], START, END)
    await srv.get_price_history(["AAPL", "MSFT"], START, END)
    await srv.get_price_history(["AAPL"], START, "2016-10-01")  # different range: refetch
    assert [c["tickers"] for c in yahoo.calls] == [["AAPL"], ["MSFT"], ["AAPL"]]


# ------------------------------------------------------------------ universe tools

async def test_universe_constituents(snapshots):
    out = await srv.get_universe_constituents("NASDAQ100")
    assert out["as_of"] == "2026-08-02"
    assert out["sector_taxonomy"] == "ICB Industry"
    assert {"ticker": "XYZ", "name": "Example Corp.", "sector": "Unknown"} in out["constituents"]


async def test_sector_classification(snapshots):
    out = await srv.get_sector_classification(["BRK-B", "BRK.B", "AAPL", "PEP"], "SP500")
    assert out["sectors"] == {
        "BRK-B": "Financials", "BRK.B": "Financials", "AAPL": "Information Technology",
        "PEP": None,  # not in the S&P 500 fixture: null, not a made-up sector
    }
    assert out["sector_taxonomy"] == "GICS Sector"


async def test_unpinned_universe_raises_toolerror(monkeypatch):
    monkeypatch.setattr(uni, "UNIVERSE_SNAPSHOTS", {"NASDAQ100": None, "SP500": None})
    with pytest.raises(ToolError, match="No snapshot is pinned"):
        await srv.get_universe_constituents("SP500")


# ------------------------------------------------------------------ through an MCP client

async def test_tool_schemas():
    async with Client(srv.mcp) as client:
        tools = {t.name: t for t in await client.list_tools()}
    assert set(tools) == {"get_price_history", "get_universe_constituents", "get_sector_classification"}
    assert set(tools["get_price_history"].inputSchema["required"]) == {"tickers", "start", "end"}
    universe = tools["get_universe_constituents"].inputSchema["properties"]["universe"]
    assert set(universe["enum"]) == {"NASDAQ100", "SP500"}


async def test_client_call_and_toolerror(yahoo):
    async with Client(srv.mcp) as client:
        result = await client.call_tool("get_price_history", {"tickers": ["AAPL"], "start": START, "end": END})
        assert result.structured_content["dates"][0] == START
        with pytest.raises(ToolError, match="start must be"):  # survives mask_error_details
            await client.call_tool("get_price_history", {"tickers": ["AAPL"], "start": "x", "end": END})
