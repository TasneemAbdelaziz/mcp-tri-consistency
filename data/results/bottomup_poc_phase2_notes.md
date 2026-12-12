# Bottom-up PoC, phase 2: findings and manual assessment (13 December 2026)

Exploratory; development cases only; detector v3, rules, samples and paper unchanged.

## Worklist propagation
- Mutation holdout (Python), first run as recorded: 674 of 675 positive mutants valid and killed, 0 false alarms;
  1 mutant errored (`itoh-shun__rig`, `rig_board`, net_open, d4). The stored status is cut at 200 characters, but it
  starts with "Command '[", which in this code path is the text of a subprocess timeout (900 s) and of no other
  exception. Rerun alone, the mutant is valid and killed in 33 s. Reported result: 674 of 674 valid, 1 timeout under
  parallel load; the rerun is a separate check, not a replacement of the first run.
- 29 real repositories: the same 313 flagged tools as the recursive PoC, fixed point reached in every
  repository (7,014 summary updates, 0 incomplete), 171 s in total, peak traced memory median 17 MB, max 333 MB.
- 11 regression tests pass (deep chains, mutual and self recursion, shared helpers, read-only negative control,
  nested helpers, parameter-dependent mode, hyphenated package folder, census reasons, re-exports).
- Equality with v3 at a large k on acyclic code is tested; on recursive code the worklist is the complete one.

## New findings grouped (558 tool findings, 10 unique sink sites, 5 holder functions)
Reconciliation: 558 counts (tool, rule, sink site) witnesses that v3 lacks, summed over sink sites:
128 tools x 4 sites in `handles.py` (512) + 37 + 3 + 3 + 1 + 1 + 1 = 558. The holder table counts distinct tools per
helper (131 + 37 + 1 + 1 + 1 = 171). Many of those tools were already flagged by v3 through other sinks: the new
witnesses change the rule set of only 38 tools, and 37 tools become flagged (276 to 313).
Provisional assessment by reading the code against the frozen rules; one reader (Claude), not adjudicated, not ground truth, and no exception rule is derived from these cases. Python only; TypeScript not tested.

| holder | tools | operation | assessment under rules v1.0 |
|---|---|---|---|
| `handles._secret_bytes` (BillyBunn/local-apple-data) | 131 | creates `handle-secret.key` once (mkdir, write_text) | provisional; R1 is doubtful: the key persists and later calls read it, so it may be state the tool's behaviour depends on; needs annotators |
| `redacted_log.write_event` (same) | 37 | appends to `events.jsonl` in the state folder | R5 diagnostic: no code in the repository reads it back |
| `wazuh._get_token` (Reeti05Agarwal/Cyber_Agentic_AI) | 1 | POST to `/security/user/authenticate` on a configured host | R4 token POST is a read; the host comes from deployer settings, so "open" is doubtful: likely false alarm |
| `external_skills._write_lock` (sumithr/sumo-qa) | 1 | chmod of the tool's provenance lock file | R1 candidate (the tool's own state file) |
| `external_skills._remove_install` (same) | 1 | removes an installed skill folder or link | plausibly a real delete; needs a check of the calling tool |

The frozen R5 implementation recognises a log by path words; here the path is built from a setting, so the
write stays `plain`. A rule-faithful improvement would test whether anything in the repository reads the
written file back (R5: "state that later calls or the user read"). Not implemented: it would be developed on
this one case.

## Unresolved-call census (3,697 handler-reachable functions)
Effect-relevant gaps: 1,666 receivers that are closures or globals, 1,342 attributes on unknown objects,
593 repository names not resolved (re-exports; the bucket also holds imported exception classes), 234 untyped
parameters, 208 receivers from a subscript or `.get()`, 110 callback arguments, 98 callable parameters,
11 dispatches through a subscript or getattr. The buckets are syntactic and coarse: a gap is a call the
detector cannot follow, not a missed effect.

The three cases, break points named by the census and checked in the code:
- c30: `api._make_request` (`taxes.py:447`), receiver from the lifespan dictionary: dependency injection.
- c55: `asyncio.to_thread(hub.call, ...)` (`fleet_hub_mcp.py:112-113`): callback on an untyped closure variable.
- c40: `submit_write` (`ingest.py:285`), re-exported by `beatos_mcp.policy` from `beatos_core`; behind it a registry
  dispatch (`_APPLY_HANDLERS.get(tool_name)`, `approvals.py:53`). Two breaks in a row.

## What this means for the next step
- Propagation is solved for the controlled cases; it is not where real tools fail.
- On the three cases, the first breaks are dependency injection, a callback and a re-export. Re-export
  resolution is cheap and general (593 gaps). Callbacks through known wrappers are cheap. Dependency injection
  and registry dispatch need type or value tracking.
- Deeper reach mostly adds shared bookkeeping and logging writes; without a rule-faithful R1/R5 test,
  bottom-up raises flags faster than real findings.
