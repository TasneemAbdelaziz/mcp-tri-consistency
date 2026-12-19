# Phase 3: CodeQL call resolution on the missing calls (exploratory, Python)

Protocol: `scripts/bottomup_poc/PROTOCOL_phase3.md`. CodeQL 2.27.6 bundle (checksum verified), standard library call resolution only (`DataFlowDispatch::viableCallable`), query `scripts/bottomup_poc/codeql/edges.ql`. Detector v3, Round 3 and the paper unchanged.

## Calibration on a small test repository

CodeQL resolved the re-exported function; it did not resolve an object taken from a dictionary, a registry lookup (`REG.get(name)`) or a callback passed to `asyncio.to_thread`.

## The three corrected cases

- c30 `update_tax_setting` (norman-finance__norman-mcp-server): handler found True, 9 functions reachable in CodeQL's call graph
  - break call `norman_mcp/tools/taxes.py:447`: CodeQL targets none
  - effect `norman_mcp/auth/provider.py:157` in `_save_state`: reachable False
- c55 `config_set` (verkyyi__claude-fleet): handler found True, 4 functions reachable in CodeQL's call graph
  - break call `bin/fleet_hub_mcp.py:112`: CodeQL targets none
  - break call `bin/fleet_hub_mcp.py:113`: CodeQL targets none
  - effect `bin/fleet_hub.py:288` in `save_operation`: reachable False
- c40 `detach_assets` (averatec0773__beatos): handler found True, 23 functions reachable in CodeQL's call graph
  - break call `packages/beatos-mcp/beatos_mcp/tools/ingest.py:285`: CodeQL targets ['submit_write (packages/beatos-core/beatos_core/agent_permission.py:43)']
  - break call `packages/beatos-core/beatos_core/approvals.py:56`: CodeQL targets none
  - effect `packages/beatos-http/beatos_http/handlers/ingest.py:203` in `_approve_attach_assets`: reachable False
  - effect `packages/beatos-http/beatos_http/handlers/ingest.py:208` in `_approve_attach_assets`: reachable False

Build and query time per repository: 16–82 s to build, 16–80 s to query (8 repositories).

## Census subset (40 calls, 8 repositories, seed 2035)

| bucket | sampled | CodeQL resolves a target | not resolved |
|---|---|---|---|
| repository name not resolved (re-export or attribute) | 8 | 1 | 7 |
| attribute on an unknown object | 8 | 1 | 7 |
| receiver from a subscript or .get() | 8 | 0 | 8 |
| callback argument | 8 | 1 | 7 |
| receiver is an untyped parameter | 8 | 0 | 8 |

Resolved calls:
- repository name not resolved (re-export or attribute): `_profile_dataframe` at `ai-solution-eng__mcp-servers/seaborn/tools/core.py:293` -> ['_profile_dataframe (seaborn/utils/stats.py:7)']
- attribute on an unknown object: `sanitizer.html` at `BillyBunn__local-apple-data/src/local_apple_data/adapters/notes.py:5497` -> ['html (src/local_apple_data/adapters/notes.py:5480)']
- callback argument: `asyncio.Semaphore` at `ai-solution-eng__mcp-servers/k8s-ops/server.py:593` -> ['_list_concurrency (k8s-ops/server.py:670)']

Reading the sampled calls changes two buckets:
- "repository name not resolved": 7 of the 8 sampled calls are constructors of repository classes (exceptions and
  data classes), not functions; the census bucket mixes both. The one sampled function re-export was resolved by CodeQL.
- "callback argument": 2 of the 8 are `asyncio.Semaphore(...)` calls, misclassified by the census; the one counted as
  resolved is an unrelated call on the same line. Of the 6 real callbacks (`asyncio.to_thread` 5, `anyio.fail_after` 1),
  CodeQL resolved none.
- Untyped parameters (0 of 8) and receivers from a subscript or `.get()` (0 of 8): none resolved. Attributes on unknown
  objects: 1 of 8.

## What this shows (8 repositories, 43 calls; development material, not a benchmark)
- CodeQL's standard call graph recovers re-exported functions, which our detector misses. It does not recover the
  three constructs that break the real cases: dependency injection, callbacks through `asyncio.to_thread`, and
  registry dispatch. None of the three cited effects becomes reachable.
- Using CodeQL would therefore fix the cheapest gap only; the hard gaps need modelling that CodeQL also lacks by
  default (framework context objects, higher-order library functions, value tracking of registry keys).
- The census needs one correction before any count is used: separate class constructors from function names.
