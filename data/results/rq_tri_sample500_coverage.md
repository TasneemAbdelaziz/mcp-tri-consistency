# Coverage-aware sensitivity of the 500-tool three-way patterns (post hoc)

Protocol: `labeling/disagreement_v1/PROTOCOL.md`, Part 2. Frozen inputs and evaluators unchanged;
only the C state of a pair without a lenient finding is reinterpreted. CA-0 = frozen analysis.

- CA-1: v3 review record of the hint's family -> insufficient coverage (unresolved).
- CA-2: CA-1 + handler without any detected effect -> unresolved.
- CA-3: CA-2 + readOnly/destructive handler whose only detected effect is network access -> unresolved.

## CA-0

| hint | pairs | no detected divergence | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 348 | 310 | 25 | 4 | 1 | 8 |
| `destructiveHint=false` | 130 | 63 | 5 | 38 | 12 | 12 |
| `openWorldHint=false` | 220 | 196 | 12 | 0 | 0 | 12 |
| all hints | 698 | 569 | 42 | 42 | 13 | 32 |

Tools: 500. Exclusive (severity order annotation > code > description > unresolved > none) and non-exclusive counts:

| pattern | exclusive | share | non-exclusive | share |
|---|---|---|---|---|
| annotation diverges | 13 | 2.6% | 13 | 2.6% |
| code diverges | 41 | 8.2% | 41 | 8.2% |
| description diverges | 41 | 8.2% | 42 | 8.4% |
| unresolved | 29 | 5.8% | 31 | 6.2% |
| no detected divergence | 376 | 75.2% | 441 | 88.2% |

## CA-1

| hint | pairs | no detected divergence | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 348 | 310 | 25 | 4 | 1 | 8 |
| `destructiveHint=false` | 130 | 63 | 5 | 38 | 12 | 12 |
| `openWorldHint=false` | 220 | 187 | 12 | 0 | 0 | 21 |
| all hints | 698 | 560 | 42 | 42 | 13 | 41 |

Tools: 500. Exclusive (severity order annotation > code > description > unresolved > none) and non-exclusive counts:

| pattern | exclusive | share | non-exclusive | share |
|---|---|---|---|---|
| annotation diverges | 13 | 2.6% | 13 | 2.6% |
| code diverges | 41 | 8.2% | 41 | 8.2% |
| description diverges | 41 | 8.2% | 42 | 8.4% |
| unresolved | 37 | 7.4% | 40 | 8.0% |
| no detected divergence | 368 | 73.6% | 439 | 87.8% |

## CA-2

| hint | pairs | no detected divergence | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 348 | 127 | 25 | 1 | 1 | 194 |
| `destructiveHint=false` | 130 | 23 | 5 | 14 | 12 | 76 |
| `openWorldHint=false` | 220 | 65 | 12 | 0 | 0 | 143 |
| all hints | 698 | 215 | 42 | 15 | 13 | 413 |

Tools: 500. Exclusive (severity order annotation > code > description > unresolved > none) and non-exclusive counts:

| pattern | exclusive | share | non-exclusive | share |
|---|---|---|---|---|
| annotation diverges | 13 | 2.6% | 13 | 2.6% |
| code diverges | 41 | 8.2% | 41 | 8.2% |
| description diverges | 14 | 2.8% | 15 | 3.0% |
| unresolved | 292 | 58.4% | 294 | 58.8% |
| no detected divergence | 140 | 28.0% | 185 | 37.0% |

## CA-3

| hint | pairs | no detected divergence | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 348 | 45 | 25 | 0 | 1 | 277 |
| `destructiveHint=false` | 130 | 18 | 5 | 7 | 12 | 88 |
| `openWorldHint=false` | 220 | 65 | 12 | 0 | 0 | 143 |
| all hints | 698 | 128 | 42 | 7 | 13 | 508 |

Tools: 500. Exclusive (severity order annotation > code > description > unresolved > none) and non-exclusive counts:

| pattern | exclusive | share | non-exclusive | share |
|---|---|---|---|---|
| annotation diverges | 13 | 2.6% | 13 | 2.6% |
| code diverges | 41 | 8.2% | 41 | 8.2% |
| description diverges | 7 | 1.4% | 7 | 1.4% |
| unresolved | 374 | 74.8% | 381 | 76.2% |
| no detected divergence | 65 | 13.0% | 98 | 19.6% |
