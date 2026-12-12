# Bottom-up PoC: manual diagnosis (12 December 2026)

Read from the pinned sources; model-free, but unverified beyond the lines named.

## Why the 3 Python "call-depth" cases stay empty
In all three, v3 and the bottom-up variant resolve the handler but no effect at all: the chain breaks at
call resolution, not at depth. The analyst's depth > 3 described the path length, not why the detector stops.
- c55 `config_set` (verkyyi/claude-fleet): the handler calls `invoke`, a nested function inside a factory
  (`bin/fleet_hub_mcp.py:105`); nested functions are not in the function table.
- c30 `update_tax_setting` (norman-finance/norman-mcp-server): calls go through an injected `api` object
  (`api._make_request("PATCH", ...)`), so the receiver type is unknown.
- c40 `detach_assets` (averatec0773/beatos): `_detach_assets_impl` lives in a package under a folder with a
  hyphen (`packages/beatos-http`), which the module-path resolution does not map to `beatos_http`.

## The 37 new flags in BillyBunn/local-apple-data
Read-only tools gain `readOnly_but_write` through two shared helpers four to six calls deep:
a redacted call log (`redacted_log.write_event`, mkdir and append) and a secret key file created on first use
(`handles._secret_bytes`, mkdir and write_text). Under rules v1.0 these look like bookkeeping or implementation
side effects (R1, C9), so most of the new flags are likely false alarms. Deeper reach raises recall on
real effects and also pulls in logging and bookkeeping writes.
