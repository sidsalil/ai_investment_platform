"""Shared fakes for the data-layer tests. No test touches the network."""

import json

import numpy as np
import pandas as pd
import pytest

import shared.data.mcp_server as srv
import shared.utils.constants as const
from shared.data import universe as uni


class FakeYahoo:
    """Stand-in for yf.download(group_by='ticker', multi_level_index=True).

    Business days in [start, end). Symbols not in `known` get all-NaN columns, as yfinance
    does for an unknown ticker. `delisted` ends a symbol's data on a given date.
    """

    def __init__(self) -> None:
        self.known = {"AAPL", "MSFT", "BRK-B", "FTR"}
        self.delisted: dict[str, str] = {}
        self.calls: list[dict] = []
        self.raise_exc: Exception | None = None
        self.drop_adj_close = False

    def __call__(self, tickers, start, end, **kwargs):
        self.calls.append({"tickers": list(tickers), "start": start, "end": end, **kwargs})
        if self.raise_exc is not None:
            raise self.raise_exc
        idx = pd.bdate_range(start, end, inclusive="left")
        fields = ["Open", "Close", "Adj Close", "Volume"]
        if self.drop_adj_close:
            fields.remove("Adj Close")
        cols, data = [], []
        for i, sym in enumerate(tickers):
            close = 100.0 + i * 10 + np.arange(len(idx))
            alive = np.full(len(idx), sym in self.known)
            if sym in self.delisted:
                alive &= idx < pd.Timestamp(self.delisted[sym])
            values = {"Open": close, "Close": close, "Adj Close": close * 0.98,
                      "Volume": np.full(len(idx), 1e6)}
            for f in fields:
                cols.append((sym, f))
                data.append(np.where(alive, values[f], np.nan))
        return pd.DataFrame(np.array(data).T, index=idx, columns=pd.MultiIndex.from_tuples(cols))


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    import requests

    def boom(*a, **k):
        raise AssertionError("network call attempted")

    monkeypatch.setattr(requests, "get", boom)


@pytest.fixture
def yahoo(monkeypatch, tmp_path):
    """FakeYahoo installed as yf.download, with the price cache in tmp_path."""
    fake = FakeYahoo()
    monkeypatch.setattr(srv.yf, "download", fake)
    monkeypatch.setattr(srv, "CACHE_DIR", tmp_path / "cache")
    return fake


def make_nasdaq_tables(rows, sector_header="ICB Industry[1]"):
    """A NASDAQ-100-shaped page as pd.read_html returns it (an unrelated table first)."""
    return [
        pd.DataFrame({"Year": [2024]}),
        pd.DataFrame(rows, columns=["Ticker", "Company", sector_header, "ICB Sector"]),
    ]


@pytest.fixture
def nasdaq_tables():
    return make_nasdaq_tables


@pytest.fixture
def snapshots(monkeypatch, tmp_path):
    """Pinned fixture snapshots for both universes under tmp_path."""
    monkeypatch.setattr(uni, "SNAPSHOT_DIR", tmp_path)
    nq = uni.build_snapshot(const.NASDAQ100, make_nasdaq_tables([
        ["AAPL", "Apple Inc.", "Technology", "Computer Hardware"],
        ["PEP", "PepsiCo", "Consumer Staples", "Beverages"],
        ["XYZ", "Example Corp.", None, None],
    ]), "2026-08-02")
    sp = uni.build_snapshot(const.SP500, [pd.DataFrame(
        [["AAPL", "Apple Inc.", "Information Technology"], ["BRK.B", "Berkshire Hathaway", "Financials"]],
        columns=["Symbol", "Security", "GICS Sector"],
    )], "2026-08-02")
    pins = {}
    for snap in (nq, sp):
        name = f"{snap['universe']}_2026-08-02.json"
        (tmp_path / name).write_text(json.dumps(snap))
        pins[snap["universe"]] = name
    monkeypatch.setattr(uni, "UNIVERSE_SNAPSHOTS", pins)
