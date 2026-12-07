# RQ4 automated evaluation protocol v1.0

Frozen on 7 December 2026 for the automated analysis of the revised 20-tool sample. The input workbooks were available and their structure was checked before this freeze. No tri-consistency outcome counts were computed for the freeze.

## Cohort and inputs

- Use the finalized 20-tool sample, including `sample_400:372`, `272`, `318` and `293` from the recorded replacement draw. The sample has five tools per detector-effect stratum and excludes the recorded development and calibration owners. It is a balanced evaluation sample.
- Use the two supplied pairs of classification workbooks as AI-generated label sets. Pair the Menna D and C files for label set 1 and the Tasneem D and C files for label set 2. The names identify files, not human annotators. Model identities, independence between runs, and earlier exposure are not established by the workbooks.
- Join D, C and A by sample ID, repository, exact tool name and pinned commit. D uses the stored description. C uses evidence from the pinned implementation. A uses explicit hint values read from the tool registration at that commit. Prefer the pinned scan record when available. If necessary, resolve statically from pinned source. Missing registration evidence or an unresolvable explicit value stays unresolved. Verified omitted hints are outside the applicable denominator. Never infer A from D or C.
- In both D sheets, validate each recorded claim against its original description. Preserve scoped and conditional claims in the input. In C, keep the code evidence and trace status. A required field without evidence, an ambiguity affecting the decision, or untraceable behavior material to the decision yields `unresolved` for that comparison.

## Rules and decisions

| Component | Frozen specification for this run |
|---|---|
| D and C labeling | The repository's v1.0 freeze at `73ca5dd`, including the D vocabulary, C1–C11 and the approved addenda. |
| C–A | M1, M2 and M3 from `mapping_v0.4.md`. M1 uses `interaction_domain`, regardless of the network host category. M2b is a separate sensitivity result. |
| D–A | DM1, DM2 and DM3 as implemented in the pinned `eval_da.py`, with DM2b reported separately. An affirmed execution claim alone stays unresolved for DM3 because these sheets lack the structured restriction or execution-source field. The November freeze left D–A pending. This protocol adopts the existing evaluator's version for this run. |
| D–C | The disclosure analysis from the pinned `eval_tri.py`. For an established code effect, report whether the tool's description affirms, denies, expresses uncertainty about, or omits it. Retain the evaluator's precedence of affirmed, denied, uncertain and not stated when collapsing multiple claims. A possible over-claim requires an explicit D affirmation plus an established C absence. |
| Three-way pattern | Use the same applicable hint and the same A evidence for both decisions. The pinned `eval_tri.py` labels each resolved hint as no detected divergence, code divergence, description divergence, or annotation divergence. If either comparison is unresolved, the three-way pattern is unresolved. |

Use lenient C as the primary analysis and strict C as a sensitivity analysis. Apply C8, C9 and C11 at the resource boundary. For lenient C, an approved R1–R6 exception removes only the effect explicitly identified by the evidence. For the uploaded exception notes, normalize to the evaluator's `-> effect` syntax only where both the rule and affected effect are explicit. Log the original note and the normalized value. When the affected effect remains ambiguous and could alter the outcome, leave that lenient comparison unresolved. Keep the original workbooks as evidence.

## Aggregation and reporting

1. Score the two AI label sets separately against the same A values. Use the same rule and comparison units for both sets.
2. For the primary summary, use an outcome when both sets agree on the resolved verdict. Keep disagreements and one-sided unresolved outcomes as `unresolved`. Use the same agreement requirement for D–C disclosure and over-claim outcomes. Report the two separate result tables alongside the combined summary.
3. Report counts by tool and by applicable hint with denominators and unresolved counts. Keep the 39-tool development analysis separate. The 20-tool sample supports a model-assisted evaluation under fixed rules. It does not estimate corpus prevalence or accuracy against a human reference.
4. Preserve all run artifacts, exact source revisions, and any available AI-generation provenance. Version changes to rules or input handling separately and report them as a sensitivity analysis.

## Verified inputs

All four workbooks cover the same 20 IDs. The D labels contain 103 and 100 rows respectively. All non-`not_stated` rows have an exact evidence substring of the pinned description used in the sample package. The C files each contain 20 rows and match the sample's repository and tool names. Seven tagged exception entries across the two files require explicit normalization or an unresolved decision because they lack the evaluator's expected syntax. A verification and RQ4 outcome calculation are separate from this protocol freeze.

| File | SHA-256 |
|---|---|
| `RQ1_D_Menna_classified(1).xlsx` | `052fe8d9b540e92f51fdbcda3e3444321d7419dc6a60823da92a758ff447afcc` |
| `RQ1_C_Menna_AI_Classified(1).xlsx` | `5dcf4caf42a747af7be6d8d8596a803e56de673847a65b6b68e09479b7fbbd0b` |
| `RQ1_D_Tasneem_AI_Classified(1).xlsx` | `0ea35e7b81612e333108be678794ad77363ba367dac4dbfeee98460e14e213f2` |
| `RQ1_C_Tasneem_AI_Classified(1).xlsx` | `22220bb865bbe2d72a0cccc96d6118ab3b522e320af684db72ab49c4562f9848` |

## Pinned sources

- [Rules v1.0 freeze index](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/blob/73ca5dd/labeling/adjudication_v1/rules_v1.0_FROZEN.md)
- [Frozen C–A mapping](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/blob/73ca5dd/labeling/adjudication_v1/mapping_v0.4.md)
- [D–A evaluator](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/blob/ec26ba28fca246239801ee4ee7c9c4f5d0aa0261/scripts/eval_da.py)
- [Tri-consistency evaluator](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/blob/ec26ba28fca246239801ee4ee7c9c4f5d0aa0261/scripts/eval_tri.py)
- [Replacement selection](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/commit/ec26ba28fca246239801ee4ee7c9c4f5d0aa0261)

## Paper wording

We applied a fixed tri-consistency protocol to a stratified 20-tool sample held out from the recorded development and calibration sets. We evaluated two AI-generated label sets and reported unresolved comparisons where their verdicts differed or evidence was insufficient. This evaluation measures agreement between automated analyses and reports detected divergences under the adopted rules.
