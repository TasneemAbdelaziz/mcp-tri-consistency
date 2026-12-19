# Independent replication: second 500-tool simple random sample (seed 2032)

Protocol: `labeling/cd_v1/PROTOCOL.md` (analysis of `labeling/tri_sample500_v1/PROTOCOL.md`). D is extracted by the frozen prompt DA v0.2 (model); A and C come
from the same pinned commit (scan v3); detector v3 frozen. Results describe automated analyses under fixed rules.

Population: 10,103 tools in 1,228 repositories (excluded before sampling: {'owner used in another sample': 4559, 'duplicate registration': 15, 'repository of the first 500-tool sample': 10559}).
Sample: 500 tools from 349 repositories. Model outputs valid 500, invalid 0, missing 0.

## Three-way pattern per (tool, hint), lenient C

| hint | pairs | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 332 | 294 | 24 | 4 | 1 | 9 |
| `destructiveHint=false` | 136 | 70 | 7 | 36 | 10 | 13 |
| `openWorldHint=false` | 266 | 229 | 20 | 0 | 0 | 17 |
| all hints | 734 | 593 | 51 | 40 | 11 | 39 |

## Three-way pattern, strict C (sensitivity)

| hint | pairs | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 332 | 289 | 29 | 3 | 2 | 9 |
| `destructiveHint=false` | 136 | 70 | 7 | 34 | 12 | 13 |
| `openWorldHint=false` | 266 | 229 | 20 | 0 | 0 | 17 |
| all hints | 734 | 588 | 56 | 37 | 14 | 39 |

## Tool level (each tool once, most severe pattern)

| pattern | tools | share (Wilson 95% CI) | repository-clustered 95% CI |
|---|---|---|---|
| annotation diverges | 11 | 2.2% (1–4%) | 1.0–3.6% |
| code diverges | 46 | 9.2% (7–12%) | 6.3–12.3% |
| description diverges | 39 | 7.8% (6–10%) | 5.4–10.6% |
| unresolved | 33 | 6.6% (5–9%) | 4.5–8.8% |
| consistent | 371 | 74.2% (70–78%) | 70.0–78.6% |

Tools with a resolved disagreement: 96; the code diverges in 46, the description in 39, the annotation in 11.

## Unresolved pairs by cause

- description unresolved (openWorldHint=false): 17
- description unresolved (destructiveHint=false): 13
- description unresolved (readOnlyHint=true): 9

## Pairwise decisions

| comparison | hint | pairs | contradiction | no contradiction | unresolved |
|---|---|---|---|---|---|
| C–A | `readOnlyHint=true` | 332 | 28 | 304 | 0 |
| C–A | `destructiveHint=false` | 136 | 18 | 118 | 0 |
| C–A | `openWorldHint=false` | 266 | 22 | 244 | 0 |
| D–A | `readOnlyHint=true` | 332 | 5 | 318 | 9 |
| D–A | `destructiveHint=false` | 136 | 46 | 77 | 13 |
| D–A | `openWorldHint=false` | 266 | 0 | 249 | 17 |

## Disclosure of the detector's effects (lenient)

| effect in the code | tools | described | uncertain | not mentioned | denied |
|---|---|---|---|---|---|
| write | 71 | 32 | 2 | 33 | 4 |
| delete | 13 | 3 | 0 | 8 | 2 |
| execute | 15 | 2 | 0 | 13 | 0 |
| network | 93 | 5 | 16 | 71 | 1 |
| all effects | 192 | 42 | 18 | 125 | 7 |

Over-claims (description affirms an effect the detector does not find): delete 14, execute 8, network 19, write 101.
