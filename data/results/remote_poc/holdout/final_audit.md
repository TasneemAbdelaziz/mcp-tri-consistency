# Holdout final eligibility audit (before inference)

Automatic check: `eligibility.py` (developed on development repositories only). Manual judgments: Claude, eligibility only; they are not effect labels. Original draw kept in ops_key.jsonl (commit 14177d5).

| Stratum | Target | Final | Shortfall |
|---|---|---|---|
| GET | 15 | 15 | 0 |
| PUT_PATCH | 10 | 10 | 0 |
| DELETE | 10 | 8 | 2 |
| POST | 15 | 15 | 0 |
| SDK | 10 | 9 | 1 |
| Total | 60 | 57 | 3 |

Shortfalls are reported, not filled: the 80-repository cap was reached (amendment 2, item 5).

## First-draw operations excluded by the automatic check

| Op | Stratum | Reason | Replacement | Code |
|---|---|---|---|---|
| h03 | GET | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h50 | `user = request.session.get("user")` |
| h06 | SDK | in-process cache or store | h43 | `const balances = await queryClient.ensureQueryData({` |
| h08 | SDK | client this not bound in this file | h44 | `await this.send<void>(GameyeClient.enableTagRequest(name, tag));` |
| h17 | POST | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h45 | `await client.identity_governance.privileged_access.group.assignment_sc` |
| h18 | POST | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h46 | `await client.role_management.directory.role_assignment_schedule_reques` |
| h20 | POST | server route registration | h48 | `api.registerHttpRoute("POST", "/api/plugins/reload", async (req) => {` |
| h24 | GET | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h51 | `"format": api_data.get("format", {}) or {},` |
| h25 | GET | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h55 | `"exclude": api_data.get("exclude", []) or [],` |
| h26 | GET | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h56 | `"include": api_data.get("include", []) or [],` |
| h31 | GET | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h57 | `timeout = api_cfg.get("timeout", 300)` |
| h32 | GET | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h65 | `client.get<{ models: string[] }>('/admin/config/ollama/models', { para` |
| h39 | GET | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h66 | `return HandbackReport(status, summary, files, got.get("tests", ""), op` |
| h40 | GET | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h67 | `files_raw = got.get("files", "")` |
| h41 | GET | HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper) | h68 | `summary = got.get("summary", "")` |

## Manual exclusions (final audit)

- h21: RpcClient writes JSON lines to a local subprocess over stdin (rpc-client.ts:4, :129); not a remote service

## Borderline, kept

- h58: Cloudflare Durable Object stub fetch with an HTTP Request object (method PUT); remote stateful object, kept
- h56: repository fetcher wrapper with method GET literal; kept by the request-object rule
- h57: repository fetcher wrapper with method GET literal; kept by the request-object rule

## Probably remote but excluded by the conservative automatic rule (not re-added)

- h08: Gameye client's own send() wrapper; probably HTTP
- h17: Microsoft Graph SDK request builder .post(); client is a parameter
- h18: Microsoft Graph SDK request builder .post(); client is a parameter
- h32: client.get on a client defined in another file; probably an axios instance

Consequence: the holdout leans toward direct library calls; calls through repository-local wrappers and SDK clients passed as parameters are under-represented.
