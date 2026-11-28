"""Build a universe snapshot from Wikipedia. Human-run, one-time; the only Wikipedia caller.

    python scripts/build_universe_snapshot.py --universe NASDAQ100

Writes shared/data/universes/<UNIVERSE>_<YYYY-MM-DD>.json and refuses to overwrite one.
Then review the file, commit it, and pin its filename in UNIVERSE_SNAPSHOTS
(shared/data/universe.py). On WSL2 this needs mirrored networking (CONTEXT.md, 2026-11-27).
"""

import argparse
import io
import json
from collections import Counter
from datetime import date

import pandas as pd
import requests

import shared.utils.constants as const
from shared.data import universe as uni

parser = argparse.ArgumentParser(description="Build a universe snapshot from Wikipedia.")
parser.add_argument("--universe", required=True, choices=sorted(uni.SOURCE_COLUMNS))
universe = parser.parse_args().universe

as_of = date.today().isoformat()
response = requests.get(const.URL[universe], headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
response.raise_for_status()
snapshot = uni.build_snapshot(universe, pd.read_html(io.StringIO(response.text)), as_of)

path = uni.SNAPSHOT_DIR / f"{universe}_{as_of}.json"
path.parent.mkdir(exist_ok=True)
with open(path, "x", encoding="utf-8") as f:  # "x" mode fails if the file already exists
    json.dump(snapshot, f, ensure_ascii=False, indent=2)

print(f"Wrote {path}: {len(snapshot['constituents'])} constituents")
for sector, count in sorted(Counter(c["sector"] for c in snapshot["constituents"]).items()):
    print(f"  {count:4d}  {sector}")
print("\nNext: review and commit the file, then set in UNIVERSE_SNAPSHOTS:")
print(f'    const.{universe}: "{path.name}",')
