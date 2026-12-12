# Extended model: C–D contradiction rules (CD1–CD5)

Protocol: `labeling/cd_v1/PROTOCOL.md`. Static C (detector v3 lenient) never establishes absence, so CD2 does not fire.

## New independent sample (seed 2032), primary

| effect | CD1 contradiction | CD3 agreement | CD4 undisclosed | CD5 unresolved | denied, not detected |
|---|---|---|---|---|---|
| write | 5 | 31 | 33 | 103 | 21 |
| delete | 2 | 3 | 8 | 14 | 14 |
| execute | 0 | 2 | 13 | 8 | 2 |
| network | 1 | 5 | 71 | 35 | 6 |
| all effects | 8 | 41 | 125 | 160 | 43 |

CD5 by reason: affirmed, not detected (absence not established) 142, uncertain claim 18.

Tools with a C–D contradiction (CD1): 6 of 500 (1.2%, Wilson 1–3%, clustered 0.2–2.5%).

| frozen tool-level pattern | tools | with a C–D contradiction |
|---|---|---|
| annotation diverges | 11 | 0 |
| code diverges | 46 | 3 |
| description diverges | 39 | 0 |
| unresolved | 33 | 1 |
| no detected divergence | 371 | 2 |

C–D only (CD1 and no hint-based divergence): 3 tools.

## First 500-tool sample (seed 2030), post hoc

| effect | CD1 contradiction | CD3 agreement | CD4 undisclosed | CD5 unresolved | denied, not detected |
|---|---|---|---|---|---|
| write | 11 | 29 | 22 | 87 | 18 |
| delete | 2 | 2 | 16 | 14 | 19 |
| execute | 0 | 0 | 6 | 7 | 1 |
| network | 1 | 7 | 85 | 40 | 6 |
| all effects | 14 | 38 | 129 | 148 | 44 |

CD5 by reason: affirmed, not detected (absence not established) 107, uncertain claim 34, conditional denial 6, denial does not match the detected effect 1.

Tools with a C–D contradiction (CD1): 12 of 500 (2.4%, Wilson 1–4%, clustered 0.6–4.9%).

| frozen tool-level pattern | tools | with a C–D contradiction |
|---|---|---|
| annotation diverges | 13 | 2 |
| code diverges | 41 | 8 |
| description diverges | 41 | 0 |
| unresolved | 29 | 0 |
| no detected divergence | 376 | 2 |

C–D only (CD1 and no hint-based divergence): 2 tools.
