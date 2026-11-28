# Checkpoint — P1-Build-1: Data Ingestion Module (yfinance MCP Server)

**Date:** 2026-11-27
**Branch:** `main` (all changes uncommitted, for Salil to review, commit, and push)
**Design reference:** `misc/notes/6_P1_Build/P1_Build1_Data_Ingestion_MCP_Server.md` (decision numbers below are from its §12 table)
**Baseline reviewed:** commit `168c747` (hand-written) + `10672b8`

> **Update 2026-11-28:** the code described in §4 was simplified on request: `cache.py` removed, the data layer rewritten shorter, 42 tests. What was dropped and why is in CONTEXT.md (2026-11-28 decision entry). §5 choices 3, 4, and 6 no longer apply; choices 1 and 2 still need confirmation.

---

## 1. Status at this checkpoint

| Item | State |
|---|---|
| Review of hand-written Build-1 code against §12 | Done (§2 below) |
| Review test suite (scratchpad, 38 tests) | Ran against `168c747`: **6 passed, 32 failed** (§3) |
| Fixes, written by Claude on explicit request | Done, **uncommitted, pending review** (§4) |
| New test suite `tests/` (split per module, shared fakes in `conftest.py`) | **55 passed** |
| mypy strict on `shared/data/` | Clean |
| ruff | Clean |
| stdio subprocess smoke test (build step 9) | Pass — lists 3 tools; unpinned universe returns the remediation `ToolError` |
| Universe snapshot files | **Not built yet** — human step (§6) |
| Client adapter `pipeline/panel.py` (build step 8b) | **Not done** — out of review scope |
| Stopwatch T1/T2/T3 (§3b/§3c) | **Not run** — still open |

---

## 2. Review findings (against `168c747`)

Line numbers refer to the **old** `shared/data/mcp_server.py` and `shared/utils/constants.py`.

### 2a. Decisions violated

- **#15, #49, #55:** the universe was scraped from Wikipedia at runtime (`mcp_server.py:80-83`); no committed snapshot (`permanent_data_cache/` empty). **#56, #57:** no pinned `UNIVERSE_SNAPSHOTS`, no remediation `ToolError`, no raise-on-missing test.
- **#15, #16:** normalization (`.replace('.B','-B')`) was in universe extraction (`:105`, `:127`), so universe output carried Yahoo `BRK-B` instead of canonical `BRK.B`. No `symbols.py`/`_to_yahoo_symbol()`. `get_price_history` passed tickers to yfinance un-normalized (`:23-31`). **#28:** no `normalized` map.
- **#25, #26:** `coverage` hardcoded `{}` (`:50`); ticker keys came from what yfinance returned (`:33`), not the requested list.
- **#29:** no `schema_version` in any response.
- **#30:** prose in `meta` (`:115`, `:136`); `meta` lacked `auto_adjust` and `source_version` (`:51-57`).
- **#33:** taxonomy strings hardcoded in code (`:115`, `:136`), not recorded in a snapshot and echoed.
- **#36, #38, #39:** no per-bucket counts, no `distinct_sectors <= 15` assertion, no `sector_level` / `sector_source_column`.
- **#37:** NASDAQ path kept every column (`:100-103`), exposing `ICB Sector` in records; `SOURCE_UNIVERSE_COLUMNS[NASDAQ100]` (`constants.py:13`) defined but unused.
- **#17:** missing sector passed through as `nan`, no `"Unknown"`, no count.
- **#10:** no input validation in `get_price_history`; total failure raised raw `IndexError` (`:34`); `requests` exceptions raw (`:80-81`); `StopIteration` (`:100`); lowercase `"nasdaq100"` passed the uppercase check (`:63`) then `KeyError` at `:69`.
- **#3:** a one-ticker list crashed — `multi_level_index=False` (`:30`) flattens columns when `len(tickers) == 1` (verified in yfinance 1.3.0 `_download_impl`), so `:34` raised `IndexError`.
- **#4:** `dates` were `pd.Timestamp` (`:43`), gaps `NaN` (`:37`), `data_fetch_timestamp` a `datetime` (`:56`) — payload not JSON.
- **#7:** no `FastMCP` instance, no `@mcp.tool`, no `mcp.run()` (`:144-146`). `requests.get` (`:80`) blocked the loop inside `async def`.
- **#32:** `get_sector_classification` unimplemented (`:140-141`).
- **#44:** research-window constants in `shared/utils/constants.py:34-51`, not `modules/p1_factor_research/config.py`.
- **#11-14, #50-53:** no cache module. **#18, #19, #20:** no `pyproject.toml`, mypy / pytest-asyncio absent, `tests/` empty.
- **Satisfied:** #1, #7's `to_thread` on `yf.download` (`:23`), #41, #43 values.

### 2b. Claimed in a comment/docstring but not mechanically enforced

- `symbol_convention: 'canonical'` (`:114`, `:134`) contradicted by `:105`/`:127`.
- `sector_taxonomy` strings (`:115`, `:136`) unchecked; `rename` at `:101` silently no-ops on header drift.
- `Literal['NASDAQ100','SP500']` hint (`:61`) not enforced (no schema without registration).
- `-> dict[str, pd.DataFrame]` (`:16`) wrong; `-> dict[str, str]` (`:140`) wrong and returned `None`. §4a: hints are the tool schema.
- `constants.py:51` formula, `:35` "trips the assert", `:50` exclusive-end — comments only, no asserts. `:54` stale ("13 months - ???").
- `meta.interval: "1d"` (`:53`) a label; `interval` never passed to `yf.download`.
- `as_of_date` parameter (`:61`) accepted and ignored.

### 2c. Wrong input → plausible value instead of exception

- `.round(2)` (`:37`) on adjusted close: 104.123456 → 104.12 (~3e-5 relative, 30× the #12 anchor tolerance).
- Unknown symbol or un-normalized `BRK.B` → all-`NaN` arrays, no `coverage` to flag it.
- Malformed / reversed dates not validated (real-yfinance surface behaviour not verified).
- `as_of_date` ignored → today's Wikipedia membership with `as_of: ''` (`:109`, `:130`).
- Source header drift (`ICB Industry` without `[1]`) → records with no `sector` key.
- Wrong-level column (30 distinct values) returned without complaint.
- `.replace('.B','-B')` handled only `.B`.
- `datetime.now()` (`:56`) naive local time, contract says UTC.

---

## 3. Review test run (against `168c747`)

- File: `/tmp/claude-1000/-home-sidsa-projects-ai-investment-platform/6af1450b-45c7-4b27-8b06-2d773f689aaa/scratchpad/build1_review/test_build1_review.py` (scratchpad — may be cleared; targets the old signatures, so it no longer applies to the fixed code).
- Result: **6 passed, 32 failed** — every failure mapped to a §2 finding.
- Passed: `auto_adjust=False`, `to_thread` off main thread, arrays parallel to `dates`, unknown universe → `ToolError`, `FETCH_START` formula, fetch end `2026-08-01`.
- Caveat: the empty-ticker-list failure was a `TypeError` from the test's own stub; real yfinance behaviour on `[]` was untested (the "no guard" finding stood).

---

## 4. Fixes made (AI-generated on explicit request — pending review)

| File | Change | Decisions |
|---|---|---|
| `shared/data/mcp_server.py` | Rewritten. `FastMCP("yfinance-data", mask_error_details=True)`, three `@mcp.tool` tools, `mcp.run()`. Strict date/ticker validation → `ToolError` naming the field. §6h five-phase flow. §4d contracts: `schema_version`, ISO dates, `null` not NaN, `coverage`, `normalized`, structured `meta`. No rounding. `multi_level_index=True` (fixes one-ticker crash). `progress=False` (progress bar on stdout would corrupt stdio JSON-RPC). Missing `Adj Close` column → `ToolError` (§1b guard). | #1, #3, #4, #7, #10, #16, #25, #26, #28-#30, #32, #50, #53 |
| `shared/data/cache.py` | New. Parquet + JSON sidecar (incl. `yfinance_version`), atomic temp + `os.replace`, data before sidecar. Single global anchor, demote the rest; later listings get `anchor_date=None` → always a miss. Partial range = full miss, refetch union range in one call (never splice). Paths via f-string, never `with_suffix`. No network, no MCP. | #11-#14, #50-#52 |
| `shared/data/universe.py` | New. Pure build + validate, shared by script and tool. Canonical dotted symbols. `distinct_sectors <= 15` at build **and** load. Footnote-tolerant header match; raw header recorded as `sector_source_column`. `"Unknown"` + per-sector counts. Fine level stored under taxonomy-specific name (`icb_sector` / `gics_sub_industry`), never exposed. Pinned `UNIVERSE_SNAPSHOTS`; missing/unpinned → error carrying the remediation command; never scrapes or writes. Refuses overwrite. | #15, #17, #33, #36-#39, #49, #55, #56 |
| `shared/data/symbols.py` | New. `_to_yahoo_symbol()` — the single `.`→`-` site; rejects malformed symbols. | #16 |
| `scripts/build_universe_snapshot.py` | New. The only Wikipedia caller; human-run; prints the pin line. | #55, #56 |
| `modules/p1_factor_research/config.py` | New. `ANALYSIS_START`, `MAX_LOOKBACK_MONTHS`, `BUFFER_MONTHS`, `FETCH_START`, `DATA_END`, derived `FETCH_END_EXCLUSIVE`; import-time asserts (formula, ordering, `DATA_END` in the past and a month end). | #41-#44, #46 |
| `pyproject.toml` | New. Pins, `[dev]` extras, pytest-asyncio auto mode, mypy strict scoped, `explicit_package_bases` (namespace `shared/`). | #18-#20 |
| `tests/conftest.py` | New. Shared fakes/fixtures: `FakeYahoo` (stubbed `yf.download`), autouse `no_network`, `yahoo` (stub + cache in `tmp_path`), `nasdaq_tables` / `sp500_tables` builders, `snapshots` (pinned fixture snapshots). | §9a |
| `tests/test_symbols.py` (7) | `_to_yahoo_symbol` round trip and rejection of malformed symbols. | #16 |
| `tests/test_config.py` (1) | Constant values + derived `FETCH_END_EXCLUSIVE`; importing runs the config asserts. | #41-#46 |
| `tests/test_cache.py` (9) | §9c tests 1-3 (hit, slice, anchor invalidation); no-splice; later listing; validation failure; version change; corrupt row count; path collision. | #11-#14, #50-#53 |
| `tests/test_universe.py` (8) | Snapshot build: wrong ICB level, footnote headers, missing column, canonical symbols + Unknown, duplicates, refuse overwrite. | #15, #17, #36-#39, #56 |
| `tests/test_mcp_server.py` (30) | §9c tests 4-7; inputs; payload contract; coverage; normalization; failure paths; universe + sector tools; missing/unpinned/tampered snapshot; in-memory `Client`. | #1, #3, #4, #7, #10, #16, #25-#30, #32, #57 |
| `shared/utils/constants.py` | Research constants removed (moved to `config.py`). | #44 |
| `main.py` | Updated to new signatures and `config`. | — |
| `shared/utils/my_logger.py` | Type annotation on `setup_logger` (for mypy strict). | #19 |
| `.gitignore` | Added `shared/data/cache/`. | build step 2 |
| `CONTEXT.md` | "Code Written" now records hand-written vs AI-generated components. | CLAUDE.md |

---

## 5. Choices made that need Salil's confirmation

1. **`get_sector_classification(tickers, universe)`** gained a `universe` argument — closes the §13 mixed-taxonomy open item by construction. Amends the §4a signature.
2. **§4a signatures:** `start`/`end` replace `start_date`/`end_date`; `as_of_date` removed (the snapshot sets the date).
3. **`unknown_sector_count` in `meta`** — follows #17; it is derivable, so it is in tension with #27.
4. **Validation failure raises (#53, recommended option).** A validation fetch with no anchor data for *any* candidate is treated as a failed call, not N invalidations.
5. **pytest pinned 9.2.0, not 8.3.4.** The venv already had pytest 9.2.0 + pytest-asyncio 1.5.0 (which needs pytest ≥ 8.4). CLAUDE.md / CONTEXT.md Stack Versions still say 8.3.4 — needs updating.
6. **cache_hits / cache_misses count unique Yahoo symbols**, not requested strings (`BRK.B` + `BRK-B` = one).

---

## 6. Next steps (the resume list — tick off as done)

1. **Review the changes** — `git status` / `git diff`. Read `shared/data/mcp_server.py`, `cache.py`, `universe.py` first. Comprehension gate (CLAUDE.md): be able to explain every non-trivial decision before committing.
2. **Confirm or reverse the six choices** in §5 above — chiefly `get_sector_classification(tickers, universe)`; also exclusive `end`, `unknown_sector_count` in `meta`, raise on validation failure, per-Yahoo-symbol cache counts, pytest 9.2.0 pin.
3. **Run the checks yourself:** `source .venv/bin/activate && pytest && mypy shared/data && ruff check .`
4. **Commit and push** to your GitHub branch.
5. **Build the universe snapshot(s):** `python scripts/build_universe_snapshot.py --universe NASDAQ100` (and `SP500` if wanted). Check the printed summary: source column should be `ICB Industry…`, distinct sectors ~8–10, note the Unknown count.
6. **Pin and commit the snapshot:** paste the printed line into `UNIVERSE_SNAPSHOTS` in `shared/data/universe.py`; commit the JSON under `shared/data/universes/`.
7. **Live smoke run:** `python main.py` — fetches NASDAQ-100 over 2013-10-01 → 2026-07-31. Run it a second time and confirm cache hits.
8. **Close the §1b empirical check:** print `.columns` from one live two-ticker `yf.download` under `auto_adjust=True` and `False`; record in CONTEXT.md.
9. **Run the T1/T2/T3 stopwatch** (notes §3b); record wall times, row counts, rate-limit errors in CONTEXT.md; apply the §3c rule.
10. **Build step 8b:** `modules/p1_factor_research/pipeline/panel.py` — `PricePanel` frozen dataclass + `panel_from_payload()` with the five §4d-iii invariant checks and explicit `dtype="float64"`. (You write it, or ask Claude to.)
11. **Tick the P1-Build-1 checkbox** in curriculum.md once 5–10 are done.
12. **Housekeeping:** reconcile `requirements.txt` with `pyproject.toml`; delete the empty `shared/data/permanent_data_cache/`; optionally upgrade pip.
13. **Start P1-Build-2** (12-1 momentum), carrying forward: minimum-count guard, lookback-ceiling check, thin-bucket sector-neutral fallback, never receiving the raw payload dict.

---

## 7. Environment changes this session

- `pip install -e ".[dev]"` into `.venv` — added mypy 2.4.1 and pandas-stubs 2.2.3.250527; project installed editable. `pip check` clean.
- Commands:
  ```bash
  source .venv/bin/activate
  pytest                 # 55 tests
  mypy shared/data       # strict, clean
  ruff check .
  python -m shared.data.mcp_server   # stdio server
  ```

## 8. Where this is recorded (knowledge-base map)

| File | What it holds for Build-1 |
|---|---|
| `checkpoints/P1-Build-1.md` (this file) | The full record: findings with old line numbers, test results, per-file changes, pending choices, next steps |
| `CONTEXT.md` → Current State | One-paragraph status + next-session goal |
| `CONTEXT.md` → Stack Versions | Installed/pinned versions, pytest drift note |
| `CONTEXT.md` → Concepts Learned — Build Phase → P1-Build-1 | "Implementation record": where things live, signatures as built, mechanics worth remembering |
| `CONTEXT.md` → Code Written | Hand-written vs AI-generated components |
| `CONTEXT.md` → Decisions Made | 2026-11-27 implementation choices; no-branches agreement |
| `CONTEXT.md` → Mistakes & Lessons | Shape-changing parameters; transformed-input validation; version drift |
| `CONTEXT.md` → Carried-Forward Action Items | Each Build-1 item tagged DONE / RESOLVED / PARTLY OPEN / SUPERSEDED |
| `curriculum.md` → P1-Build-1 | Status, build-order steps done vs open, checkbox gate |
| `CLAUDE.md` | Current state, commands, directory structure, stack, branch rule |
| `README.md` | Setup and data-layer commands, WSL2 networking note |
| `misc/notes/6_P1_Build/P1_Build1_Data_Ingestion_MCP_Server.md` | The design (unchanged — read-only). Its header still says "Implementation not yet written"; this checkpoint supersedes that line |

## 9. Working agreements recorded this session

- No new git branches — write uncommitted on the current branch; Salil commits and pushes (overrides CLAUDE.md's "generate on a branch"; saved to Claude memory).
- Code generation only on explicit per-instance request (CLAUDE.md Code Ownership Policy).
