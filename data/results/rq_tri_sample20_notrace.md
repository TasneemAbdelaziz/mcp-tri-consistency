# RQ4: tri-consistency on the independent 20-tool sample (model-assisted), sensitivity without the could_not_trace rule

Frozen protocol: Menna branch `185885c`, `Week 4/RQ4_Automated_Protocol_FROZEN.md` (v1.0, 7 Dec 2026).
Label sets 1 and 2 are **AI-generated** (files named Menna and Tasneem; the names identify files, not
annotators). Results measure agreement between automated analyses under fixed rules, not accuracy
against a human reference, and do not estimate corpus prevalence.

Tools: 20. D label rows: set 1 103, set 2 100. A(t): explicit values at the pinned commits (`data/results/rq4_sample20_A.md`).

Input SHA-256 values match the protocol.

## Combined three-way pattern (primary: lenient C, both sets agree)

| hint | applicable | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 12 | 3 | 4 | 0 | 1 | 4 |
| `destructiveHint=false` | 6 | 1 | 1 | 1 | 0 | 3 |
| `openWorldHint=false` | 11 | 9 | 0 | 0 | 0 | 2 |
| all hints | 29 | 13 | 5 | 1 | 1 | 9 |

## Combined three-way pattern, strict C (sensitivity)

| hint | applicable | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 12 | 3 | 4 | 0 | 1 | 4 |
| `destructiveHint=false` | 6 | 1 | 1 | 1 | 0 | 3 |
| `openWorldHint=false` | 11 | 9 | 0 | 0 | 0 | 2 |
| all hints | 29 | 13 | 5 | 1 | 1 | 9 |

## Label set 1 only, lenient

| hint | applicable | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 12 | 4 | 4 | 0 | 1 | 3 |
| `destructiveHint=false` | 6 | 1 | 1 | 1 | 0 | 3 |
| `openWorldHint=false` | 11 | 9 | 0 | 0 | 0 | 2 |
| all hints | 29 | 14 | 5 | 1 | 1 | 8 |

## Label set 2 only, lenient

| hint | applicable | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 12 | 3 | 4 | 0 | 1 | 4 |
| `destructiveHint=false` | 6 | 1 | 1 | 1 | 0 | 3 |
| `openWorldHint=false` | 11 | 9 | 0 | 0 | 0 | 2 |
| all hints | 29 | 13 | 5 | 1 | 1 | 9 |

## Pairwise decisions per hint (lenient C; combined = both sets agree)

| comparison | hint | applicable | contradiction | no contradiction | unresolved | set 1 / set 2 contradictions |
|---|---|---|---|---|---|---|
| C–A | `readOnlyHint=true` | 12 | 7 | 3 | 2 | 7 / 7 |
| C–A | `destructiveHint=false` | 6 | 3 | 3 | 0 | 3 / 3 |
| C–A | `openWorldHint=false` | 11 | 0 | 10 | 1 | 0 / 0 |
| C–A | `destructiveHint=false, M2b/DM2b (overwrite or delete only)` | 6 | 1 | 4 | 1 | 2 / 1 |
| D–A | `readOnlyHint=true` | 12 | 1 | 9 | 2 | 1 / 1 |
| D–A | `destructiveHint=false` | 6 | 1 | 2 | 3 | 1 / 1 |
| D–A | `openWorldHint=false` | 11 | 0 | 10 | 1 | 0 / 0 |
| D–A | `destructiveHint=false, M2b/DM2b (overwrite or delete only)` | 6 | 1 | 2 | 3 | 1 / 1 |

## Disclosure: how descriptions treat the code's effects (lenient C; both sets agree)

| effect in the code | tools (agreed) | described | uncertain | not mentioned | denied | unresolved (sets differ) |
|---|---|---|---|---|---|---|
| write | 14 | 6 | 1 | 5 | 2 | 1 |
| delete | 4 | 0 | 0 | 3 | 1 | 1 |
| execute | 5 | 3 | 0 | 2 | 0 | 1 |
| network | 14 | 4 | 1 | 9 | 0 | 2 |
| all effects | 37 | 13 | 2 | 19 | 3 | 5 |

Over-claims (both sets: the description affirms an effect the code does not have): delete 1.

## Per tool (combined, lenient)

| tool | readOnlyHint=true | destructiveHint=false | openWorldHint=false |
|---|---|---|---|
| sample_400:12 list_my_programme_catalog | consistent | – | consistent |
| sample_400:17 audit_security | code diverges | – | – |
| sample_400:82 upload_image | – | unresolved | unresolved |
| sample_400:84 create_invoice_draft | – | consistent | consistent |
| sample_400:90 instance_probe | unresolved | – | – |
| sample_400:100 apply_nutrition_plan | – | unresolved | consistent |
| sample_400:133 officecli_edit | – | – | consistent |
| sample_400:159 read_section | code diverges | – | consistent |
| sample_400:166 page_read | code diverges | – | – |
| sample_400:167 append_to_document | – | code diverges | consistent |
| sample_400:226 verify_mockup_quality | code diverges | – | – |
| sample_400:240 create_pull_request | – | – | – |
| sample_400:248 get_salaries_from_link | consistent | – | consistent |
| sample_400:272 gdrive_read_sheet | – | description diverges | – |
| sample_400:286 start_activity_import | – | unresolved | consistent |
| sample_400:293 get_studio_attack_latest_result | consistent | – | – |
| sample_400:318 mcx_search | annotation diverges | – | unresolved |
| sample_400:341 retrieve | unresolved | – | consistent |
| sample_400:372 xc_tf_plan | unresolved | – | – |
| sample_400:386 tracecheck_review | unresolved | – | – |

## Detector v3 against the agreed C–A decisions (lenient)

The reference is the agreement of two AI-generated label sets, so this is agreement, not accuracy.

| hint | agreed decisions | both contradiction | detector flags | detector agrees | detector misses | detector extra flags | no scan record |
|---|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 10 | 7 | 4 | 7 | 3 | 0 | 0 |
| `destructiveHint=false` | 6 | 3 | 2 | 1 | 3 | 2 | 0 |
| `openWorldHint=false` | 10 | 0 | 1 | 8 | 0 | 1 | 1 |

## Exception normalisation log

| set | tool | special_case | original note | normalised | rationale |
|---|---|---|---|---|---|
| set 1 | sample_400:82 | R2 | R2/P3: rollback removes only the object created by this call; no separate semantic delete. | R2 -> delete | rule R2 and the removed object named (rollback of the object created by this call) |
| set 1 | sample_400:272 | R2 | R2/P3: normal cleanup removes only the same-call copy. The copy that may remain still counts as a write. | R2 -> delete | rule R2 and the removed object named (same-call copy) |
| set 1 | sample_400:293 | R4 | R4: POST is a lookup. No write/delete/executes effect to suppress. |  | R4 note states there is no effect to suppress |
| set 1 | sample_400:386 | R3 | R3: fixed Git read commands only; C8/C9 exclude reconstructible cache and incidental Git bookkeeping. | R3 -> execute | rule R3 and the operation named (fixed Git read commands); C2: does not cover other effects |
| set 2 | sample_400:82 | R2 | delete — cleanup targets the new object from this call after an insert error. | R2 -> delete | special_case R2; note names delete of the object created by this call |
| set 2 | sample_400:272 | R2 | delete — only the newly created conversion copy is removed. | R2 -> delete | special_case R2; note names delete of the conversion copy only |
| set 2 | sample_400:293 | R4 | read — history POST carries a query and sorting parameters. |  | R4 note names a read (history query), not a suppressible effect |

## D evidence check

Every affirmed, denied or uncertain claim quotes an exact substring of its description.
