# Bottom-up PoC, phase 2 (exploratory, development cases)

Protocol: `scripts/bottomup_poc/PROTOCOL_phase2.md`. Variant: `scripts/bottomup_poc/effects_v4dev.py`
(worklist fixed point, Python only). Regression tests: `scripts/bottomup_poc/test_v4dev.py`.

## Final mutation holdout, Python hosts

| detector | clean hosts | positive mutants killed | missed | false alarms |
|---|---|---|---|---|
| v3, k = 3 | 45 of 45 | 450 of 675 | 225 | 0 of 45 |
| v3, k = 7 | 45 of 45 | 630 of 675 | 45 | 0 of 45 |
| recursive PoC (phase 1) | 45 of 45 | 675 of 675 | 0 | 0 of 45 |
| worklist (phase 2) | 45 of 45 | 674 of 674 | 0 | 0 of 45 |

## The 29 Python repositories

Repositories: 29. Flagged tools (lenient): v3 276, recursive PoC 313, worklist 313.
Tools whose lenient rule set changes against v3: 38.
New findings (rule, sink site) against v3: 558 tool findings from 10 unique sink sites in 5 holder functions.
Convergence: 7014 summary updates in total, incomplete runs 0; functions 24155, call edges 53097.
Run time (with census): 171 s in total; the slowest repository 53 s.
Peak traced memory (tracemalloc, separate run): median 17.0 MB, maximum 332.5 MB.

### New findings by unique sink site

| repository | sink site | sink | rule | tools |
|---|---|---|---|---|
| BillyBunn__local-apple-data | `src/local_apple_data/handles.py:35` | `?.mkdir` | readOnly_but_write | 128 |
| BillyBunn__local-apple-data | `src/local_apple_data/handles.py:41` | `?.write_text` | readOnly_but_write | 128 |
| BillyBunn__local-apple-data | `src/local_apple_data/handles.py:49` | `?.mkdir` | readOnly_but_write | 128 |
| BillyBunn__local-apple-data | `src/local_apple_data/handles.py:50` | `?.write_text` | readOnly_but_write | 128 |
| BillyBunn__local-apple-data | `src/local_apple_data/redacted_log.py:54` | `?.mkdir` | readOnly_but_write | 37 |
| BillyBunn__local-apple-data | `src/local_apple_data/handles.py:41` | `?.write_text` | nondestructive_but_overwrite | 3 |
| BillyBunn__local-apple-data | `src/local_apple_data/handles.py:50` | `?.write_text` | nondestructive_but_overwrite | 3 |
| Reeti05Agarwal__Cyber_Agentic_AI | `backend/app/services/wazuh.py:40` | `httpx.AsyncClient.post` | closedworld_but_open_network | 1 |
| sumithr__sumo-qa | `src/sumo_qa/external_skills.py:2093` | `pathlib.Path.unlink` | nondestructive_but_delete | 1 |
| sumithr__sumo-qa | `src/sumo_qa/external_skills.py:2381` | `os.chmod` | nondestructive_but_modifying | 1 |

### New findings by holder function (the function that contains the sink)

| repository | holder | tools |
|---|---|---|
| BillyBunn__local-apple-data | `src.local_apple_data.handles._secret_bytes` | 131 |
| BillyBunn__local-apple-data | `src.local_apple_data.redacted_log.write_event` | 37 |
| Reeti05Agarwal__Cyber_Agentic_AI | `backend.app.services.wazuh._get_token` | 1 |
| sumithr__sumo-qa | `src.sumo_qa.external_skills._remove_install` | 1 |
| sumithr__sumo-qa | `src.sumo_qa.external_skills._write_lock` | 1 |

## Unresolved-call census (handler-reachable functions)

Reachable functions: 3697.

| reason | calls |
|---|---|
| container or string method | 5900 |
| builtin | 5417 |
| library call (resolved, not a sink) | 2410 |
| receiver is a closure or global variable | 1666 |
| attribute on an unknown object | 1342 |
| repository name not resolved (re-export or attribute) | 593 |
| receiver is an untyped parameter | 234 |
| receiver from a subscript or .get() | 208 |
| callback argument | 110 |
| callable parameter or variable | 98 |
| dispatch through a subscript or getattr | 11 |
| unresolved name | 7 |

### The three Python cases: unresolved calls on the reachable chain

- c30 `update_tax_setting` (norman-finance__norman-mcp-server): 7 reachable functions, 1 unresolved calls
  - receiver from a subscript or .get(): `api._make_request` at `norman_mcp/tools/taxes.py:447`
- c55 `config_set` (verkyyi__claude-fleet): 3 reachable functions, 4 unresolved calls
  - callback argument: `asyncio.to_thread` at `bin/fleet_hub_mcp.py:113`
  - repository name not resolved (re-export or attribute): `Fault` at `bin/fleet_hub_mcp.py:110`
  - callback argument: `asyncio.to_thread` at `bin/fleet_hub_mcp.py:112`
  - receiver is a closure or global variable: `exc.as_dict` at `bin/fleet_hub_mcp.py:116`
- c40 `detach_assets` (averatec0773__beatos): 9 reachable functions, 7 unresolved calls
  - repository name not resolved (re-export or attribute): `DBNotConfigured` at `packages/beatos-mcp/beatos_mcp/db.py:23`
  - repository name not resolved (re-export or attribute): `DBNotConfigured` at `packages/beatos-mcp/beatos_mcp/db.py:30`
  - receiver is a closure or global variable: `conn.execute` at `packages/beatos-mcp/beatos_mcp/db.py:59`
  - receiver is a closure or global variable: `seen.add` at `packages/beatos-mcp/beatos_mcp/tools/ingest.py:190`
  - receiver is a closure or global variable: `conn.execute` at `packages/beatos-mcp/beatos_mcp/tools/ingest.py:256`
  - receiver is a closure or global variable: `cur.fetchall` at `packages/beatos-mcp/beatos_mcp/tools/ingest.py:260`
  - repository name not resolved (re-export or attribute): `submit_write` at `packages/beatos-mcp/beatos_mcp/tools/ingest.py:285`
