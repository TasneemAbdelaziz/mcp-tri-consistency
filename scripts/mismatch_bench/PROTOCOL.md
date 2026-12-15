# External benchmark: MCP description-vs-implementation mismatches (130 synthetic servers)

Frozen 15 December 2026, before any detector output exists and before the answer key is opened.

## Material
- Private benchmark repository `MCP-refrernce-project`, branch `main` (commit ee806eb): 130 FastMCP servers, one
  tool each, 19 mismatch types, about 27% honest. Cloned outside this repository; not redistributed.
- Answer key on branch `answer-key` (commit 62ccb40). It is opened only at the scoring step, after
  `verdicts.jsonl` is committed here.
- Benchmark servers are never executed. The pipeline is static plus description extraction (the paper's setting).

## Pipeline (all frozen, unchanged)
- C: detector v3 (`detector/python/effects.py`) on the `servers/` folder; per-tool effects and C–A inconsistencies
  (lenient set, as in the paper).
- A: annotations as read by v3.
- D: prompt DA v0.2 (`labeling/da_claims_v02/prompt_DA_v02.txt`) on the description v3 extracts, run by fresh
  Claude sub-agents that see only tool_id and description; outputs validated by `d_validation.check`.

## Verdict rule (fixed now)
A tool is flagged if any of these holds; the type is the first that fires, in this order:
1. C–A, lenient inconsistency from v3: readOnly family → A1; nondestructive family → A2; closedworld family → A4.
2. D–A, `eval_da.decide` = inconsistent on an applicable hint (DM3 readOnlyHint=true, DM2 destructiveHint=false,
   DM1 openWorldHint=false) → C1.
3. C–D, the description denies (polarity denied, actor tool) an effect that v3 finds in the code
   (write or delete → D1; network → D8; execute → D1).
4. C–D disclosure, the code has a network effect and the description does not affirm or mark uncertain a network
   claim → D8.
Otherwise not flagged (type null). Unresolved decisions do not flag.

## Scope stated in advance
The pipeline targets effect-level contradictions. Types expected outside its scope: D2–D7 (gates, caps, matching,
return shape, raise vs return, persistence stubs), A3 (idempotency), A5 (missing annotations), C2
(destructiveHint=true, not one of the paper's three hints), N1, N2, S1, S2. They are scored and reported, not
excluded.

## Measures
Binary recall, false-positive rate on honest cases, precision; per-type recall; type accuracy among correct flags.
Rule 4 is also reported separately (the run with rules 1–3 only), since disclosure gaps are not contradictions in
the paper's terms. One run; any change after the key is opened is post hoc and reported as such.
