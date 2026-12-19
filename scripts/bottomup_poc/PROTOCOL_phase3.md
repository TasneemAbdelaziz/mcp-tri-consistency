# Phase 3: can an existing analysis framework recover the missing calls? (CodeQL, feasibility)

Written on 13 December 2026, before CodeQL is run on any repository. Exploratory and time-boxed (one working day).
Detector v3, rules v1.0, Round 3, samples and paper unchanged. Python only (CodeQL 2.27.6 bundle, standard library).

**Question.** For calls our detector cannot follow, does CodeQL's own call graph (its type and points-to
inference, module resolution and dispatch) find the target function? Recovered call targets and paths are
measured; an unresolved call is not assumed to be a missed effect.

## Material
1. The three corrected cases (c30 `update_tax_setting`, c55 `config_set`, c40 `detach_assets`):
   - break calls: `api._make_request` (taxes.py:447), `asyncio.to_thread(hub.call, ...)` (fleet_hub_mcp.py:112-113),
     `submit_write` (ingest.py:285) and the registry call `handler(conn, payload)` (approvals.py:56);
   - for each: does CodeQL resolve a target, which one, and is the function holding the effect the analyst cited
     reachable from the handler in CodeQL's call graph (path reported)?
2. A census subset: 40 calls, 8 from each of five buckets (repository name not resolved, attribute on an unknown
   object, receiver from a subscript or `.get()`, callback argument, receiver is an untyped parameter), drawn with
   seed 2035 from the census of the three case repositories plus five other repositories drawn with the same seed.
   Per call: CodeQL target inside the repository / outside / none.

## Method
- One CodeQL database per repository (`codeql database create --language=python`), source unchanged.
- Queries use CodeQL's standard call resolution only; no custom models, no added sinks. The queries are committed
  with the results. If the standard library offers no resolution for a construct (for example `asyncio.to_thread`),
  that is reported as a result, not patched.
- Measures: targets recovered per bucket; for the three cases, reachability of the effect's function; database
  build and query time; failures.

## Not in this phase
- Effect relevance (business effect versus logging or bookkeeping): the available human relevance judgments are
  few and come from the development set, whose adjudication started from model proposals. The Round 3 code sheets
  carry the same `special_case` column, so relevance is evaluated on Round 3 labels when they exist.
- TypeScript; Joern (not installed; Java 18 here, Joern needs 19 or newer).
