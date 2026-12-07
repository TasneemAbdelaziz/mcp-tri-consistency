# Description extraction (frozen prompt DA v0.2) against the development-set reference

Criteria: `labeling/d_validation_v1/CRITERIA.md` (Part A) with the measures of `D_EXTRACTION_EVAL_CRITERIA.md`.
Model output: Claude Opus 5.5 sub-agents, frozen prompt DA v0.2, descriptions only (`labeling/d_validation_v1/A_outputs/`).
Valid outputs 40 of 40; invalid 0; missing 0 (invalid or missing count as no claims).
Development-set evaluation: the rules were refined on these tools.
Reference: blind labels of both annotators; disagreements settled by consensus.
Tools scored: 40.


Units (tool, effect): 200.

## Basic extraction (positive = affirmed)

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| read | 21 | 0 | 3 | 16 | 1.00 (85–100%) | 0.88 (69–96%) | 0.93 |
| write | 11 | 0 | 0 | 29 | 1.00 (74–100%) | 1.00 (74–100%) | 1.00 |
| delete | 3 | 0 | 0 | 37 | 1.00 (44–100%) | 1.00 (44–100%) | 1.00 |
| execute | 2 | 0 | 1 | 37 | 1.00 (34–100%) | 0.67 (21–94%) | 0.80 |
| network | 2 | 0 | 2 | 36 | 1.00 (34–100%) | 0.50 (15–85%) | 0.67 |
| **all five (micro)** | 39 | 0 | 6 | 155 | 1.00 (91–100%) | 0.87 (74–94%) | 0.93 |
| **behavioral four (micro)** | 18 | 0 | 3 | 139 | 1.00 (82–100%) | 0.86 (65–95%) | 0.92 |

## Detailed extraction (affirmed with write mode / network world)

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| read | 21 | 0 | 3 | 16 | 1.00 (85–100%) | 0.88 (69–96%) | 0.93 |
| write | 11 | 0 | 0 | 29 | 1.00 (74–100%) | 1.00 (74–100%) | 1.00 |
| delete | 3 | 0 | 0 | 37 | 1.00 (44–100%) | 1.00 (44–100%) | 1.00 |
| execute | 2 | 0 | 1 | 37 | 1.00 (34–100%) | 0.67 (21–94%) | 0.80 |
| network | 2 | 0 | 2 | 36 | 1.00 (34–100%) | 0.50 (15–85%) | 0.67 |
| **all five (micro)** | 39 | 0 | 6 | 155 | 1.00 (91–100%) | 0.87 (74–94%) | 0.93 |
| **behavioral four (micro)** | 18 | 0 | 3 | 139 | 1.00 (82–100%) | 0.86 (65–95%) | 0.92 |

## Denials (positive = denied)

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| all five (micro) | 5 | 0 | 0 | 195 | 1.00 (57–100%) | 1.00 (57–100%) | 1.00 |

## Stance agreement (affirmed / denied / uncertain / not stated)

Accuracy 0.94; Cohen's kappa 0.87 over 200 units.

| reference \ model | affirmed | denied | uncertain | not_stated |
|---|---|---|---|---|
| affirmed | 39 | 0 | 2 | 4 |
| denied | 0 | 5 | 0 | 0 |
| uncertain | 0 | 0 | 6 | 2 |
| not_stated | 0 | 0 | 3 | 139 |

## Decision level (D–A rules, model claims vs reference claims)

| rule | applicable | agree | both contradiction | reference only | model only | other differences |
|---|---|---|---|---|---|---|
| DM3 | 22 | 22 | 0 | 0 | 0 | 0 |
| DM2 | 12 | 9 | 1 | 0 | 0 | 3 |
| DM2b | 12 | 9 | 0 | 0 | 0 | 3 |
| DM1 | 19 | 16 | 0 | 1 | 0 | 2 |

## Evidence

Model claims with an exact-substring evidence: 61 of 61.

## Sensitivity: units where both annotators agreed before adjudication

Units: 179 of 200.

Basic:

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| all five (micro) | 32 | 0 | 2 | 145 | 1.00 (89–100%) | 0.94 (81–98%) | 0.97 |
| behavioral four (micro) | 12 | 0 | 1 | 130 | 1.00 (76–100%) | 0.92 (67–99%) | 0.96 |

Detailed:

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| all five (micro) | 32 | 0 | 2 | 145 | 1.00 (89–100%) | 0.94 (81–98%) | 0.97 |
| behavioral four (micro) | 12 | 0 | 1 | 130 | 1.00 (76–100%) | 0.92 (67–99%) | 0.96 |