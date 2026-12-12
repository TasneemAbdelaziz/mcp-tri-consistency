# Bottom-up PoC: manual diagnosis (12 December 2026)

Read from the pinned sources; model-free, but unverified beyond the lines named.

## Why the 3 Python "call-depth" cases stay empty (corrected 12 December 2026)
In all three, v3 and the bottom-up variant resolve the handler but no effect at all: the chain breaks at
call resolution, not at depth. The first version of this note named nested functions and a hyphenated
package folder; following each chain to the end showed both were wrong. Nested functions are in the
function table, and the beatos import resolves. The actual break points:
- c55 `config_set` (verkyyi/claude-fleet): the nested `invoke` resolves, but it calls
  `asyncio.to_thread(hub.call, ...)`: a callback passed as an argument, on `hub`, an untyped parameter of
  `make_server` (`bin/fleet_hub_mcp.py:93-114`).
- c30 `update_tax_setting` (norman-finance/norman-mcp-server): `api = ctx.request_context.lifespan_context["api"]`,
  an object taken from the framework's lifespan dictionary (`norman_mcp/tools/taxes.py:418`); its type is unknown.
- c40 `detach_assets` (averatec0773/beatos): the chain resolves to `beatos_core.agent_permission.submit_write`,
  which calls `apply(conn, tool_name, payload)`, a registry that dispatches on the tool name
  (`packages/beatos-core/beatos_core/agent_permission.py:77`): dynamic dispatch.

## The 37 new flags in BillyBunn/local-apple-data
Read-only tools gain `readOnly_but_write` through two shared helpers four to six calls deep:
a redacted call log (`redacted_log.write_event`, mkdir and append) and a secret key file created on first use
(`handles._secret_bytes`, mkdir and write_text). Under rules v1.0 these look like bookkeeping or implementation
side effects (R1, C9), so most of the new flags are likely false alarms. Deeper reach raises recall on
real effects and also pulls in logging and bookkeeping writes.
