# Description extraction (frozen prompt DA v0.2) against the development-set reference

Criteria: `labeling/d_validation_v1/CRITERIA.md` (Part A) with the measures of `D_EXTRACTION_EVAL_CRITERIA.md`.
Model output: Claude Opus 5.5 sub-agents, frozen prompt DA v0.2, descriptions only (`labeling/d_validation_v1/A_outputs/`).
Valid outputs 40 of 40; invalid 0; missing 0 (invalid or missing count as no claims).
Sensitivity: the three tools whose earlier model labels were seen are excluded.
Reference: blind labels of both annotators; disagreements settled by consensus.
Tools scored: 37.


Units (tool, effect): 185.

## Basic extraction (positive = affirmed)

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| read | 20 | 0 | 3 | 14 | 1.00 (84–100%) | 0.87 (68–95%) | 0.93 |
| write | 10 | 0 | 0 | 27 | 1.00 (72–100%) | 1.00 (72–100%) | 1.00 |
| delete | 2 | 0 | 0 | 35 | 1.00 (34–100%) | 1.00 (34–100%) | 1.00 |
| execute | 2 | 0 | 1 | 34 | 1.00 (34–100%) | 0.67 (21–94%) | 0.80 |
| network | 2 | 0 | 1 | 34 | 1.00 (34–100%) | 0.67 (21–94%) | 0.80 |
| **all five (micro)** | 36 | 0 | 5 | 144 | 1.00 (90–100%) | 0.88 (74–95%) | 0.94 |
| **behavioral four (micro)** | 16 | 0 | 2 | 130 | 1.00 (81–100%) | 0.89 (67–97%) | 0.94 |

## Detailed extraction (affirmed with write mode / network world)

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| read | 20 | 0 | 3 | 14 | 1.00 (84–100%) | 0.87 (68–95%) | 0.93 |
| write | 10 | 0 | 0 | 27 | 1.00 (72–100%) | 1.00 (72–100%) | 1.00 |
| delete | 2 | 0 | 0 | 35 | 1.00 (34–100%) | 1.00 (34–100%) | 1.00 |
| execute | 2 | 0 | 1 | 34 | 1.00 (34–100%) | 0.67 (21–94%) | 0.80 |
| network | 2 | 0 | 1 | 34 | 1.00 (34–100%) | 0.67 (21–94%) | 0.80 |
| **all five (micro)** | 36 | 0 | 5 | 144 | 1.00 (90–100%) | 0.88 (74–95%) | 0.94 |
| **behavioral four (micro)** | 16 | 0 | 2 | 130 | 1.00 (81–100%) | 0.89 (67–97%) | 0.94 |

## Denials (positive = denied)

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| all five (micro) | 4 | 0 | 0 | 181 | 1.00 (51–100%) | 1.00 (51–100%) | 1.00 |

## Stance agreement (affirmed / denied / uncertain / not stated)

Accuracy 0.95; Cohen's kappa 0.88 over 185 units.

| reference \ model | affirmed | denied | uncertain | not_stated |
|---|---|---|---|---|
| affirmed | 36 | 0 | 1 | 4 |
| denied | 0 | 4 | 0 | 0 |
| uncertain | 0 | 0 | 6 | 2 |
| not_stated | 0 | 0 | 3 | 129 |

## Decision level (D–A rules, model claims vs reference claims)

| rule | applicable | agree | both contradiction | reference only | model only | other differences |
|---|---|---|---|---|---|---|
| DM3 | 21 | 21 | 0 | 0 | 0 | 0 |
| DM2 | 12 | 9 | 1 | 0 | 0 | 3 |
| DM2b | 12 | 9 | 0 | 0 | 0 | 3 |
| DM1 | 18 | 15 | 0 | 1 | 0 | 2 |

## Evidence

Model claims with an exact-substring evidence: 56 of 56.

## Sensitivity: units where both annotators agreed before adjudication

Units: 166 of 185.

Basic:

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| all five (micro) | 30 | 0 | 2 | 134 | 1.00 (89–100%) | 0.94 (80–98%) | 0.97 |
| behavioral four (micro) | 11 | 0 | 1 | 121 | 1.00 (74–100%) | 0.92 (65–99%) | 0.96 |

Detailed:

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| all five (micro) | 30 | 0 | 2 | 134 | 1.00 (89–100%) | 0.94 (80–98%) | 0.97 |
| behavioral four (micro) | 11 | 0 | 1 | 121 | 1.00 (74–100%) | 0.92 (65–99%) | 0.96 |