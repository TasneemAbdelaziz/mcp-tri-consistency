# Large-scale tri-consistency, source-code-first (500-tool simple random sample)

Protocol: `labeling/tri_sample500_v1/PROTOCOL.md`. D is extracted by the frozen prompt DA v0.2 (model); A and C come
from the same pinned commit (scan v3); detector v3 frozen. Results describe automated analyses under fixed rules.

Population: 20,662 tools in 1,575 repositories (excluded before sampling: {'owner used in another sample': 4559, 'duplicate registration': 15}).
Sample: 500 tools from 347 repositories. Model outputs valid 500, invalid 0, missing 0.

## Three-way pattern per (tool, hint), lenient C

| hint | pairs | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 348 | 310 | 25 | 4 | 1 | 8 |
| `destructiveHint=false` | 130 | 63 | 5 | 38 | 12 | 12 |
| `openWorldHint=false` | 220 | 196 | 12 | 0 | 0 | 12 |
| all hints | 698 | 569 | 42 | 42 | 13 | 32 |

## Three-way pattern, strict C (sensitivity)

| hint | pairs | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 348 | 292 | 43 | 4 | 1 | 8 |
| `destructiveHint=false` | 130 | 59 | 9 | 35 | 15 | 12 |
| `openWorldHint=false` | 220 | 196 | 12 | 0 | 0 | 12 |
| all hints | 698 | 547 | 64 | 39 | 16 | 32 |

## Tool level (each tool once, most severe pattern)

| pattern | tools | share (Wilson 95% CI) | repository-clustered 95% CI |
|---|---|---|---|
| annotation diverges | 13 | 2.6% (2–4%) | 1.2–4.3% |
| code diverges | 41 | 8.2% (6–11%) | 4.8–12.0% |
| description diverges | 41 | 8.2% (6–11%) | 5.7–11.1% |
| unresolved | 29 | 5.8% (4–8%) | 3.8–8.0% |
| consistent | 376 | 75.2% (71–79%) | 70.3–80.1% |

Tools with a resolved disagreement: 95; the code diverges in 41, the description in 41, the annotation in 13.

## Unresolved pairs by cause

- description unresolved (destructiveHint=false): 12
- description unresolved (openWorldHint=false): 12
- description unresolved (readOnlyHint=true): 8

## Pairwise decisions

| comparison | hint | pairs | contradiction | no contradiction | unresolved |
|---|---|---|---|---|---|
| C–A | `readOnlyHint=true` | 348 | 27 | 321 | 0 |
| C–A | `destructiveHint=false` | 130 | 19 | 111 | 0 |
| C–A | `openWorldHint=false` | 220 | 12 | 208 | 0 |
| D–A | `readOnlyHint=true` | 348 | 5 | 335 | 8 |
| D–A | `destructiveHint=false` | 130 | 50 | 68 | 12 |
| D–A | `openWorldHint=false` | 220 | 0 | 208 | 12 |

## Disclosure of the detector's effects (lenient)

| effect in the code | tools | described | uncertain | not mentioned | denied |
|---|---|---|---|---|---|
| write | 70 | 36 | 2 | 22 | 10 |
| delete | 21 | 3 | 0 | 16 | 2 |
| execute | 9 | 0 | 3 | 6 | 0 |
| network | 122 | 7 | 29 | 85 | 1 |
| all effects | 222 | 46 | 34 | 129 | 13 |

Over-claims (description affirms an effect the detector does not find): delete 13, execute 4, network 11, write 79.
