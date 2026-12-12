# Pilot 81: D(t) claim extraction, validation report

**Model-generated labels (Claude), not human reference labels.** Pilot calibration of `prompt_DA_v02.txt` and schema 2.1,
both unchanged. No D–A or C–D comparison was made. The full set of 77,047 descriptions was not processed.

## Inputs
- `inputs_81.jsonl`: `census_v2:1..81`, records 1–81 of the census (`data/raw/census_v2/tools_full.jsonl`), 13 servers.
  The 8 pilot inputs received earlier are records 1–8 in the same order, so the 81 are taken as records 1–81.
  **Assumption to confirm:** if the intended 81 differ, the continuation must be redone on the intended set.
- Tools 1–8: the original run-1 outputs (`claims_claude_run1.jsonl`), copied unchanged and not corrected.

## Validation
- Tools processed: **81** (expected 81); order preserved: yes.
- Missing tool IDs: none; duplicated tool IDs: none.
- Schema 2.1 validation: **81 of 81 records pass**.
- Exact-evidence validation: **112 of 112 claims** quote an exact substring.
- needs_review rule (rule 9): consistent for every record.

## Distributions
Claims: 112 in 73 tools.

| effect | claims |
|---|---|
| read | 60 |
| write | 32 |
| network | 17 |
| delete | 3 |

| polarity | claims |
|---|---|
| affirmed | 93 |
| uncertain | 10 |
| denied | 9 |

| effect × polarity | claims |
|---|---|
| delete / affirmed | 2 |
| delete / denied | 1 |
| network / affirmed | 8 |
| network / denied | 1 |
| network / uncertain | 8 |
| read / affirmed | 59 |
| read / uncertain | 1 |
| write / affirmed | 24 |
| write / denied | 7 |
| write / uncertain | 1 |

| actor | claims |
|---|---|
| tool | 103 |
| provider | 4 |
| unknown | 4 |
| other_tool | 1 |

| write mode | claims |
|---|---|
| additive | 19 |
| modifying | 7 |
| unknown | 6 |

| network interaction domain | claims |
|---|---|
| unspecified | 11 |
| open | 5 |
| closed | 1 |

- Tools with no stated effect: **8** (census_v2:8, census_v2:9, census_v2:11, census_v2:16, census_v2:53, census_v2:54, census_v2:55, census_v2:57).
- Tools requiring review: **24** of 81.

## Ambiguous cases and rule applications to check
- census_v2:7: uncertain network claim (rule 9).
- census_v2:12: Rule application: cache maintenance is the tool's stated purpose; the bookkeeping exclusion may not be intended here.
- census_v2:14: Network domain unspecified (rule 9); cache exclusion applied to a cache-maintenance tool.
- census_v2:15: Network domain unspecified (rule 9); cache exclusion applied to a cache-maintenance tool.
- census_v2:16: Rule application: the tool's only stated effect is excluded; a reviewer should confirm.
- census_v2:17: Cache exclusion applied to a cache-maintenance tool.
- census_v2:18: Cache exclusion applied to a cache-maintenance tool.
- census_v2:19: Uncertain network claims; vendor target and domain unspecified (rule 9).
- census_v2:20: Uncertain network claim; write modes of undo/restore are a judgment (modifying vs overwrite).
- census_v2:21: Network denial has unspecified target and domain (rule 9).
- census_v2:22: Uncertain claim; actor attribution (rule 9).
- census_v2:23: Uncertain network claim (rule 9).
- census_v2:27: Uncertain network claim; ambiguous meaning of 'network' (rule 9).
- census_v2:34: Network target and domain unspecified (rule 9).
- census_v2:38: Uncertain network claim (rule 9).
- census_v2:41: Unknown actor (rule 9).
- census_v2:52: Unknown actor (rule 9).
- census_v2:58: Uncertain network claim (rule 9).
- census_v2:59: Uncertain claim; unknown actor (rule 9).
- census_v2:60: Rule gap: whether email delivery counts as network is not defined.
- census_v2:67: Network domain unspecified (rule 9).
- census_v2:69: Whether the persisted job is a write is unresolved under the lifecycle rule.
- census_v2:74: Rule gap: email delivery as network (as census_v2:60).
- census_v2:78: Unknown actor (rule 9).

## Proposed improvements to the rules (not applied)
The prompt and rules were not changed during the pilot. Weaknesses found:

| issue | observed in | proposal |
|---|---|---|
| Cache-maintenance tools | The bookkeeping exclusion removes the only stated effect of tools whose purpose is cache maintenance (census_v2:12, 14-18, 16). | State whether the exclusion applies when the cache change is the tool's primary purpose, or record it with a dedicated scope (e.g. cache) and a flag. |
| Email and messaging | Whether sending an email or a message is a network effect is undefined (census_v2:60, 74, 27). | Define message and email delivery: write (send) only, or write plus network to the recipient. |
| 'Network' as a business word | 'the network' often names a community or marketplace (census_v2:20, 27, 38, 40), not a transport. | Add an illustration: a business 'network' is not network transport unless communication is stated. |
| Provider-side consequences | Consequences such as aggregation, elevation or refresh (census_v2:41, 52, 78) have no explicit actor. | Say whether provider-side consequences of a call are recorded, and with which actor. |
| Background jobs | Long-running jobs that persist and are polled (census_v2:69) fall between lifecycle and write. | Clarify whether a persisted job record is a write. |
| Denied writes need a mode | The schema requires a write mode even for denied writes (census_v2:21, 56, 74). | Allow mode=null for denied writes, or state that unknown is the convention. |
| Payments | Paid calls and settlement (census_v2:59) have no category. | Decide whether a charge or settlement is a write and on which scope. |

## Next step
Human review of `pilot_81_review.xlsx` (green columns). Do not process the full dataset before the pilot is approved.
