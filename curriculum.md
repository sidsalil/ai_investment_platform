# AI Investment Platform - Curriculum

> Living curriculum for the (now 2-project) journey to AI Product Manager /
> Financial Services PM / Forward Deployed Engineer conversations.
> Last updated: 2026-11-28 (**code-ownership model changed** — Claude Code is
> the developer from here on; Salil works as product manager / forward
> deployed product manager: specs and acceptance criteria, review of every
> diff, tests, merge decision. Comprehension gate before merge unchanged. See
> CONTEXT.md → Career Pivot Decisions, 2026-11-28, and the Phase 3 working-model
> note below.)
> Previously, 2026-11-27 (P1-Build-1 **implemented, reviewed, and fixed** —
> hand-written first pass reviewed against the notes §12 decision table;
> review fixes AI-generated on explicit request; 55 tests pass; mypy strict and
> ruff clean; uncommitted pending review. **Checkbox stays unticked** until the
> universe snapshot is built and pinned, the stopwatch is run, and
> `pipeline/panel.py` (build step 8b) exists. Save point:
> `checkpoints/P1-Build-1.md`.)
> Previously, 2026-08-02 (P1-Build-1 **design locked and taught** — Data
> ingestion module / yfinance MCP server. 20 decisions locked; three stale
> third-party-library facts corrected against current sources; two locked
> Phase 2 interfaces amended (`get_price_history` becomes a batch tool taking
> `tickers: list[str]`; `run_research_pipeline` becomes `async def`). **No
> P1-Build-1 code written yet — the sprint's design is complete, the sprint
> is not.** Checkbox stays unticked until the server runs and the tests pass.
> Previously, 2026-07-21 (P1-Arch-3 complete — Orchestrator + subagent
> design. Plan object fully instantiated for P1's 7 pipeline stages; exact
> validator/memo subagent handoff payload schemas locked; full subagent
> failure-propagation table designed (blocking severity escalates to a human
> checkpoint, not an automatic plan revision); plan-revision check cadence
> open question resolved (hybrid deterministic-trigger design); per-agent
> data-access/network-egress scope table designed, closing the P1-Arch-1
> diagram-annotation carry-forward. Phase 2 (Architecture & Design) now
> COMPLETE (5/5) — P1-Arch-0, P1-Arch-1, P1-Arch-2, P1-Arch-3, P1-Arch-4 all
> done. Phase 3 (Build Sprints) begun with P1-Build-0 (Python foundations prerequisite, complete 2026-07-30) and P1-Build-1 (design locked 2026-08-02, implementation pending). Next: write P1-Build-1 code.
> Previously, 2026-07-21 (P1-Arch-2 complete — Data flow design, full
> boundary-by-boundary data-shape walkthrough for Project 1 locked, including
> the data-plane/context-plane distinction and the MCP-invocation-locus
> decision). Before that, 2026-07-20
> (P1-Arch-1 complete — System design, full architecture diagram for
> Project 1 locked, including the MCP-vs-native-tool scope decision and the
> tracing-vs-product-metrics subsystem distinction). Before that, 2026-07-19 (P1-LE2 complete — AI product metrics & KPIs,
> second and final lesson of the Evals & Model Evals track, now 2/2 COMPLETE.
> This was the final lesson of Phase 1 overall — Finance (10/10),
> AI/Agentic (17/17), Backtesting Rigor (3/3), and Evals (2/2) are all
> complete: 32/32 concept lessons. Next: Phase 2, Architecture & Design.
> On 2026-07-18, P1-LE1, Model evals vs. system evals, was completed —
> first lesson of the Evals & Model Evals track. Earlier the same
> day, P1-LB3, The multiple-testing problem
> (p-hacking) — third and final lesson of the Backtesting Rigor track, now
> COMPLETE at 3/3. Earlier the same day, P1-LB2, Out-of-sample vs. in-sample
> discipline, and P1-LB1, Walk-forward validation done properly, were also
> completed — the first two lessons of the Backtesting Rigor track. Also earlier the same
> day, P1-LA17, Prompt engineering fundamentals, completed the
> AI/Agentic track at 17/17, COMPLETE. Also earlier the same day, P1-LA16,
> Fine-tuning vs. prompting vs. RAG, was completed. On
> 2026-07-16, P1-LA15, RAG fundamentals, was completed. P1-LA14, Deployment
> basics, and P1-LA13, Latency & cost tradeoffs, also completed 2026-07-16.
> On 2026-07-15, P1-LA12, Observability & tracing,
> P1-LA11, AI governance and human-in-the-loop design, P1-LA10, Agent
> security & adversarial failure modes, P1-LA9, Agent failure modes
> (reliability), P1-LA8, Context engineering, and P1-LA7, Subagents &
> multi-agent orchestration, also completed. On 2026-07-14, P1-LA5 completed,
> Finance track hit 10/10
> complete, and the AI/Agentic and Evals tracks were expanded — see
> "AI/Agentic and Evals track expansion" note below)
>
> **Superseded a 4-project plan.** Old versions preserved as
> `curriculum_OLD_2026-05-25.md` (pre-restructure) and
> `curriculum_OLD_2026-07-12.md` (progress through P1-L5, old single-track
> structure — this file merges that progress into the new structure).
> Projects 3-4 kept below as reference only — not in active scope.
>
> **AI/Agentic and Evals track expansion (2026-07-14):** Before starting the
> AI/Agentic track, reviewed the original 14-lesson plan against current
> (2026) AI PM hiring signal — governance, accountability, and security are
> now consistently flagged as the top differentiators for AI PM roles in an
> agentic-AI market, not just tool-use/orchestration mechanics. Added three
> lessons to close that gap: split the original "Agent failure modes" lesson
> into a reliability half (LA9) and a new security/adversarial half (LA10);
> added a new governance and human-in-the-loop design lesson (LA11), which
> directly extends the model-risk-awareness pattern already established in
> the Finance track (P1-L2, P1-L8, P1-L9); and added a new fine-tuning vs.
> prompting vs. RAG decision-framework lesson (LA16). Also added a second
> Evals-track lesson (LE2) on AI product metrics/KPIs, distinct from LE1's
> model-evals-vs-system-evals framing — LE1 asks "does the pipeline work,"
> LE2 asks "how does a PM know the product is succeeding." AI/Agentic track
> grew from 14 to 17 lessons; Evals track grew from 1 to 2 lessons. No
> lessons in either track were complete at the time of this expansion, so
> lessons were renumbered in place rather than appended out of order.
>
> **Scope change rationale:** collapsed from 4 projects to 2 to trade
> breadth-across-projects for depth-within-projects, and to make room for an
> AI/agentic concept track, backtesting rigor, and evals/model-evals — none
> of which existed as explicit lessons in the original plan.
>
> **Target roles (updated 2026-11-28):** AI Product Manager, Product Manager —
> Financial Services, Forward Deployed Product Manager. Forward Deployed
> Engineer dropped as a target: with Claude Code as the developer, the
> portfolio no longer supports an engineering-authorship claim.
> **Target roles (as of 2026-07-11, superseded):** AI Product Manager, Product Manager —
> Financial Services, Forward Deployed Engineer. Standing caveat on FDE: this
> portfolio strengthens FDE *conversations* (systems design, agent debugging,
> model evals) but does not substitute for professional software engineering
> experience, which is what frontier-lab FDE hiring bars actually screen for.
> AI PM and Financial Services PM remain the primary near-term targets.

---

## How to use this document

- **Check off lessons as you complete them.** "Complete" means: concepts understood AND deliverables produced AND completion criteria met. Not "I read about it."
- **Lessons within a phase should generally be done in order.** As of this update: **Phase 1 (Concept Lessons) is fully complete — 32/32.** Finance track complete (10/10), AI/Agentic track **17/17 — COMPLETE** (P1-LA1, P1-LA2, P1-LA3, P1-LA4, P1-LA5, P1-LA6, P1-LA7, P1-LA8, P1-LA9, P1-LA10, P1-LA11, P1-LA12, P1-LA13, P1-LA14, P1-LA15, P1-LA16, P1-LA17 done), Backtesting Rigor track **3/3 — COMPLETE** (P1-LB1, P1-LB2, P1-LB3 done), Evals track **2/2 — COMPLETE** (P1-LE1, P1-LE2 done). **Phase 2 (Architecture & Design) is COMPLETE — 5/5 (P1-Arch-0, P1-Arch-1, P1-Arch-2, P1-Arch-3, P1-Arch-4 all done). Phase 3 (Build Sprints) begun: P1-Build-0 (Python foundations prerequisite) complete 2026-07-30; P1-Build-1 design locked 2026-08-02 with implementation pending. Next: write P1-Build-1 code.**
- **Time estimates assume focused work, not calendar time.**
- **Update CONTEXT.md after every lesson.** This curriculum tracks what's done; CONTEXT.md tracks where you are now.
- **One lesson ≈ one Claude conversation, typically.**
- **Don't skip the "Explain it back" checkpoints.**
- **Log hours in CONTEXT.md's Hours-Logged Tracker.** The estimate below is largely untested against your actual pace — recalibrate using real data as you go.

---

## Cross-Project Meta-Skills

| Skill | After P1 | After P2 |
|-------|----------|----------|
| Python (pandas, numpy) | Strong | Production |
| Quant finance vocabulary | Factor research + backtesting rigor | + event-driven backtesting mechanics |
| Agentic AI (tool use → orchestration) | Tool use, MCP, planning loops, subagent orchestration | Planning loop via Agent SDK, applied at production scale |
| Evaluation discipline | Model evals + system evals, regression eval suite | Strategy-quality reviewer subagent, iterating evals |
| Product thinking | Product brief, case study, systems-design writeup | Architecture maturity, robustness memo |
| Financial data handling | Time series, walk-forward, out-of-sample discipline | Multi-asset, event simulation |
| Methodology rigor | Look-ahead, survivorship, multiple-testing awareness | Full walk-forward validation, slippage/cost realism |

---

# PROJECT 1: Factor Research Copilot

**Goal:** Build an AI agent system that converts natural-language investment hypotheses into Python-based factor research with statistical validation, methodology checks, and auto-generated research memos — architected to demonstrate the full agentic pattern range (tool use, planning, multi-agent orchestration) in one system, with rigorous backtesting and both model- and system-level evals.

**Estimated effort:** ~106-149 hours *(updated 2026-07-14 for AI/Agentic and Evals track expansion)*

**Status:** **Phase 1 (Concept Lessons) — COMPLETE (32/32).** Finance track complete (10/10); AI/Agentic track **17/17 — COMPLETE** (P1-LA1, P1-LA2, P1-LA3, P1-LA4, P1-LA5, P1-LA6, P1-LA7, P1-LA8, P1-LA9, P1-LA10, P1-LA11, P1-LA12, P1-LA13, P1-LA14, P1-LA15, P1-LA16, P1-LA17 done); Backtesting Rigor track **3/3 — COMPLETE** (P1-LB1, P1-LB2, P1-LB3 done); Evals track **2/2 — COMPLETE** (P1-LE1, P1-LE2 done). **Phase 2 (Architecture & Design) — COMPLETE (5/5): P1-Arch-0, P1-Arch-1, P1-Arch-2, P1-Arch-3, P1-Arch-4 all done. Phase 3 (Build Sprints) — begun; P1-Build-0 (Python foundations prerequisite) complete 2026-07-30; P1-Build-1 design locked 2026-08-02, implementation pending. Next: write P1-Build-1 code.**

## Phase 1: Concept Lessons — Finance Track (~15-25 hours) — COMPLETE

### [x] P1-L1: What is a factor and why does anyone care? — **completed 2026-05-25**
- **Concepts:** What a factor is, why factor investing exists, the major historical factors (value, momentum, size), CAPM → Fama-French history
- **Deliverable:** Notes in CONTEXT.md under "Concepts Learned — Finance Track"
- **Estimated time:** 1-2 hours

### [x] P1-L2: The universe - what stocks am I testing on? — **completed 2026-05-25**
- **Concepts:** Why we restrict the universe, survivorship bias intro, the S&P 500 as a starting universe, point-in-time universe problem
- **Decision logged:** NASDAQ-100 for development → S&P 500 for final eval/demo. Survivorship bias acknowledged in P1-Polish-4.
- **Estimated time:** 1 hour

### [x] P1-L3: Returns - the foundation everything builds on — **completed 2026-07-12**
- **Concepts:** Simple vs log returns, when each is appropriate, adjusted vs raw prices (dividends, splits), total return vs price return
- **Deliverable:** Notes (P1_L3_Returns.md); a small Jupyter notebook computing both return types on AAPL data (hand-written per coding-ownership rule)
- **Decision logged:** Log returns for internal factor/backtest math; simple returns for cross-asset combination and reporting language. Adjusted close is the required default price series for all return calculations.
- **Estimated time:** 1-2 hours

### [x] P1-L4: Signal construction - turning data into predictions — **completed 2026-07-12**
- **Concepts:** Raw factors vs normalized factors, z-scoring, winsorization, sector neutralization (intuition)
- **Deliverable:** Notes (P1_L4_Signal_Construction.md); worked 8-stock numerical example covering z-scoring, winsorization, and sector-neutral z-scoring
- **Decision logged:** Signal construction pipeline order is raw factor → winsorize (1st/99th percentile default, configurable) → sector-neutral z-score. Sector-neutral z-scoring is the default signal for portfolio construction; universe-wide z-scoring retained as an optional diagnostic to detect sector-bet contamination.
- **Estimated time:** 2 hours

### [x] P1-L5: Portfolio construction from signals — **completed 2026-07-12**
- **Concepts:** Decile/quintile portfolios, long-only vs long-short, equal weighting vs signal weighting
- **Deliverable:** Notes (P1_L5_Portfolio_Construction.md); hand-computed quintile example for 20 stocks with equal-weight and signal-weight long-short portfolios
- **Decision logged:** Quintile bucketing (5 buckets) as default, deciles configurable for the S&P 500 final run. Long-short equal-weighted is the research/IC default from P1-L6 onward; long-only equal-weighted top-quintile retained as a practitioner-facing alternative for the memo. Signal-weighting retained as a configurable diagnostic.
- **Estimated time:** 1-2 hours

### [x] P1-L6: Information Coefficient and statistical evaluation — **completed 2026-07-13**
- **Concepts:** IC, rank IC, Information Ratio, hit rate, t-statistics for IC, what "predictive" actually means statistically
- **Deliverable:** Notes (P1_L6_Information_Coefficient.md); worked 10-stock example covering Pearson IC, rank IC (Spearman), hit rate, single-period and time-series t-statistics, and a 6-month IR calculation
- **Decision logged:** Rank IC (Spearman) is the primary headline metric for Project 1 reporting (robust to fat-tailed return outliers); Pearson IC retained as diagnostic. IR and time-series t-statistic (t = IR × √T) must be computed across the full backtest window rather than reported for a single period, to avoid cherry-picking.
- **Estimated time:** 2 hours

### [x] P1-L7: Factor decay and turnover — **completed 2026-07-13**
- **Concepts:** How long signals predict (1-day, 1-week, 1-month forward returns), decay curves, half-life, turnover, the turnover-cost relationship
- **Deliverable:** Notes (P1_L7_Factor_Decay_and_Turnover.md); illustrative 7-horizon decay curve worked example with half-life calculation; worked 5-stock turnover example (25% one-way turnover); turnover-cost comparison across monthly/weekly/daily rebalancing frequencies
- **Decision logged:** Rebalancing frequency locked to monthly (matches illustrative half-life ~21 trading days, matches academic convention). Forward-return window for all IC/IR metrics locked to 1-month (21 trading days), matching the rebalancing cadence. Overlapping forward-return window / autocorrelation concern (raised in P1-L6) resolved by construction — monthly rebalance matching monthly forward window means no autocorrelation-adjusted standard error is needed.
- **Estimated time:** 1-2 hours

### [x] P1-L8: The biases that kill backtests — **completed 2026-07-13**
- **Concepts:** Look-ahead bias (deep — restatement/reporting lag, point-in-time index membership, sector reclassification), survivorship bias (deep — magnitude quantification and construction mechanics), selection bias (universe, time-period, and factor/publication selection), data snooping (distinguished from multiple testing)
- **Deliverable:** Notes (P1_L8_The_Biases_That_Kill_Backtests.md); worked 5-stock survivorship-bias magnitude example (22-point illustrative bias); worked fundamentals-restatement look-ahead example (P/E 20.0x vs. look-ahead-contaminated 22.2x); worked time-period-selection IR comparison across four historical windows; worked dollar-neutral vs. beta-neutral numerical example (+0.20 net beta from a 1.30/0.90 average-beta split); a 9-row "methodology gotchas" cheat sheet mapping each bias to mitigation and residual disclosed risk
- **Decision logged:** Beta-neutral construction is explicitly out of scope for Project 1 (dollar-neutral equal-weighting from P1-L5 remains the default; residual market beta disclosed, not hedged). Survivorship bias and the yfinance delisting-return gap are documented, disclosed limitations, not solved. Project 1's factor/universe choices are framed as replication of established literature, not novel discovery, directly addressing publication bias and data snooping.
- **Estimated time:** 2-3 hours — this lesson matters more than most

### [x] P1-L9: Transaction costs and real-world frictions — **completed 2026-07-14**
- **Concepts:** Bid-ask spread (half-spread cost model), market impact (temporary vs. permanent, square-root law), commissions, total transaction cost model, the backtest-vs-live gap (implementation shortfall: fill-price idealization, execution latency, capacity constraints, crowding)
- **Deliverable:** Notes (P1_L9_Transaction_Costs_and_Real_World_Frictions.md); worked spread-cost example (10 bps spread → 5 bps one-way); worked square-root impact table (1%-25% participation → 2.0-10.0 bps); worked total-cost example (9.5 bps one-way for a $2M trade); worked capacity-decay table ($10M-$2B AUM → 6.1-14.4 bps one-way cost)
- **Decision logged:** Flat assumed 10 bps one-way transaction cost parameter (not computed from data — yfinance lacks bid/ask/execution data), configurable. Turnover-cost drag constant updated from P1-L7's 5 bps placeholder to 10 bps. Square-root impact model and AUM-scaled capacity/crowding effects understood conceptually but not implemented — logged as "what I'd build next" items.
- **Estimated time:** 1-2 hours

### [x] P1-L10: Risk and performance metrics — **completed 2026-07-14**
- **Concepts:** Sharpe ratio (and annualization), Sortino ratio (downside deviation), max drawdown, drawdown duration, Calmar ratio, beta-to-market (via covariance/variance regression)
- **Deliverable:** Notes (P1_L10_Risk_and_Performance_Metrics.md); worked 6-month Sharpe/Sortino example (annualized Sharpe ≈1.85, annualized Sortino ≈8.89); worked 8-month equity-curve max drawdown example (−16.67%) with drawdown duration (6 months peak-to-new-peak); worked Calmar example (≈0.90); worked 5-month beta-to-market regression example (β≈1.84); full metrics glossary table for the repo
- **Decision logged:** No new locked design decisions (this lesson is metric definitions, not a pipeline design choice) — open item logged for P1-Build-6: choice of market benchmark series for beta-to-market calculation not yet resolved, revisit at build time.
- **Estimated time:** 1-2 hours

## Phase 1: Concept Lessons — AI/Agentic Track (~25-31 hours)

### [x] P1-LA1: What is an LLM agent — **completed 2026-07-14**
- **Concepts:** Agent vs. chatbot vs. fixed workflow (full comparison table); the perceive-reason-act loop (perceive/reason/act/observe/repeat-or-stop), also called the agent loop, and its relation to ReAct (P1-LA5 preview) and the OODA loop (analogy only); autonomy as a spectrum (fixed workflow → single tool-use loop → ReAct loop → planning loop → multi-agent orchestration), not a binary
- **Deliverable:** Notes (P1_LA1_What_Is_An_LLM_Agent.md); worked three-way comparison of the same task ("test 12-month momentum on the NASDAQ-100") implemented as a fixed workflow, a chatbot, and a full agent, including a 7-iteration loop trace showing the agent adaptively handling an unexpected data-quality issue (3 tickers with insufficient history) without any hardcoded branch for it
- **No design decisions locked this lesson** — this is a conceptual-foundations lesson (definitions and mental models), not a pipeline design choice. First lesson of the AI/Agentic track.
- **Estimated time:** 1 hour

### [x] P1-LA2: Tool use / function calling fundamentals — **completed 2026-07-14**
- **Concepts:** How a model decides to call a tool (probabilistic pattern-matching, not deterministic dispatch), tool schemas (name, description, input_schema in JSON Schema format), the five-step request/response cycle (send message+tools → model returns tool_use or text → application executes → application sends tool_result → model gives final answer or loops again), `stop_reason` (`tool_use` vs `end_turn`), parallel vs. sequential tool calls, first look at tool-related failure modes (wrong parameters, unnecessary call, missed necessary call, hallucinated call)
- **Deliverable:** Notes (P1_LA2_Tool_Use_Function_Calling_Fundamentals.md); full worked five-step trace of a `get_price_history` tool call for a concrete AAPL price question, including exact JSON at every step
- **No new locked design decisions this lesson** — mechanics/vocabulary lesson, directly informs P1-Build-1 (tool description quality) and P1-Build-7 (orchestrator's tool-use cycle)
- **Estimated time:** 1-2 hours

### [x] P1-LA3: MCP (Model Context Protocol) — **completed 2026-07-14**
- **Concepts:** The N×M integration problem MCP solves (analogized to FIX protocol and USB-C); client/server/host architecture; the three MCP primitives (Tools, Resources, Prompts); how MCP's tool discovery (`tools/list`) and execution (`tools/call`) map onto the P1-LA2 five-step tool-use cycle without changing the model's reasoning mechanics; stdio vs. HTTP-based transport; MCP vs. bespoke integration tradeoffs; a security preview of least-privilege server scoping (full depth deferred to P1-LA10)
- **Deliverable:** Notes (P1_LA3_MCP_Model_Context_Protocol.md); full worked re-run of the P1-LA2 `get_price_history` five-step trace, now showing the added discovery step (`tools/list`) and server-side execution (`tools/call`) with exact JSON at each step; MCP-vs-bespoke-integration comparison table
- **No new locked design decisions this lesson** — protocol/architecture-mechanics lesson, directly informs the implementation approach for P1-Build-1 (MCP server) and P1-Build-7 (orchestrator as MCP client). Confirms (does not newly decide) the 2026-07-11 decision that MCP is in scope from Project 1.
- **Estimated time:** 2 hours

### [x] P1-LA4: Structured outputs & schema validation — **completed 2026-07-14**
- **Concepts:** Pydantic models, why structured outputs matter for reliability, schema validation as a guardrail; JSON Schema revisited as a producer/consumer contract; required/optional/Literal/nested/constrained Pydantic fields; two mechanisms for eliciting structured output from an LLM (prompt+parse vs. tool-call-based extraction); the validation-failure retry pattern (preview of P1-LA9)
- **Deliverable:** Notes (P1_LA4_Structured_Outputs_Schema_Validation.md); worked `TradeTicket` Pydantic examples (valid, coercible, and failing inputs); full `FactorSpec` field design for Project 1 with a worked success case and a worked validation-failure case
- **Decision logged:** `FactorSpec` will be implemented as a Pydantic model (fields: hypothesis_text, factor_type, universe, lookback_months, exclusion_months, rebalance_frequency, long_short) as the typed contract the orchestrator (P1-Build-7) produces for all downstream modules. Validation failures use a retry-with-feedback pattern (specific error fed back to the model as a new turn). Choice between prompt+parse and tool-call-based extraction mechanisms deferred to P1-Build-7 implementation time.
- **Estimated time:** 1-2 hours

### [x] P1-LA5: ReAct-style tool-use loops — **completed 2026-07-14**
- **Concepts:** The Thought/Action/Observation pattern (ReAct = "Reason + Act"); its 2022 origin as a text-scratchpad prompting technique for models without native tool-calling, vs. its modern meaning (visible reasoning before each tool call) now that tool_use/tool_result are structural; three-way comparison against reasoning-only (Chain-of-Thought) and acting-only patterns; criteria for when a single reactive loop is sufficient vs. needing a planning loop (P1-LA6); loop termination via `stop_reason: "end_turn"`; native-tool-use-vs-explicit-ReAct-prompting mechanics (system prompt vs. the API's `thinking`/adaptive-thinking parameter)
- **Deliverable:** Notes (P1_LA5_ReAct_Style_Tool_Use_Loops.md); worked momentum-test Thought/Action/Observation trace; worked typo-correction error-recovery trace; follow-up precise mapping of Thought↔Reason / Observation↔Perceive-Observe onto P1-LA1's agent loop, producing the "Thought masquerading as Observation" hallucination red-flag pattern
- **No new locked design decisions this lesson** — mechanics/vocabulary lesson. Open item: mechanism for visible orchestrator reasoning in P1-Build-7 (system-prompt instruction vs. `thinking` parameter) deferred to build time.
- **Estimated time:** 1-2 hours

### [x] P1-LA6: Planning loops — **completed 2026-07-15**
- **Concepts:** Multi-step planning vs. reactive tool use; precise definition of a planning loop (persistent plan artifact formed before execution, executed step by step, revised on downstream-assumption-invalidating observations) vs. ReAct's one-step-ahead reasoning; the reactive-trader-vs-portfolio-manager-with-a-thesis analogy; the concrete decision criterion for when an agent needs to plan ahead vs. react turn-by-turn; plan representation as a structured object parallel to P1-LA4's `FactorSpec`; the specific plan-revision trigger condition; preview of planning-specific failure modes (deferred to P1-LA9)
- **Deliverable:** Notes (P1_LA6_Planning_Loops.md); two-way worked trace of the P1-LA1/LA5 momentum task run first as pure ReAct and then as a planning loop, with an explicit plan-revision step triggered by the same 3-tickers-insufficient-history surprise; minimal JSON plan-object representation; decision-criterion table (ReAct-sufficient vs. planning-needed)
- **No new locked pipeline design decisions this lesson** — conceptual-foundations lesson (planning vs. reactive execution mental models), not a pipeline design choice. Concrete plan representation and replan-check trigger for P1-Build-7 deferred to that build sprint.
- **Estimated time:** 1-2 hours

### [x] P1-LA7: Subagents & multi-agent orchestration — **completed 2026-07-15**
- **Concepts:** A subagent defined mechanically as a separate Claude conversation invoked/returned via P1-LA2's 5-step tool-use cycle; orchestrator-worker pattern as the multi-agent point on the P1-LA1 autonomy spectrum; the plan object's new `owner` field; a five-signal decision table for when to decompose across agents (persona mismatch, independence/conflict-of-interest, context isolation, task substantiality, parallelizability) vs. keep work in one agent's loop; how results merge back as structured objects read by orchestrator code
- **Deliverable:** Notes (P1_LA7_Subagents_and_Multi-Agent_Orchestration.md); worked numerical token-accounting example (single-agent ≈56,000 total input tokens across 7 stages vs. subagent-isolated ≈31,200 tokens); the "grading your own homework" independence argument for the validator subagent specifically; full stage-by-stage ownership mapping of Project 1's architecture (orchestrator: stages 1-5; validator subagent: stage 6; memo subagent: stage 7)
- **No new locked pipeline design decisions beyond the ownership mapping** — architectural output (who owns each plan step and why), directly usable at P1-Build-7/P1-Build-8 implementation time.
- **Estimated time:** 2 hours

### [x] P1-LA8: Context engineering — **completed 2026-07-15**
- **Concepts:** Context window as fixed-size working memory; context engineering defined as deliberate design of what enters the window vs. naive concatenation; the LLM-context-vs-application-memory distinction (raw data lives in Python/pandas, never in context); context rot / "lost in the middle"; just-in-time retrieval; compaction; system prompt design (standing mandate vs. per-run specifics, via an Investment Policy Statement analogy); the decision framework for what belongs upfront vs. fetched/compacted on demand
- **Deliverable:** Notes (P1_LA8_Context_Engineering.md); two worked numerical examples (naive raw-OHLCV-in-context blowing past any viable token budget vs. ~150-250 token structured summary; naive full-transcript carryforward reaching ~12,000+ tokens by stage 7 vs. ~600 tokens using only structured handoff objects, extending P1-LA7's ~56k/~31.2k token-accounting example); full stage-by-stage context mapping for Project 1's 7-stage architecture
- **No new locked pipeline design decisions this lesson** — architectural/discipline output (what belongs in context at each stage), directly usable at P1-Build-7/P1-Build-8 implementation time. Carried-forward requirement: each stage's tool/function returns a small structured object, not a raw computation dump.
- **Estimated time:** 1-2 hours

### [x] P1-LA9: Agent failure modes (reliability)
- **Concepts:** Infinite loops, hallucinated tool calls, malformed outputs, retry/backoff strategy, timeout handling
- **Scope note (added 2026-07-14):** This lesson is now scoped to *reliability* failure modes only — things that go wrong because the agent is unreliable, not because someone is attacking it. Adversarial/security failure modes split out to P1-LA10.
- **Estimated time:** 1-2 hours

### [x] P1-LA10: Agent security & adversarial failure modes — **completed 2026-07-15**
- **Concepts:** Prompt injection (direct and indirect, e.g. malicious instructions embedded in a fetched web page or document), "excessive agency" (an agent doing more than it should because nothing technically stopped it, per OWASP's 2025 LLM Top 10 framing — LLM01 Prompt Injection, LLM06 Excessive Agency), tool-access scoping and least-privilege design ("prefer deterministic access controls over prompted instructions not to call a tool" — directly relevant to the MCP server's tool permissions in P1-Build-1), data exfiltration risk (the "confused deputy" pattern) when an agent can both read sensitive data and make outbound calls, including the documented 2024 Slack AI indirect-injection exfiltration case
- **Why this is its own lesson, not folded into LA9:** reliability failure modes are bugs; security failure modes assume an adversary. Different mental model, and increasingly a distinct interview topic as agentic systems get more autonomous.
- **Deliverable:** Notes (P1_LA10_Agent_Security_Adversarial_Failure_Modes.md); master security failure-mode cheat sheet (6 rows: direct injection, indirect injection, excessive functionality, excessive permissions, excessive autonomy, data exfiltration)
- **Decision logged:** No new locked architecture decisions — this lesson's conclusions manifest as build-sprint tool-scoping requirements for P1-Build-1/P1-Build-7/P1-Build-8 (see CONTEXT.md carried-forward action items), not new pipeline design decisions.
- **Estimated time:** 1-2 hours

### [x] P1-LA11: AI governance and human-in-the-loop design — **completed 2026-07-15**
- **Concepts:** Levels of agent autonomy (fixed workflow → single tool-use loop → planning loop → fully autonomous multi-agent system) and how required human oversight changes at each level; permission/access scoping as a governance mechanism, not just a security one; escalation and human-approval checkpoints (when should the system stop and ask a human before proceeding); accountability — who owns a decision an agent made; automation bias (the tendency to over-trust a system that's been reliable so far)
- **Why this matters for your target roles specifically:** 2026 hiring signal consistently frames governance/accountability design — not tool-use mechanics — as the top AI PM differentiator in an agentic-AI market. This is also a direct extension of the model-risk-awareness pattern already established in the Finance track (P1-L2 survivorship bias disclosure, P1-L8 bias cheat sheet, P1-L9 implementation-shortfall framing) — same instinct, applied to agent behavior instead of backtest methodology.
- **Direct project tie-in:** frame the P1-Build-8 methodology validator subagent explicitly as a governance/human-in-the-loop control (an automated check that flags issues for human review before a memo ships) — this lesson gives you the vocabulary to describe that build as "governance," not just "a subagent."
- **Deliverable:** Notes (P1_LA11_AI_Governance_Human_In_The_Loop_Design.md); master governance cheat sheet (5 rows: autonomy levels, governance-scoped permissions, escalation checkpoints, accountability roles, automation bias); escalation-checkpoint scoring framework (Consequence × Reversibility × Confidence-gap) worked against 4 P1 actions; accountability framework borrowed from financial model risk management (SR 11-7-style Owner/Developer-Operator/Independent Validator roles); automation bias illustrated via the verified 2012 Knight Capital trading-algorithm incident
- **Decision logged:** No new locked architecture decisions — this lesson's conclusions manifest as build-sprint/documentation requirements reframing existing mechanisms (validator subagent, `ValidationResult.severity` field) with governance vocabulary, not new pipeline design (see CONTEXT.md carried-forward action items)
- **Estimated time:** 1-2 hours

### [x] P1-LA12: Observability & tracing for agentic systems — **completed 2026-07-15**
- **Concepts:** Logging vs. tracing vs. monitoring as distinct terms; trace-vs-span vocabulary (OpenTelemetry); a seven-type trace event taxonomy (`perceive`, `reason`, `act`, `observe`, `escalation`, `subagent_invocation`, `subagent_result`) operationalizing the P1-LA1 Reason-vs-Perceive distinction and the P1-LA11 escalation checkpoint as first-class, visually distinct event types; a full `TraceEvent` Pydantic schema; correlation-ID (`trace_id`) pattern threading one trace across the orchestrator and both subagents
- **Deliverable:** Notes (P1_LA12_Observability_Tracing_For_Agentic_Systems.md); worked hallucination-debugging example (a `reason` event asserting an IPO date with no supporting `observe` event); worked escalation-event example pairing a blocking `ValidationResult` with an `escalation` event carrying P1-LA11's scoring fields
- **Decision logged:** `TraceEvent` schema and seven-type taxonomy locked as-is for P1-Build-7/P1-Build-8. No sampling at P1's scale (log everything, every run). No tracing UI/viewer being built — trace files inspected directly as JSON-lines.
- **Estimated time:** 1-2 hours

### [x] P1-LA13: Latency & cost tradeoffs — **completed 2026-07-16**
- **Concepts:** Token economics (input vs. output pricing asymmetry, parallel input processing vs. sequential/autoregressive output generation); the tool-use loop's context re-sending problem and superlinear cost growth with iteration count; latency components (time to first token, generation speed, serial-dependency compounding across a multi-stage pipeline); the three-way cost/latency/quality tradeoff in model selection; a two-question decision framework (task well-definedness + stakes, reusing the P1-LA11 Consequence × Reversibility × Confidence-gap framework) for when a smaller/cheaper model is appropriate
- **Deliverable:** Notes (P1_LA13_Latency_Cost_Tradeoffs.md); worked 7-iteration cost table (P1-LA1 trace) showing superlinear cost growth; worked end-to-end latency budget table (~26.5 sec, serial dependency chain); worked model-selection table applying the framework to P1's three subagents (extractor, validator, memo-writer)
- **Decision logged:** Validator subagent stays on the larger/stronger model (high-stakes escalation checkpoint per P1-LA11); factor-spec extractor and memo-writer subagent flagged as candidates for a smaller/cheaper model, pending the actual model-evals comparison (curriculum's existing "What you build" deliverable: run all three subagents on two models, compare cost/latency/quality) before the assignment is finalized.
- **Estimated time:** 1 hour

### [x] P1-LA14: Deployment basics — **completed 2026-07-16**
- **Concepts:** Containerization intuition (image vs. container vs. Dockerfile, shipping-container analogy), environment config (secrets/config injected at runtime, never hardcoded), basic AWS Bedrock deployment (managed model hosting behind AWS IAM/VPC/billing, enterprise compliance/procurement fit)
- **Decision logged:** AWS Bedrock scoped OUT of P1's build — P1's hosted demo calls the Anthropic API directly. Bedrock understood conceptually for Fidelity-context interview conversations; reinforces existing stack decision that Bedrock applies from Project 3 onward. P1 application hosting recommended as Streamlit Community Cloud or Render/Railway/Fly.io over AWS App Runner/ECS.
- **Deliverable:** Notes (P1_LA14_Deployment_Basics.md)
- **Estimated time:** 2 hours

### [x] P1-LA15: RAG fundamentals — **completed 2026-07-16**
- **Concepts:** Retrieval-Augmented Generation (RAG) two-phase pipeline (offline indexing: chunking, embedding, vector database; query-time: embed query, similarity search, top-k retrieval, inject into context, generate), embeddings as meaning-space vectors, cosine similarity as the comparison metric, semantic search vs. keyword search, when RAG is (and is not) relevant to a research-copilot document-lookup use case
- **Deliverable:** Notes (P1_LA15_RAG_Fundamentals.md), including a worked 3-D toy numerical example computing cosine similarity between a query and three document chunks
- **Decision logged:** No RAG component added to Project 1's build scope — all 13 current build sprints need either structured MCP/yfinance data or generation over already-computed data, not unstructured-document search. RAG understood as a mechanism, available if a genuine future need arises (e.g., citing academic literature in the memo generator); revisit only if a concrete need surfaces.
- **Estimated time:** 1-2 hours

### [x] P1-LA16: Fine-tuning vs. prompting vs. RAG — **completed 2026-07-18**
- **Concepts:** What fine-tuning actually is at an intuition level (adjusting model weights on a custom dataset vs. everything covered so far, which leaves the model's weights untouched); the decision framework for choosing between prompting, RAG, and fine-tuning for a given problem — cost, data requirements, latency, maintainability, and "is the problem really a knowledge-access problem (→ RAG) or a behavior/style/format problem (→ prompting or fine-tuning)"; why fine-tuning is rarely the first move in practice, and what would have to be true about Project 1 for it to become the right call
- **Deliverable:** Notes (P1_LA16_Finetuning_vs_Prompting_vs_RAG.md), including a one-page decision-framework note applying the three options to three concrete Project 1 scenarios (factor-spec extractor phrasing gap, memo generator tone mismatch, and a hypothetical academic-citation RAG scenario) plus a worked numerical cost/break-even comparison using current Sonnet-tier API pricing
- **Decision logged:** No fine-tuning added to Project 1's build scope — same "mechanism understood, not built into current scope, revisit only if a concrete need surfaces" posture already established for RAG in P1-LA15. Explicit bar set for reconsideration: recurring documented behavior gap + demonstrated prompting failure + sufficient labeled training data (minable from P1-LA12 trace logs) + call volume sufficient to repay setup cost.
- **Estimated time:** 1-2 hours

### [x] P1-LA17: Prompt engineering fundamentals — **completed 2026-07-18 — AI/Agentic track now 17/17, COMPLETE**
- **Concepts:** Few-shot examples (in-context learning, zero-shot vs. few-shot, Anthropic's 3-5-example guidance, worked token-cost comparison at Sonnet-tier pricing); chain-of-thought prompting (basic/guided/structured levels, tie to P1-LA12's `reason`-type trace events, extended-thinking-vs-manual-CoT nuance); structured prompting patterns (XML tag structuring, nesting, combining few-shot + CoT + structure, standard prompt architecture ordering, long-context instruction placement)
- **Deliverable:** Notes (P1_LA17_Prompt_Engineering_Fundamentals.md)
- **Decision logged:** No new build-scope decisions — this lesson formalizes technique for prompts already planned across P1's components (factor-spec extractor, methodology validator, memo generator, subagent orchestrator instructions). One action item carried forward: check extended-thinking availability before hand-building CoT scaffolding in Phase 3 build sprints.
- **Estimated time:** 1 hour

## Phase 1: Concept Lessons — Backtesting Rigor Track (~4-6 hours) — COMPLETE (3/3)

### [x] P1-LB1: Walk-forward validation done properly — **completed 2026-07-18**
- **Concepts:** Rolling vs. expanding windows, train/test discipline over time, why naive monthly rebalancing isn't the same as proper walk-forward validation
- **Deliverable:** Notes (P1_LB1_Walk_Forward_Validation.md); worked numerical example walking forward an IC-weighted Value/Momentum composite factor over 4 rolling folds, contrasted against a naive full-sample fit (~26% relative IC inflation)
- **Open item carried forward:** rolling vs. expanding window choice (and window length) deferred to P1-Arch
- **Estimated time:** 1-2 hours

### [x] P1-LB2: Out-of-sample vs. in-sample discipline — completed 2026-07-18
- **Concepts:** What "out-of-sample" actually means in a backtest context, how to structure a test split for time series
- **Deliverable:** In-sample vs. out-of-sample comparison built into P1-Build-5
- **Estimated time:** 1-2 hours

### [x] P1-LB3: The multiple-testing problem (p-hacking) — completed 2026-07-18
- **Concepts:** Why testing many factor variants and reporting only the best one is dishonest, correction approaches (intuition level)
- **Explain back:** "I tested momentum, volatility, and value — why can't I just report whichever had the best backtest?" — answered in notes: "best backtest" is the output of a selection process that mechanically inflates the reported number in proportion to how many things were tested (family-wise error rate, worked table 5%→92.3% for n=1→50); fix is disclosing/correcting for the search (Bonferroni, FDR/Benjamini-Hochberg) or validating on data with zero influence on selection (P1-LB2's untouched holdout)
- **Deliverable:** Notes (P1_LB3_Multiple_Testing_Problem.md); worked FWER table, Bonferroni worked example, Benjamini-Hochberg FDR 10-variant worked example, Deflated Sharpe Ratio and Harvey-Liu-Zhu (2016) t-stat>3.0 framework, direct tie to P1-LB2's winner's curse as the n=3 instance of the general formula
- **Carried forward to P1-Build-8 (methodology validator):** flag undisclosed variant counts, missing multiple-testing correction, and "novel" factor claims not framed against Harvey-Liu-Zhu
- **Estimated time:** 1-2 hours

## Phase 1: Concept Lessons — Evals & Model Evals Track (~2-4 hours)

### [x] P1-LE1: Model evals vs. system evals — **completed 2026-07-18**
- **Concepts:** Model evals test the underlying LLM's raw capability (benchmark-style); system evals test your specific pipeline end-to-end. Why interviewers care about the distinction.
- **Sub-concepts:** LLM-as-judge methodology (and its failure modes — verbosity bias, self-preference bias); golden dataset and rubric design; eval metrics for structured/agentic output (task success rate, schema-validity rate, groundedness/faithfulness)
- **Deliverable:** Notes (P1_LE1_Model_Evals_vs_System_Evals.md)
- **Estimated time:** 1-2 hours

### [x] P1-LE2: AI product metrics & KPIs — **completed 2026-07-19 — Evals track now 2/2, COMPLETE. Final lesson of Phase 1 (32/32 concept lessons).**
- **Concepts:** How a PM defines product-level success for an AI feature, distinct from LE1's pipeline-level evals — four metric families: (1) adoption & usage (access/trial/repeat-use/depth-of-use funnel); (2) override/escalation rate (how often a human rejects or edits the agent's output — a real signal of trust and quality, not a vanity metric, explicitly distinguished from P1-LA11's system-initiated escalation checkpoints); (3) trust calibration (does user trust in the system track its actual reliability, or drift ahead of/behind it — over-trust ties to P1-LA11's automation-bias risk, under-trust is wasted adoption); (4) ROI/cost-of-quality framing (cost per successful task and full cost-of-quality — compute + human correction time — not just cost per API call, only meaningful against a real counterfactual baseline)
- **Why this is separate from LE1:** LE1 answers "does my pipeline work" (an engineering/system question); LE2 answers "how would I know, as a PM, whether this product is succeeding in the hands of a real portfolio manager or analyst" — a distinct interview question, answered without conflating it with eval scores.
- **Worked examples:** 200-analyst adoption funnel (70% trial, 43% retention among trialers); 500-memo override-rate example (22% total, healthy-engagement zone); 3-group trust-calibration example (over-trust, under-trust, well-calibrated); cost-of-quality example ($0.048/successful-task compute-only vs. $0.304/memo all-in with human correction time, 7.6x higher)
- **Honest scope decision:** Project 1 is single-user, so no real adoption/trust/ROI data exists or is fabricated — the deliverable is the framework plus instrumentation design (a `user_id`/`session_id` gap noted for Phase 2, a `human_action` field carried to P1-Build-8), consistent with the standing no-fabricated-metrics principle.
- **Follow-up (2026-07-19, same day):** production instrumentation architecture worked out in full — capture/calculation/presentation three-layer design, OLTP/OLAP-style storage separation, and 2-3 separate dev-sprint breakdown. Resolved this lesson's open question: build a synthetic multi-user event dataset plus a real aggregation+dashboard pipeline against it, rather than leaving metrics as described-but-unbuilt. Full detail in the notes file.
- **Deliverable:** Notes (P1_LE2_AI_Product_Metrics_and_KPIs.md), including the four-family metrics framework applied to Project 1 with worked numerical examples for each family, plus the same-day follow-up on production instrumentation architecture
- **Estimated time:** 1-2 hours

**Phase 1 completion criteria:**
- All Finance, AI/Agentic, Backtesting Rigor, and Evals lessons checked off
- You can explain factor research AND the agent architecture end-to-end to a non-technical friend in 10 minutes
- CONTEXT.md "Concepts Learned" sections are populated with your own-words summaries across all four tracks

## Phase 2: Architecture & Design (~7.5-12 hours) — COMPLETE (5/5)

### [x] P1-Arch-0: Tooling setup — Claude Code configuration and initial test — **completed 2026-07-20 — Phase 2 begun**
- **Why this lesson exists:** Per the 2026-07-20 code-ownership policy revision (see CONTEXT.md → Career Pivot Decisions), the default remains hand-coding — Claude Code's default role is to diff my code, flag issues, and suggest refactors. Full generation is available as an opt-in exception when I explicitly ask for it, gated on comprehension rather than authorship either way. This lesson configures the tool with those defaults and guardrails in place, before any real use happens in Phase 2/3. **[Superseded 2026-11-28: Claude Code is now the developer by default — see the Phase 3 working-model note. The CLI-only and approve-every-write configuration still applies; the `CLAUDE.md` code-ownership section needs updating by hand.]**
- **Note:** Install and authentication were already complete as of 2026-05-25 (see Environment Setup Checklist — `claude-code: 2.1.150` via npm, authenticated on Claude Pro). Not re-covered here.
- **Configuration decisions to make and record:**
  - Confirm CLI only — do **not** install the VS Code extension (per earlier discussion, its one-click diff-accept UX works against the comprehension-gate policy; the CLI in an integrated terminal pane is deliberately higher-friction)
  - Set permission mode to require approval on every file write (default behavior — do not enable "accept all" mode for this project)
  - Create a `CLAUDE.md` in the repo root documenting: the code-ownership policy (default mode = review/diff/refactor-suggest on my own code; full generation only on explicit request), the branch-only-never-main rule, and a pointer to this CONTEXT.md decision log
- **Initial test (no real project code yet):**
  - In a scratch/throwaway directory, ask Claude Code to explain what it sees in a small existing file or generate one trivial, low-stakes file (e.g., a `.gitignore`) to confirm the permission-prompt → diff → approve/reject loop actually works end to end
  - Confirm `claude mcp list` runs (empty list expected at this stage — MCP server config comes later in Phase 3 build sprints)
- **Deliverable:** `CLAUDE.md` at repo root; confirmation notes in CONTEXT.md that the config decisions and approval-loop test succeeded
- **Estimated time:** 0.25-0.5 hour (reduced from original 0.5-1 hour estimate now that install/auth is out of scope)

### [x] P1-Arch-1: System design — **completed 2026-07-20**
- **Deliverable:** Architecture diagram showing the major components (data layer via MCP, factor calc, portfolio construction, metrics, LLM orchestrator, validation subagent, memo subagent, tracing, UI)
- **Stored at:** `docs/architecture/project_01_factor_research.md`
- **Key decisions locked:** (1) deterministic-vs-agentic is the primary organizing lens for every box in the diagram; (2) only the yfinance data layer is an MCP server — factor calc, portfolio construction, and factor metrics are native (non-MCP) tools; (3) tracing/observability and the product metrics subsystem are two separate cross-cutting components, with product metrics fed only by tracing, never directly by the research pipeline; (4) the factor metrics module (IC/rank IC/t-stat/hit rate) is distinct from the product metrics subsystem despite the shared word "metrics"; (5) the validator's output edge is labeled as a recommendation, not a decision gate, per P1-LA11's governance model.
- **Deliverable:** Notes (P1_Arch1_System_Design.md) + architecture diagram (`project_01_factor_research.md`)
- **Estimated time:** 2-3 hours

### [x] P1-Arch-2: Data flow design — **completed 2026-07-21**
- **Deliverable:** Sequence diagram or written walkthrough: "User asks 'test momentum on S&P 500' → orchestrator plans → calls MCP tools → delegates to validation subagent → delegates to memo subagent → produces output"
- **Key decisions locked:** (1) two parallel flows distinguished — the data plane (real Python DataFrames/objects in RAM) vs. the context plane (only compact structured summaries entering the LLM's prompt), pinning the P1-LA7 "context window ≠ application memory" principle down concretely at every boundary; (2) MCP invocation locus — the LLM orchestrator makes exactly one native tool call (`run_research_pipeline`), and native Python code (not the model) is the actual MCP client looping over every ticker; (3) `FactorSpec` carried forward as a live Python object between stages, re-serialized only for fresh-subagent handoffs; (4) a provisional `FactorMetricsResult` field sketch, flagged for finalization at P1-Arch-4.
- **Deliverable:** Notes (`P1_Arch2_Data_Flow_Design.md`) + inline six-stage sequence diagram rendered in chat
- **Estimated time:** 1-2 hours

### [x] P1-Arch-3: Orchestrator + subagent design — **completed 2026-07-21**
- **Concepts applied:** How the main agent's planning loop delegates to the validation subagent and memo-writing subagent, what gets passed between them, how failures propagate
- **Key decisions locked:** (1) plan object fully instantiated for P1's actual 7 stages, with two new fields — `plan_assumptions` (concrete per-step downstream beliefs a conflict-check tests against) and a new `"escalated"` status value distinct from `"failed"`; (2) exact validator and memo subagent handoff payload schemas locked field-by-field, replacing P1-Arch-2's provisional "compact handoff" language; (3) full subagent failure-propagation table designed — most importantly, `ValidationResult.severity="blocking"` escalates to a human checkpoint (per P1-LA11's Consequence×Reversibility×Confidence-gap ≥12 threshold) rather than an automatic plan revision, resolving an ambiguity left open since P1-LA7; (4) plan-revision check cadence resolved — hybrid deterministic-trigger design (cheap code-only heuristics after every stage, LLM conflict-check call only when a heuristic trips), closing the open question carried since P1-LA6/P1-Build-7; (5) per-agent data-access/network-egress scope table designed, closing the P1-Arch-1 carried-forward diagram-annotation item per P1-LA10's confused-deputy principle.
- **Deliverable:** Notes (`P1_Arch3_Orchestrator_And_Subagent_Design.md`)
- **Estimated time:** 2-3 hours (matched actual scope)

### [x] P1-Arch-4: Module structure and interfaces — **completed 2026-07-22**
- **Deliverable:** A skeleton of Python file/function signatures (no implementation)
- **Key decisions locked:** (1) full repo directory structure (`shared/data/` for the reusable yfinance MCP server, `modules/p1_factor_research/` for everything project-specific including a single shared `schemas.py`, `ui/`, `tests/`); (2) all six Pydantic models finalized with real types — `FactorSpec` (gained new `exclusion_criteria: list[str] | None` field, captured but not operationalized by the P1 pipeline, enforced via a new sixth validator check-table row), `FactorMetricsResult` (13 fields), `RunMetadata` (4 fields), `ValidationResult` (6-row check table), `MemoResult` (3 fields), `SubagentCallResult` (rebuilt as a genuine Pydantic discriminated union — `ValidatorCallResult | MemoCallResult` on an `agent` discriminator, not a loose `Union`); (3) `run_research_pipeline`'s signature corrected from the stale P1-Arch-2 sketch to `(factor_spec: FactorSpec) -> tuple[FactorMetricsResult, RunMetadata]`, since `RunMetadata` didn't exist when the original signature was sketched; (4) full function-signature skeleton written for every module, plus a worked end-to-end type trace.
- **Deliverable:** Notes (`P1_Arch4_Module_Structure_And_Interfaces.md`), full repo tree, full function-signature skeleton for every module.
- **Estimated time:** 2-3 hours (matched actual scope)

**Phase 2 completion criteria:**
- You can draw the full architecture (including orchestrator/subagent/MCP layers) on a whiteboard from memory
- A junior developer could read your architecture doc and understand the system without asking you questions
- Your skeleton compiles (even if functions just `pass`)

## Phase 3: Build Sprints (~49-68 hours)

> **Working model (from 2026-11-28).** In every sprint below, "What you build" means what Salil specifies and accepts. Claude Code writes the code and tests. Each sprint runs in this order:
>
> | Step | Owner | Output |
> |---|---|---|
> | 1. Spec | Salil | Inputs, outputs, invariants, the decision-log rows the sprint must satisfy, and the test that proves each one |
> | 2. Implement | Claude Code | Code and tests, left uncommitted on the current branch |
> | 3. Review | Salil | Findings against the decision log, not against how the code reads |
> | 4. Test | Salil | Run the suite, read the tests, add the cases the spec named that are missing |
> | 5. Merge | Salil | Only once every non-trivial decision in the diff can be explained without prompting |
>
> **Manual-first stays, as an acceptance criterion:** for each finance/stats computation, Claude Code implements both the manual version and the library built-in, plus a test that the two match. Salil reads the manual version to understand the mechanics.
>
> **Why the review is against the decision log:** the 2026-11-27 Build-1 review found that most defects were places where the code returned a plausible value where the design required an exception. A read-through does not catch those. A test written from the spec does.

### [x] P1-Build-0: Python Foundations for the Build Phase — **completed 2026-07-30 — prerequisite, gates P1-Build-1**
- **Why this lesson exists:** Phase 1's 32 concept lessons covered finance, agentic AI, backtesting rigor, and evals — but **no Python language engineering**. Phase 2 then locked a full function-signature skeleton using seven Python constructs never taught. Originally scoped as "Async I/O fundamentals"; broadened after an audit of the P1-Arch-4 skeleton against all thirteen build sprints surfaced six further untaught prerequisites.
- **Naming note:** briefly mis-proposed as `P1-L33`. Wrong twice over — `P1-L` denotes the **Finance track specifically** (P1-L1…P1-L10, closed), and "32" is a sum across four separately-prefixed tracks (10+17+3+2), not a flat sequence. Renumbered to `P1-Build-0`, following the `P1-Arch-0` precedent for a 0-numbered in-phase prerequisite.
- **Organizing idea:** every construct taught is **syntactic sugar**. Longhand version shown first, then the sugar, then the demonstration they are identical — the same manual-first discipline used for finance/stats code.
- **Concepts:** (1) modules/packages/imports — `sys.path` as the thing Python actually searches, `__init__.py`, absolute vs. relative imports, the `python file.py` vs. `python -m package.file` launch difference, `ModuleNotFoundError`/`ImportError`/`NameError` distinguished, `pip install -e .` as the structural fix; (2) decorators — functions as objects, `@x` as sugar for one reassignment, decorators-with-arguments, `functools.wraps`; (3) exceptions — sentinel-return vs. raise, `try`/`except`/`else`/`finally`, custom exception classes carrying structured fields, chaining via `raise ... from e`; (4) context managers — `with` as sugar for `try`/`finally`, the `__enter__`/`__exit__` protocol, `pathlib`, `json` dump/dumps, why JSON Lines beats a JSON array (append cost + crash safety); (5) async I/O — concurrency vs. parallelism, event loop, coroutines, `gather`, `asyncio.to_thread`, `create_task` fire-and-forget, task garbage-collection, async propagating upward; (6) pytest — discovery, `pytest.raises`, `tmp_path`, `monkeypatch`, `pytest-asyncio`; (7) venv/`pyproject.toml`/`.env`/`.gitignore`.
- **Deliverable:** Notes (`P1_Build0_Python_Foundations_For_Build_Phase.md`) + embedded decorator execution-flow diagram (`P1_Build0_Decorator_Execution_Flow.png`)
- **Follow-up clarification (2026-07-31):** closures taught explicitly - omitted from the original lesson body and surfaced by a follow-up question. The decorator never invokes `wrapper`; it returns it, and the caller invokes it because the name was rebound. Diagram embedded with a caption marking the decoration-time / call-time phase boundary.
- **Key finding:** the three MCP tool signatures locked as `async def` at P1-Arch-4 may be cargo-culting — **yfinance is a synchronous blocking library**, so a naive `async def` wrapping it blocks the entire event loop, which is strictly worse than a plain synchronous server. Three amendments proposed (see CONTEXT.md).
- **Package decision (resolved 2026-07-31):** standalone `fastmcp` (PrefectHQ, `pip install fastmcp`) over the official SDK's bundled `mcp.server.fastmcp` / newer `MCPServer`. Driver: `fastmcp` pins the legacy pre-2026-07-28 MCP protocol line, which is what current clients actually speak; the official SDK's newer line is ahead of client-side support. See CONTEXT.md decision log for full rationale.
- **Estimated time:** 5-7 hours

### [ ] P1-Build-1: Data ingestion module (MCP server) — **design locked 2026-08-02; implemented + reviewed + fixed 2026-11-27; three closing tasks remain**
- **Implementation status (2026-11-27) — save point `checkpoints/P1-Build-1.md`:**
  - **Built:** FastMCP server with the three tools (`shared/data/mcp_server.py`), price cache (`shared/data/cache.py`), snapshot build/load (`shared/data/universe.py`), the single normalization site (`shared/data/symbols.py`), the human-run snapshot script (`scripts/build_universe_snapshot.py`), research-window constants (`modules/p1_factor_research/config.py`), `pyproject.toml`, and 55 tests in `tests/` (one file per module plus `conftest.py`).
  - **Verified:** `pytest` 55/55; `mypy shared/data` strict, clean; `ruff check` clean; a stdio subprocess client lists all three tools (build step 9).
  - **Build-order steps done:** 1, 2, 5b, 6, 7, 8, 9, 10. Step 3 is partly done (column behaviour verified from the yfinance source and guarded in code, not yet printed from a live download).
  - **Still open (gates the checkbox):**
    - Step 4, the T1/T2/T3 stopwatch.
    - Step 5, run the snapshot script, commit the file, and pin it in `UNIVERSE_SNAPSHOTS`. Until then the universe tools raise a `ToolError` carrying the build command, by design.
    - Step 8b, `pipeline/panel.py`.
  - **Interface notes:** `get_sector_classification` now takes a `universe` argument. `end` is exclusive throughout the data layer.
- **Status is deliberately honest:** the 2026-08-02 session delivered the full design lesson, resolved every open decision gating this sprint, and defined a 10-step build order. It produced no code. The checkbox stays unticked until the server runs and the seven specified tests pass. Notes: `P1_Build1_Data_Ingestion_MCP_Server.md`.
- **PREREQUISITE:** P1-Build-0 must be complete. Build-1 requires async I/O, decorators (`@mcp.tool`), exceptions, context managers/`pathlib`/`json`, package imports, and pytest — none of which Phase 1 covered.
- **What you build:** An MCP server wrapping yfinance that downloads, caches, and serves clean OHLCV data for a list of tickers — replaces a bespoke wrapper with a proper MCP tool interface
- **Key concerns:** Caching, handling failures, date alignment
- **Scope boundary (locked 2026-08-02):** this server knows nothing about factors, z-scores, quintiles, or IC. Anything factor-specific that leaks in here is work to redo at the Project 2 Polygon.io swap, which is the entire reason the data layer is the one MCP-boundary component.
- **THREE STALE FACTS CORRECTED 2026-08-02 (verified against current sources):** (1) yfinance's HTTP layer is `curl_cffi`, not `requests` — the "blocking library" conclusion holds, the premise did not; and `curl_cffi` ships an `AsyncSession`, so "this library can never be async" is not permanently safe. (2) **`auto_adjust=True` has been `download()`'s default since yfinance 0.2.54 (Feb 2025), which removes the `Adj Close` column entirely — `Close` IS the adjusted close.** yfinance 1.0 introduced no breaking changes, so this holds on the installed 1.3.0. (3) Yahoo's sector field is its own `sectorKey` taxonomy, **not licensed GICS** — the P1-Build-3 wording below is corrected accordingly.
- **NEW CONCEPT taught here, not covered in Phase 1 or 2 — the MCP boundary is a serialization boundary.** Two OS processes talking JSON-RPC over stdio pipes; a DataFrame cannot cross. Worked sizing for 100 tickers x ~2,516 trading days x 3 fields: per-row records = 13.8 MB, columnar = 7.3 MB, batch with a shared date index = 4.1 MB — a 71% reduction from an interface change rather than a code optimization.
- **TWO PHASE 2 INTERFACES AMENDED as a result:** `get_price_history` becomes a **batch** tool, `(tickers: list[str], start: str, end: str)` (does not violate the P1-Arch-2 MCP-invocation-locus decision, whose load-bearing claim is that the *model* is not in the loop); and **`run_research_pipeline` becomes `async def`**, because the FastMCP client API is async and `asyncio.run()` cannot be used as an escape hatch from inside the orchestrator's already-running event loop.
- **Decisions locked (20 in total — see CONTEXT.md decision log for full rationale on each):** fetch with `auto_adjust=False` to obtain raw **and** adjusted close together; columnar payload with one shared date index; MCP client opened once per run; tools stay `async def` with the blocking call routed through `asyncio.to_thread`; `gather` fan-out gated on a pre-committed stopwatch rule; three-class error taxonomy (input validation and total failure raise `ToolError`, partial data gaps returned in a `missing` key); cache key `(ticker, interval, auto_adjust)` over a canonical max range with slices served; anchor-date invalidation at 1e-6 relative tolerance, batched across the universe in one request; Parquet + JSON sidecar carrying `yfinance_version`; atomic write, data file before sidecar; universe and sectors frozen to a dated snapshot; ticker normalization (`.`->`-`) in **one** vendor-adapter function (`shared/data/symbols.py`) immediately before the yfinance call, with the snapshot holding canonical dotted form and responses keyed by the caller's exact string — **normalize inward, echo outward** (corrected same-day by follow-up; original text placed this in the snapshot script); unsectored names grouped as `"Unknown"` with an explicit count; absolute imports + `pip install -e .`; mypy scoped strict to `shared/data/` and `schemas.py`.
- **`missing` is a finance decision, not an engineering one:** a delisted ticker mid-range *is* survivorship bias arriving physically. Raising makes the backtest unrunnable; silently dropping means implementing the bias in code while the memo claims only to disclose it (P1-L2/P1-L8). Returning it structurally makes the gap a fact the system knows about itself.
- **New dependencies identified:** `pyarrow` (Parquet cache), `pytest-asyncio` with `asyncio_mode = "auto"`, `mypy`, and `lxml` or `html5lib` for `pandas.read_html`. Run `pip check` after installing.
- **Tests specified (7):** cache hit (proved by the stub *not* being called a second time), cache slice, anchor invalidation, bad date format, reversed range, partial gap, and a schema round-trip via FastMCP's in-memory `Client(mcp)` transport — the last catches a wrong type hint before any model ever calls the tool.
- **Follow-up (2026-08-02, eighth) — corrects the seventh:** the constituents flow diagram used an undefined term and omitted the scrape path. **Memoization dropped** — a non-optimization on a 7 KB parse, and `lru_cache` persists across tests unless `.cache_clear()` is called. **The apparent gap is the design:** the universe snapshot is a **build-time artifact committed to the repo** (like a lockfile), so the tool never scrapes, never writes, and never self-heals; the scrape is a script a human runs once and commits. Lazy-scrape would silently re-date the universe on any fresh clone, in CI, or after deleting a cache directory — un-pinning the reproducibility guarantee through a path nobody inspects. Three-layer check: pinned filename constant (not a glob), `ToolError` carrying the remediation command, and a script that refuses to overwrite an existing dated file.
- **Follow-up (2026-08-02, seventh):** cache control flow specified, and the premise corrected — **constituents and price history are not both caches.** Constituents are a *frozen snapshot* (no TTL, no invalidation, no network on the tool path); a generic cache layer over both would eventually refresh the universe mid-project and silently destroy reproducibility. Five-phase price-history flow: validate/normalize → classify locally → one batched validation call → one batched fetch of misses → write → assemble, with short-circuits reducing a **steady-state session to one network call**. Two problems surfaced: the earlier "one request validates the whole cache" claim holds only if anchor dates coincide (they don't — resolved with a single `GLOBAL_ANCHOR` plus demotion of later listings), and **partial coverage must be treated as a full miss**, because splicing segments fetched at different times joins two different adjustment bases and fabricates a price jump at the seam that a momentum factor reads as a return.
- **Follow-up (2026-08-02, sixth):** the price-history date range is **fixed, not rolling**, and **there are two start dates**. A rolling `today − 10y` window makes P1-LB2's "holdout examined exactly once" incoherent — the holdout gains months continuously — and supplies a legitimate-sounding reason to re-examine it. Fixed constants in `modules/p1_factor_research/config.py` (not `shared/data/`): **`FETCH_START = "2013-10-01"`** (corrected same-day from 2014-01-01), `ANALYSIS_START = "2016-01-01"`, `DATA_END = "2026-07-31"`, `MAX_LOOKBACK_MONTHS = 24`, `BUFFER_MONTHS = 3` → a 127-month analysis window; the split within it remains P1-Build-5's decision. **`max_lookback` is a declared policy ceiling that the assertion checks against; the buffer is mechanical slack only (trading-day→calendar-month conversion, NaN holes, month alignment). Design margin goes in the ceiling — hiding it in the buffer pre-defeats the guard.** A 504-trading-day window needs ~26.5 calendar months once converted at a 19-day/month floor rather than the 21-day average. **`FETCH_START ≠ ANALYSIS_START` — the gap is lookback burn-in.** A naive equal-start fetch silently NaNs the first 13 monthly rebalance dates (10.2% of the window), and the loss falls on the oldest data where the training period most needs depth. Survivorship bias scales with window length, so a bounded window is a methodological choice rather than a compromise.
- **Follow-up (2026-08-02, fifth) — BLOCKING ITEM CLOSED:** the NASDAQ-100 page carries **both** `ICB Industry` (11 buckets) and `ICB Sector` (45 buckets). **Use `ICB Industry`** — the true counterpart to `GICS Sector`. Both columns captured in the snapshot (a frozen snapshot cannot be extended later without changing its `as_of` date and breaking prior-run reproducibility); only the coarse one exposed as `sector`. **Mechanical guard required:** `assert distinct_sectors <= 15` in the snapshot script, since neither column raises when loaded and the wrong one produces plausible-looking z-scores against two-stock buckets. Snapshot metadata records `sector_level` and `sector_source_column`. **No hardcoded sector string literals anywhere** — ICB says `"Technology"`, GICS says `"Information Technology"`, so a reused filter returns an empty frame rather than an error.
- **Follow-up clarification (2026-08-02, fourth) — EMPIRICAL, closes an open item:** the NASDAQ-100 Wikipedia page publishes **ICB, not GICS** (the S&P 500 page does publish GICS). Acceptable, with a trap: **ICB "Sector" is level 3 with 45 members; GICS "Sector" is level 1 with 11. GICS Sector corresponds to ICB *Industry*.** An "ICB Sector" column would give ~2 names per bucket on a 100-stock universe — fatal for sector-neutral z-scoring. **Confirm the exact column header before writing the snapshot script.** Not a Wikipedia quirk: Nasdaq migrated its own index family to ICB in 2020, so each provider publishes the taxonomy it licenses — per-index native taxonomy is the more defensible choice, not a compromise. No ICB→GICS crosswalk; S&P 500 fallback join withdrawn. **Larger finding: the NASDAQ-100 is by construction non-financial and Technology-heavy, so sector-neutral z-scoring on it is inherently lopsided** — a memo-level limitation that promotes the minimum-count guard from defensive to load-bearing.
- **Follow-up clarification (2026-08-02, third):** the three tool response contracts consolidated into notes Section 4d, now authoritative and superseding the earlier Section 5c sketch. `coverage` (every requested ticker) replaces `missing` (exception list) — an exception list needs a server-side classification step that can be buggy; a uniform record does not. Every ticker present in every series map always, dead ones as all-null arrays, giving a five-way key-set invariant. Derivable fields (`count`, `sector_counts`, coverage `kind`) cut. Two rules named: **a payload carries facts, not conclusions drawn from those facts**, and **optimize the shape that is large, prefer the self-describing form elsewhere** — which is why prices are columnar and the ~7 KB universe list is records. `get_universe_constituents` includes `sector` (one loader, two views with `get_sector_classification`). `meta` blocks are structured, never prose: the memo module owns disclosure sentences and interpolates payload facts.
- **Follow-up clarification (2026-08-02, second):** how the wire payload becomes pandas, and what downstream functions receive. Manual-first reconstruction verified identical to the library constructor. **Methodology bug found: `.mean(axis=1)` skips NaN silently**, so a date with one surviving stock returns that stock's own price as the "cross-sectional mean" — and P1-L4's z-scoring is cross-sectional per date, where a one-stock peer group yields a z-score of exactly zero by construction. Mitigation carried to P1-Build-2/3 as a **minimum-count guard**. Also locked: wide (dates × tickers) layout, explicit `dtype="float64"` on every frame, and **the raw payload dict never leaves the adapter** — it becomes a frozen `PricePanel` dataclass in a new `pipeline/panel.py`. Principle named across both follow-ups: *a transport or vendor detail must not outlive the adapter that handles it.*
- **Follow-up clarification (2026-08-02):** ticker normalization placement corrected. It belongs in a single vendor-adapter function, not the snapshot script — the snapshot is a portable artifact P2's Polygon server also reads, so Yahoo-form symbols in it would leak vendor symbology into a vendor-neutral file. Also surfaced a verified `pathlib` bug: `Path('cache/BRK.B').with_suffix('.parquet')` and `Path('cache/BRK').with_suffix('.parquet')` both yield `cache/BRK.parquet`, silently collided. New file: `shared/data/symbols.py`.
- **FIRST TWO IMPLEMENTATION TASKS ARE EMPIRICAL, NOT CODE:** (a) `print(.columns)` on a two-ticker download under both `auto_adjust` settings to confirm documented behaviour on the installed 1.3.0; (b) run the T1/T2/T3 stopwatch and apply the pre-committed rule.
- **[Resolved 2026-08-02] Carried-forward requirement (from P1-Build-0):** Resolve the `async def` question before implementing — measure yfinance's native multi-ticker batch `download()` first; only add `asyncio.to_thread` concurrency if a stopwatch shows it is needed. Package choice resolved 2026-07-31: `pip install fastmcp` (standalone), import as `from fastmcp import FastMCP`. Add `pytest-asyncio` as a dependency (all three tools are async). Docstrings on the three MCP tools are **model-facing tool descriptions**, not developer comments — write them to the P1-LA2 standard.
- **Environment status (2026-08-02):** `fastmcp` 3.4.5 installed and `pip check` clean. The install upgraded Starlette 0.41.3 → 1.3.1, which broke FastAPI 0.115.5's pin; resolved by upgrading FastAPI. Established in the same pass that **FastAPI has no role in P1 or P2** — Streamlit runs in-process, the MCP server uses stdio transport, and FastMCP's HTTP path would use Starlette/uvicorn directly regardless. Before writing Build-1 code: pin `fastmcp`, `mcp`, `starlette`, `fastapi`, and `yfinance` in `pyproject.toml`, and `pip install pytest-asyncio` (confirmed absent from `pip freeze` on 2026-08-02). Stack Versions in CONTEXT.md verified in full against `pip freeze` the same day; fastapi resolved to 0.141.1.
- **[Resolved 2026-08-02] Carried-forward requirement (from P1-L2, P1-L3):** Parameterize the universe so NASDAQ-100 ↔ S&P 500 switch is a config change. Source constituents from a stable public source (Wikipedia standard); freeze snapshot date for reproducibility. Confirm exact yfinance adjusted-close column name/behavior at implementation time. Cache invalidation must treat a new dividend/split as invalidating the entire cached adjusted-close series for that ticker.
- **Located in:** `shared/data/`
- **Tests:** Pytest tests that verify caching works and bad inputs fail cleanly
- **Estimated time:** 5-7 hours

### [ ] P1-Build-2: Factor calculation - Momentum
- **What you build:** A function that computes 12-month-minus-1-month momentum for a universe of stocks at a date
- **Key concerns:** Point-in-time correctness, NaN handling, vectorization
- **Carried-forward requirement (from P1-L4):** Winsorization (1st/99th percentile default, configurable) applied before z-scoring; sector-neutral z-scoring as the default signal path, universe-wide as diagnostic flag.
- **Carried-forward requirement (from P1-Build-1 follow-up, 2026-08-02):** every factor declares its **maximum lookback**, and the pipeline asserts `ANALYSIS_START − max_lookback >= FETCH_START`. Without this, adding a longer-lookback factor later silently NaNs the front of the training window instead of raising.
- **Carried-forward requirement (from P1-Build-1 follow-up, 2026-08-02), METHODOLOGY-CRITICAL:** every cross-sectional operation needs a **minimum-count guard**. `.mean(axis=1)` skips NaN silently, so a thin surviving cross-section yields a clean-looking number computed from very few stocks; a z-score against a one-stock peer group is exactly zero by construction. Compute `df.count(axis=1)` per date, mask dates below threshold to NaN, and feed the count into `RunMetadata`. Threshold decided at P1-Build-4 against P1-L5's bucket-size reasoning.
- **Carried-forward requirement (from P1-Build-1 follow-up, 2026-08-02):** takes a `PricePanel` / DataFrames, **never the raw MCP payload dict**. Pass `dtype="float64"` explicitly — omitting it makes an all-null (fully delisted) column `object` dtype.
- **Located in:** `modules/p1_factor_research/`
- **Estimated time:** 3-4 hours

### [ ] P1-Build-3: Factor calculation - Other factors
- **What you build:** Volatility factor (rolling std of returns), liquidity factor (dollar volume), simple value factor if data available
- **Carried-forward requirement (from P1-Build-1, 2026-08-02):** under the locked `auto_adjust=False` fetch setting, **Volume is not split-adjusted.** Raw share counts are correct for a raw dollar-volume liquidity factor, but a 2016 share count for a stock that has since split 4:1 is on a pre-split basis, producing a discontinuity at the split date. Handle deliberately; do not discover it as an anomaly.
- **Carried-forward requirement (from P1-Build-1 follow-up, 2026-08-02):** sector taxonomy is **per-universe** — GICS Sector for S&P 500, ICB Industry for NASDAQ-100. Recorded in the snapshot file, echoed by the tool, never hardcoded. The memo states taxonomy by name **and level**; sector-level results are never compared across universes without stating that the taxonomies differ.
- **Carried-forward requirement (from P1-L4):** Same winsorization + sector-neutral z-scoring pipeline as P1-Build-2. **Corrected 2026-08-02:** this line previously read "GICS sector via yfinance `.info`, or a static mapping." Wrong on the source — GICS is a licensed S&P/MSCI product and yfinance exposes Yahoo's own `sectorKey` taxonomy, whose labels do not match the eleven GICS sector names. **Sector now comes from the frozen Wikipedia constituent snapshot's genuine `GICS Sector` column, resolved at P1-Build-1** — one scrape instead of ~100 `.info` calls, with correct labels. Unsectored names are grouped as `"Unknown"` with an explicit count returned, not excluded.
- **Carried-forward requirement (from P1-L8):** If a value factor uses fundamentals data, align it to the actual announcement/reporting date, not the quarter-end date, to avoid restatement-driven look-ahead bias.
- **Estimated time:** 3-4 hours

### [ ] P1-Build-4: Portfolio construction
- **What you build:** Take a factor signal at a date, build long-only quintile portfolios and long-short top-vs-bottom quintile portfolio
- **Carried-forward requirement (from P1-L5):** Default to quintile bucketing (5 buckets), configurable to deciles. Implement both long-short equal-weighted (research/IC default) and long-only equal-weighted top-quintile (practitioner-facing alternative), plus a signal-weighted option. Deterministic tie-breaking rule for stocks straddling bucket boundaries (e.g., secondary sort by ticker or market cap).
- **Carried-forward requirement (from P1-L7):** Implement monthly rebalancing as the default cadence, as a configurable parameter (not hardcoded) so alternate frequencies can be tested as a diagnostic.
- **Note (from P1-L8):** Long-short construction here is dollar-neutral equal-weighted only; beta-neutral construction is explicitly out of scope for Project 1.
- **Estimated time:** 3-4 hours

### [ ] P1-Build-5: Backtest mechanics (+ in-sample/out-of-sample)
- **What you build:** Walk forward in time, rebalance portfolio monthly, accumulate returns, apply transaction costs, and explicitly surface in-sample vs. out-of-sample performance side by side
- **Key concerns:** No look-ahead bias, realistic costs, proper walk-forward structure (per P1-LB1/LB2)
- **Carried-forward requirement (from P1-L9):** Implement a flat, configurable transaction cost parameter (default 10 bps one-way) applied to traded value at every rebalance via cost drag = turnover × cost_bps_per_unit_turnover. Do not attempt to compute spread/impact from yfinance data (not available) — flat assumption is a deliberate, disclosed simplification.
- **Carried-forward requirement (from P1-Build-1, 2026-08-02):** `get_price_history` returns partial data gaps in a `missing` key rather than raising. The pipeline must count these and propagate the count into `RunMetadata` alongside `variants_tested` and `holdout_touched`. A silently-ignored `missing` list reintroduces survivorship bias in code while the memo claims only to disclose it.
- **Estimated time:** 5-7 hours - **the hardest build sprint**

### [ ] P1-Build-6: Metrics calculation
- **What you build:** Compute IC, decile spreads, Sharpe, drawdown, turnover from backtest results
- **Carried-forward requirement (from P1-L6):** Implement Pearson IC, rank IC (Spearman), and hit rate at each rebalance date; implement IR and the time-series t-statistic aggregated across the full backtest window, not per-period. Primary forward-return window is 1-month (21 trading days), matching the monthly rebalance cadence.
- **Carried-forward requirement (from P1-L7):** Implement IC calculation at multiple forward-return horizons (1-day, 1-week, 1-month, 2-month, 3-month, 6-month) to produce an empirical decay curve as a diagnostic artifact, plus a half-life calculation (horizon where IC first falls to ≤50% of its shortest-horizon value). Implement turnover calculation (Σ|weight_new − weight_old| / 2) at every rebalance date for both long and short legs; feed into a simple cost-drag estimate ahead of the full transaction-cost treatment in P1-Build-5/P1-L9.
- **Estimated time:** 2-3 hours

### [ ] P1-Build-7: LLM integration - Natural language → factor spec (orchestrator)
- **What you build:** The main orchestrator agent's planning loop: takes "test 12-month momentum on the S&P 500," produces a structured FactorSpec object, plans the sequence of tool calls needed
- **Key concept:** Structured outputs, schema validation, planning loop (per P1-LA6)
- **Carried-forward requirement (from P1-Build-1, 2026-08-02):** `run_research_pipeline` is now `async def`, so `run_orchestrator` is async and the FastMCP `Client` is opened **once per run** inside the pipeline and reused for every tool call (a stdio client spawns a subprocess; per-call open/close would spawn a process per call). Verify no `asyncio.run()` appears anywhere below the single UI-layer boundary — it raises inside a running loop.
- **Estimated time:** 4-6 hours

### [ ] P1-Build-8: Methodology validator (subagent)
- **What you build:** A validation subagent, delegated to by the orchestrator, that flags suspicious factor specs (look-ahead suspects, unrealistic assumptions, statistical/multiple-testing concerns)
- **This is your AI PM/FDE differentiator** — shows you understand model risk and multi-agent delegation
- **Carried-forward requirement (from P1-L4):** Flag signals where the universe-wide z-score and sector-neutral z-score diverge sharply for many stocks in the same direction — a diagnostic for a signal that's really a disguised sector bet.
- **Carried-forward requirement (from P1-L6):** Flag reporting of a single best-period IC without an accompanying IR/time-series t-statistic as a p-hacking-adjacent red flag.
- **Carried-forward requirement (from P1-L8):** Flag a single-window backtest report (no comparison across historical sub-periods) as a time-period-selection-bias red flag.
- **Carried-forward requirement (from P1-Build-1, 2026-08-02):** Add two data-quality check-table rows — one flagging a run where `missing` tickers exceed some fraction of the universe, one flagging a large `"Unknown"` sector bucket. Both are facts the data layer deliberately surfaces rather than absorbing silently, and both belong in the memo.
- **Estimated time:** 5-6 hours

### [ ] P1-Build-9: Research memo generator (subagent)
- **What you build:** A memo-writing subagent, delegated to by the orchestrator, that takes backtest results and generates a 1-page research memo with hypothesis, methodology, results, limitations
- **Estimated time:** 4-5 hours

### [ ] P1-Build-10: Tracing / observability layer
- **What you build:** Logging for every tool call and agent decision, so you can debug and explain *why* the agent did what it did
- **Estimated time:** 2-3 hours

### [ ] P1-Build-11: Model comparison eval
- **What you build:** Run the extractor/validator/memo-writer subagents on two different models (e.g., larger vs. smaller Claude model), compare cost, latency, and quality — your model-evals artifact in practice
- **Estimated time:** 2-3 hours

### [ ] P1-Build-12: Deployment
- **What you build:** Containerize the system and deploy to a live hosted endpoint (Streamlit Community Cloud, or Render/Railway/Fly.io), not just local. Secrets injected as platform environment variables, never committed.
- **Corrected 2026-08-02:** this line previously read "deploy to a hosted endpoint (AWS Bedrock)." Wrong twice over. (1) It contradicts the decision logged at P1-LA14 (2026-07-16) scoping Bedrock **out** of P1 — P1's demo calls the Anthropic API directly, and Bedrock is scoped in from Project 3 onward. (2) It commits the exact conflation P1-LA14 was written to prevent: Bedrock is a **model-inference** option, not an application host. Where the application runs and where model inference comes from are two independent questions. The line predated LA14 and was never swept.
- **Estimated time:** 3-5 hours

### [ ] P1-Build-13: Streamlit UI
- **What you build:** Web interface where user types a question, sees factor running, gets charts + memo
- **Carried-forward requirement (from P1-Build-1, 2026-08-02):** Streamlit is synchronous and the orchestrator is now async. Call `asyncio.run(run_orchestrator(user_query))` **exactly once**, at the UI boundary — that is the single crossing point into the event loop for the whole application.
- **Estimated time:** 4-6 hours

**Phase 3 completion criteria:**
- You can run the full pipeline end-to-end: type a question → orchestrator plans → MCP tools execute → validator subagent runs → memo subagent runs → get charts + memo
- All build sprints have working code with at least one test each
- The validator catches at least 5 different methodology mistakes you've intentionally seeded
- The system is reachable via a live hosted endpoint, not just local code

## Phase 4: Polish & Ship (~13-20 hours)

### [ ] P1-Eval: Build the regression eval set
- **What you build:** 25 natural-language prompts, each with an expected factor spec output, re-runnable as a regression suite whenever prompts/models change. Includes the model-comparison results from P1-Build-11 and a paragraph on what production eval/monitoring would look like.
- **Deliverable:** `docs/eval_reports/project_01_factor_extraction_eval.md`
- **Estimated time:** 3-5 hours

### [ ] P1-Polish-1: Product brief
- **What you write:** 2-page PRD covering problem, user, workflow before/after, solution, success metrics
- **Deliverable:** `docs/product_briefs/project_01_factor_research.md`
- **Note (from P1-L8):** Frame the project explicitly as replication of established, heavily-retested factor literature (momentum, and value if built), not as novel factor discovery.
- **Estimated time:** 2-3 hours

### [ ] P1-Polish-2: README
- **What you write:** Professional README with problem statement, demo, architecture, how to run, limitations, what you learned
- **Deliverable:** `modules/p1_factor_research/README.md`
- **Estimated time:** 1-2 hours

### [ ] P1-Polish-3: Demo video
- **What you record:** 5-7 minute screen recording: state the problem, show the workflow, walk through architecture, highlight one design decision
- **Estimated time:** 1-2 hours

### [ ] P1-Polish-4: Methodology risk memo
- **What you write:** Honest accounting of what your project does NOT do (point-in-time data, survivorship bias, no slippage modeling)
- **Carried-forward requirement (from P1-L2, P1-L3, P1-L5):** Include explicit "Universe choice and survivorship-bias acknowledgment" section, expected magnitude, production fix path. Note yfinance's unreliable delisting-return capture. Note the long-only vs long-short distinction and why long-short is used for research validity.
- **Carried-forward requirement (from P1-L8):** Add explicit sections for look-ahead bias (restatement/reporting lag, index membership, sector reclassification), selection bias (universe and time-period choices), data snooping framing, and the dollar-neutral vs. beta-neutral disclosure with the worked-example numbers from P1-L8 (the +0.20 net beta example). Use the P1-L8 "methodology gotchas" cheat sheet table as direct source material for this memo.
- **Carried-forward requirement (from P1-L9):** Add a "Transaction cost model" section (flat-bps assumption, component breakdown, why it's a data-driven simplification not an oversight) and a separate "Backtest-vs-live gap (implementation shortfall)" section (fill-price idealization, execution latency, capacity constraints, crowding) — kept distinct from the P1-L8 research-methodology bias sections.
- **Estimated time:** 1 hour

### [ ] P1-Polish-5: Case-study one-pager
- **What you write:** One page: problem → user → key tradeoff decisions (universe choice, subagent orchestration vs. single loop, model selection for cost/latency) → what you'd build next
- **Carried-forward requirement (from P1-L8):** Beta-neutral construction (not implemented in P1) is a legitimate "what I'd build next" talking point.
- **Carried-forward requirement (from P1-L9):** Square-root market impact modeling (with real execution/TAQ data) and AUM-scaled capacity-curve modeling are both legitimate "what I'd build next" talking points.
- **Estimated time:** 1-2 hours

### [ ] P1-Polish-6: Systems-design writeup
- **What you write:** The kind of doc you'd whiteboard through in an interview — agent architecture, MCP layer, subagent delegation, and the failure modes you handled.
- **Estimated time:** 2-3 hours

**PROJECT 1 COMPLETION CRITERIA:**
- All lessons (four Phase-1 tracks) + builds + polish items checked off
- Working demo someone else can run from your README, plus a live hosted endpoint
- Demo video recorded
- Product brief, README, eval report, risk memo, case study, systems-design writeup all in your repo
- Repo pushed to GitHub, ready for portfolio link
- You can explain the project — including the agent architecture and eval methodology — to a hiring manager in 5 minutes with no notes

**Resume bullet earned (revised 2026-11-28 for the Claude Code-as-developer model):**
> Designed and shipped an agentic AI Factor Research system (planning-loop orchestrator, subagent delegation, MCP data layer) that converts natural-language investment hypotheses into factor tests with IC analysis, walk-forward validation, transaction-cost sensitivity, model-comparison evals, and research memos with methodology risk caveats. Wrote the specifications and acceptance criteria; directed Claude Code as the implementing developer; reviewed every change against a 50+ item design decision log and owned testing and release.

*Previous wording (implied hand-built code, no longer accurate):* "Built an agentic AI Factor Research system (planning-loop orchestrator + subagent delegation via MCP) that converts natural-language investment hypotheses into Python-based factor tests with IC analysis, walk-forward validation, decile returns, transaction-cost sensitivity, model-comparison evals, and automated research memos with methodology risk caveats."

---

# PROJECT 2: Backtesting Copilot

**Goal:** AI-assisted strategy backtesting where users describe strategies in natural language and get rigorous, event-driven backtests with realistic frictions, automated quality review, and benchmark comparison — the systems-engineering complement to Project 1.

**Estimated effort:** ~57-84 hours *(updated 2026-07-15 — added a model-routing lesson/architecture/build addition, see below)*

**Status:** Not started

**Prerequisites:** Project 1 complete (or Phase 3 substantially complete); understanding of factor research, returns, transaction costs, walk-forward validation

> **Model-routing addition (2026-07-15):** Evaluated curriculum fit against a
> Perplexity Product Manager posting (general PM role, not Forward Deployed
> Engineer — corrected framing from an earlier assumption). Gap identified:
> the entire curriculum calls a single model provider (Claude via Agent SDK),
> while the target company's product thesis is model-agnostic, multi-model
> orchestration. Added P2-L11, P2-Arch-4, and P2-Build-11 (~7-14 hours) to
> close that gap with a real, evidence-backed routing build rather than just
> conceptual fluency. A second gap — product-led growth / retention
> instrumentation — was also identified and **explicitly declined** as a
> net-new project: it would have required either fabricated usage data or a
> real user-acquisition effort disproportionate to a self-initiated portfolio
> project. Decision: speak to PLG/flywheel thinking conceptually in
> interviews if it comes up, without a dedicated build. See CONTEXT.md
> decision log for full reasoning.

## Phase 1: Concept Lessons (~10-15 hours)

### [ ] P2-L1: Backtest vs paper trading vs live
### [ ] P2-L2: Event-driven vs vectorized backtesting
- Architecture choice with major downstream implications
### [ ] P2-L3: Position sizing schemes
- Equal weight, volatility-weighted, signal-weighted, Kelly intuition
### [ ] P2-L4: Rebalancing frequency tradeoffs
### [ ] P2-L5: Transaction costs deeper
- Bid-ask, market impact, commission structures, model choices
### [ ] P2-L6: Slippage modeling
### [ ] P2-L7: Walk-forward validation (applied at engine level)
- Builds directly on P1-LB1/LB2 — now implemented inside an event-driven engine
### [ ] P2-L8: Out-of-sample testing
### [ ] P2-L9: Multiple testing problem (p-hacking) — applied
- Builds directly on P1-LB3
### [ ] P2-L10: Realistic backtest gotchas
- Timezone bugs, data quality, corporate actions, exchange holidays
### [ ] P2-L11: Model routing and multi-model orchestration
- **Added 2026-07-15** — motivated by a target-role gap analysis against a Perplexity PM posting (see CONTEXT.md decision log). Concepts: task classification before dispatch, cost/quality/latency as three competing axes, why single-vendor model lock-in is a product risk and not just a cost line item, routing-by-task-type (in scope) vs. dynamic/learned routing (explicitly out of scope for this build). Deliverable: a decision table in CONTEXT.md mapping Project 2's model-calling subtasks (strategy parsing, backtest-quality review, tear-sheet summarization) to a proposed model tier, with reasoning per row.
- **Estimated time:** 1-2 hours

## Phase 2: Architecture & Design (~6-10 hours)

### [ ] P2-Arch-1: Event-driven engine design
### [ ] P2-Arch-2: Strategy specification schema design
### [ ] P2-Arch-3: Module structure
### [ ] P2-Arch-4: Router design
- **Added 2026-07-15.** Where the router sits in the call flow (before dispatch, after subtask classification), what gets logged per decision (subtask type, model chosen, cost, latency, and later quality outcome), how it interacts with the P2-Build-6 planning loop without becoming its own agent. Deliverable: extend the P2-Arch-1 architecture diagram to show the router as a layer.
- **Estimated time:** 1-2 hours

## Phase 3: Build Sprints (~25-35 hours)

### [ ] P2-Build-1: Event loop and core engine
### [ ] P2-Build-2: Order/fill simulation with costs
### [ ] P2-Build-3: Portfolio accounting
### [ ] P2-Build-4: Multi-asset support
### [ ] P2-Build-5: Risk controls (position limits, exposure caps)
### [ ] P2-Build-6: LLM strategy parser (natural language → strategy YAML)
- Uses Claude Agent SDK planning loop — applied version of P1-LA6
### [ ] P2-Build-7: Backtest quality reviewer (subagent)
- Applied version of P1-LA7 subagent orchestration, at production-simulation scale
### [ ] P2-Build-8: Tear sheet / metrics dashboard
### [ ] P2-Build-9: Benchmark comparison
### [ ] P2-Build-10: Streamlit UI
### [ ] P2-Build-11: Model router + before/after eval comparison
- **Added 2026-07-15.** Depends on P2-Build-6 and P2-Build-7 (needs the strategy parser and quality-reviewer subagent to exist as real model-calling subtasks before routing can be applied to them). Implement the router as a function/lookup in front of the existing model calls — no new agent framework. Run the P2-Eval strategy-prompt eval set twice: once fixed on a single model (baseline), once with routing enabled. Report the delta in cost, latency, and quality (did the reviewer subagent's judgment hold up on a cheaper model or not). Decision to log: which subtasks stay on the stronger model and why, backed by the eval delta rather than assumption.
- **Estimated time:** 5-10 hours

## Phase 4: Polish & Ship (~8-12 hours)

### [ ] P2-Eval: 25 strategy prompts → expected configs eval
### [ ] P2-Polish-1: Product brief
### [ ] P2-Polish-2: README
### [ ] P2-Polish-3: Demo video
### [ ] P2-Polish-4: Robustness memo

**Resume bullet earned (revise at P2 time to the same "specified, directed Claude Code, reviewed, tested" framing as P1):**
> Built an AI Backtesting Copilot (event-driven simulation engine, Claude Agent SDK planning loop) that transforms natural-language trading strategy descriptions into executable Python backtests with transaction costs, slippage, turnover analysis, exposure controls, benchmark comparison, and an automated strategy-quality reviewer subagent.

---

# PROJECT 3: Portfolio Construction Copilot *(deprioritized 2026-07-11 — reference only)*

**Goal:** Convert natural-language portfolio constraints into optimized portfolios using multiple optimization approaches, with risk decomposition, scenario analysis, and tradeoff explanation.

**Estimated effort:** 45-60 hours | **Status:** Not started, not in active scope

<details>
<summary>Original scope (collapsed)</summary>

## Phase 1: Concept Lessons (~12-18 hours)
P3-L1 Portfolio theory basics · P3-L2 Mean-variance optimization (Markowitz) · P3-L3 Why max-Sharpe is unstable · P3-L4 Covariance estimation problems · P3-L5 Covariance shrinkage (Ledoit-Wolf) · P3-L6 Risk parity intuition · P3-L7 Risk contribution analysis · P3-L8 Constrained optimization · P3-L9 Tracking error and active risk · P3-L10 Scenario analysis and stress testing · P3-L11 VaR vs CVaR

## Phase 2: Architecture & Design (~5-7 hours)
P3-Arch-1 Optimizer abstraction · P3-Arch-2 Constraint specification language · P3-Arch-3 Module structure

## Phase 3: Build Sprints (~20-30 hours)
P3-Build-1 Equal-weight/min-variance optimizers · P3-Build-2 Max-Sharpe optimizer · P3-Build-3 Risk parity optimizer · P3-Build-4 Covariance estimation · P3-Build-5 Constraint engine · P3-Build-6 Risk decomposition · P3-Build-7 Scenario shock framework · P3-Build-8 LLM constraint extractor · P3-Build-9 Infeasible-constraint detection · P3-Build-10 Comparison/explanation layer · P3-Build-11 Streamlit UI

## Phase 4: Polish & Ship (~8-12 hours)
P3-Eval · P3-Polish-1 Product brief · P3-Polish-2 README · P3-Polish-3 Demo video · P3-Polish-4 Governance & risk-controls memo

**Resume bullet:**
> Built an AI Portfolio Construction Copilot that converts natural-language investment constraints into optimized portfolios comparing equal-weight, minimum-variance, max-Sharpe, and risk-parity allocations with covariance shrinkage, risk decomposition, scenario shocks, and infeasibility detection.

</details>

---

# PROJECT 4: ML Signal Lab *(deprioritized 2026-07-11 — reference only)*

**Goal:** AI-assisted framework for designing, running, evaluating, and governing financial machine learning experiments with rigorous validation and methodology checks.

**Estimated effort:** 50-70 hours | **Status:** Not started, not in active scope

<details>
<summary>Original scope (collapsed)</summary>

## Phase 1: Concept Lessons (~15-20 hours)
P4-L1 Why ML for finance is hard · P4-L2 Train/test/validation splits for time series · P4-L3 Walk-forward validation (deeper) · P4-L4 Rolling vs expanding windows · P4-L5 Feature engineering for time series · P4-L6 Leakage detection · P4-L7 Classification vs regression · P4-L8 Bias-variance · P4-L9 Model interpretability (SHAP) · P4-L10 Model cards · P4-L11 Overfitting detection · P4-L12 Production model monitoring

## Phase 2: Architecture & Design (~6-8 hours)
P4-Arch-1 ML pipeline design · P4-Arch-2 Experiment tracking schema · P4-Arch-3 Model card schema

## Phase 3: Build Sprints (~25-35 hours)
P4-Build-1 Feature generation · P4-Build-2 Walk-forward validation framework · P4-Build-3 Model wrappers · P4-Build-4 Leakage detector · P4-Build-5 Hyperparameter search · P4-Build-6 Model comparison framework · P4-Build-7 SHAP integration · P4-Build-8 LLM experiment design assistant · P4-Build-9 Methodology reviewer · P4-Build-10 Model card auto-generator · P4-Build-11 Streamlit dashboard

## Phase 4: Polish & Ship (~8-12 hours)
P4-Eval · P4-Polish-1 Product brief · P4-Polish-2 README · P4-Polish-3 Demo video · P4-Polish-4 ML model risk and governance memo

**Resume bullet:**
> Built an AI ML Signal Lab for financial time-series research with walk-forward validation, leakage detection, SHAP-based interpretability, AI-assisted experiment design, automated methodology review, and model card generation.

</details>

---

# MASTERY MARKERS

## Technical
- [ ] Build a Python project from empty repo to deployable, hosted demo
- [ ] Design an LLM-powered agentic system: tool use, planning loop, and multi-agent orchestration
- [ ] Design and implement an MCP server as a tool/data layer
- [ ] Write both a model eval and a system eval for an AI feature you build
- [ ] Recognize and avoid look-ahead bias, survivorship bias, multiple-testing bias, and overfitting in financial research
- [ ] Implement a non-trivial event-driven simulation correctly
- [ ] Debug an agent failure mode (loop, hallucinated call) using a tracing/observability layer
- [ ] Translate ambiguous user requests into structured specifications

## Domain
- [ ] Explain factor investing to a non-quant
- [ ] Critique a backtest for methodology errors, including multiple-testing/p-hacking
- [ ] Explain the tradeoffs between model evals and system evals
- [ ] Discuss agent architecture (tool use vs. planning vs. orchestration) intelligently

## Product/Communication
- [ ] Write a clear product brief and a one-page case study for an AI-native workflow
- [ ] Draw a full system architecture diagram (including agent/MCP layers) from memory
- [ ] Produce a 5-minute demo video that holds attention
- [ ] Explain either project in 5 minutes with no notes
- [ ] Discuss model risk, governance, evals, and limitations honestly

---

# PORTFOLIO COMPLETION & APPLICATION READINESS

Applies once Project 1 (and ideally Project 2) are substantially built. Do not wait for 100% polish across both projects before starting to apply — start once P1's build sprints are substantially done and a rough demo exists; finish polish in parallel with early-stage interview pipeline.

### [ ] Resume rewrite
- Both existing tailored resumes (AI PM version, Applied AI/Solutions Engineer version) were written assuming four shipped projects. Rewrite for the real 2-project scope with the depth this scope actually earned — one deep agentic system beats four described in a sentence each, but bullet language needs to reflect that, not just get trimmed.
- **Revised 2026-11-28:** the third variant targets Forward Deployed Product Manager, not Forward Deployed Engineer. Lead with the artifacts Salil owns: specs and acceptance criteria, the design decision log, code-review findings, test plans, evals, and the systems-design writeup. State that implementation was by Claude Code under his direction. No engineering-authorship claim.
- *Superseded:* Add a third resume variant or section addressing Forward Deployed Engineer conversations specifically, leaning on systems-design writeup, agent debugging, and model-evals artifacts — without overclaiming production SWE experience.

### [ ] Live, hosted demo
- Not just local code or a video. A link an interviewer can click during the conversation. Covered by P1-Build-12 (deployment).

### [ ] STAR-format interview stories (3-5)
- Pulled from the actual build as you hit them, not written retroactively. Strong candidates: debugging an agent infinite loop, a methodology mistake the validator caught, the model-comparison tradeoff decision, a walk-forward/OOS surprise. **Added 2026-11-28:** a defect you caught while reviewing Claude Code's work against the decision log (the Build-1 review — one-ticker lists crashing, plausible values where the spec required exceptions — is the first candidate). That story is the direct evidence for an FDPM or AI PM role.

### [ ] One piece of public writing
- LinkedIn post or short article on one hard decision from the build (subagent design, or eval methodology). Signals communication ability for PM roles specifically.

### [ ] Fidelity-workflow translation paragraph
- For Financial Services PM roles: one paragraph connecting the copilot's design choices to a real asset-management research desk problem — domain fluency layered on top of the technical build.

### [ ] LinkedIn updates
- GitHub links, project descriptions, Featured section content — low-risk, can do now. Headline changes and Open to Work badge remain deferred per existing discreet-search preference.

### [ ] Decision point: when to start applying
- Recommended: once P1 Phase 3 (Build Sprints) is substantially complete and a rough demo exists — do not wait for full Phase 4 polish across both projects. Polish finishes in parallel with early pipeline activity.

---

# COMPLETION TRACKING

## Project status summary

| Project | Concepts | Architecture | Build | Polish | Shipped |
|---------|---------|--------------|-------|--------|---------|
| P1: Factor Research (Finance) | ☑ 10/10 | ☑ 5/5 | ☐ 0/13 (+ P1-Build-0 done; P1-Build-1 implemented 2026-11-27, 3 closing tasks open) | ☐ 0/6 | ☐ |
| P1: Factor Research (AI/Agentic) | ☑ 17/17 | — | — | — | — |
| P1: Factor Research (Backtesting Rigor) | ☑ 3/3 — COMPLETE | — | — | — | — |
| P1: Factor Research (Evals) | ☑ 2/2 — COMPLETE | — | — | — | — |
| P2: Backtesting Copilot | ☐ 0/11 | ☐ 0/4 | ☐ 0/11 | ☐ 0/5 | ☐ |
| ~~P3: Portfolio Construction~~ | deprioritized | — | — | — | — |
| ~~P4: ML Signal Lab~~ | deprioritized | — | — | — | — |

## Aggregate metrics (2-project scope)

- Total P1 lessons planned: 10 (finance) + 17 (AI/agentic) + 3 (backtesting rigor) + 2 (evals) = 32
- Total P1 architecture items planned: 5 (P1-Arch-0 through P1-Arch-4) — **COMPLETE, 5/5**
- Total P1 build sprints planned: 13, plus P1-Build-0 (Python foundations prerequisite)
- Total P1 polish items planned: 6
- Total P2 lessons planned: 11
- Total P2 architecture items planned: 4 (P2-Arch-1 through P2-Arch-4)
- Total P2 build sprints planned: 11
- Total P2 polish items planned: 5
- **Total trackable items (active scope):** 87 (32 + 5 + 13 + 6 + 11 + 4 + 11 + 5)
- **Total estimated hours (active scope):** ~163-233 hours (~106-149 for P1, ~57-84 for P2)
- *(Updated 2026-07-14: AI/Agentic track grew from 14→17 lessons and Evals track from 1→2 lessons — see "AI/Agentic and Evals track expansion" note at the top of this document. Adds roughly 6-9 hours to the P1 estimate.)*
- *(Updated 2026-07-15: Added P2-L11, P2-Arch-4, P2-Build-11 — model routing addition, ~7-14 hours — see decision note under Project 2's goal section and CONTEXT.md decision log.)*
- *(Updated 2026-07-22: "Total trackable items" corrected from 78 to 87 — P1's 5 architecture items and P2's 4 architecture items were being tracked in the phase-by-phase curriculum and in the project status summary table above, but had been left out of this aggregate count. No new scope added; this is a counting fix, not a plan change.)*

Update monthly:

| Month | Lessons completed | Architecture completed | Builds completed | Polish completed |
|-------|------------------|------------------------|------------------|-------------------|
| 2026-05 | 2 (P1-L1, P1-L2) | 0 | 0 | 0 |
| 2026-08 | 0 | 0 | 0 completed (P1-Build-1 design locked 2026-08-02, implementation pending) | 0 |
| 2026-11 | 0 | 0 | 0 completed (P1-Build-1 implemented, reviewed and fixed 2026-11-27; snapshot, stopwatch and `panel.py` still open) | 0 |
| 2026-07 | 30 (P1-L3, P1-L4, P1-L5, P1-L6, P1-L7, P1-L8, P1-L9, P1-L10, P1-LA1, P1-LA2, P1-LA3, P1-LA4, P1-LA5, P1-LA6, P1-LA7, P1-LA8, P1-LA9, P1-LA10, P1-LA11, P1-LA12, P1-LA13, P1-LA14, P1-LA15, P1-LA16, P1-LA17, P1-LB1, P1-LB2, P1-LB3, P1-LE1, P1-LE2) | 5 (P1-Arch-0, P1-Arch-1, P1-Arch-2, P1-Arch-3, P1-Arch-4 — Phase 2 now COMPLETE) | 0 | 0 |

---

# NOTES ON THIS CURRICULUM

- Project 2 lessons are sketched at title level for now (per original plan); full content develops when you approach it. Don't try to learn it ahead of time.
- Time estimates are a first-pass estimate, not a commitment — you have zero hours logged against the new AI/agentic, backtesting-rigor, or evals tracks yet. Recalibrate using CONTEXT.md's Hours-Logged Tracker.
- This curriculum focuses on shippable, interview-ready artifacts, not "I learned X." Hiring managers care what you can do and explain, not what you read about.
- Projects 3 and 4 remain fully scoped below (collapsed) in case priorities shift again later — no work needed to revive them, just uncollapse and resume.
