"""Universe snapshots: committed JSON files, never scraped at runtime.

scripts/build_universe_snapshot.py scrapes Wikipedia and calls build_snapshot(). The MCP
tools only call load_snapshot(), which reads the file pinned in UNIVERSE_SNAPSHOTS.
Tickers are stored in canonical dotted form (BRK.B), exactly as Wikipedia publishes them.
"""

import json
import re
from pathlib import Path
from typing import Any

import pandas as pd

import shared.utils.constants as const
from shared.data.symbols import _to_yahoo_symbol

SNAPSHOT_DIR = Path(__file__).parent / "universes"

# Pinned snapshot filenames. None = not built yet: run the script, commit the file, and
# paste its filename here. Pinning (not "latest file in the folder") keeps runs reproducible.
UNIVERSE_SNAPSHOTS: dict[str, str | None] = {
    const.NASDAQ100: 'NASDAQ100_2026-11-28.json',
    const.SP500: 'SP500_2026-11-28.json',
}

# Source column for each output field. Each index has its own sector taxonomy, so sector
# labels are not comparable across universes. For the NASDAQ-100 we want ICB Industry
# (~11 buckets), not ICB Sector (~45), which is too fine for sector neutralization.
SOURCE_COLUMNS = {
    const.NASDAQ100: {"ticker": "Ticker", "name": "Company", "sector": "ICB Industry"},
    const.SP500: {"ticker": "Symbol", "name": "Security", "sector": "GICS Sector"},
}
MAX_SECTORS = 15  # more distinct sectors than this means the wrong column was picked
UNKNOWN_SECTOR = "Unknown"


def build_snapshot(universe: str, tables: list[pd.DataFrame], as_of: str) -> dict[str, Any]:
    """Turn the tables scraped from a Wikipedia page into a snapshot dict. No network."""
    cols = SOURCE_COLUMNS[universe]
    for table in tables:
        # Wikipedia headers carry footnote markers that come and go: "ICB Industry[14]".
        table = table.rename(columns=lambda c: re.sub(r"\[.*?\]", "", str(c)).strip())
        if set(cols.values()) <= set(table.columns):
            break
    else:
        raise ValueError(f"no table on the page has the columns {list(cols.values())}")

    df = table[list(cols.values())].set_axis(list(cols), axis=1)
    df["ticker"] = df["ticker"].str.strip()
    df["sector"] = df["sector"].fillna(UNKNOWN_SECTOR)
    for ticker in df["ticker"]:
        _to_yahoo_symbol(ticker)  # raises on a malformed ticker
    if df["ticker"].duplicated().any():
        raise ValueError(f"duplicate tickers: {sorted(df.loc[df['ticker'].duplicated(), 'ticker'])}")
    if df["sector"].nunique() > MAX_SECTORS:
        raise ValueError(
            f"'{cols['sector']}' has {df['sector'].nunique()} distinct values (max {MAX_SECTORS}); "
            "wrong sector column?"
        )
    return {
        "universe": universe,
        "as_of": as_of,
        "source_url": const.URL[universe],
        "sector_taxonomy": cols["sector"],
        "constituents": df.to_dict(orient="records"),
    }


def load_snapshot(universe: str) -> dict[str, Any]:
    """Read the pinned snapshot. Raises ValueError if the universe is unknown or unpinned."""
    if universe not in UNIVERSE_SNAPSHOTS:
        raise ValueError(f"universe must be one of {sorted(UNIVERSE_SNAPSHOTS)}; got {universe!r}")
    filename = UNIVERSE_SNAPSHOTS[universe]
    if filename is None:
        raise ValueError(
            f"No snapshot is pinned for {universe}. Build one with "
            f"'python scripts/build_universe_snapshot.py --universe {universe}', commit it, "
            "and pin its filename in UNIVERSE_SNAPSHOTS (shared/data/universe.py)."
        )
    snapshot: dict[str, Any] = json.loads((SNAPSHOT_DIR / filename).read_text(encoding="utf-8"))
    return snapshot
