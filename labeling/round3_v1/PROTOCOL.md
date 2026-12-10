# Round 3: human validation of the detector and the description extractor — frozen protocol

Frozen on 10 December 2026, **before** the tools are drawn and before any label or model output exists.
Script: `scripts/make_round3_100.py`, committed together with this file.
Nothing here changes after labels are seen; any change is a new, separately reported version.

**Why.** RQ1 rests on 18 independent human-labeled tools with 7 inconsistent cases. RQ4 at scale rests on
model-extracted descriptions. Round 3 labels 100 new tools by hand, code and description, to measure both
the frozen detector and the frozen extractor on real code. Every earlier result stays unchanged.

## Population and design

- Population: the tri-consistency population of `labeling/tri_sample500_v1/PROTOCOL.md` (scan v3; A, D, C and
  an applicable hint; owners of the development set, the evaluation set and validation set B excluded), minus
  the tools of samples a and b.
- Strata: applicable hint (`readOnlyHint=true`, `destructiveHint=false`, `openWorldHint=false`) × frozen
  detector v3 lenient finding for that hint (flagged / not flagged). Six strata, sizes 17, 17, 17, 17, 16, 16.
- Within a stratum: seeded shuffle (seed 2034), one tool per owner across the whole round; a tool is
  drawn at most once. The one-per-owner rule departs from simple random sampling; this is reported.
- Waves: each stratum is split in half; wave 1 (50 tools) is a complete stratified sample by itself.
  If wave 2 is not finished, wave 1 is reported alone, with that fact stated.

## Labels

- Two annotators (Tasneem, Menna) label every tool independently under the frozen rules v1.0
  (`labeling/adjudication_v1/rules_v1.0_FROZEN.md`, mapping, guide, D rules), with the round-2 sheets.
- Order and blindness: the D sheet first, from the description only; at least one day later the C sheet,
  from the code only. Annotators do not see annotations, detector output, the key file, model output or
  each other's sheets, and do not discuss the tools until both have finished a wave.
- Agreement is computed before adjudication (Cohen's kappa per effect for C; polarity per effect for D).
  Disagreements are adjudicated with a recorded reason; adjudicated labels are the reference.

## Model output (sealed)

- The frozen prompt DA v0.2 (schema 2.1) is run once on `model_inputs.jsonl` by fresh Claude Opus 5.5
  sub-agents that see only `tool_id` and description. The outputs are validated (schema, exact evidence),
  never edited or rerun, and committed **before** any human label exists. Annotators never open them.

## Measures

1. Detector v3 (lenient primary, strict sensitivity) against the adjudicated C labels mapped by rules v1.0,
   for the stratum hint of each tool:
   - precision_h = share of the flagged stratum that is truly inconsistent;
   - recall_h = N_f·p_f / (N_f·p_f + N_n·q_n), with N the stratum population sizes, p_f the precision and q_n
     the share of truly inconsistent tools in the not-flagged stratum; F1 from these;
   - pooled over hints with the same population weights; 95% intervals by stratified bootstrap
     (2,000 resamples, seed 2034). Raw counts are reported next to every estimate.
   - Tools not traced by the annotators (`could_not_trace = yes`) are reported and left out of the measure.
2. Extractor (prompt DA v0.2) against the adjudicated D labels: polarity agreement and kappa per effect;
   precision and recall of affirmed and of denied claims for write, delete, execute and network.
3. Three-way attribution: per (tool, hint), the automated pattern (detector + extractor, rules of the 500-tool
   protocol) against the pattern from the human labels; confusion matrix, with the agreement on
   "code / description / annotation diverges" reported separately.
4. Error causes: each detector and extractor error is assigned a cause from the error table of the paper,
   or a new cause, with the evidence line.

## Afterwards

- Detector v3 and prompt DA v0.2 stay frozen for this round. A fix found here becomes a new version
  (detector v4), tested on a new holdout not used in development; the v3 results stay as reported.
- Larger sample c (`labeling/tri_sample_c_v1`) is paused, not abandoned: drawn, no output produced.
