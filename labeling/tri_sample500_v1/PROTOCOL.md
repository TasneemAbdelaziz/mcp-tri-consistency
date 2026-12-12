# Large-scale tri-consistency, source-code-first: frozen protocol (500-tool probability sample)

Frozen on 8 December 2026, **before** any model output of this round exists.
Scripts: `scripts/tri_sample500.py` (build, validate, analyse), committed together with this file.
Nothing here changes after outputs are seen; any change is a new, separately reported version.

## Population and sample

- Frame: the RQ2 corpus (5,000 repositories at pinned commits), detector v3 scan (`data/results/scan_v3`).
- Population: tool registrations with all three artifacts from the same commit:
  - A: at least one explicit hint (true or false);
  - D: a literal description at the registration (or the FastMCP docstring), as recorded by the detector;
  - C: a handler resolved by the detector;
  - and at least one applicable restrictive hint (`readOnlyHint=true`; `destructiveHint=false` without
    `readOnlyHint=true`; `openWorldHint=false`).
- Excluded before sampling: repositories of owners in the development, evaluation, calibration and
  tri-consistency samples, all mutation host sets, and the description-mutation hosts (they serve other
  results). Exact registration duplicates (same repository, file, line) count once.
- Design: simple random sample without replacement of **500 tools**, seed 2030. Every tool has the same
  inclusion probability, so tool-level proportions need no weights.
- Clustering: tools of one repository are correlated. Intervals use a repository-clustered percentile
  bootstrap (2,000 resamples of the sampled repositories, seed 2030), next to Wilson intervals.

## Artifacts

- D: claims from the frozen prompt DA v0.2 (schema 2.1), run by fresh Claude Opus 5.5 sub-agents that see
  only `tool_id` and description (no name, server, annotation, code or detector output). Outputs are
  validated (schema, exact evidence) and never edited. Invalid outputs count as unresolved D.
- A: the explicit hints of the registration at the pinned commit.
- C: frozen detector v3, lenient findings (strict as sensitivity).

## Decisions and measures (frozen evaluators and rules, unchanged)

- D–A: `eval_da.decide` (DM3 readOnly, DM2 nondestructive, DM1 closed world) on the model claims.
  DM2 is not applied to tools with `readOnlyHint=true`, as in the other RQ4 analyses.
- C–A: inconsistent when a lenient finding of the hint's family exists, otherwise no contradiction.
- Three-way pattern per (tool, applicable hint): consistent, code diverges, description diverges,
  annotation diverges (code and description agree against the annotation), unresolved.
- Reported: counts per hint and overall; tool-level shares (a tool counts once, with its most severe
  pattern: annotation diverges > code diverges > description diverges > unresolved > consistent) with
  Wilson and clustered intervals; pairwise C–A and D–A decisions; C–D disclosure of the detector's lenient
  effects (described, uncertain, not mentioned, denied) and over-claims; unresolved counts by cause.
- Interpretation: D is model-extracted. The extractor was evaluated on the development set (Table XIX)
  and by description mutation testing (Table XX). The results describe automated analyses under fixed
  rules, kept separate from the development, independent and registry-first results.
