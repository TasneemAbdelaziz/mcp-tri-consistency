# Third independent sample (sample c, 1,000 tools) — frozen protocol

Frozen on 10 December 2026, **before** the sample is drawn and before any output exists.
Script: `scripts/tri_sample_c.py` (build, validate, analyse), committed together with this file.
Nothing here changes after outputs are seen; any change is a new, separately reported version.

**Why.** Enlarge the tri-consistency evidence with a larger sample from repositories not yet studied.
Sample c is a prespecified replication. Every earlier result (rules v1.0, evaluators, samples a and b,
their follow-ups and the extended C–D model) stays unchanged.

## Population and design

- Population: as in `labeling/tri_sample500_v1/PROTOCOL.md` (scan v3; A, D, C and an applicable hint;
  same owner exclusions), minus **every repository of sample a** (`labeling/tri_sample500_v1`) **and of
  sample b** (`labeling/cd_v1/sample_b`). Before drawing: 5,124 tools in 879 repositories qualify.
- Design: simple random sample of 1,000 tools without replacement, seed 2033; 20 batches of 50.
- Clustered bootstrap as before (2,000 resamples by repository, seed 2033); Wilson intervals.

## Inputs, frozen components

- C and A: detector v3 (`da1eab9`, k = 3), scan v3 at the pinned commits; lenient C primary, strict C sensitivity.
- D: frozen prompt DA v0.2 (schema 2.1), fresh Claude Opus 5.5 sub-agents that see only `tool_id` and
  description, one batch each; outputs validated (schema, exact evidence) and never edited or rerun;
  invalid or missing outputs count as unresolved D. Labels are model-generated.
- Rules: frozen D–A evaluator, rules v1.0, tool-level severity order, and the C–D rules CD1–CD5 of
  `labeling/cd_v1/PROTOCOL.md`, all unchanged.

## Measures

- The frozen 500-tool analysis repeated unchanged on sample c (`data/results/rq_tri_sample_c.md`).
- C–D verdicts on sample c and a side-by-side table of the tool-level patterns and CD1 shares of samples a,
  b and c (`data/results/rq_tri_samples_abc.md`). The samples are reported separately, not pooled, because
  each comes from a different population (earlier samples' repositories removed).
- Replication criterion (descriptive, stated in advance): the ordering of the three divergence types and
  whether each share of c lies within the Wilson interval of sample a. Differences are reported as found.

## Not done

- No evidence-based disagreement analysis, coverage-aware variants or depth sensitivity on sample c.
