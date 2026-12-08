# Call-depth sensitivity of detector v3 (post hoc)

Protocol: `labeling/disagreement_v1/PROTOCOL.md`, Part 3. Detector v3 unchanged, run with `--k`.

## Mutation testing, final-holdout hosts

| k | clean hosts | inline | d1 | d2 | d3 | d4 | d5 | d6 | d7 | d8 | xmod | guard | alias | obj | objvar | false alarms | invalid | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 89 of 89 | 159/159 | 79/79 | 0/79 | 0/79 | 0/79 | 0/79 | 0/79 | 0/79 | 0/79 | 79/79 | 79/79 | 79/79 | 79/79 | 79/79 | 0/79 | 159 | 1329.0 |
| 3 | 89 of 89 | 159/159 | 79/79 | 79/79 | 79/79 | 0/79 | 0/79 | 0/79 | 0/79 | 0/79 | 79/79 | 79/79 | 79/79 | 79/79 | 79/79 | 0/79 | 159 | 1146.5 |
| 5 | 87 of 89 | 154/154 | 77/77 | 77/77 | 77/77 | 77/77 | 77/77 | 0/77 | 0/77 | 0/77 | 77/77 | 77/77 | 77/77 | 77/77 | 77/77 | 0/77 | 159 | 1316.9 |
| 7 | 87 of 89 | 154/154 | 77/77 | 77/77 | 77/77 | 77/77 | 77/77 | 77/77 | 77/77 | 0/77 | 77/77 | 77/77 | 77/77 | 77/77 | 77/77 | 0/77 | 159 | 1069.8 |

Summary:

| k | clean hosts | positive mutants killed | missed | false alarms | seconds |
|---|---|---|---|---|---|
| 1 | 89 of 89 | 633 of 1186 | 553 | 0 of 79 | 1329 |
| 3 | 89 of 89 | 791 of 1186 | 395 | 0 of 79 | 1146 |
| 5 | 87 of 89 | 924 of 1155 | 231 | 0 of 77 | 1317 |
| 7 | 87 of 89 | 1078 of 1155 | 77 | 0 of 77 | 1070 |
