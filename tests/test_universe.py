"""shared/data/universe.py: snapshot build and load (no network)."""

import pandas as pd
import pytest

import shared.utils.constants as const
from shared.data import universe as uni


@pytest.mark.parametrize("header", ["ICB Industry[1]", "ICB Industry", "ICB Industry [a]"])
def test_build_finds_table_despite_footnote_markers(nasdaq_tables, header):
    snap = uni.build_snapshot(
        const.NASDAQ100, nasdaq_tables([["AAPL", "Apple", "Technology", "HW"]], header), "2026-08-02"
    )
    assert snap["constituents"] == [{"ticker": "AAPL", "name": "Apple", "sector": "Technology"}]
    assert snap["sector_taxonomy"] == "ICB Industry"


def test_build_keeps_dotted_tickers_and_fills_unknown_sector():
    tables = [pd.DataFrame([["BRK.B", "Berkshire", None]], columns=["Symbol", "Security", "GICS Sector"])]
    snap = uni.build_snapshot(const.SP500, tables, "2026-08-02")
    assert snap["constituents"] == [{"ticker": "BRK.B", "name": "Berkshire", "sector": "Unknown"}]


def test_build_rejects_too_many_sectors(nasdaq_tables):  # e.g. ICB Sector picked instead of ICB Industry
    rows = [[f"T{i}", f"Co{i}", f"Sector{i}", "x"] for i in range(30)]
    with pytest.raises(ValueError, match="distinct values"):
        uni.build_snapshot(const.NASDAQ100, nasdaq_tables(rows), "2026-08-02")


def test_build_rejects_missing_column():
    tables = [pd.DataFrame([["AAPL", "Apple", "Tech"]], columns=["Ticker", "Company", "Industry"])]
    with pytest.raises(ValueError, match="no table"):
        uni.build_snapshot(const.NASDAQ100, tables, "2026-08-02")


@pytest.mark.parametrize("rows, match", [
    ([["AAPL", "Apple", "IT", "x"], ["AAPL", "Apple", "IT", "x"]], "duplicate"),
    ([["brk/b", "Bad", "IT", "x"]], "invalid ticker"),
])
def test_build_rejects_bad_tickers(nasdaq_tables, rows, match):
    with pytest.raises(ValueError, match=match):
        uni.build_snapshot(const.NASDAQ100, nasdaq_tables(rows), "2026-08-02")


def test_load_unpinned_universe_names_the_build_command(monkeypatch):
    monkeypatch.setattr(uni, "UNIVERSE_SNAPSHOTS", {const.NASDAQ100: None, const.SP500: None})
    with pytest.raises(ValueError, match="build_universe_snapshot.py --universe NASDAQ100"):
        uni.load_snapshot(const.NASDAQ100)


def test_load_unknown_universe_raises():
    with pytest.raises(ValueError, match="universe must be one of"):
        uni.load_snapshot("nasdaq100")
