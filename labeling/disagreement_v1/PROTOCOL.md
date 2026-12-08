# Evidence-based disagreement analysis of the 500-tool sample: frozen protocol

Frozen on 8 December 2026, **before** any analyst output, coverage-aware recomputation or depth run exists.
Scripts: `scripts/disagreement.py` (build, validate, classify, coverage) and `scripts/depth_sensitivity.py`
(mutation, sample), committed together with this file and the two prompts.

**Status.** Every analysis here is a *follow-up defined after* the frozen 500-tool results
(`data/results/rq_tri_sample500.md`) and the post-hoc analysis (`rq_tri_sample500_posthoc.md`) were seen.
The paper reports them as post hoc. Nothing here changes after outputs are seen; any change is a new,
separately reported version.

**Preserved unchanged.** Detector v3 (`da1eab9`), sink catalogs, labeling rules v1.0, prompt DA v0.2, schema
2.1, the D–A evaluator, the 500-tool protocol (`labeling/tri_sample500_v1/PROTOCOL.md`), its inputs, model
outputs and results. No case is excluded or relabeled to reproduce an earlier conclusion. Failed or
inconclusive outcomes are reported.

## Part 1. Evidence-based disagreement analysis (independent AI-assisted code analysis)

### Cases (unit: pair of a tool and an applicable hint, lenient C, from the frozen 500-tool analysis)

- **Primary:** all 42 pairs with the pattern *description diverges* (38 `destructiveHint=false`, 4 `readOnlyHint=true`).
- **Control** (seed 2031, simple random draws without replacement, fixed before any output):
  10 *code diverges* pairs, 5 *annotation diverges* pairs, 15 *consistent* pairs (no detected divergence).
- Cases get opaque ids (`c01`…) in a shuffled order (seed 2031). The analysts do not know the group.

### Analyst

- Fresh Claude Opus 5.5 sub-agents with the frozen prompt `prompt_code_analyst.txt`.
- Input per case: the local source tree of the repository at the pinned commit (scan v3 SHA), the tool name and
  the registration file and line. **Not given:** description, annotation, hint, detector output, group, any label.
- Effects must rest on executable code lines. Tool names, function names inside the repository, docstrings,
  comments and descriptions are not evidence. A call into a third-party client library counts as evidence of
  a remote effect only through the library method actually called (signal `sdk_method`), reported separately.
- Output per case (one JSON object): trace status (complete or incomplete, with reasons) and a list of effects,
  each with category, write mode, target, interaction domain, call chain, depth from the handler, call kinds
  along the chain, signal, and evidence (file, line, exact code).

### Validation (mechanical, `validate`)

- JSON parses; fields and values as in the prompt; `case_id` copied.
- **Evidence check:** the evidence code (whitespace-normalized) occurs in the pinned file within ±2 lines of the
  stated line. Effects with failed evidence are dropped and counted. Outputs are never edited.

### Description check (D side)

- A separate fresh sub-agent with `prompt_d_check.txt` sees only the description and the claims behind the
  D–A contradiction (effect, mode, evidence span). It answers whether the description states that the tool
  itself performs that effect: yes, no, unclear. It sees no code, annotation or analyst output.
- Applied to the 42 primary pairs and the 5 annotation-diverges control pairs.

### Cause of a description-diverges pair (rules applied in order, `classify`)

"Violating effect" (as in the C–A rules) = for `destructiveHint=false`: delete, or write with mode modifying or
overwrite; for `readOnlyHint=true`: write, delete or execute; for `openWorldHint=false`: network with world open.
Targets `in_memory` are reported separately and do not count.

1. D check = no → **incorrect description extraction**.
2. At least one violating effect with valid evidence exists:
   - every violating effect has target `remote_http` or `remote_sdk` → **remote-service effect not recognized**;
   - else every local violating effect has depth > 3 → **call-depth limitation**;
   - else every local violating effect within depth 3 has `dynamic_dispatch`, `injected_object` or `callback`
     among its call kinds → **unresolved function call**;
   - else → **missing sink in the detector catalog**.
3. No violating effect, trace complete → **description contradiction confirmed by code** (D check yes or unclear).
4. No violating effect, trace incomplete → **insufficient evidence**.

Sensitivity: rule 2 without effects whose only signal is `sdk_method`.

### Control measures

- *Code diverges* and *annotation diverges*: the analyst reports a violating effect (agreement with v3).
- *Consistent*: the analyst reports a violating effect that v3 did not flag (undetected effects among
  "no detected divergence"), with a Wilson interval.
- In-memory-only effects are reported separately.

Limitations stated in the paper: one AI analyst per case; correctness rests on the mechanical evidence check,
not on a human reference; agreement with v3 is not accuracy.

## Part 2. Coverage-aware sensitivity of the three-way patterns (mechanical, `coverage`)

Evaluator version CA (separate from the frozen evaluator). The C state of a pair is *contradiction*,
*no contradiction detected* or *insufficient coverage* (unresolved):

- **CA-1:** a v3 review record of the hint's family → insufficient coverage.
- **CA-2:** CA-1, plus a handler with no detected effect of any category (after the lenient drop) → insufficient coverage.
- **CA-3:** CA-2, plus, for `readOnlyHint` and `destructiveHint`, a handler whose only detected effect is network access → insufficient coverage.

Reported for each variant: patterns per hint, tool-level shares with the frozen severity order, and
**non-exclusive** tool-level counts (a tool counts under every pattern present in any of its pairs).
The label "consistent" is reported as "no detected divergence".

## Part 3. Call-depth sensitivity (`depth_sensitivity.py`)

Detector v3 unchanged, run with its existing `--k` option, k = 1, 3, 5, 7.

- **Mutation:** final-holdout hosts (`data/tmp/mutation_work_final`, same host selection as the final run,
  `--per 15`), all positive and negative operators inline, the existing placements, and helper chains d1–d8.
  Reported per k: positive mutants killed by depth, false alarms on negative mutants, invalid mutants, and
  wall-clock time.
- **Sample:** the 347 repositories of the 500-tool sample at the pinned SHAs. Reported per k: lenient findings
  per hint among the 500 sampled tools, changes against k = 3 (scan v3), tools without a resolved handler,
  timeouts and wall-clock time. k = 3 must reproduce scan v3; differences are reported.

## Part 4. Detector v4

Not built in this protocol. If Parts 1–3 show a gap worth closing, v4 is a new version with its own freeze,
evaluated on a new holdout drawn after that freeze. v3 remains the baseline of every reported result.
