# Extended model: C–D contradiction rules, tested on a new independent sample — frozen protocol

Frozen on 8 December 2026, **before** the new sample is drawn and before any C–D verdict is computed.
Script: `scripts/cd_extended.py` (build, validate, analyse), committed together with this file.
Nothing here changes after outputs are seen; any change is a new, separately reported version.

**Why.** The frozen model decides contradictions for C–A and D–A only and reports C–D as disclosure.
The extended model adds explicit C–D contradiction rules. It is a separate, versioned extension: every
earlier result (rules v1.0, evaluators, the 500-tool analysis and its follow-ups) stays unchanged.
The rules were written after the 500-tool results were seen, so their primary test is a **new independent
sample**. Their application to the first 500-tool sample is reported as post hoc.

## C–D rules (per tool and effect e ∈ {write, delete, execute, network})

D: claims of prompt DA v0.2 (schema 2.1) with actor `tool` or null. A claim with a non-null `condition`
is *conditional*. C: lenient effects of frozen detector v3 (kinds in the lenient drop removed).

A denial **matches** the detected effects when:
- write, denied mode null, unknown or additive → any detected write;
- write, denied mode modifying or overwrite → a detected write with mode modifying or overwrite;
- network, denied domain open → a detected network effect with world open; otherwise any detected network effect;
- delete, execute → any detected effect of the category.

| Rule | Condition | Verdict |
|---|---|---|
| CD1 | D denies e unconditionally, and the denial matches a detected effect | **contradiction** |
| CD2 | D affirms e, and the absence of e is established in C | **contradiction** |
| CD3 | D affirms e, and C detects e | agreement |
| CD4 | D does not state e, and C detects e | undisclosed |
| CD5 | D states e as uncertain, or denies e conditionally, or the denial does not match, while C detects e; or D affirms e and C does not detect e | unresolved |
| – | D denies e, and C detects no e | no contradiction detected |

**CD2 under static analysis.** A static detector with bounded reachability does not establish absence
(post-hoc result: the detector finds 36 of 115 writes that descriptions affirm). In the static model,
CD2 therefore never fires; such pairs fall under CD5 and are counted as "affirmed, not detected".

## Measures

- Per effect: CD1, CD3, CD4, CD5 and "no contradiction detected" counts; CD1 per denial type.
- Tool level: tools with at least one CD1 contradiction (Wilson and repository-clustered intervals).
- Extended tri-consistency: cross-tabulation of the frozen tool-level pattern (C–A/D–A, severity order)
  with the C–D verdict; tools with a C–D contradiction and no hint-based divergence ("C–D only").
- On the new sample, the frozen 500-tool analysis (three-way patterns, tool level, disclosure) is also
  repeated unchanged, as an independent replication.

## New independent sample

- Population: as in `labeling/tri_sample500_v1/PROTOCOL.md` (scan v3; A, D, C and an applicable hint;
  same owner exclusions), minus **every repository of the first 500-tool sample**.
- Design: simple random sample of 500 tools without replacement, seed 2032; clustered bootstrap as before
  (2,000 resamples, seed 2032).
- D: frozen prompt DA v0.2, fresh Claude Opus 5.5 sub-agents that see only `tool_id` and description;
  outputs validated (schema, exact evidence) and never edited; invalid outputs count as unresolved D.
