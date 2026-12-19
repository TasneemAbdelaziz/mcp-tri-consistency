# Evidence-based disagreement analysis of the 500-tool sample (post hoc)

Protocol: `labeling/disagreement_v1/PROTOCOL.md`. One AI code analyst per tool (Claude Opus 5.5, blind to
description, annotation, detector output and group); evidence checked mechanically against the pinned code.

Analyst outputs: 71 of 71 tools; schema problems 0; effects {'valid': 257, 'dropped (evidence not found)': 0}.
Description check: 47 of 47 valid.

## Causes of the 42 description-diverges pairs

| cause | `destructiveHint` | `readOnlyHint` | all |
|---|---|---|---|
| description contradiction confirmed by code | 1 | 2 | 3 |
| incorrect description extraction | 1 | 0 | 1 |
| missing sink in the detector catalog | 9 | 0 | 9 |
| call-depth limitation | 6 | 0 | 6 |
| unresolved function call | 3 | 1 | 4 |
| remote-service effect not recognized | 16 | 1 | 17 |
| insufficient evidence | 2 | 0 | 2 |

## Causes of the 42 description-diverges pairs (sensitivity: SDK-method evidence ignored)

| cause | `destructiveHint` | `readOnlyHint` | all |
|---|---|---|---|
| description contradiction confirmed by code | 4 | 2 | 6 |
| incorrect description extraction | 1 | 0 | 1 |
| missing sink in the detector catalog | 9 | 0 | 9 |
| call-depth limitation | 6 | 0 | 6 |
| unresolved function call | 3 | 1 | 4 |
| remote-service effect not recognized | 12 | 1 | 13 |
| insufficient evidence | 3 | 0 | 3 |

Description check answers (primary and annotation-diverges pairs): {'yes': 44, 'unclear': 2, 'no': 1}.

## Control groups

| pattern (v3, frozen) | pairs | analyst reports a violating effect | of which in v3 lenient findings' category | trace incomplete |
|---|---|---|---|---|
| code diverges | 10 | 9 (60–98%) | 9 | 4 |
| annotation diverges | 5 | 5 (57–100%) | 5 | 2 |
| consistent | 15 | 4 (11–52%) | 0 | 4 |

## In-memory-only and remote effects reported by the analyst (all tools)

- write/delete targets: {'remote_http': 24, 'in_memory': 30, 'local_fs': 54, 'local_db': 45, 'os_state': 4, 'remote_sdk': 11, 'other': 5}
