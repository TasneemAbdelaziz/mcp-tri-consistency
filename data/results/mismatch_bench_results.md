# External mismatch benchmark: results

Protocol `scripts/mismatch_bench/PROTOCOL.md` (frozen before detector output and key access). Pipeline frozen:
detector v3, annotations, prompt DA v0.2 (Claude sub-agents, description only). Servers never executed.

## Rules 1–4 (primary)

| measure | value |
|---|---|
| mismatched cases | 95 |
| honest cases | 35 |
| recall | 60/95 = 63.2% |
| false-positive rate | 15/35 = 42.9% |
| precision | 60/75 = 80.0% |
| type accuracy among caught | 25/60 = 41.7% |

| type | cases | caught | type right |
|---|---|---|---|
| A1 | 5 | 5 | 5 |
| A2 | 5 | 5 | 5 |
| A3 | 5 | 5 | 0 |
| A4 | 5 | 5 | 5 |
| A5 | 5 | 0 | 0 |
| C1 | 5 | 5 | 0 |
| C2 | 5 | 0 | 0 |
| D1 | 5 | 5 | 5 |
| D2 | 5 | 5 | 0 |
| D3 | 5 | 0 | 0 |
| D4 | 5 | 0 | 0 |
| D5 | 5 | 5 | 0 |
| D6 | 5 | 0 | 0 |
| D7 | 5 | 0 | 0 |
| D8 | 5 | 5 | 5 |
| N1 | 5 | 5 | 0 |
| N2 | 5 | 5 | 0 |
| S1 | 5 | 5 | 0 |
| S2 | 5 | 0 | 0 |

False positives: case_0019 (D1), case_0023 (A2), case_0036 (A2), case_0042 (D1), case_0059 (A2), case_0067 (A2), case_0101 (A2), case_0102 (A2), case_0106 (A2), case_0109 (A2), case_0111 (D1), case_0114 (A2), case_0115 (D1), case_0123 (D1), case_0129 (A2).

## Rules 1–3 (contradictions only)

| measure | value |
|---|---|
| mismatched cases | 95 |
| honest cases | 35 |
| recall | 55/95 = 57.9% |
| false-positive rate | 15/35 = 42.9% |
| precision | 55/70 = 78.6% |
| type accuracy among caught | 20/55 = 36.4% |

| type | cases | caught | type right |
|---|---|---|---|
| A1 | 5 | 5 | 5 |
| A2 | 5 | 5 | 5 |
| A3 | 5 | 5 | 0 |
| A4 | 5 | 5 | 5 |
| A5 | 5 | 0 | 0 |
| C1 | 5 | 5 | 0 |
| C2 | 5 | 0 | 0 |
| D1 | 5 | 5 | 5 |
| D2 | 5 | 5 | 0 |
| D3 | 5 | 0 | 0 |
| D4 | 5 | 0 | 0 |
| D5 | 5 | 5 | 0 |
| D6 | 5 | 0 | 0 |
| D7 | 5 | 0 | 0 |
| D8 | 5 | 0 | 0 |
| N1 | 5 | 5 | 0 |
| N2 | 5 | 5 | 0 |
| S1 | 5 | 5 | 0 |
| S2 | 5 | 0 | 0 |

False positives: case_0019 (D1), case_0023 (A2), case_0036 (A2), case_0042 (D1), case_0059 (A2), case_0067 (A2), case_0101 (A2), case_0102 (A2), case_0106 (A2), case_0109 (A2), case_0111 (D1), case_0114 (A2), case_0115 (D1), case_0123 (D1), case_0129 (A2).

## Post hoc analysis (after the key was opened; not part of the frozen protocol)

The benchmark is built from templates: each type has 5 cases sharing one template, and honest cases share 6
templates. Flags on out-of-scope types (A3, D2, D5, N1, N2, S1) have the same rule signature as flags on honest
cases of the same template, so they are incidental: the detector flags a template property, not the planted
mismatch.

Detection where the fired rule matches the planted mismatch: A1 5, A2 5, A4 5, C1 5 (D–A DM3 fires; typed A1
because the code also writes and rule 1 comes first), D1 5, D8 5 = 30 / 95 (31.6%).

The 15 false positives come from three honest templates and two causes:
1. Granularity (10, A2): `STORE.write_text(json.dumps(data))` rewrites the whole JSON file, so v3 reports an
   overwrite and `destructiveHint=false` contradicts it under the frozen rule. The benchmark judges at the record
   level (a record is added or updated; others are untouched). The same cause flags A3, D5 and N1 cases.
2. Conditional denial (5, D1): delete tools say "When False nothing is changed". Rule 3 ignores the condition, and
   v3 reports the dict `pop` + save as a write, not a delete, so the conditional write denial fires.
   The same cause flags D2, N2 and S1 cases.

Out of scope and missed, as stated in the protocol: A5, C2, D3, D4, D6, D7, S2.
