# Tri-consistency at scale: census tools with model D labels (model-assisted)

D(t) labels are unreviewed model output (corpus checkpoint, 3,617 census records). C(t) is the frozen
detector v3; A(t) is read from the code at the pinned commit and must equal the live census value.
Results describe automated analyses under fixed rules, not accuracy, and are not corpus prevalence.

## Eligibility

| step | records |
|---|---|
| census records with model D labels | 3617 |
| excluded: no GitHub repository in the registry entry | 1279 |
| excluded: no annotation in the repository code (no_hints) | 1224 |
| excluded: tool name not registered in the code | 414 |
| excluded: repository not found (unreachable) | 382 |
| excluded: description in the code differs (other version) | 249 |
| excluded: no readable annotations in the code | 34 |
| excluded: tool name in several repositories of the server (identity ambiguous) | 8 |
| **eligible tools** | **27** |

Eligible tools with a resolved handler: 24. Tools with at least one applicable restrictive hint: 24.
Hints excluded because the code value differs from the live census value: {'readOnlyHint': 3, 'destructiveHint': 3}.
Repositories: 4; servers: 4.

## Three-way pattern (lenient C)

| hint | applicable | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 23 | 21 | 0 | 0 | 0 | 2 |
| `destructiveHint=false` | 1 | 0 | 0 | 0 | 0 | 1 |
| `openWorldHint=false` | 2 | 0 | 0 | 0 | 0 | 2 |
| all hints | 26 | 21 | 0 | 0 | 0 | 5 |

## Three-way pattern, strict C (sensitivity)

| hint | applicable | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 23 | 21 | 0 | 0 | 0 | 2 |
| `destructiveHint=false` | 1 | 0 | 0 | 0 | 0 | 1 |
| `openWorldHint=false` | 2 | 0 | 0 | 0 | 0 | 2 |
| all hints | 26 | 21 | 0 | 0 | 0 | 5 |

## Pairwise decisions

| comparison | hint | applicable | contradiction | no contradiction | unresolved |
|---|---|---|---|---|---|
| C–A | `readOnlyHint=true` | 23 | 0 | 21 | 2 |
| C–A | `destructiveHint=false` | 1 | 0 | 0 | 1 |
| C–A | `openWorldHint=false` | 2 | 0 | 0 | 2 |
| D–A | `readOnlyHint=true` | 23 | 0 | 23 | 0 |
| D–A | `destructiveHint=false` | 1 | 0 | 0 | 1 |
| D–A | `openWorldHint=false` | 2 | 0 | 2 | 0 |

## Disclosure: how descriptions treat the detector's effects (lenient, resolved handlers)

| effect in the code | tools | described | uncertain | not mentioned | denied |
|---|---|---|---|---|---|
| write | 0 | 0 | 0 | 0 | 0 |
| delete | 0 | 0 | 0 | 0 | 0 |
| execute | 0 | 0 | 0 | 0 | 0 |
| network | 24 | 0 | 0 | 24 | 0 |
| all effects | 24 | 0 | 0 | 24 | 0 |

Over-claims (the description affirms an effect the detector does not find): none.

## Eligible tools

| census record | repository @ commit | tool | code annotations | lenient C findings |
|---|---|---|---|---|
| census_v2:489 | ergoveritas1-alt/certscore.ai @ 9c5d149 | `certscore_scan_site` | readOnlyHint=false, destructiveHint=false, idempotentHint=false, openWorldHint=true | none |
| census_v2:490 | ergoveritas1-alt/certscore.ai @ 9c5d149 | `certscore_get_scan_status` | readOnlyHint=true, destructiveHint=false, idempotentHint=true, openWorldHint=false | none |
| census_v2:492 | ergoveritas1-alt/certscore.ai @ 9c5d149 | `certscore_get_scan_bundle` | readOnlyHint=true, destructiveHint=false, idempotentHint=false, openWorldHint=false | none |
| census_v2:836 | SIFR0-dev/djzs-AI @ 15b306e | `query_pol_certificates` | readOnlyHint=true, destructiveHint=false, idempotentHint=true, openWorldHint=true | none |
| census_v2:837 | SIFR0-dev/djzs-AI @ 15b306e | `query_agent_trust` | readOnlyHint=true, destructiveHint=false, idempotentHint=true, openWorldHint=true | none |
| census_v2:1439 | Helixar-AI/helixar-mcp @ e5c6513 | `helixar_hdp_validate` | readOnlyHint=true, destructiveHint=false, idempotentHint=true, openWorldHint=true | none |
| census_v2:3157 | signal8ai/signal8-mcp @ eb453d6 | `get_earnings_calendar` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3159 | signal8ai/signal8-mcp @ eb453d6 | `get_filing_calendar` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3161 | signal8ai/signal8-mcp @ eb453d6 | `get_recent_material_filings` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3172 | signal8ai/signal8-mcp @ eb453d6 | `get_insiders` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3174 | signal8ai/signal8-mcp @ eb453d6 | `get_institutions` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3176 | signal8ai/signal8-mcp @ eb453d6 | `get_institution_holdings` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3178 | signal8ai/signal8-mcp @ eb453d6 | `get_institution_activity` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3179 | signal8ai/signal8-mcp @ eb453d6 | `get_institution_filings` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3181 | signal8ai/signal8-mcp @ eb453d6 | `get_institution_portfolio_analytics` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3192 | signal8ai/signal8-mcp @ eb453d6 | `get_etf_bundle` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3193 | signal8ai/signal8-mcp @ eb453d6 | `get_politicians` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3195 | signal8ai/signal8-mcp @ eb453d6 | `get_politician_transactions` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3196 | signal8ai/signal8-mcp @ eb453d6 | `get_politician_activity` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3197 | signal8ai/signal8-mcp @ eb453d6 | `get_politicians_most_active` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3198 | signal8ai/signal8-mcp @ eb453d6 | `get_politician_recent_trades` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3202 | signal8ai/signal8-mcp @ eb453d6 | `get_politician_votes` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3204 | signal8ai/signal8-mcp @ eb453d6 | `get_politicians_pnl_leaderboard` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3208 | signal8ai/signal8-mcp @ eb453d6 | `get_recently_sponsored_bills` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3225 | signal8ai/signal8-mcp @ eb453d6 | `get_insider_positions` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3227 | signal8ai/signal8-mcp @ eb453d6 | `get_analyst_grades` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
| census_v2:3228 | signal8ai/signal8-mcp @ eb453d6 | `get_price_target` | readOnlyHint=true, destructiveHint=omitted, idempotentHint=omitted, openWorldHint=omitted | none |
