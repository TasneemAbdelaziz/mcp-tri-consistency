# Post-hoc analyses of the 500-tool source-code-first sample

Defined after the frozen results (`rq_tri_sample500.md`) were seen; not part of the frozen protocol.
Inputs unchanged: frozen model outputs (prompt DA v0.2) and the v3 scan (lenient effects).

## 1. Description-witnessed detection

Tools whose description affirms an effect of the tool (model claim), by what detector v3 finds in the code.

| effect affirmed by the description | tools | detector finds the effect | no effect at all | network access only | other effects only |
|---|---|---|---|---|---|
| write | 115 | 36 (24–40%) | 59 | 13 | 7 |
| delete | 16 | 3 (7–43%) | 6 | 1 | 6 |
| execute | 4 | 0 (0–49%) | 2 | 0 | 2 |
| network | 18 | 7 (20–61%) | 8 | 0 | 3 |

## 2. Detector effects behind 'description diverges' pairs of `destructiveHint=false`

Pairs: 38.

- detector finds no effect at all: 24
- detector finds network access only: 7
- detector finds an additive write only: 4
- detector finds other effects only (read, execute): 3
