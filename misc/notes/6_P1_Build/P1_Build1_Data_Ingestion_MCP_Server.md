# P1-Build-1: Data Ingestion Module (yfinance MCP Server)

**Date:** 2026-08-02
**Project:** 1 — Factor Research Copilot
**Phase:** 3 — Build Sprints
**Prerequisite:** P1-Build-0 (Python Foundations for the Build Phase), completed 2026-07-30
**Located in:** `shared/data/mcp_server.py`
**Status at end of this session:** design locked, all open decisions resolved, build order defined. **Implementation not yet written.**

---

## 0. What this sprint actually is, and what "done" means

Everything in Phase 2 was paper. This is the first sprint where code has to run. The deliverable is one file — `shared/data/mcp_server.py` — plus a cache directory, two frozen snapshot files, a `pyproject.toml`, and a test file.

**Scope boundary, stated up front so it doesn't creep:** this server knows nothing about factors, z-scores, quintiles, or Information Coefficient (IC). It fetches prices, tells you who's in the universe, and tells you what sector a stock is in. That's it. Every temptation to "just also compute returns here, since I have the data" is scope creep across the Model Context Protocol (MCP) boundary and should be refused — the whole point of the P1-Arch-1 decision to make *only* the data layer an MCP server is that this component is the one designed to be swapped for Polygon.io in Project 2. Anything factor-specific that leaks in here is work you'll have to redo at the swap.

**Done means:** the server starts, a client can call all three tools, bad inputs raise informative errors, the cache demonstrably prevents a second network call, and the tests pass without touching the network.

---

## 1. Three factual corrections before we design anything

Three claims currently recorded in `CONTEXT.md` / `curriculum.md` are wrong or imprecise. Each was verified against current sources on 2026-08-02.

### 1a. yfinance is no longer built on `requests`

`CONTEXT.md` (2026-07-30 finding) says yfinance is "a **synchronous, blocking library** built on `requests`." The first half is right; the second is out of date. yfinance moved its Hypertext Transfer Protocol (HTTP) layer to `curl_cffi` during the 0.2.x line — passing a `requests.Session` object now raises an exception, with the library's own error text stating that the Yahoo application programming interface (API) requires a `curl_cffi` session rather than a `requests` session.

Why this matters and isn't pedantry: `curl_cffi` **does** ship an `AsyncSession` class. The library documents an async request session used via `async with AsyncSession() as s: r = await s.get(...)`. So the underlying transport is async-capable even though yfinance's public API is not.

This changes nothing about the decision today — yfinance exposes no async entry point, so it is still blocking from the caller's side — but it means "the underlying library can never be async" is not a safe permanent assumption. Useful to know if the design ever needs defending in an interview.

**Conclusion unchanged, premise corrected.**

### 1b. There is no `Adj Close` column any more (by default)

Carried-forward item from P1-L3: *"Confirm exact yfinance adjusted-close column name/behavior at implementation time (API details may have shifted)."* It has shifted, and this is the single most consequential fact in this sprint.

When `auto_adjust=True`, yfinance removes the "Adj Close" column, adjusts Open/High/Low/Close for splits and dividends, and adjusts Volume inversely for stock splits. The `download()` function now defaults to already-adjusted prices, so the `Close` column *is* the adjusted close and a separate `Adj Close` column is redundant and omitted. This flipped in version 0.2.54, released February 2025 — users reported the column disappearing immediately after upgrading.

The yfinance 1.0 release notes state there are no breaking changes, only deprecation warnings for a new config method. So on the installed 1.3.0, the 0.2.54 behavior holds.

| Setting | Columns returned | What `Close` means | What it's used for |
|---|---|---|---|
| `auto_adjust=True` (**current default**) | `Open, High, Low, Close, Volume` | **Adjusted** close (total return) | All factor math (P1-L3 rule) |
| `auto_adjust=False` (legacy) | `Open, High, Low, Close, Adj Close, Volume` | **Raw** traded close | Dollar transaction costs (P1-Build-5) |

With `auto_adjust=False`, yfinance returns raw unadjusted prices in the OHLC columns and includes the calculated adjusted close in its own `Adj Close` column.

**The design decision this forces:** P1-L3 locked *"always use adjusted close for return calculations; raw close is reserved for computing actual dollar transaction costs (P1-Build-5)."* Both are needed. Under `auto_adjust=True` only one is available. Therefore:

> **DECISION: `get_price_history` fetches with `auto_adjust=False` and returns both `Close` (raw) and `Adj Close` (adjusted), plus `Volume`.**

Cost: one extra column on the wire. Benefit: the Build-5 transaction-cost work does not require a second, differently-parameterized fetch of the entire universe six sprints later.

**Volume subtlety (carry into P1-Build-3):** under `auto_adjust=True` volume is split-adjusted; under `False` it is not. Taking `False` means volume is raw share count — which is what a dollar-volume liquidity factor wants (raw price × raw shares) — but a share count from 2016 for a stock that has since split 4:1 is on a pre-split basis. Record this; it will otherwise surface as an unexplained discontinuity in a liquidity factor.

**Verification step required at implementation:** print `.columns` on a real two-ticker download under both settings before writing anything else. The documented behavior is verified; behavior on the specific installed 1.3.0 is not. One `print` closes that gap.

### 1c. Yahoo's sector field is not GICS

`curriculum.md` P1-Build-3 says *"GICS sector via yfinance `.info`."* The Global Industry Classification Standard (GICS) is a licensed product jointly developed by Standard & Poor's (S&P) and MSCI, described in S&P's own material as their exclusive property. A free scraping API is not serving licensed GICS.

What Yahoo returns is its own taxonomy. yfinance's documentation shows the field as `sectorKey`, used as `yf.Sector(msft.info.get('sectorKey'))` — keys are lowercase-hyphenated strings in Yahoo's own vocabulary (`technology`, `financial-services`, `consumer-cyclical`). These do not match the eleven GICS sector names: Communication Services, Consumer Discretionary, Consumer Staples, Energy, Financials, Health Care, Industrials, Information Technology, Materials, Real Estate, Utilities.

The partition is *similar* — both cut the market roughly eleven ways — but the labels and some boundary assignments differ. Calling it "GICS" in a research memo would be a small but real accuracy failure of exactly the kind a quant reviewer notices.

**Better source, already in hand:** the Wikipedia constituent tables being scraped for the universe carry a genuine `GICS Sector` column sourced from S&P. The S&P 400 page's table columns are Symbol, Security, GICS Sector, GICS Sub-Industry, Headquarters Location, SEC filings; the S&P 500 page lists component stocks with ticker symbols, GICS sectors and sub-industries. One scrape yields universe *and* sector together, with correct labels, in one request instead of 100.

> **DECISION: sector classification comes from the same frozen Wikipedia snapshot as the universe, not from `yfinance .info`.** **Amended 2026-08-02 (see §1c-i): the taxonomy is the one native to each index — GICS for the S&P 500, ICB for the NASDAQ-100 — not GICS universally.** The S&P 500 fallback join is withdrawn: it would silently mix taxonomies, and it cannot cover the NASDAQ-100's non-US constituents anyway.

This also retires the P1-L4 carried-forward concern about `.info` reliability across 100 tickers — `.info` is never called.


---

### 1c-i. Follow-up (2026-08-02): the NASDAQ-100 page carries ICB, not GICS

The open item flagged in Section 13 ("confirm the NASDAQ-100 Wikipedia page carries GICS columns") was closed empirically: **it does not.** `https://en.wikipedia.org/wiki/List_of_NASDAQ-100_companies` publishes **ICB (Industry Classification Benchmark)**; `https://en.wikipedia.org/wiki/List_of_S%26P_500_companies` publishes GICS. This is acceptable, subject to three conditions.

#### Condition 1 - VERIFY WHICH ICB LEVEL THE COLUMN IS. This is the one that breaks the build.

ICB and GICS both use the word "Sector" for **different levels of their hierarchies**:

| | Level 1 | Level 2 | Level 3 | Level 4 |
|---|---|---|---|---|
| **ICB** (FTSE Russell) | **Industry — 11** | Supersector — 20 | **Sector — 45** | Subsector — 173 |
| **GICS** (S&P / MSCI) | **Sector — 11** | Industry Group — 24 | Industry — 68 | Sub-Industry — 157 |

ICB V.2019 provides four levels: 11 Industries, 20 Supersectors, 45 Sectors, 173 Subsectors; the structure remained stable at those counts as of August 2025. (Pre-2019 ICB had 10/19/41/114 — relevant only if an older source is ever used.)

**GICS Sector corresponds to ICB *Industry*, not ICB Sector.**

Consequence, and it is severe: if the Wikipedia column is headed **"ICB Sector," that is 45 buckets across 100 stocks — roughly 2 names per bucket.** Sector-neutral z-scoring on a two-stock peer group returns +/-1 by construction and on a one-stock group returns exactly 0. That is the Section 5d-iii failure mode arriving through a different door. If the column is headed **"ICB Industry," there are 11 buckets** and the granularity matches GICS Sector.

**Check the exact column header before writing the snapshot script.** One line of difference; weeks of debugging difference.

#### Condition 2 - label it honestly; it is not a Wikipedia quirk

The Nasdaq-100 article cites "Nasdaq Migration to New ICB Codes for NQGI Family Sector Indexes and Nasdaq Composite Index (COMP)," dated September 2020 — **Nasdaq migrated its own index family to ICB.** S&P uses GICS for its indices.

So the divergence is not an editor being sloppy: **each index provider publishes the taxonomy it actually licenses.** That reframes the situation favourably. Using ICB for the NASDAQ-100 and GICS for the S&P 500 is not a compromise; it is using each index's native classification, which is the more defensible position rather than the weaker one.

#### Condition 3 - know precisely what breaks and what does not

**Does NOT break — within a single run.** Sector-neutral z-scoring computes mean and standard deviation *within* each bucket. The math is indifferent to what the buckets are called or who defined them; it requires only that the partition be sensible and internally consistent. A NASDAQ-100 run labelled entirely with ICB is internally consistent. No adjustment needed.

**Does break — three things:**

| Risk | Consequence |
|---|---|
| Cross-universe comparison | "Momentum is strongest in Technology" across a NASDAQ-100 run and an S&P 500 run compares two differently-defined sets. Not a rounding error — a category error. |
| Memo label | Writing "GICS" for a NASDAQ-100 run is false, and is the kind of false a quant reviewer catches immediately. |
| Hardcoded taxonomy in the Section 4d-v contract | That spec hardcoded `"sector_taxonomy": "GICS sector as published in the source table"`. **Wrong — it is per-universe.** Corrected below. |

> **DO NOT build an ICB->GICS crosswalk.** Tempting because both have 11 top-level buckets, but the boundaries genuinely differ and the two schemes disagree on real companies. A hand-built mapping is a fabricated methodology with no citable source behind it. Use each index's native taxonomy and label it.

#### The larger finding this surfaces: the NASDAQ-100 is structurally lopsided

The Nasdaq-100 article states the index comprises 100 of the largest **non-financial** companies listed on Nasdaq, is limited to a single exchange, and holds financial companies in a separate index (the Nasdaq Financial-100). It also notes the index includes seven companies incorporated outside the United States.

**There are therefore structurally no Financials in the universe, and the Technology bucket is very large.** Even at the correct 11-bucket level, the sector distribution is severely lopsided — plausibly 50+ names in Technology against single digits in several others. Sector-neutral z-scoring across buckets of 55 and 3 is not one operation; it is a well-estimated one and a very noisy one glued together and then treated as comparable.

This is a methodology limitation of running a sector-neutral factor on the NASDAQ-100 *at all*, and it belongs in the memo as a stated limitation rather than being discovered in the results. It also promotes the Section 5d-iii minimum-count guard from defensive to **load-bearing**.

> **DECISION: the snapshot script records the per-bucket constituent count. P1-Build-2 refuses to sector-neutralize a bucket below threshold, falling back to universe-wide z-scoring for those names with the fallback disclosed** — rather than emitting a z-score computed against three stocks.

#### RESOLVED same-day: the page carries BOTH `ICB Industry` and `ICB Sector`

Checked directly. The NASDAQ-100 table publishes **both** columns, so Condition 1 is closed.

> **DECISION: use `ICB Industry` — the 11-bucket level and the true counterpart to `GICS Sector`.** `ICB Sector` is the 45-bucket level and would produce roughly 2 names per bucket on a 100-stock universe.

**Capture both columns in the snapshot even though P1 consumes only the coarse one.** The reason is not optionality for its own sake: **a frozen snapshot cannot be extended later without changing its `as_of` date**, which would break the reproducibility of every run already made against the old snapshot. Anything the source offers at scrape time is free now and expensive later.

**The second levels are not parallel across the two universes** — do not store them under a shared field name implying equivalence, which would be a crosswalk by the back door:

| Universe | Coarse (used in P1) | Fine (captured, unused in P1) |
|---|---|---|
| NASDAQ-100 | ICB Industry — 11 | ICB Sector — 45 |
| S&P 500 | GICS Sector — 11 | GICS Sub-Industry — 157 |

#### The footgun this creates, and a mechanical guard against it

Now that a column literally named `Sector` exists and is *not* the wanted field, the obvious loader is the wrong loader:

```python
row["ICB Sector"]        # 45 buckets — silently wrong
row["ICB Industry"]      # 11 buckets — correct
```

Neither raises. A z-score against a two-stock bucket is a clean-looking number. **This is the third instance in this sprint of a failure that returns a plausible value instead of an exception** (the others: `.mean(axis=1)` skipping NaN in §5d-iii, and `with_suffix` collapsing `BRK.B` onto `BRK` in §7b-i).

Mitigation is a runtime assertion in the snapshot script, **not** a note in a document:

```python
distinct = len({c["sector"] for c in constituents})
assert distinct <= 15, f"sector column has {distinct} distinct values — wrong ICB level?"
```

The separation is clean and cannot be straddled: the correct column yields roughly 8-10 distinct values for the NASDAQ-100 (fewer than 11, since the index has no Financials and likely no Real Estate), while the wrong column would yield 25-35. Log the actual count into the snapshot metadata alongside the assertion.

#### Snapshot metadata: record the level, not just the taxonomy

```json
"meta": {
  "sector_taxonomy": "ICB",
  "sector_level": "Industry",
  "sector_source_column": "ICB Industry",
  "distinct_sectors": 9,
  "fine_taxonomy": "ICB",
  "fine_level": "Sector",
  "fine_source_column": "ICB Sector"
}
```

`sector_source_column` is the field that makes a wrong-column bug **auditable after the fact** rather than requiring it to be re-derived from scratch.

#### One concrete cross-universe failure worth knowing

ICB Industry says `"Technology"`. GICS Sector says `"Information Technology"`. So a filter written against a NASDAQ-100 run and reused on an S&P 500 run:

```python
tech = df[df["sector"] == "Technology"]   # NASDAQ-100: ~50 names.  S&P 500: 0 names.
```

Returns an empty frame, not an error. Same shape as every other trap in this sprint. **Anything that filters or groups on sector strings must be parameterized by universe, never hardcoded to a literal.**

#### Corrections to earlier sections

| Section | Was | Now |
|---|---|---|
| 1c decision | "sector classification comes from the frozen Wikipedia GICS column" | "...from the frozen Wikipedia snapshot's **native taxonomy for that index**, which is GICS for S&P 500 and ICB for NASDAQ-100" |
| 4d-v `meta.sector_taxonomy` | Hardcoded `"GICS sector as published in the source table"` | **Per-universe**, e.g. `"ICB Industry (level 1) as published in the source table"` or `"GICS Sector as published in the source table"`. The snapshot file records it; the tool echoes it. |
| 4d-vi `get_sector_classification` meta | Same hardcoded string | Same per-universe treatment; when serving an ad-hoc ticker list spanning universes, the taxonomy field must state which snapshot each label came from, or the tool must refuse mixed-taxonomy requests. **Open item.** |
| Section 13 open item | "confirm the NASDAQ-100 page carries GICS columns" | **Closed — it does not. Replaced by "confirm which ICB *level* the column is."** |

---

## 2. The finding that changes an architecture decision: nothing crosses MCP except JSON

Not covered in Phase 1 or Phase 2. The most important new concept in this sprint.

### 2a. The intuition

Think of the MCP boundary the way you'd think of a Financial Information eXchange (FIX) session between an order management system (OMS) and a broker. Inside the OMS, an order is a rich object with references, computed fields, and links to other objects. The moment it crosses to the broker it becomes a flat tag=value text message. Nothing structural survives. Every field is flattened into text, sent, and rebuilt on the other side — and the message has a real size and a real cost.

MCP over stdio transport has the same shape. The server and the pipeline are **two separate operating-system processes**. They communicate by writing JavaScript Object Notation Remote Procedure Call (JSON-RPC) text to each other's standard input/output pipes. A pandas DataFrame is a C-level memory structure in one process's heap. It cannot be handed to another process. It is serialized to JSON text, piped, and parsed back.

Phase 2 designed `get_price_history` as if it returns price data. It returns *a JSON representation of* price data, and the size of that representation is a design variable under your control.

### 2b. Worked numeric example — the size of the wire payload

Universe: NASDAQ-100 (100 tickers). Range: 10 years ≈ **2,516 trading days**. Simplify to three fields (date, close, volume) for a clean comparison.

**Format A — list of records** (the naive `df.to_dict(orient="records")`):

```
{"date":"2016-08-01","close":102.35,"volume":28123400},
```

Byte count: `{"date":"` = 9, date = 10, `",` = 2 → 21. `"close":` = 8, value ≈ 6, `,` = 1 → 15. `"volume":` = 9, value = 8, `},` = 2 → 19. **≈ 55 bytes per row.**

**Format B — columnar** (`{"dates":[...], "close":[...], "volume":[...]}`): keys written once instead of 2,516 times.

**Format C — batch with shared date index:** the date array is paid once for all 100 tickers rather than once per ticker.

| Format | Per ticker | × 100 tickers | Saving vs. A |
|---|---|---|---|
| **A. Records** — 2,516 × 55 B | 138 KB | **13.8 MB** | — |
| **B. Columnar** — dates 2,516×13 B + close 2,516×7 B + volume 2,516×9 B + overhead | 73 KB | **7.3 MB** | 47% |
| **C. Batch + shared date index** — dates once for all, then 100 × (close + volume) | — | **4.1 MB** | **71%** |

Format C arithmetic in full:
- Dates, paid once: 2,516 × 13 B = 32,708 B ≈ 32.7 KB
- Per-ticker numeric payload: 2,516 × (7 + 9) = 40,256 B ≈ 40.3 KB
- × 100 tickers = 4,025,600 B ≈ 4,026 KB
- Total ≈ 4,059 KB ≈ **4.1 MB**

**A → C is a 71% reduction, achieved by changing the interface, not by optimizing any code.**

That 4.1 MB still has to be JSON-serialized, written to a pipe, read, and parsed — roughly a second or two of pure overhead per run on a modern machine. Not fatal. But 13.8 MB with per-row key repetition is three-plus times that for zero benefit.

### 2c. Consequence 1: `get_price_history` should take a list of tickers

Format C requires a **batch** tool — one call carrying many tickers — because the shared date index only exists if the tickers travel together.

This amends a locked decision, so both sides of the argument:

| | Per-ticker tool (`ticker: str`) — currently locked | Batch tool (`tickers: list[str]`) — proposed |
|---|---|---|
| MCP round trips per run | ~100 | 1 |
| Wire payload | 7.3 MB (Format B) | 4.1 MB (Format C) |
| Matches yfinance's native shape | No — yfinance batches internally | Yes — `download()` takes a ticker list |
| Cache granularity | Naturally per-ticker | Must be per-ticker internally anyway |
| One bad ticker | Fails only that call | Must not fail the whole batch — needs a partial-failure contract |
| Reuse by another client | Slightly more flexible | Slightly less |

The per-ticker version's one genuine advantage is error isolation, which is solvable (see §5c). The batch version's advantages are structural.

**Does this violate the P1-Arch-2 MCP-invocation-locus decision?** No. That decision states the large language model (LLM) orchestrator never makes per-ticker MCP calls itself; native Python code holds the MCP client and does the looping outside the model's context. The load-bearing claim is **the model is not in the loop**. Whether the native code makes 100 calls or 1 is orthogonal — the raw price panel still never enters any model's context either way. The batch tool strengthens the decision by removing the loop entirely.

> **DECISION (amendment to P1-Arch-4 skeleton): `get_price_history(tickers: list[str], start: str, end: str)`.** A single ticker is a list of one.

### 2d. Consequence 2: `run_research_pipeline` has to become `async`

A straight contradiction in the locked skeleton, and the P1-Build-0 lesson "async propagates upward" biting for real.

Chain of reasoning:

1. The FastMCP client API is async. The documented pattern is `async with client: result = await client.call_tool("greet", {"name": "World"})`.
2. `await` is only legal inside `async def`. So whatever function holds the MCP client must be `async def`.
3. That function is `run_research_pipeline`, which P1-Arch-4 locked as a **plain** `def` returning `tuple[FactorMetricsResult, RunMetadata]`.
4. The escape hatch would be `asyncio.run(...)` inside the sync function — except `asyncio.run()` raises if called from inside an already-running event loop.
5. And a loop is already running: the P1-Arch-4 follow-up locked `asyncio.create_task(log_event(event))` in the orchestrator, which is only legal inside a running loop. So `run_orchestrator` is async, therefore `run_research_pipeline` is called from inside a loop, therefore `asyncio.run()` inside it would crash.

> **CORRECTION to the P1-Arch-4 skeleton: `async def run_research_pipeline(factor_spec: FactorSpec) -> tuple[FactorMetricsResult, RunMetadata]`.**

**Where async stops:** the pure-pandas functions inside it (`compute_raw_factor`, `winsorize`, `sector_neutral_zscore`, the metrics functions) stay plain `def`. They are central-processing-unit (CPU)-bound. Marking them `async` would be exactly the cargo-culting the Build-0 finding warned about — an `async def` with no genuine await point inside is a plain function wearing a costume.

**Where async ends at the top:** Streamlit is synchronous. At the UI boundary in P1-Build-13, call `asyncio.run(run_orchestrator(user_query))` **once**, at the very top.

```
Streamlit (sync)
  └─ asyncio.run(...)                      ← the one boundary crossing
       └─ run_orchestrator                      async
            └─ run_research_pipeline                async  ← corrected 2026-08-02
                 ├─ await client.call_tool(...)       async (MCP)
                 └─ compute_raw_factor(...)           sync  (pandas, CPU-bound)
```

### 2e. MCP client lifecycle

A stdio client **spawns a subprocess**. Opening and closing the client per tool call would spawn and tear down a process per call. FastMCP's documented pattern for multiple operations is a single `async with` block wrapping several `call_tool` invocations.

> **DECISION: open the MCP client once per pipeline run inside `run_research_pipeline`, reuse it for every tool call in that run, close it on exit.**

Also relevant to secrets hygiene: FastMCP's stdio transport documentation notes that stdio servers inherit only a small allowlist of environment variables, and anything else — including API keys and other credentials — does not reach the server unless passed explicitly via `env`. This is a free least-privilege win: the data server cannot see `ANTHROPIC_API_KEY` unless deliberately handed it, and it has no reason to.

---

## 3. Resolving the `async def` question on the tools

Carried-forward item: measure before building concurrency machinery.

### 3a. Separating three questions that were being treated as one

| Question | What it decides |
|---|---|
| Q1. Do the three tool functions carry the `async def` keyword? | Interface shape |
| Q2. Does the blocking yfinance call get routed through `asyncio.to_thread`? | Whether the event loop stays responsive during a fetch |
| Q3. Do we fan out N concurrent fetches with `asyncio.gather`? | Whether we build real concurrency machinery |

The Build-0 finding treated these as one decision. They are not, and separating them makes two of the three easy.

**Q1: yes.** Cost is the keyword. Benefit is that the interface survives the Project 2 Polygon.io swap unchanged if Polygon ships an async client. FastMCP accepts both — the official quickstart shows a plain `def` tool, and async tools work identically.

**Q2: yes, one line.** `await asyncio.to_thread(yf.download, ...)` instead of `yf.download(...)`. This is the difference between "the event loop is frozen for 30 seconds" and "the loop is free while a worker thread does the blocking work." Even with a single client, a frozen loop means the server cannot respond to a cancellation or a `tools/list` request during the fetch. One line to avoid that is a good trade.

The entire mechanical difference (illustrative snippet, not the implementation):

```python
# Blocks the event loop for the whole fetch:
raw = yf.download(tickers, start=start, end=end, auto_adjust=False)

# Same work, on a worker thread; loop stays responsive:
raw = await asyncio.to_thread(
    yf.download, tickers, start=start, end=end, auto_adjust=False
)
```

`asyncio.to_thread` takes the **function object** (note: no parentheses after `yf.download`) plus its arguments, hands it to a thread-pool worker, and returns an awaitable.

**Q3 is the only one needing measurement**, and it is the one where the answer is most likely "no." yfinance's `download()` already threads internally across tickers. An `asyncio.gather` fan-out on top of a library that already parallelizes creates two layers of concurrency competing for the same rate-limited endpoint — and Yahoo rate-limits, with yfinance shipping a dedicated `YFRateLimitError` for exactly this case.

### 3b. The stopwatch harness

Throwaway script, not part of the server. Run it, record the numbers, delete it. Three timings over the same 100 tickers and the same date range:

| Run | What | Rough shape |
|---|---|---|
| **T1** | One batch call: `yf.download(all_100, start, end)` | 1 call, yfinance threads internally |
| **T2** | Sequential loop: 100 separate `yf.download(one, ...)` calls | 100 calls, no concurrency |
| **T3** | `asyncio.gather` of 100 `asyncio.to_thread(yf.download, one, ...)` | 100 calls, your concurrency |

Structure:

```python
t0 = time.perf_counter()
raw = yf.download(tickers, start=START, end=END, auto_adjust=False)
print(f"T1 batch: {time.perf_counter() - t0:.1f}s, rows={len(raw)}")
```

Record **three** things per run, not one: wall time, row count returned, and whether any ticker came back empty or raised. A run that is fast because it silently dropped 30 tickers is not a fast run.

### 3c. Decision rule — pre-committed before seeing the numbers

Pre-committing to the rule before seeing data is the same discipline as P1-LB2's holdout: it prevents rationalizing whichever answer was already preferred.

| Condition | Decision |
|---|---|
| T1 < 30s and no rate-limit errors | **Batch only.** No fan-out. Q3 = no. |
| T1 between 30s and 90s | **Batch only, but chunk** into groups of ~25 tickers, sequentially, to bound memory and give partial progress. Still no `gather`. |
| T1 > 90s **and** T3 < T1/2 **and** T3 has no rate-limit errors | Fan-out is justified. Build it. |
| T3 produces rate-limit errors at any T1 | **Fan-out rejected regardless of speed.** A faster path that gets throttled is not faster. |

**Stated prior, on the record:** T1 is expected to land in the first row. A 100-ticker, 10-year batch download is a routine yfinance workload. If it does, the correct outcome of this entire thread is one `asyncio.to_thread` line and *zero* concurrency machinery — and the honest write-up is "I measured, the simple thing was fast enough, so I didn't build the complicated thing."

---

## 4. The three tools

### 4a. Signatures

```python
@mcp.tool
async def get_price_history(
    tickers: list[str], start: str, end: str
) -> dict: ...

@mcp.tool
async def get_universe_constituents(universe: str) -> dict: ...

@mcp.tool
async def get_sector_classification(tickers: list[str]) -> dict: ...
```

**Dates as `str`, not `datetime.date`.** JSON has no date type. A `date` in the signature means FastMCP generates a schema with a string-format-date constraint and then parses it — extra machinery for something immediately re-serialized. Take `str` in ISO-8601 (`"2016-08-01"`) and validate it explicitly, so the error message you control is the one the caller sees. Document the format in the docstring, since the docstring is what a model reads.

**`dict` as return type, not a Pydantic model.** Tempting given the P1-Arch-4 pattern, but resist it for the price payload specifically: the columnar structure is a bag of parallel arrays whose keys are ticker symbols, which a fixed model cannot express without dynamic field creation. `dict` is honest about what it is. Pydantic's job in this project is enforcing trust boundaries on LLM output; this boundary's producer is your own deterministic code, so the risk profile differs.

**Type hints are load-bearing in this file** (P1-Build-0 finding). FastMCP inspects them to generate the input JSON Schema. A wrong hint here is a wrong schema is a model calling the tool with wrong argument types. This is the file that most justifies adding a type checker (§8).

### 4b. Docstrings are product surface

The P1-Build-0 finding reclassified these as model-facing tool descriptions, held to the P1-LA2 tool-description-quality standard.

| Bad — a developer comment | Good — a tool description |
|---|---|
| `"""Get price history."""` | `"""Fetch daily historical prices for one or more US-listed equities.`<br><br>`Returns both raw close (actual traded price) and adjusted close (corrected for splits and dividends; use this for return calculations).`<br><br>`Dates must be ISO-8601 'YYYY-MM-DD'. Tickers use Yahoo convention: share classes are hyphenated (BRK-B, not BRK.B).`<br><br>`Tickers with no data in the range are returned in the 'missing' key rather than raising."""` |

The bad version tells a reader nothing they could not guess from the function name. The good version answers the four questions a caller actually has: which price to use for what, what date format, what ticker format, and what happens on partial failure. That last one is the difference between a caller that handles missing data and one that silently computes a factor on 87 stocks while believing it has 100.

**Mechanical trap (carried from P1-Build-0):** any hand-written decorator wrapping one of these must use `@functools.wraps(func)`. Without it, the wrapper's `__name__` is literally `"wrapper"` and its `__doc__` is `None` — FastMCP reads both, so the result is a tool named `wrapper` with no description.

### 4c. Server construction and transport

```python
from fastmcp import FastMCP

mcp = FastMCP("yfinance-data", mask_error_details=True)

if __name__ == "__main__":
    mcp.run()   # stdio is the default transport
```

The FastMCP quickstart confirms `mcp.run()` with stdio for local servers and `mcp.run(transport="http", port=8000)` for remote. Stdio is the locked choice — no ports, no network surface, the client spawns and owns the process lifecycle.

`mask_error_details=True` is deliberate; see §5a.

**Security check against the P1-LA10 least-privilege requirement.** The requirement was: only price and sector tools, no generic query tool, no filesystem-write tool, no outbound capability. This server writes to a cache directory. Is that a violation? No, and the distinction matters: **there is no exposed tool that takes a path.** The cache directory is a hardcoded constant internal to the implementation. A caller — model or otherwise — has no way to name a file. That is the P1-LA10 principle exactly: the control is that the function does not exist, not that the model is asked nicely not to call it.

---

## 4d. Consolidated response contracts (follow-up clarification, 2026-08-02)

Surfaced by the question "what is the desired response shape from `get_price_history` and `get_universe_constituents`." Both had been specified in fragments across Sections 5c, 5d and 7b-i and never assembled; `get_universe_constituents` had never been specified at all. This section is the authoritative contract and **supersedes the response sketch in Section 5c**. These are the shapes Test 7 (schema round-trip) asserts against.

### 4d-i. `get_price_history`

```json
{
  "schema_version": 1,
  "dates": ["2016-08-01", "2016-08-02", "..."],
  "adj_close": {"AAPL": [102.35, 102.81, "..."], "BRK.B": ["..."], "FTR": [null, null, "..."]},
  "raw_close": {"AAPL": ["..."], "BRK.B": ["..."], "FTR": ["..."]},
  "volume":    {"AAPL": ["..."], "BRK.B": ["..."], "FTR": ["..."]},
  "coverage": {
    "AAPL":  {"first": "2016-08-01", "last": "2026-08-01", "observations": 2516},
    "BRK.B": {"first": "2016-08-01", "last": "2026-08-01", "observations": 2516},
    "FTR":   {"first": "2016-08-01", "last": "2021-04-30", "observations": 1183}
  },
  "normalized": {"BRK.B": "BRK-B"},
  "meta": {
    "source": "yfinance",
    "source_version": "1.3.0",
    "auto_adjust": false,
    "interval": "1d",
    "requested_start": "2016-08-01",
    "requested_end": "2026-08-01",
    "retrieved_at_utc": "2026-08-02T14:03:11Z",
    "cache_hits": 98,
    "cache_misses": 2
  }
}
```

### 4d-ii. Three changes from the earlier fragments, with reasoning

**Change 1 - `missing` is replaced by `coverage`, which covers every requested ticker rather than only the broken ones.**

Section 5c specified `missing` as an exception list. That is the weaker design, and the reason generalizes: **an exception list requires the server to classify a ticker as broken, and any bug in that classification means a problem ticker silently fails to appear.** A uniform per-ticker record has no classification step, so there is nothing to get wrong. The caller derives the categories it needs:

| Category | Predicate the caller applies |
|---|---|
| Fully absent | `observations == 0` |
| Truncated (delisted mid-range) | `last < requested_end` |
| Interior holes (halts, sparse trading) | `observations < number of index positions between `first` and `last`` |

Cost: ~100 small records instead of ~3, roughly 8 KB against a 4.1 MB payload. Irrelevant.

**Change 2 - every requested ticker appears in all three series maps, always, including fully dead names as all-null arrays.**

This gives the adapter a hard invariant to assert: `set(adj_close) == set(raw_close) == set(volume) == set(coverage) == set(requested)`. No branching, no conditional key lookup, no partial-shape handling. An all-null column costs about 12.6 KB (`"null,"` x 2,516 dates), which buys uniformity very cheaply.

Consequence worth noting: Section 5d's Gotcha 1 (an all-null column becoming `object` dtype) is now *guaranteed* to occur on delisted names rather than merely possible. That is acceptable precisely because the adapter passes `dtype="float64"` unconditionally - a guaranteed failure mode with a guaranteed mitigation is safer than an intermittent one.

**Change 3 - derivable fields are cut.**

The first draft of these contracts included `count` and `sector_counts` in the universe payload and a `kind` discriminator in `coverage`. All three derive from data already present in the payload. Including them creates two sources of truth that can disagree after a bug, and a wire payload is the wrong place to lose that argument. The adapter computes them.

> **RULE: a payload carries facts, not conclusions drawn from those facts.**

### 4d-iii. Invariants the adapter asserts on `get_price_history`

- `len(dates) >= 1` - an empty result is a Section 5b *total failure* and raises `ToolError` rather than returning an empty payload
- every array in every series map has `len == len(dates)`
- `dates` parses as ISO-8601 and is strictly increasing
- the four key sets listed in Change 2 are identical
- every key in `normalized` appears in the series maps, since `normalized` is keyed by the *requested* string

**What `dates` actually is:** the union of trading days *actually observed* across the requested tickers within the range, sorted ascending. **Not an exchange calendar** - no calendar is available, and presenting the index as one would be fabricated precision. Recorded explicitly so the memo does not overclaim.

### 4d-iv. Field notes on `get_price_history`

| Field | Decision and reasoning |
|---|---|
| `normalized` | Flat `{requested: vendor}` map containing **only entries that changed**; empty dict when nothing did. **This closes the open item flagged in Section 7b-i.** Flat rather than a list of records because there is exactly one fact per entry; `coverage` uses nested objects because it has three. |
| `schema_version` | One integer that lets a client fail loudly instead of raising `KeyError` when the shape changes at the P2 Polygon.io swap. |
| `meta` | Deliberately structured, not prose. An earlier draft carried a `price_basis` string explaining what adjusted close means - a maintenance smell, since prose in a payload drifts from the code. The payload carries `auto_adjust: false`; the **memo module owns the sentence**. |
| `cache_hits` / `cache_misses` | Counts, not a per-ticker map. Enough to answer "did this run touch the network" for `RunMetadata` without O(n) noise. |

### 4d-v. `get_universe_constituents`

```json
{
  "schema_version": 1,
  "universe": "nasdaq100",
  "as_of": "2026-08-02",
  "constituents": [
    {"ticker": "AAPL",  "name": "Apple Inc.",              "sector": "Information Technology"},
    {"ticker": "BRK.B", "name": "Berkshire Hathaway Inc.", "sector": "Financials"},
    {"ticker": "XYZ",   "name": "Example Corp.",           "sector": "Unknown"}
  ],
  "meta": {
    "source_url": "https://en.wikipedia.org/wiki/Nasdaq-100",
    "snapshot_file": "nasdaq100_2026-08-02.json",
    "symbol_convention": "canonical",
    "sector_taxonomy": "ICB Industry (level 1) as published in the source table"
  }
}
```

**`sector_taxonomy` is per-universe, not a constant** — GICS Sector for the S&P 500, ICB Industry for the NASDAQ-100. See §1c-i. The snapshot file records it and the tool echoes it; nothing hardcodes a taxonomy name.

**Why records here and columnar for prices - this looks inconsistent with Section 2b and is not.** Prices are O(dates x tickers) = 251,600 values, where per-row key repetition costs 6.5 MB. Constituents are O(tickers) = 100 records, about 7 KB in total. The columnar optimization buys nothing at that size and costs readability.

> **RULE: optimize the shape that is large. Prefer the self-describing form everywhere else.**

Field notes:

| Field | Decision and reasoning |
|---|---|
| `ticker` | **Canonical dotted form** (`BRK.B`) per Section 7b-i. This tool's output feeds `get_price_history`'s input, and Yahoo's hyphen convention lives only inside `shared/data/`. |
| `sector` | Included here, which raises why `get_sector_classification` also exists. Sector is an attribute of the constituent record in the snapshot file; splitting it would force the pipeline into two calls to reconstruct one row of one table. `get_sector_classification` serves the case this tool cannot: an ad-hoc ticker list from a `FactorSpec` that is not a named universe. **Same loader function, two views - they cannot disagree.** |
| `"Unknown"` | A normal sector value per Section 7c. No special-casing, no separate list. |
| Survivorship | **No disclosure prose in the payload.** It carries the facts (`as_of`, `source_url`); the memo module owns the sentence and interpolates them. Prose in a data payload drifts from the code; facts in a payload cannot. But the facts must be *present*, or the memo has to invent them - which is how a disclosure becomes decorative. |

### 4d-vi. `get_sector_classification`, for completeness

```json
{"schema_version": 1,
 "as_of": "2026-08-02",
 "sectors": {"AAPL": "Information Technology", "ZZZZ": "Unknown"},
 "meta": {"snapshot_file": "nasdaq100_2026-08-02.json",
          "sector_taxonomy": "GICS sector as published in the source table"}}
```

Every requested ticker is present; unknown ones map to `"Unknown"` rather than being absent - the same uniformity argument as `coverage` in Change 2.

---

## 5. Errors: what "bad inputs fail cleanly" means

### 5a. The mechanism

FastMCP splits exceptions into two classes. Raise `ToolError` for errors the model should see — its message is always delivered to the client regardless of the `mask_error_details` setting. Any other exception is treated as internal; with `mask_error_details=True` the client sees a generic message instead of a stack trace. `ToolError` lives at `fastmcp.exceptions`, and `mask_error_details` is a real `FastMCP(...)` constructor argument.

The split maps onto a familiar trading-systems distinction: a **reject** (the counterparty tells you exactly what was wrong with the order so you can fix and resubmit) versus an **internal error** (something broke on their side; you get an error code, not their stack trace).

```python
from fastmcp.exceptions import ToolError

if start_date > end_date:
    raise ToolError(f"start ({start}) must be earlier than end ({end}).")
```

On the client side, `client.call_tool(...)` raises `ToolError`; alternatively pass `raise_on_error=False` and inspect `result.is_error`. The pipeline should let it raise — a failed data fetch is not something to paper over.

### 5b. The taxonomy — three kinds of failure, three responses

The carried-forward item says: raise a specific informative exception; never return `None`, an empty DataFrame, or an error dict. Correct but underspecified — there are three distinct failure classes and they do not all get the same treatment.

| Class | Example | Response | Why |
|---|---|---|---|
| **Input validation** — the caller is wrong | `start="08/01/2016"`, `end` before `start`, `tickers=[]`, unknown universe name | `raise ToolError` naming the exact violated rule | Caller can fix and retry. Message must name the field and the rule. |
| **Total upstream failure** — nothing came back | Yahoo down, rate limit hit, zero rows for every ticker | `raise ToolError` naming the cause | The run cannot proceed on no data. Failing loudly is correct. |
| **Partial data gap** — some tickers have no data | 3 of 100 delisted mid-range | **Return** in a `missing` key, do not raise | Structural, not a bug. See below. |

The third row needs defending because it looks like it contradicts "never return an error dict."

It does not, and the reason is a finance reason rather than an engineering one. A ticker with no data over part of the range is **the survivorship-bias problem physically arriving at the door.** P1-L2 and P1-L8 locked survivorship bias as a disclosed, unsolved limitation. If `get_price_history` raises on the first delisted name, the NASDAQ-100 backtest is unrunnable. If it silently drops them, the system has *implemented* survivorship bias in code while the memo claims merely to disclose it. Neither is acceptable.

Returning them structurally is the third option: the data that exists comes back, the names that do not are enumerated, and the pipeline can count them into `RunMetadata` so the validator can see the number. The gap becomes a fact the system knows about itself.

> **NEW CARRIED-FORWARD ITEM → P1-Build-5/7:** the pipeline must propagate the `missing` count into `RunMetadata`.
> **NEW CARRIED-FORWARD ITEM → P1-Build-8:** the validator check table should gain a row flagging a run where missing tickers exceed some fraction of the universe.

### 5c. Worked example — a five-ticker call with one bad input and one gap

Call: `get_price_history(["AAPL", "MSFT", "NEE", "FTR", "BRK.B"], "2016-08-01", "2026-08-01")`

| Ticker | What happens | Where it lands |
|---|---|---|
| AAPL | 2,516 rows | `data` |
| MSFT | 2,516 rows | `data` |
| NEE | 2,516 rows | `data` |
| FTR | Delisted 2021 — 1,100 rows then nothing | `data` (partial) + noted in `missing` with its last date |
| `BRK.B` | Not a Yahoo symbol as written — normalized to `BRK-B` **by the server** (see §7b-i) before the fetch; if it still returns nothing, `missing` | `data`, keyed back as `"BRK.B"` — the caller's exact string |

**Note (2026-08-02 follow-up): the response sketch below is superseded by the authoritative contract in Section 4d.** It is retained because the worked example of *which ticker lands where* is still correct; only the field names and the coverage-vs-missing structure changed. In the current contract, `missing` is replaced by `coverage`, which reports every requested ticker rather than only the broken ones.

Response shape (superseded — see Section 4d-i):

```
{"dates": [...2516 ISO strings...],
 "adj_close": {"AAPL": [...], "MSFT": [...], "NEE": [...], "FTR": [...]},
 "raw_close":  {...},
 "volume":     {...},
 "missing":    [{"ticker": "FTR", "last_date": "2021-04-30",
                 "reason": "no data after 2021-04-30"}]}
```

Every array is the same length as `dates`, with `null` where a value is absent. That invariant — **all arrays parallel to a single date index** — is what makes reconstruction on the client side a one-liner and what makes the shared-date-index savings from §2b real.

Contrast: the same call with `start="08/01/2016"` fetches no data at all and raises `ToolError("start must be ISO-8601 'YYYY-MM-DD'; got '08/01/2016'.")`. The caller can act on that. `ToolError("invalid input")` would be useless, and returning an empty result would be actively harmful — P1-Build-0's exact warning: an empty DataFrame flowing silently downstream surfaces four modules later as a nonsensical IC.

---

### 5d. Reading the payload into pandas, and what downstream functions should receive (follow-up clarification, 2026-08-02)

Surfaced by two follow-up questions: how does the §5c response shape get read into a pandas DataFrame, and should downstream functions receive the raw JSON or a processed DataFrame. All numeric behaviour below was executed and verified, not asserted.

#### 5d-i. The shape is three panels sharing one index, not one table

`adj_close`, `raw_close`, and `volume` are each a (dates x tickers) grid. `dates` is the shared index. `missing` and `normalized` are metadata about the fetch, not data, and belong in no frame. So reconstruction produces **three** DataFrames plus two metadata objects carried alongside.

#### 5d-ii. Manual first, then the library built-in

**Manual** - transpose the dict-of-columns into row-major, then build from a nested list:

```python
idx = pd.to_datetime(payload["dates"]); idx.name = "date"
tickers = list(payload["adj_close"])
rows = [[payload["adj_close"][t][i] for t in tickers] for i in range(len(idx))]
manual = pd.DataFrame(rows, index=idx, columns=tickers, dtype="float64")
```

**Library:**

```python
lib = pd.DataFrame(payload["adj_close"], index=idx, dtype="float64")
```

**Verified: `manual.equals(lib)` returns `True`.**

What the constructor does: a `dict` of `{name: sequence}` is pandas' native column-wise input - each key becomes a column, each list becomes that column's values, and the passed `index` labels the rows. The manual version performs the transposition explicitly; the constructor performs it in C.

Worth noticing: **the wire format chosen in Section 2b purely for size happens to be exactly pandas' native constructor signature.** A convenience rather than a design justification, but it means reconstruction is one line instead of a parsing routine - a second dividend from the columnar choice.

#### 5d-iii. Three gotchas, all verified against a live run

**Gotcha 1 - omit `dtype=` and an all-null column silently becomes `object`.**

| Column in the test payload | Without `dtype=` | With `dtype="float64"` |
|---|---|---|
| `AAPL` (all floats) | `float64` | `float64` |
| `NEE` (floats + one `null`) | `float64` | `float64` |
| `FTR` (all `null`) | **`object`** | `float64` |

An `object` column breaks every numeric operation downstream - `.pct_change()`, `.rank()`, `.mean()` either raise or return nonsense depending on the operation. It occurs only for *fully* delisted names, i.e. exactly the case you least want failing strangely. **Always pass `dtype="float64"` explicitly.**

**Gotcha 2 - Volume needs its own dtype decision.** Verified dtypes without `dtype=`: `AAPL` -> `int64`, `NEE` -> `float64`, `FTR` -> `object`. Three dtypes in one frame, determined by which stocks happened to have gaps.

| Option | Result | Cost |
|---|---|---|
| `dtype="float64"` | Uniform, NaN works | Share counts become floats; precision loss only above 2^53 shares, which never occurs in practice |
| `.astype("Int64")` (pandas nullable) | Stays integer, `<NA>` for gaps | Slightly slower, some older numpy interop is awkward |

**Recommendation: `float64`**, for one dtype across the whole panel; the precision concern is theoretical at equity share counts.

**Gotcha 3 - the dangerous one: `.mean(axis=1)` skips NaN silently.** Verified output from the test payload:

| Date | AAPL | NEE | FTR | `.mean(axis=1)` | Stocks actually used |
|---|---|---|---|---|---|
| 2026-07-29 | 211.20 | 74.10 | NaN | 142.65 | 2 |
| 2026-07-30 | 213.05 | 74.55 | NaN | 143.80 | 2 |
| 2026-07-31 | 212.40 | NaN | NaN | **212.40** | **1** |

The last row is a cross-sectional mean of a single stock, returned as a number with no warning. This lands directly on P1-L4's winsorize-then-z-score pipeline, where mean and standard deviation are computed cross-sectionally per date: a z-score against a one-stock "peer group" is exactly zero by construction, and against a two-stock group is +/-1 by construction. Neither is a signal; both look like one.

> **NEW CARRIED-FORWARD REQUIREMENT -> P1-Build-2 / P1-Build-3:** every cross-sectional operation must carry a **minimum-count guard**. Compute `df.count(axis=1)` per date and mask dates below a threshold to NaN rather than emitting a z-score (candidate threshold ~20 names for a quintile construction, to be decided at Build-4 against the bucket-size reasoning in P1-L5). The per-date count should also feed `RunMetadata`, since "how many dates were dropped for a thin cross-section" is a methodology fact the validator should see rather than a silent internal detail.

#### 5d-iv. Wide, long, or MultiIndex columns

| Layout | Shape | Good for | Bad for |
|---|---|---|---|
| **Wide** (dates x tickers, one frame per field) | 2,516 x 100 | Cross-sectional ops: `.rank(axis=1)`, `.mean(axis=1)`, quintile bucketing, IC per date | Grouping by sector |
| **Long / tidy** (date, ticker, adj_close, ...) | 251,600 x 5 | `groupby(["date","sector"])` for sector-neutral z-scoring | Every cross-sectional op becomes a groupby; ~10x the memory |
| **MultiIndex columns** (field, ticker) | 2,516 x 300 | Holding all three fields in one object | Slicing syntax becomes noisy |

P1's dominant access pattern is cross-sectional per date - factor calc, winsorization, z-scoring, bucketing, and IC all operate across tickers at a single date. **Wide is the right default.** Sector-neutral z-scoring is the one exception and does not require long form: `df.groupby(sector_map, axis=1)` groups columns directly by a ticker->sector mapping.

Note the symmetry: wide is also what yfinance hands you natively - a multi-ticker `download()` returns MultiIndex columns, and `raw["Close"]` slices out precisely the wide frame wanted. The server transposes wide -> columnar JSON; the client transposes back. No information is lost in either direction.

#### 5d-v. JSON or DataFrame as input to downstream functions?

**Neither travels far. The dict has exactly one lifetime: from `client.call_tool()` to one adapter function. Nothing downstream of that adapter ever sees it.**

Three reasons, in increasing order of importance:

1. **A `dict` type hint tells mypy nothing.** `payload["adj_clse"]` is a runtime `KeyError` six functions deep, at minute four of a run. P1-Arch-4's entire interface-first discipline exists to catch that class of mismatch on paper; passing `dict` around opts every downstream function out of it.
2. **Every consumer re-parses, and they diverge.** If `factor_calc` takes the payload it builds a DataFrame; so does `portfolio_construction`; so does `factor_metrics`. Three independent `dtype=` decisions, one of which will be forgotten - reproducing the `object`-dtype bug of Gotcha 1 in exactly one code path. One conversion, one place, gotchas handled once.
3. **It leaks the transport format inward - the same principle as the Section 7b-i ticker question.** The keys `"adj_close"` / `"raw_close"` / `"dates"` are `shared/data`'s serialization choice. If `factor_calc.py` knows those strings, changing the wire format at the P2 Polygon.io swap breaks `factor_calc.py` - precisely the leak closed by keeping Yahoo's hyphen convention inside `shared/data/`.

Two instances of the same failure shape in two consecutive follow-ups makes this a load-bearing pattern rather than a one-off:

> **PRINCIPLE: a transport or vendor detail - symbology, wire format, column names - must not outlive the adapter that handles it.** One function absorbs it; everything past that function speaks the domain's own vocabulary.

#### 5d-vi. What the adapter returns

Not three loose DataFrames: they share an index invariant nothing would enforce, and every downstream signature would have to repeat all three plus the metadata.

```python
@dataclass(frozen=True)
class PricePanel:
    adj_close: pd.DataFrame     # dates x tickers, float64
    raw_close: pd.DataFrame     # dates x tickers, float64
    volume:    pd.DataFrame     # dates x tickers, float64
    missing:   list[MissingTicker]
    normalized: dict[str, str]
```

**Why a frozen dataclass and not a Pydantic model** - a consistency check against P1-Arch-4, not an exception to it. That lesson locked: Pydantic where a real trust boundary is crossed (LLM output, subagent handoffs); plain types where the producer is already-trusted internal code. `PricePanel` is built by your own deterministic adapter. Pydantic also cannot meaningfully validate a DataFrame - it requires `arbitrary_types_allowed` and returns no actual checking, i.e. ceremony without enforcement. `frozen=True` because the panel is the run's input and nothing downstream should mutate it in place.

It stays **out of `schemas.py`**, which deliberately holds only the six models crossing agent boundaries and deliberately avoids a pandas import. New module: `modules/p1_factor_research/pipeline/panel.py`, holding `PricePanel` and `panel_from_payload()`.

#### 5d-vii. Where validation goes

The payload does cross a process boundary and can be malformed - a truncated pipe write, a server-side bug. Validate **in the adapter**, explicitly, before constructing anything:

- every array in every field has `len == len(dates)`
- `dates` parses and is strictly increasing
- the ticker key sets match across all three fields
- every ticker named in `missing` is accounted for

Explicit `raise` statements suffice here rather than a Pydantic model, because the producer is your own server on a local pipe - fallible, not adversarial. **If this MCP server were third-party, that judgment flips** and the payload would warrant a real schema. Recording the condition makes this a decision rather than an omission.

#### 5d-viii. The parsed dict is larger than the wire

The JSON *text* is ~4.1 MB (Section 2b). The *parsed Python objects* are considerably larger: 100 tickers x 2,516 dates x 3 fields = 754,800 values, each a Python `float` object (~24 bytes) plus an 8-byte list pointer, ~32 bytes each -> **~24 MB**. The same data as three float64 DataFrames: 754,800 x 8 bytes ~= **6 MB**.

The dict is therefore roughly **4x the memory of the frames it becomes**, and holding it alongside them means carrying ~30 MB where 6 MB would do. Not fatal at NASDAQ-100 scale; it begins to matter at S&P 500 scale (5x the tickers). Another reason the adapter should convert immediately and let the payload fall out of scope.

---

## 6. The cache

### 6a. The problem, restated precisely

P1-L3 established the mechanic, worth restating because it is counterintuitive: **adjusted close is not a historical fact, it is a derived value that changes.** Raw close on 2016-08-01 is frozen forever. Adjusted close on 2016-08-01 changes every time the issuer pays a dividend or splits, because the entire history is rescaled.

So the naive cache — "I have AAPL 2016-2026, I'll reuse it" — is wrong in a way that produces no error, just silently stale numbers.

### 6b. Cache key design — the mistake to avoid first

Obvious approach: key on `(ticker, start, end)`. Wrong, and it fails in a way that is easy to miss because it never errors — it just never hits.

| Run | Request | Naive key `(ticker,start,end)` | Better key `(ticker, interval, auto_adjust)` |
|---|---|---|---|
| 1 | AAPL 2016-01-01 → 2026-01-01 | miss, store | miss, store canonical max range |
| 2 | AAPL 2018-01-01 → 2020-01-01 | **miss** (different key) → re-download | **hit** → slice from cached range |
| 3 | AAPL 2016-01-01 → 2026-08-01 | **miss** → re-download | **hit** if cached range covers it, else extend |

> **DECISION: cache one canonical maximal range per ticker; serve narrower requests as slices.** The key is `(ticker, interval, auto_adjust)`. The stored range is metadata, not part of the key.

### 6c. Detecting invalidation cheaply — the anchor check

The question is "has an adjustment event occurred since I cached this." The obvious route is fetching each ticker's corporate-action history and fingerprinting it — a separate HTTP call per ticker, 100 extra requests, which is exactly the cost the cache exists to avoid.

Better: **test the thing you actually care about, not a proxy for it.** What matters is whether the historical adjusted series has moved. So re-fetch one old day and compare.

Pick an **anchor date** — one trading day near the *start* of the cached range, chosen because it accumulates every adjustment factor since. Store its adjusted close in the metadata sidecar. On a cache hit, re-fetch a small window containing the anchor and compare.

Cost: a small window for all 100 tickers is **one batched `yf.download` call**, not 100 — the same short date range is fetched for every ticker at once. One request validates the entire cache.

> **Qualified by §6h-iv (same-day follow-up):** this holds only if all anchor dates coincide, and they do not — a later-listing ticker's anchor sits years after a long-listed one's. Resolved by defining a single `GLOBAL_ANCHOR` at the first trading day on or after `FETCH_START` and demoting tickers without data there to misses.

**Worked example — AAPL, three sessions:**

| Session | Cached anchor value (2016-08-01) | Re-fetched anchor | Relative difference | Verdict |
|---|---|---|---|---|
| 1 (initial) | — | 102.3512 | — | Miss → download 2,516 rows, store |
| 2 (three days later) | 102.3512 | 102.3512 | 0 | **Hit** → serve from cache |
| 3 (after a $0.27 dividend at a ~$232 price) | 102.3512 | 102.2321 | 1.16 × 10⁻³ | **Invalidate** → full re-download |

Session 3 arithmetic in full:
- Dividend multiplier applied to every prior adjusted price: 1 − (0.27 / 232) = 0.998836
- New anchor value: 102.3512 × 0.998836 = 102.2321
- Relative difference: (102.3512 − 102.2321) / 102.3512 = 0.001164 = 1.16 × 10⁻³

**Choosing the tolerance.** Exact equality is expected when nothing changed, so the tolerance only absorbs floating-point round-trip through JSON and Parquet. Use a relative tolerance of **1 × 10⁻⁶**. Margin sanity check: the smallest realistic event is roughly a $0.01 dividend on a $500 stock = 2 × 10⁻⁵ relative — twenty times the tolerance. Comfortable separation, no false positives from float noise, no false negatives from small dividends.

**Direction check** (easy to get backwards): a **new dividend makes historical adjusted prices go down.** Adjusted price = raw × cumulative factor, and each dividend multiplies that factor by something less than one. Splits work the same way (a 4:1 split divides historical adjusted prices by 4). Both move in the same direction and both are caught by the same check.

### 6d. Metadata sidecar — what to store and why each field earns its place

```
cache/
  AAPL.parquet
  AAPL.meta.json
```

| Field | Why it's there |
|---|---|
| `ticker` | Guards against a mismatched pair after a rename |
| `range_start`, `range_end` | Determines whether a request is a slice or needs an extend |
| `auto_adjust` | A cache written under one setting is **not interchangeable** with the other |
| `anchor_date`, `anchor_adj_close` | The §6c invalidation check |
| `row_count` | Cheap corruption check — compare to the Parquet's length on load |
| `fetched_at_utc` | Staleness reporting and debugging |
| `yfinance_version` | **The one people skip.** The 0.2.54 `auto_adjust` flip is the precedent: a library upgrade silently changed what `Close` meant. A cache written by a different yfinance version is suspect. |

The general principle behind that last row: **a cache must record the semantics under which it was written, not just the data.** Data plus a version string is auditable; data alone is a guess.

### 6e. Storage format

| Format | Size (2,516 rows) | Preserves dtypes | New dependency | Notes |
|---|---|---|---|---|
| CSV | ~150 KB | No — dates and floats re-parsed on every load | None | Slow, lossy on the DatetimeIndex |
| Pickle | ~60 KB | Yes | None | Fragile across pandas versions; arbitrary-code-execution risk on load |
| **Parquet** | **~40 KB** | **Yes** | `pyarrow` | Columnar, typed, fast |

> **DECISION: Parquet.** One dependency, and it pays for itself in dtype fidelity alone — the DatetimeIndex surviving a round trip without re-parsing eliminates a whole class of silent date bugs.

`pyarrow` is not in the current `pip freeze`. Add it, and re-run `pip check` afterward — the 2026-08-02 lesson applied.

### 6f. Atomic writes

P1-Build-0's context-manager section made the point abstractly: a cache file left open on an exception can be truncated on disk, and the next run reads a corrupt cache with no error raised.

The fix is two lines, the standard pattern:

```python
tmp = path.with_suffix(".tmp")
df.to_parquet(tmp)
tmp.replace(path)          # os.replace under the hood — atomic on POSIX
```

Write to a temp name, then rename. Rename is atomic on the filesystem: either the old file is there or the new one is, never a half-written one. If the process dies mid-write, the result is an orphan `.tmp` and an intact previous cache.

**Order matters:** write the data file first, *then* the metadata sidecar. If metadata is written first and the process crashes, the metadata claims data that is not there. Data-then-metadata means a crash leaves orphan data and no metadata, which reads as a cache miss — the safe failure direction.


---

## 6g. The date range: fixed, not rolling — and there are two start dates (follow-up, 2026-08-02)

Surfaced by the question "am I downloading 10 years, and is it current-date minus 10 years or anchored to a fixed start?" The worked examples throughout this lesson used `2016-08-01 -> 2026-08-01`, which is a *rolling* window relative to today, and that was never a decision — it was an artefact of writing examples on 2026-08-02. Checked against the split spec: CONTEXT.md records the 84/36-month split as **explicitly illustrative, not a locked data range**, with the exact range deferred to P1-Build-5 "to be finalized against actual yfinance data availability at build time." So the question is genuinely open, and the *fetch* range has to be decided here even though the *split* belongs to Build-5.

### 6g-i. Rolling is wrong, and the decisive reason is the holdout

P1-LB2 locked: the holdout is examined **exactly once**; `chronological_three_way_split(touch_holdout: bool = False)` makes it structurally awkward to reach; `holdout_touched` is tracked in `RunMetadata`.

A rolling end date means **the holdout gains new months continuously.** "Examined once" stops being a coherent claim — the holdout examined on Monday is not the holdout that exists on Friday. And worse, a rolling window *manufactures a legitimate-sounding reason to look again*: "there's new data now." That is precisely the rationalization the discipline exists to block, and a rolling window supplies it for free.

Three further reasons:

| Problem | With a rolling window |
|---|---|
| Cache (§6b) | "One canonical maximal range per ticker" becomes a moving target; the range extends every day, and the anchor date shifts too if `start` rolls |
| Reproducibility | The same configuration run a week apart produces different numbers with no configuration difference to explain them. The memo's figures are not reproducible. |
| Universe consistency | The universe snapshot is frozen at a fixed `as_of`. A price window drifting past it means applying August-2026 membership to later prices, with the mismatch growing silently. |

> **DECISION: both endpoints are fixed absolute dates, stored as constants, never computed from `datetime.today()`.**

### 6g-ii. There are two start dates, and conflating them silently costs a year

Not specified anywhere prior to this follow-up.

- **Analysis start** — the first date a signal is computed and the first training fold begins.
- **Fetch start** — how far back prices must actually be pulled.

They are not the same. The gap is **lookback burn-in**: a 12-month momentum signal with a 1-month skip needs 13 months of prior prices before it can produce its first value.

Worked, assuming analysis starts 2016-01-01:

| | Fetch start = 2016-01-01 (naive) | Fetch start = 2014-01-01 [see note] |
|---|---|---|
| First date momentum is computable | 2017-02-01 | 2016-01-01 |
| Monthly rebalance dates lost to NaN | 13 | 0 |
| As a share of a 127-month analysis window | **10.2%** | 0% |
| Where the loss falls | The **oldest** data — the front of the training period | — |

**Note on the right-hand column:** `2014-01-01` is used here only to illustrate the momentum case — 24 months is ample for a 13-month lookback. It is **not** the recommended constant; §6g-vi corrects `FETCH_START` to `2013-10-01` once the 24-month declared ceiling and the 3-month mechanical buffer are separated.

No error, no warning: 13 months of silent NaN at exactly the end of the sample the chronological split most needs to be ample. **This is the fourth instance in this sprint of a failure that returns a plausible value rather than raising** (the others: `.mean(axis=1)` skipping NaN, `with_suffix` collapsing `BRK.B` onto `BRK`, and loading `ICB Sector` instead of `ICB Industry`).

> **RULE: `FETCH_START = ANALYSIS_START − max_lookback − buffer`.**

### 6g-iii. Recommended constants

```python
FETCH_START    = "2014-01-01"   # 24 months of burn-in before analysis
ANALYSIS_START = "2016-01-01"   # first signal date, first training fold
DATA_END       = "2026-07-31"   # last completed month before the universe snapshot
```

> **SUPERSEDED same-day by §6g-vi.** `FETCH_START = "2014-01-01"` gives exactly 24 months of burn-in, which equals `max_lookback` with **zero buffer** — contradicting the rule stated immediately above it. Corrected to `2013-10-01` (= 24-month declared ceiling + 3-month mechanical buffer). The 24 vs 26.5 calendar-month gap for a 504-trading-day window is worked out in §6g-vi Term 2(a).

| Constant | Reasoning |
|---|---|
| `DATA_END = 2026-07-31` | A **completed month end**, at or before the universe snapshot date. Month-end alignment matters because P1-L7 locked monthly rebalancing; a partial trailing month produces a ragged final rebalance period. |
| 24 months of burn-in, not 13 | P1-Build-3 adds a volatility factor using rolling standard deviation of returns, and a 24-month window is a plausible choice not yet made. Margin costs ~26% more rows (≈3,170 trading days vs 2,516, roughly 5.2 MB on the wire instead of 4.1 MB). Discovering the need later costs a full re-fetch **and** a changed snapshot date. |
| Why not fetch from 2010 or earlier | **Survivorship bias scales with window length.** Applying a 2026 constituent list to 2010 prices asserts that every current NASDAQ-100 member existed and thrived for 16 straight years. The bias being disclosed gets materially worse the further back the window reaches. A bounded window is a methodological choice, not a compromise. |

Analysis window under these constants: 2016-01-01 to 2026-07-31 = **127 months**. The three-way split within that window remains **P1-Build-5's decision**, constrained only by having to fall inside it.

### 6g-iv. Where the constants live

**Not in `shared/data/`.** The analysis window is a research-design fact, not a data-layer fact, and `shared/data/` is the layer swapped for Polygon.io in P2 — putting P1's research dates there is the same leak as the ticker convention (§7b-i) and the wire format (§5d-v). They belong in `modules/p1_factor_research/config.py`, and they flow into `RunMetadata` and the memo.

This also resolves a small ambiguity in §6b: **the server needs no hardcoded canonical range.** It caches whatever maximal range it has been asked for and extends as needed. Since the pipeline always requests the same fixed window, the cache converges to it after run 1.

### 6g-v. Consequence worth naming

**Changing `ANALYSIS_START` or `DATA_END` invalidates the holdout.** New data means the holdout already examined is a different holdout. The window is therefore not a routine configuration knob — it is versioned like the universe snapshot, and changing it after the holdout has been touched is a research-design decision that should increment `variants_tested`, not a tweak.


### 6g-vi. Burn-in decomposed: what `max_lookback` and `buffer` actually are (follow-up, 2026-08-02)

Surfaced by a direct challenge to the "24 months of burn-in" figure and the `FETCH_START` code comment. **Working it through exposed an inconsistency in §6g-iii:** the rule states `FETCH_START = ANALYSIS_START − max_lookback − buffer`, but the recommended `2014-01-01` is exactly 24 months before `ANALYSIS_START`. If `max_lookback` is 24 months, that leaves **zero buffer**. The number and the formula did not agree. Corrected below.

#### What burn-in is

A rolling indicator cannot produce a value until its window is full. A 20-day moving average has no value on day 1 — 20 days of prices must exist first. The trading-desk analogue: after a data outage, the indicators on the screen stay blank until enough bars have refilled.

Applied here: **a factor's first computable date is not the first date prices exist for — it is the first date enough *prior* prices exist for.** Burn-in is that gap.

#### Term 1 — `max_lookback` is a declared *policy ceiling*, not the current maximum

Not the longest window the *current* factors need; the longest window **the project has declared as its ceiling**. This distinction is the whole answer to "what is the buffer for," per Term 3.

| Factor | Window | Notes |
|---|---|---|
| 12-1 momentum (P1-Build-2) | 13 months | 12 months of returns plus the 1-month skip that avoids short-term reversal |
| Volatility (P1-Build-3) | **Undecided** | Common choices span 1, 3, 6, 12 and 24 months |
| Liquidity / dollar volume (P1-Build-3) | Typically 1-3 months | Short; not binding |

The undecided one forces the ceiling. Momentum needs 13; a 24-month volatility window would need 24. **`MAX_LOOKBACK_MONTHS = 24` as a declared project ceiling.**

#### Term 2 — the buffer is MECHANICAL SLACK ONLY, and it is derived rather than picked

The buffer covers three concrete mechanical effects. **It does not cover "factors I might add later"** — see Term 3.

**(a) Trading days do not convert cleanly to calendar months. This is the largest component and it is quantifiable.**

If the volatility factor is written as `.rolling(504).std()` — 504 *trading* days, the conventional way to express "two years of daily data" — how many calendar months of prices does that require?

| Assumed trading days per month | 504 trading days requires |
|---|---|
| 21 (annual average, 252/12) | 24.0 months |
| **19 (conservative floor)** | **26.5 months** |

19 is the realistic floor: February 2026, for example, has 19 trading days (28 days -> 20 weekdays, minus Presidents' Day). A window landing across a run of short months needs materially more calendar time than the average implies.

**A nominally "24-month" lookback specified in trading days actually needs ~26.5 calendar months of prices.** That gap is an arithmetic requirement, not margin for comfort — and writing "24 months of burn-in" in §6g-iii glossed over it.

**(b) NaN holes inside the window.** `.rolling(504).std()` with default `min_periods` requires 504 *non-null* observations. A ticker with a halt, a data gap, or a late listing has its first valid output pushed later than the calendar suggests. The buffer absorbs some of this, though the real handling is the §4d `coverage` reporting, not more history.

**(c) Month-boundary alignment.** `ANALYSIS_START = 2016-01-01` is not a trading day; the first rebalance lands on the first trading day of January. Small, but drift in the wrong direction.

> **`BUFFER_MONTHS = 3`** — (a)'s 2.5 months rounded up, with room for (b) and (c). **Derived, not picked.**

#### Term 3 — future factor lookbacks belong in `max_lookback`, NOT in the buffer

This is the design point, and it changes where the margin should sit.

Hiding future-proofing inside the buffer **pre-defeats the assertion that is supposed to catch the problem.** Suppose `MAX_LOOKBACK_MONTHS = 13` (momentum only) with `BUFFER_MONTHS = 14` quietly set "to leave room." In P1-Build-3 a 24-month volatility factor is added. The assertion still passes — there *is* enough data — so **nothing is learned, and the next longer factor fails silently instead of loudly.** The guard has been disabled by the very slack added to be safe.

With `MAX_LOOKBACK_MONTHS = 24` declared and `BUFFER_MONTHS = 3` mechanical, adding a 30-month factor trips the assertion immediately and names exactly what to change.

> **RULE: `max_lookback` is the project's declared policy ceiling and is what the assertion checks against. The buffer is mechanical slack for unit conversion and gaps. Design margin goes in the ceiling, where the assertion can see it.**

#### Revised constants (supersede §6g-iii)

```python
ANALYSIS_START      = "2016-01-01"   # first signal date, first training fold
MAX_LOOKBACK_MONTHS = 24             # declared ceiling; any factor exceeding this trips the assert
BUFFER_MONTHS       = 3              # mechanical: trading-day conversion, NaN holes, month alignment
FETCH_START         = "2013-10-01"   # = ANALYSIS_START − 24 − 3 months
DATA_END            = "2026-07-31"
```

**`2013-10-01`, not `2014-01-01`** — the extra three months are what the formula actually requires once the trading-day conversion is done honestly.

#### What it costs

| `FETCH_START` | Burn-in | Trading days | Wire payload | Max lookback supported |
|---|---|---|---|---|
| 2016-01-01 | 0 | ~2,667 | 4.3 MB | none — first 13 months silently NaN |
| 2015-01-01 | 12 mo | ~2,919 | 4.8 MB | ~9 months |
| 2014-01-01 (superseded rec) | 24 mo | ~3,171 | 5.2 MB | ~21 months |
| **2013-10-01 (current)** | **27 mo** | **~3,234** | **5.3 MB** | **24 months** |
| 2013-01-01 | 36 mo | ~3,423 | 5.6 MB | ~33 months |

The entire span from worst to best option is about 1.3 MB and a few seconds on one fetch.

#### The asymmetry — the actual reason to buy margin

**Over-fetching is linear and trivial; under-fetching is a step function.**

Over-fetch by 3 months: 63 extra rows per ticker, ~2% more payload, a fraction of a second, ~1 MB more cache.

Under-fetch, discovered in P1-Build-3 when a 24-month volatility window is chosen:

1. Change `FETCH_START`.
2. Every cached Parquet's `range_start` no longer covers the request -> **full re-download of all 100 tickers.**
3. The anchor-date check re-runs; any adjustment events since the original fetch now propagate through the entire series.
4. The subtle one: extending `FETCH_START` backward makes previously-NaN early dates computable, so **the analysis window gains observations at its front.** The training period's composition changes, fitted parameters change, and every downstream number moves.

**Precision on point 4, to avoid overstating it:** extending `FETCH_START` backward does **not** invalidate the holdout in the P1-LB2 sense — `ANALYSIS_START` and `DATA_END` are unchanged, so the holdout is the same slice of calendar. It is a **reproducibility break, not a discipline break** — materially less bad than moving `DATA_END`, but still a "prior results no longer reproduce" event.

#### The guard that makes this self-enforcing

Documentation does not catch this class; consistent with every other trap in this sprint, the failure returns plausible values rather than raising.

```python
required = pd.Timestamp(ANALYSIS_START) - pd.DateOffset(months=MAX_LOOKBACK_MONTHS + BUFFER_MONTHS)
assert pd.Timestamp(FETCH_START) <= required, (
    f"FETCH_START {FETCH_START} insufficient for {MAX_LOOKBACK_MONTHS}mo lookback; need {required.date()}"
)
```

**For factors specified in trading days rather than months, convert at the conservative floor of 19 days per month, never the 21-day average** — the average is exactly what produces the 2.5-month shortfall computed in Term 2(a).


---

## 6h. Cache control flow (follow-up, 2026-08-02)

Surfaced by the question "caching will be for constituents and actual price history calls — how should the logical flow work?" The premise is half right, and the half that is not is the important half.

### 6h-i. Constituents and price history are NOT both caches

Three distinct things get called "caching," and only one of them is one.

| | Constituents / sectors | Price history |
|---|---|---|
| What it is | A **frozen snapshot** — a version-controlled artifact committed to the repo | A **derived-data cache** — a local copy of remote data |
| Source of truth | The file *is* the source of truth for a run | Yahoo is; the file is a copy |
| Can go stale | No — by design | **Yes, silently** (adjusted close is rescaled by every dividend) |
| Invalidation | None. Ever. | Required |
| Changing it | Changes `as_of` -> a new snapshot file -> a research-design event | Routine |
| Network inside a tool call | **Never** | Yes, on miss |

**Why the distinction is load-bearing:** a single generic cache layer over both would end up carrying time-to-live or freshness logic on the constituents file. One day it refreshes itself mid-project, the universe changes underneath the work, and every prior run becomes unreproducible — with no error raised. **The snapshot's entire value is that it cannot do that.**

> **The universe file needs no cache. Reading it is already the fast path.** At most it takes in-process memoization so repeated calls within a single run do not re-read the same JSON.

### 6h-ii. Flow: `get_universe_constituents` / `get_sector_classification`

```
validate universe name ────► not in known set? raise ToolError
        │
        ▼
memoized loader (in-process, per run)      ← SUPERSEDED, see §6h-ix
        │
        ├─ already loaded this run? ──► return it
        │
        ▼
read universes/nasdaq100_2026-08-02.json from repo
        │
        ▼
assert file exists, schema_version known, distinct_sectors <= 15
        │
        ▼
return records
```

> **SUPERSEDED by §6h-ix.** Two faults: "memoized loader" was used without being defined (and should not be a step at all — it is a non-optimization on a 7 KB JSON parse, and `lru_cache` introduces a test-isolation footgun), and the diagram showed no path from "no snapshot file" to "snapshot file," which needs to be stated explicitly as a deliberate absence rather than left looking like an omission.

No network, no expiry, no invalidation. **The scrape lives in a separate script a human runs deliberately — it is not on the tool path and never fires during a run.** That separation *is* the reproducibility guarantee.


### 6h-ix. Correction to §6h-ii: "memoized loader" was undefined and does not belong; and where the Wikipedia scrape actually happens (follow-up, 2026-08-02)

Two problems with the §6h-ii diagram, both raised directly.

#### Problem 1 — "memoized loader" was used without being defined, and should not be a step at all

**Memoization** is caching a function's return value in memory, keyed by its arguments, so that a repeated call with the same arguments returns the stored object rather than recomputing it. Analogy from the trading-systems world: a pricing service that builds a curve once at session start and hands the same object to every downstream consumer, instead of rebuilding it per request.

Concretely here: `get_universe_constituents("nasdaq100")` and `get_sector_classification(...)` read the same JSON file, so without memoization each call re-parses it; with `functools.lru_cache`, the first call reads and the rest return the same parsed object.

**Honest assessment: it does not belong in that diagram.** Parsing 7 KB of JSON takes microseconds and there will be two or three calls per run. A non-optimization was promoted to a named step in a flow chart — precisely the kind of thing this project's own pushback discipline says to cut.

There is one non-performance argument for it (every consumer in a run provably sees the same object), but that is better served by loading once in the pipeline and passing the object down — the §5d-v principle again.

`lru_cache` also carries a real footgun: it persists for the process lifetime, so a test that writes a different snapshot to `tmp_path` and calls again receives the **stale cached value** unless the test calls `.cache_clear()`. A marginal optimization that costs a test-isolation bug is net-negative.

> **CORRECTED: drop memoization. Read the file per call. Add it only if profiling says otherwise, which it will not.**

#### Problem 2 — the flow had no path from "no snapshot file" to "snapshot file," which looked like a gap and is actually the point

The natural instinct is: "Wikipedia has to be called at least once, so the tool needs a first-time path." That is the **lazy-initialization** instinct, and here it is wrong.

**The snapshot file is committed to the repo. It is a build-time artifact, not a runtime one** — like `poetry.lock` or `requirements.lock`: a generator is run deliberately, the output is committed, and the application never regenerates it at startup. "The first time" happens once, on one machine, by a human. It never happens again on any other machine, in continuous integration (CI), or on a fresh clone, because the file arrives with the clone.

**So there is no first-time path in the tool. There is a script, and there is a file.**

**Why lazy-scrape would be actively harmful:**

| Situation | Consequence |
|---|---|
| Fresh clone on 2026-09-15 | Snapshot silently dated 2026-09-15 — a different universe than the one prior results were computed on |
| A colleague clones on a different day | Different universe again. Same code, same config, different answers. |
| CI runs | Yet another universe, and tests now depend on Wikipedia's uptime |
| `cache/` deleted while debugging something unrelated | Universe silently re-dated; prior backtests no longer reproduce |
| Wikipedia edits a row between two runs | Constituents change with no diff, no commit, no signal |

Every one of those is silent. §7a's entire justification was that the universe is pinned so the memo can say "constituents as of 2026-08-02" and mean it. **Lazy-scrape un-pins it through a path nobody thinks to inspect.**

There is also a mundane blocker: the filename encodes a date. At runtime, which date would it write? Today's — at which point the pinned constant no longer matches, and there are two snapshots with no rule for choosing between them.

#### The check, in three layers

**Layer 1 — the filename is a pinned constant, not a glob.**

```python
UNIVERSE_SNAPSHOTS = {"nasdaq100": "nasdaq100_2026-08-02.json"}
```

Not `latest`, not "most recent file in the directory," not a glob. Pinned. Changing the universe means editing this line, which appears in a diff.

**Layer 2 — the tool raises with the remediation, and never self-heals.** The message is the whole point. Not `FileNotFoundError` but:

> `ToolError("Universe snapshot 'nasdaq100_2026-08-02.json' not found. It is a committed repo artifact — run: python scripts/build_universe_snapshot.py --universe nasdaq100")`

Someone seeing that either restores the file from git (the common case — they deleted it) or runs the script deliberately (the rare case — first-time setup).

**Layer 3 — the script refuses to overwrite.** If the target dated file already exists, the script exits rather than rewriting it. Producing a new snapshot requires a **new dated filename plus a config edit** — two changes that both appear in version control. Re-dating the universe becomes visible rather than accidental.

#### Corrected flow (supersedes the §6h-ii diagram)

```
┌── ONE TIME, BY A HUMAN, OUTSIDE ANY RUN ────────────────────┐
│  python scripts/build_universe_snapshot.py --universe X     │
│    GET wikipedia                                            │
│    parse table → take "ICB Industry", not "ICB Sector"      │
│    keep canonical dotted symbols (BRK.B)                    │
│    assert distinct_sectors <= 15                            │
│    refuse if target file already exists                     │
│    write universes/<universe>_<YYYY-MM-DD>.json             │
│  git add + commit  ← the file is now a repo artifact        │
└─────────────────────────────────────────────────────────────┘
                            │
── AT RUN TIME ─────────────▼─────────────────────────────────
get_universe_constituents("nasdaq100")
      │
      ├─ name not in UNIVERSE_SNAPSHOTS? ──► ToolError
      │
      ├─ pinned file missing? ──► ToolError + remediation command
      │                            (NEVER scrape, NEVER write)
      │
      ├─ schema_version unrecognised? ──► ToolError
      │
      ├─ distinct_sectors > 15? ──► ToolError (wrong ICB level, §1c-i)
      │
      ▼
   read JSON, return records
```

**The load-bearing property is an absence: no arrow runs from the runtime path back up into the scrape box.** That absence *is* the reproducibility guarantee — structurally the same as §6h-i, where the constituents file has no invalidation logic because it must never invalidate itself.

#### Test consequence

Tests never touch Wikipedia. They point `UNIVERSE_SNAPSHOTS` at a small fixture file under `tmp_path` holding ~5 tickers and ~3 sectors. **Add a test asserting the tool raises on a missing file rather than doing anything clever** — that is the test that catches someone later adding a "helpful" fallback.

### 6h-iii. Flow: `get_price_history` — five phases

**Phase 0 — Validate and normalize (no I/O).** Date format, range ordering, non-empty ticker list -> `ToolError` on failure. Then `_to_yahoo_symbol()` per §7b-i, retaining the requested->normalized map for Phase 5.

**Phase 1 — Classify against the cache (local only, no network).** For each ticker, read its sidecar and bucket it:

| Sidecar state | Bucket |
|---|---|
| Sidecar or Parquet absent | **MISS** |
| `auto_adjust` or `interval` differs from the request | **MISS** — incompatible basis, not reusable |
| `row_count` disagrees with the Parquet's actual length | **MISS** — corrupt |
| Cached range does not cover the request | **MISS** (see §6h-v, "never splice") |
| Range covers, everything consistent | **CANDIDATE HIT** — pending validation |

A pure filesystem pass. Cheap, and it determines whether Phase 2 is needed at all.

**Phase 2 — One batched validation call.** For all CANDIDATE HITs, fetch a short window containing the anchor date and compare each cached `anchor_adj_close` at 1e-6 relative tolerance (§6c). Match -> confirmed HIT. Mismatch -> demote to MISS.

*Short-circuits:* zero candidates (first run ever) -> skip Phase 2 entirely. Zero misses -> skip Phase 3 instead. **A steady-state session therefore makes exactly one network call.**

**Phase 3 — One batched fetch for all misses.** Fetch the **full canonical range**, not the requested slice — the cache always stores the maximum range so that slices are free later (§6b).

**Phase 4 — Write.** Per fetched ticker: atomic Parquet write, then sidecar (§6f). Only tickers actually fetched are written.

**Phase 5 — Assemble the response.** Load each ticker's canonical frame, slice to `[start, end]`, build the union date index, emit the columnar payload with `coverage` per §4d, keys echoed as the caller's exact requested strings, and `cache_hits` / `cache_misses` in `meta`.

### 6h-iv. Problem this flow exposes: §6c's "one batched request validates the entire cache" is not quite true

That claim was asserted in §6c without being checked. **It holds only if all anchor dates coincide — and they do not.** Each ticker's anchor sits near the start of *its own* cached range, and a 2023 initial public offering (IPO) has a far later `first` date than a long-listed name. Anchors scatter across a decade, so "one short window" would have to span years.

| Approach | Cost |
|---|---|
| A window spanning min->max anchor | Potentially 10 years wide. Defeats the purpose entirely. |
| Group tickers by anchor date, one call per group | Correct, but builds grouping logic for a handful of tickers |
| **Global anchor + demote the rest** | One call. Late listings become misses and are re-downloaded. |

> **DECISION: define a single `GLOBAL_ANCHOR` — the first trading day on or after `FETCH_START`. Tickers with data there are validated in one call. Tickers without (later listings) are treated as misses and re-fetched.**

Cost stated honestly: roughly 10 unnecessary re-downloads per session for a NASDAQ-100 with ~10 post-2013 listings. Bounded, cheap, and it buys a flow with no grouping logic in it. If a stopwatch later shows it matters, add per-anchor grouping then — not before.

### 6h-v. Never splice cache segments — a correctness bug, not an efficiency one

The tempting optimization when a cached range *partially* covers a request is to fetch only the missing piece and concatenate.

**Do not.** Adjusted close is rescaled by every subsequent corporate action, so a segment fetched in January and a segment fetched in March are on **different adjustment bases**. Joining them inserts a **fabricated price jump at the seam**, proportional to whatever dividends were paid in between.

A momentum factor reads that seam as a return. It would appear as a suspiciously strong signal at one specific date, in every ticker that had been spliced, and would be extremely hard to trace back to its cause.

> **RULE: partial coverage is a full miss. Re-fetch the entire canonical range. Never concatenate segments fetched at different times.**

**This is the fifth instance in this sprint of a failure that produces a plausible number rather than an exception** (the others: `.mean(axis=1)` skipping NaN, `with_suffix` collapsing `BRK.B` onto `BRK`, loading `ICB Sector` instead of `ICB Industry`, and lookback burn-in).

### 6h-vi. When validation itself fails

If the Phase 2 call is rate-limited or errors, there are two defensible options. This is a genuine judgment call, not a fact:

| Option | Argument |
|---|---|
| **Raise `ToolError`** | The cache exists *because* adjusted close changes silently. Serving unvalidated adjusted close is the precise thing the design defends against, and a transient rate limit is recoverable by retrying. |
| Serve the cache, set `cache_validated: false` in `meta` | Surfaces rather than hides, consistent with the `coverage` philosophy — but relies on someone actually reading the flag. |

**Recommendation: raise.** Unvalidated prices are not detectable downstream, whereas a rate limit is recoverable. The second option is defensible *if* the flag is also propagated into `RunMetadata` and given a P1-Build-8 validator check-table row. **What would be wrong is serving unvalidated data with no signal at all.**

### 6h-vii. Worked walkthrough — five tickers, four sessions

| Session | Situation | Phase 2 calls | Phase 3 calls | `cache_hits` / `cache_misses` |
|---|---|---|---|---|
| 1 — first run ever | All 5 uncached | 0 (skipped) | 1 | 0 / 5 |
| 2 — next day | All 5 candidates, all anchors match | 1 | 0 (skipped) | 5 / 0 |
| 3 — after an AAPL dividend | AAPL anchor moves 102.3512 -> 102.2321 | 1 | 1 (AAPL only) | 4 / 1 |
| 4 — new snapshot adds a 2024 IPO | 5 validate, 1 new ticker has no cache | 1 | 1 (new ticker) | 5 / 1 |

**Steady state is one network call per session.** That is the number this design buys.

### 6h-viii. Where it lives

`shared/data/cache.py`, built and unit-tested **standalone before any MCP tool sits on top of it** (build order step 7 precedes step 8). It exposes roughly `classify(tickers, spec)`, `validate(candidates)`, `write(ticker, frame, meta)`, `load_slice(ticker, start, end)` — and knows nothing about MCP, tools, or JSON. Debugging cache logic through a subprocess boundary is meaningfully worse than debugging it directly.

---

## 7. Universe and sectors

### 7a. Freeze, don't scrape at runtime

Both `get_universe_constituents` and `get_sector_classification` read from a **frozen snapshot file committed to the repo**, populated by a one-time offline script. Three reasons, in order of importance:

1. **Reproducibility.** Wikipedia is edited continuously. A backtest whose universe silently changes between runs is not a backtest. Freezing gives a stated snapshot date for the methodology memo.
2. **Tests do not touch the network.** A test that hits Wikipedia is slow, non-deterministic, and fails offline — P1-Build-0's definition of not-a-unit-test.
3. **Honest survivorship-bias disclosure.** P1-L2 locked this as a disclosed limitation. "Constituents as of 2026-08-02, applied retroactively across the full backtest window" is a precise, defensible statement. "Whatever Wikipedia said when I ran it" is not.

Scraping is `pandas.read_html(url)`, which requires `lxml` or `html5lib` — check whether either is present before assuming.

**Environment prerequisite discovered 2026-11-27 — WSL2 mirrored networking.** The Wikipedia call failed from WSL with network connection errors until `C:\Users\<user>\.wslconfig` on the Windows host was given:

```ini
[wsl2]
networkingMode=mirrored
```

Mirrored mode replaces WSL2's default NAT setup — where WSL runs on a virtualized Ethernet adapter with its own IP address — by mirroring the Windows network interfaces into Linux, so WSL shares the host's network configuration. Microsoft lists improved VPN compatibility, IPv6 and multicast support, and `127.0.0.1` reachability in both directions among its benefits. Requires Windows 11 22H2 or higher, and takes effect only after `wsl --shutdown`.

Three qualifications worth recording rather than forgetting:

| Point | Consequence |
|---|---|
| The fix is **machine-local and outside the repo** | A fresh clone on another machine reproduces the original failure with no diff to explain it. It belongs in the README setup section — carried forward to P1-Polish-2. |
| The setting is **global to every WSL distro** on that machine | Not scoped to this project; changing it affects other work. |
| Microsoft's docs do **not** attribute DNS behaviour to mirrored mode | DNS handling is a separate `dnsTunneling` setting, on by default on Windows 11 22H2+. The mechanism behind this particular fix is therefore not established — only that the scrape failed before and worked after. Do not write a causal DNS claim into the README. |

**Design point this reinforces:** the snapshot script is the *only* code in the project that makes an outbound call to Wikipedia. Once the snapshot file is committed, no run-time path needs network access to Wikipedia ever again. That is a direct practical dividend of the build-time-artifact decision in §6h-ix — a networking problem on one machine, at one moment, cannot break a run.

Suggested layout: `shared/data/universes/nasdaq100_2026-08-02.json`, containing ticker, company name, and GICS sector per constituent, plus a header block recording the source URL and snapshot date.

### 7b. Ticker normalization — a real gotcha

Wikipedia and Yahoo disagree on share-class separators. This silently drops names if unhandled.

| Wikipedia / canonical symbol | Yahoo symbol | Company |
|---|---|---|
| `BRK.B` | `BRK-B` | Berkshire Hathaway Class B |
| `BF.B` | `BF-B` | Brown-Forman Class B |
| `AAPL` | `AAPL` | Apple — unchanged |

Rule: replace `.` with `-`. **Where that rule is applied is answered in §7b-i below — and the answer is not the snapshot script.**

---

### 7b-i. Where normalization lives (follow-up clarification, 2026-08-02)

**Superseded reasoning, recorded because the reversal is the point.** The first pass of this lesson gave two inconsistent answers: §7b said "apply it in the snapshot script so the frozen file already holds Yahoo-convention symbols," while the §5c worked example said `BRK.B` was "normalized to `BRK-B` before the call" without saying by whom. Surfaced by a follow-up question ("who does the normalization, where?"). Worked through properly, the snapshot script is the **wrong** place.

**Why the original argument fails.** The stated rationale was: normalize in the snapshot script, because normalizing at each call site means one call site eventually forgets. That argument is only valid if there *are* many call sites — and there are many only if there is no single chokepoint. Once normalization lives in exactly one adapter function, the premise evaporates and the argument dies with it. The original reasoning was solving a problem created by the absence of the very structure it should have proposed.

**The stronger consideration, missed on the first pass.** The snapshot file is a **portable data artifact** — P2's Polygon.io server reads the same universe file. If it holds `BRK-B`, the file is Yahoo-coupled, leaking one vendor's symbology into a vendor-neutral artifact. That is precisely the leak the MCP boundary exists to prevent under the P1-Arch-1 reuse rationale, and it would surface at the P2 swap as a class of silent lookup failures.

> **DECISION (corrected): the frozen snapshot file holds the canonical exchange/Wikipedia form (`BRK.B`). Normalization happens in exactly one place — a private `_to_yahoo_symbol()` helper inside `shared/data/`, called immediately before the list is handed to `yf.download`, and nowhere else.**

**The rule: normalize inward, echo outward.**

The second half of the question — unspecified on the first pass — is what convention the **response keys** use. If a caller asks for `BRK.B` and the response comes back keyed `BRK-B`, the caller's lookup by its own string fails: best case a `KeyError`, worst case a `.get()` returning `None` that flows downstream as a missing factor value.

| | Response keyed by normalized (`BRK-B`) | Response keyed as-requested (`BRK.B`) |
|---|---|---|
| Caller lookup | Breaks silently | Always works |
| Yahoo convention visible outside `shared/data/` | Yes — leaks | No |
| Survives the P2 Polygon swap | No — pipeline is coupled to Yahoo symbology | Yes |

> **RULE: the server normalizes on the way in and echoes the caller's exact string back on the way out.** It holds the requested→normalized map internally for the duration of the call. Nothing outside `shared/data/` ever learns that Yahoo uses hyphens.

**Worked example:**

| Caller passes | Sent to `yf.download` | Response key | Cache filename |
|---|---|---|---|
| `"AAPL"` | `AAPL` | `"AAPL"` | `AAPL.parquet` |
| `"BRK.B"` | `BRK-B` | `"BRK.B"` | `BRK-B.parquet` |
| `"BRK-B"` | `BRK-B` | `"BRK-B"` | `BRK-B.parquet` |

Rows 2 and 3 are the same security, fetched once and cached once, returned under two different keys. That is correct: the cache is a vendor-side concern, the response is a caller-side contract.

**Why the server must normalize at all, given the snapshot is canonical.** Tickers do not only arrive from `get_universe_constituents`. A `FactorSpec` can carry an explicit ticker list extracted from a natural-language query ("test momentum on BRK.B and AAPL"), and an LLM emitting a tool call will very plausibly write the conventional dotted form. The tool is a public interface at a trust boundary; it must be robust to the conventional written form regardless of which path the symbols came down.

**Collision handling.** If one call contains both `BRK.B` and `BRK-B`, two requested strings map to one Yahoo symbol. Fetch once, return both keys — do **not** raise. It is not an error, it is a caller being sloppy, and the §5b `missing` philosophy applies: do not fail a batch over something recoverable. But surface it: return a `normalized` map alongside `missing`, showing every rewrite performed. Silent coercion at a trust boundary hides caller bugs, which matters most in exactly the case where the caller is an LLM generating the ticker list.

**A concrete `pathlib` bug the dot causes** (verified, not asserted):

```
Path('cache/BRK.B').with_suffix('.parquet')  ->  cache/BRK.parquet
Path('cache/BRK').with_suffix('.parquet')    ->  cache/BRK.parquet
```

`with_suffix` replaces everything after the last dot in the final path component, so **`BRK.B` and `BRK` silently collide on the same cache file** — no error, just Berkshire Class B data served under Class A's key. Two consequences: (1) an independent reason the cache must key on the normalized hyphen form; (2) build cache paths as `cache_dir / f"{sym}.parquet"`, never `(cache_dir / sym).with_suffix(".parquet")`. The §6f atomic-write snippet uses `with_suffix` for the `.tmp` name only, which is safe (`BRK.B.parquet` -> `BRK.B.tmp`), but it is one character away from the broken version.

**Resulting file layout:**

```
shared/data/
  symbols.py        <- _to_yahoo_symbol(), the ONE normalization site
  cache.py          <- keys on normalized form
  mcp_server.py     <- builds the requested->normalized map, echoes on return
  universes/nasdaq100_2026-08-02.json   <- canonical form, BRK.B
```

`symbols.py` as its own module, rather than a helper buried in `mcp_server.py`, is deliberate: it is the file P2 will have a sibling of (`_to_polygon_symbol()`), and naming it now makes the vendor-swap boundary visible rather than something rediscovered at swap time.

**Generalizable principle worth keeping:** a vendor's identifier convention is an implementation detail of the adapter that talks to that vendor. It belongs in one function, applied at the last moment before the vendor call, and it must not appear in any artifact or return value that outlives the call.

### 7c. Sector coverage and the `Unknown` bucket

Some names will lack a sector — recent additions, a Wikipedia formatting inconsistency, or a NASDAQ-100 name absent from the S&P 500 table if that fallback join is used.

Not a cosmetic gap: **P1-L4 locked sector-neutral z-scoring as the default signal path.** A stock with no sector cannot be sector-neutralized. Two options, and the choice must be disclosed:

| Option | Effect | Cost |
|---|---|---|
| Exclude unsectored names from the universe | Sector-neutral math stays clean | Shrinks the universe; a *second* selection bias on top of survivorship |
| Group them into an `"Unknown"` sector | Universe preserved | The `Unknown` bucket's z-scores are meaningless if it holds 2 stocks |

> **DECISION: group as `"Unknown"`, and have the tool return the unsectored count explicitly**, so the pipeline can put it in `RunMetadata` and the validator can flag it. A large count is a data-quality problem the memo should state — but that judgment belongs to the validator, not to the data layer silently deleting rows.

Same instinct as §5b: the data layer's job is to make gaps visible, never to resolve them by deletion.

---

## 8. Environment decisions closed at this sprint

Four carried-forward items land here.

**Imports: absolute + `pip install -e .`** — the P1-Build-0 proposed amendment, now accepted. The cost of relative imports is that a file using them can never be run directly as a script (`ImportError: attempted relative import with no known parent package`), and running a subagent file directly will be wanted during debugging. `pip install -e .` registers the repo root as a permanent import location, making `python file.py` and `python -m package.file` behave identically and eliminating the most common `ModuleNotFoundError` class outright. One `pyproject.toml`, one install, problem retired.

**Type checker: yes, mypy — but scoped.** The P1-Build-0 finding is decisive: inside `mcp_server.py` the type hints are consumed by FastMCP to generate the tool's input schema, so a wrong hint silently produces a wrong schema. Ruff lints but does not type-check. Configure mypy in `pyproject.toml`, strict on `shared/data/` and `modules/p1_factor_research/schemas.py`, permissive elsewhere. Strict-everywhere on a first build is how a type checker becomes something you disable.

**`pytest-asyncio`: required, not optional.** Confirmed absent from `pip freeze` on 2026-08-02. All three tools are async; pytest cannot run `async def` tests without it. Set `asyncio_mode = "auto"` in `pyproject.toml` to avoid decorating every test.

**Pinning:** `fastmcp`, `mcp`, `starlette`, `fastapi`, `yfinance`, plus new additions `pyarrow`, `pytest-asyncio`, `mypy`, and the `read_html` parser (`lxml` or `html5lib`). The yfinance pin is the load-bearing one and §1b is now the proof: the meaning of the `Close` column changed under a point release. An unpinned yfinance means the adjusted-close verification silently expires.

Run `pip check` after installing. The 2026-08-02 lesson: `pip install X` is not an environment-level operation and can break a package it was never asked to touch.

---

## 9. Tests

### 9a. The core technique

A yfinance wrapper cannot be unit-tested by calling yfinance. `monkeypatch` replaces `yf.download` with a stub returning a small fixed DataFrame. The test then asserts on your logic, not on Yahoo's uptime.

The cache test is the clever one, and it is worth understanding *why* it works: "the cache was used" is not directly observable, but "the stub was not called" is. Have the stub increment a counter; call the tool twice; assert the counter is 1. **Absence of a network call is the observable proof of a cache hit.**

### 9b. Testing the MCP layer without a subprocess

FastMCP ships an in-memory transport. Per its documentation, in-memory transport connects directly to a FastMCP server instance within the same Python process, eliminating both subprocess management and network overhead, which makes it ideal for testing. The server object is passed straight to `Client`:

```python
from fastmcp import Client
async with Client(mcp) as client:          # mcp is the server object, not a path
    result = await client.call_tool("get_price_history", {...})
```

This exercises real schema generation, real validation, and real error mapping — everything except the pipe — at unit-test speed. Use it for the tool-layer tests, and spawn an actual stdio subprocess exactly once as a smoke test.

### 9c. The seven tests to write

| # | Test | Asserts |
|---|---|---|
| 1 | Cache hit | Stub called once across two identical calls |
| 2 | Cache slice | A narrower date range hits cache, returns correct row count |
| 3 | Anchor invalidation | Stub returns a shifted anchor → full re-download triggered |
| 4 | Bad date format | Raises `ToolError`, message names the field and expected format |
| 5 | Reversed date range | Raises `ToolError` |
| 6 | Partial gap | A ticker with no data lands in `missing`, others still return |
| 7 | Schema round trip | Via in-memory `Client`, tool appears in `list_tools()` with the expected input schema |

Test 7 catches the P1-Build-0 hint-is-load-bearing failure — a wrong type hint shows up as a wrong schema here, before any model ever calls the tool.

Use the `tmp_path` fixture for every cache test so nothing writes into the repo or leaks state between tests.

---

## 10. Build order

Strict dependency order. Each step independently verifiable — resist doing two at once.

| Step | Action | Verified by |
|---|---|---|
| 1 | `pyproject.toml`, venv, `pip install -e .`, add `pyarrow`/`pytest-asyncio`/`mypy`, pin, `pip check` | `pip check` clean; `import modules...` works from any directory |
| 2 | `.gitignore` includes `.env` and `cache/` **before** either exists | `git status` shows neither |
| 3 | **Verify §1b empirically**: two-ticker download, print `.columns` under both `auto_adjust` settings | Column names match the §1b table |
| 4 | Run the §3b stopwatch, record T1/T2/T3, apply the §3c rule | Three numbers written into CONTEXT.md |
| 5 | Snapshot script: scrape Wikipedia, write `universes/nasdaq100_2026-08-02.json` with tickers **in canonical dotted form** + GICS sectors. **Do not normalize here** (§7b-i) | 100 tickers, sector coverage count logged, `BRK.B`-style symbols present unmodified |
| 5b | `shared/data/symbols.py` with `_to_yahoo_symbol()` — the single normalization site | Round-trip test: `BRK.B`->`BRK-B`, `AAPL`->`AAPL` |
| 6 | `get_universe_constituents` + `get_sector_classification` (pure file reads — easiest tools first) | In-memory `Client` returns both |
| 7 | Cache module: read, write atomically, sidecar, anchor check — **standalone, no MCP** | Tests 1-3 pass |
| 8 | `get_price_history`: fetch → normalize → cache → columnar serialize | Tests 4-6 pass |
| 8b | Client-side adapter: `pipeline/panel.py` with `PricePanel` + `panel_from_payload()`, including the four validation checks and explicit `dtype="float64"` | Round-trip test: payload → panel → same values, all three frames `float64` |
| 9 | Wire up `mcp.run()`; smoke-test over real stdio | Subprocess client lists three tools and calls each |
| 10 | mypy strict on `shared/data/` | Clean |

Step 7 before step 8 is the important ordering: build the cache as a plain module with plain tests, then put an MCP tool on top of it. Debugging cache logic through a subprocess boundary is significantly worse than debugging it directly.

---

## 11. Pushback

**The `async` thread has consumed more design attention than it deserves.** Three CONTEXT.md entries, a P1-Build-0 finding, a Mistakes-and-Lessons entry, and now a section here — for what will almost certainly resolve to one `asyncio.to_thread` line. The original error (locking `async def` without checking the library) was real and the lesson generalizes well. But the *remediation* has now cost more than the mistake. Run the stopwatch, apply the pre-committed rule, write down the number, and close it.

**Don't let this sprint's design quality become a reason to keep designing.** The estimate is 5-7 hours. This lesson has produced enough decisions to fill that. The next artifact should be running code and passing tests, not another design document. The resume currently describes a finished state that does not exist yet, and the gap closes with commits.

---

## 12. Summary of decisions locked in this session

| # | Decision | Supersedes / amends |
|---|---|---|
| 1 | Fetch with `auto_adjust=False`; return both raw `Close` and `Adj Close` plus `Volume` | Resolves P1-L3 carried-forward item |
| 2 | Sector classification from the frozen Wikipedia GICS column, not `yfinance .info` | Amends curriculum P1-Build-3 wording; retires P1-L4 `.info`-reliability item |
| 3 | `get_price_history(tickers: list[str], ...)` — batch, not per-ticker | Amends P1-Arch-4 skeleton |
| 4 | Columnar payload with a single shared date index; all arrays parallel to `dates` | New |
| 5 | `run_research_pipeline` becomes `async def` | Corrects P1-Arch-4 skeleton |
| 6 | MCP client opened once per pipeline run, reused for all calls | New |
| 7 | Tools stay `async def`, blocking call routed via `asyncio.to_thread` | Resolves P1-Build-0 open decision (Q1, Q2) |
| 8 | Fan-out concurrency gated on a pre-committed stopwatch rule | Resolves P1-Build-0 open decision (Q3) |
| 9 | Partial data gaps returned in `missing`, not raised | New; ties to P1-L2/L8 survivorship disclosure |
| 10 | Input-validation and total-failure errors raise `ToolError` with the specific violated rule | Resolves P1-Build-0 "fail cleanly" item |
| 11 | Cache key `(ticker, interval, auto_adjust)`; canonical max range, slices served | New |
| 12 | Anchor-date invalidation check, tolerance 1 × 10⁻⁶, batched across the universe in one call | Resolves P1-L3 cache-invalidation item |
| 13 | Parquet storage + JSON metadata sidecar including `yfinance_version` | New |
| 14 | Atomic write (temp + rename), data file before sidecar | Applies P1-Build-0 context-manager lesson |
| 15 | Universe and sectors frozen to a dated snapshot file, not scraped at runtime, in **canonical (dotted) symbol form** so the artifact stays vendor-neutral for the P2 swap | Resolves P1-L2 carried-forward item |
| 16 | Ticker normalization (`.` → `-`) applied in **one** vendor-adapter function (`shared/data/symbols.py`), immediately before the yfinance call — **not** in the snapshot script, which holds canonical `BRK.B` form. Server normalizes inward, echoes the caller's exact string outward | New; **corrected same-day by follow-up — see §7b-i** |
| 17 | Unsectored names grouped as `"Unknown"` with an explicit count returned | New |
| 18 | Absolute imports + `pyproject.toml` + `pip install -e .` | Accepts P1-Build-0 proposed amendment |
| 19 | mypy added, strict on `shared/data/` and `schemas.py` only | Resolves P1-Build-1 type-checker question |
| 20 | `pytest-asyncio` with `asyncio_mode = "auto"`; `pyarrow` added | Resolves P1-Build-0 dependency item |
| 21 | Payload converted **once**, in one adapter, into a frozen `PricePanel` dataclass (three wide float64 DataFrames + metadata); no downstream function ever receives the raw dict | Follow-up §5d |
| 22 | Wide (dates × tickers) as the default pandas layout; `dtype="float64"` passed explicitly on every frame including Volume | Follow-up §5d |
| 23 | Payload validated in the adapter with explicit raises, not Pydantic — condition recorded: a third-party MCP server would flip this | Follow-up §5d |
| 24 | `PricePanel` lives in a new `pipeline/panel.py`, not `schemas.py` (which avoids a pandas import and holds only agent-boundary models) | Follow-up §5d |
| 25 | `coverage` (every requested ticker) replaces `missing` (exception list only) — no server-side classification step means no classification bug | Follow-up §4d; supersedes §5c |
| 26 | Every requested ticker present in all three series maps, always, dead ones as all-null arrays; five-way key-set identity is an adapter invariant | Follow-up §4d |
| 27 | Derivable fields cut from payloads (`count`, `sector_counts`, coverage `kind`) — a payload carries facts, not conclusions | Follow-up §4d |
| 28 | `normalized` is a flat `{requested: vendor}` map of changed entries only | Follow-up §4d; closes the §7b-i open item |
| 29 | `schema_version` on all three tool responses | Follow-up §4d |
| 30 | `meta` is structured, never prose; the memo module owns disclosure sentences and interpolates payload facts | Follow-up §4d |
| 31 | Universe returned as records, not columnar — optimize the shape that is large, prefer self-describing elsewhere | Follow-up §4d |
| 32 | `get_universe_constituents` includes `sector`; `get_sector_classification` serves ad-hoc non-universe ticker lists. One loader, two views | Follow-up §4d |
| 33 | Sector taxonomy is **per-universe and native to the index** — GICS for S&P 500, ICB for NASDAQ-100; `sector_taxonomy` recorded in the snapshot and echoed, never hardcoded | Follow-up §1c-i; amends §1c and §4d-v |
| 34 | No ICB→GICS crosswalk — a hand-built mapping is fabricated methodology with no citable source | Follow-up §1c-i |
| 35 | S&P 500 fallback join for NASDAQ-100 sectors withdrawn — silently mixes taxonomies and cannot cover non-US constituents | Follow-up §1c-i; withdraws part of §1c |
| 36 | Snapshot script records per-bucket constituent counts; P1-Build-2 falls back to universe-wide z-scoring for thin buckets, disclosed | Follow-up §1c-i |
| 37 | `ICB Industry` (11) is the neutralization grain for NASDAQ-100, not `ICB Sector` (45); both columns captured, only the coarse one exposed as `sector` | Follow-up §1c-i; closes the blocking item |
| 38 | Snapshot script asserts `distinct_sectors <= 15` — a mechanical guard against loading the wrong ICB level, since neither column raises | Follow-up §1c-i |
| 39 | Snapshot metadata records `sector_level` and `sector_source_column`, making a wrong-column bug auditable after the fact | Follow-up §1c-i |
| 40 | Any code filtering or grouping on sector strings is parameterized by universe — `"Technology"` (ICB) vs `"Information Technology"` (GICS) silently returns an empty frame, not an error | Follow-up §1c-i |
| 41 | Date range endpoints are **fixed absolute constants**, never computed from `datetime.today()` — a rolling window makes "holdout examined once" incoherent and supplies a legitimate-sounding reason to re-examine it | Follow-up §6g |
| 42 | `FETCH_START` ≠ `ANALYSIS_START`; the gap is lookback burn-in. `FETCH_START = ANALYSIS_START − max_lookback − buffer` | Follow-up §6g |
| 43 | ~~`FETCH_START = 2014-01-01`~~ → **`FETCH_START = 2013-10-01`**, `ANALYSIS_START = 2016-01-01`, `DATA_END = 2026-07-31` (split within the window stays P1-Build-5's decision) | Follow-up §6g, **corrected §6g-vi** |
| 44 | Constants live in `modules/p1_factor_research/config.py`, not `shared/data/` — the analysis window is a research-design fact, not a data-layer fact | Follow-up §6g |
| 45 | Changing `ANALYSIS_START` / `DATA_END` invalidates the holdout and increments `variants_tested`; it is versioned like the universe snapshot, not a routine knob | Follow-up §6g |
| 46 | `MAX_LOOKBACK_MONTHS = 24` is a **declared policy ceiling**, not the current maximum; `BUFFER_MONTHS = 3` is **mechanical slack only**. Design margin goes in the ceiling, where the assertion can see it — hiding it in the buffer pre-defeats the guard | Follow-up §6g-vi |
| 47 | Trading-day lookbacks convert to calendar months at a **conservative floor of 19 days/month**, never the 21-day average — a 504-day window needs ~26.5 calendar months, not 24 | Follow-up §6g-vi |
| 49 | Constituents are a **frozen snapshot, not a cache** — no TTL, no invalidation, no network on the tool path. A generic cache layer over both would destroy the §7a reproducibility guarantee silently | Follow-up §6h |
| 50 | Five-phase `get_price_history` flow: validate/normalize → classify locally → one batched validation call → one batched fetch of misses → write → assemble. Steady state is **one network call per session** | Follow-up §6h |
| 51 | Single `GLOBAL_ANCHOR` at the first trading day on/after `FETCH_START`; tickers without data there are demoted to misses rather than grouped by anchor | Follow-up §6h-iv; qualifies §6c |
| 52 | **Partial coverage is a full miss — never concatenate segments fetched at different times.** Different adjustment bases create a fabricated price jump at the seam that a momentum factor reads as a return | Follow-up §6h-v |
| 54 | Memoization dropped from the constituents loader — a non-optimization on a 7 KB parse, and `lru_cache` persists across tests unless `.cache_clear()` is called | Follow-up §6h-ix; corrects §6h-ii |
| 55 | The universe snapshot is a **build-time artifact committed to the repo**, like a lockfile — the tool never scrapes, never writes, and never self-heals on a missing file | Follow-up §6h-ix |
| 56 | Three-layer check: pinned filename constant (not a glob), `ToolError` carrying the remediation command, and a script that refuses to overwrite an existing dated file | Follow-up §6h-ix |
| 58 | WSL2 mirrored networking (`networkingMode=mirrored` in `.wslconfig`) is an environment prerequisite for the snapshot scrape; machine-local, outside the repo, so it must be documented in the README | Follow-up 2026-11-27, §7a |
| 57 | A test asserts the tool **raises** on a missing snapshot — the test that catches a future "helpful" lazy-scrape fallback | Follow-up §6h-ix |
| 53 | Validation-call failure raises `ToolError` rather than silently serving unvalidated cache (alternative: serve with `cache_validated: false` propagated to `RunMetadata` and a validator check row) | Follow-up §6h-vi |
| 48 | Extending `FETCH_START` backward is a **reproducibility break, not a holdout-discipline break** — `ANALYSIS_START`/`DATA_END` are unchanged, so the holdout is the same calendar slice; but the analysis window gains front-end observations and all downstream numbers move | Follow-up §6g-vi |

---

## 13. Open items still not resolved

- **Stopwatch numbers (T1/T2/T3) not yet measured** — the §3c rule is pre-committed but the input is missing. This is the first task at implementation.
- **`.columns` under yfinance 1.3.0 not empirically confirmed** — documented behavior verified, installed behavior not.
- **[CLOSED 2026-08-02] NASDAQ-100 Wikipedia page GICS columns** — confirmed it publishes **ICB, not GICS**. See §1c-i.
- **[CLOSED 2026-08-02] Which ICB level the NASDAQ-100 column is** — the page carries **both** `ICB Industry` (11) and `ICB Sector` (45). `ICB Industry` is the one to use. Both captured in the snapshot; only the coarse one exposed as `sector`.
- **Mixed-taxonomy behaviour of `get_sector_classification` is unspecified** — when serving an ad-hoc ticker list spanning universes with different taxonomies, decide whether to label per-source or refuse the request.
- **Sector-concentration threshold and fallback behaviour undecided** — the NASDAQ-100 has structurally no Financials and a very large Technology bucket; P1-Build-2 needs a rule for when to fall back from sector-neutral to universe-wide z-scoring.
- **`lxml` / `html5lib` presence not confirmed** in the current environment.
- **Minimum-count threshold for the cross-sectional guard is not chosen** — §5d-iii specifies the guard and the mechanism (`df.count(axis=1)` masking) but names only a candidate (~20). Decide at P1-Build-4 against P1-L5's bucket-size reasoning.
- **Exact anchor-date choice** — "near the start of the cached range" needs to become a specific rule (e.g. the first trading day at or after `range_start`, with a fallback if that day is missing for a given ticker).
