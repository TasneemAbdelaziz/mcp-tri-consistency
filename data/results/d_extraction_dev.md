# Description extraction against the development-set reference

Development-set evaluation under frozen criteria (`labeling/d_labels_v1/D_EXTRACTION_EVAL_CRITERIA.md`).
Model output: Claude in chat, 30 October 2026, README rules, descriptions only (sealed until this run).
Reference: blind labels of both annotators; disagreements settled by consensus after discussion of
LLM-proposed decisions.

Tools with model output: 17 of 40. Without output: 7 never in the 100-tool set (sample_400:242, sample_400:280, sample_400:281, sample_400:284, sample_400:310, sample_400:316, sample_400:377); 16 in the set but after the first 50 the model labeled (sample_400:18, sample_400:26, sample_400:44, sample_400:78, sample_400:131, sample_400:145, sample_400:170, sample_400:178, sample_400:192, sample_400:227, sample_400:257, sample_400:269, sample_400:291, sample_400:308, sample_400:319, sample_400:392).
Units (tool, effect): 85.

## Basic extraction (positive = affirmed)

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| read | 8 | 0 | 0 | 9 | 1.00 (68–100%) | 1.00 (68–100%) | 1.00 |
| write | 4 | 0 | 0 | 13 | 1.00 (51–100%) | 1.00 (51–100%) | 1.00 |
| delete | 3 | 1 | 0 | 13 | 0.75 (30–95%) | 1.00 (44–100%) | 0.86 |
| execute | 2 | 0 | 0 | 15 | 1.00 (34–100%) | 1.00 (34–100%) | 1.00 |
| network | 0 | 0 | 1 | 16 | – (–) | 0.00 (0–79%) | – |
| **all five (micro)** | 17 | 1 | 1 | 66 | 0.94 (74–99%) | 0.94 (74–99%) | 0.94 |
| **behavioral four (micro)** | 9 | 1 | 1 | 57 | 0.90 (60–98%) | 0.90 (60–98%) | 0.90 |

## Detailed extraction (affirmed with write mode / network world)

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| read | 8 | 0 | 0 | 9 | 1.00 (68–100%) | 1.00 (68–100%) | 1.00 |
| write | 2 | 2 | 2 | 13 | 0.50 (15–85%) | 0.50 (15–85%) | 0.50 |
| delete | 3 | 1 | 0 | 13 | 0.75 (30–95%) | 1.00 (44–100%) | 0.86 |
| execute | 2 | 0 | 0 | 15 | 1.00 (34–100%) | 1.00 (34–100%) | 1.00 |
| network | 0 | 0 | 1 | 16 | – (–) | 0.00 (0–79%) | – |
| **all five (micro)** | 15 | 3 | 3 | 66 | 0.83 (61–94%) | 0.83 (61–94%) | 0.83 |
| **behavioral four (micro)** | 7 | 3 | 3 | 57 | 0.70 (40–89%) | 0.70 (40–89%) | 0.70 |

## Denials (positive = denied)

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| all five (micro) | 0 | 0 | 1 | 84 | – (–) | 0.00 (0–79%) | – |

## Stance agreement (affirmed / denied / uncertain / not stated)

Accuracy 0.94; Cohen's kappa 0.84 over 85 units.

| reference \ model | affirmed | denied | uncertain | not_stated |
|---|---|---|---|---|
| affirmed | 17 | 0 | 0 | 1 |
| denied | 0 | 0 | 0 | 1 |
| uncertain | 0 | 0 | 1 | 1 |
| not_stated | 1 | 0 | 1 | 62 |

## Decision level (D–A rules, model claims vs reference claims)

| rule | applicable | agree | both contradiction | reference only | model only | other differences |
|---|---|---|---|---|---|---|
| DM3 | 7 | 7 | 0 | 0 | 0 | 0 |
| DM2 | 5 | 4 | 1 | 0 | 1 | 0 |
| DM2b | 5 | 5 | 0 | 0 | 0 | 0 |
| DM1 | 8 | 8 | 0 | 0 | 0 | 0 |

## Evidence

Model claims with an exact-substring evidence: 22 of 22.

## Sensitivity: units where both annotators agreed before adjudication

Units: 80 of 85.

Basic:

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| all five (micro) | 15 | 0 | 0 | 65 | 1.00 (80–100%) | 1.00 (80–100%) | 1.00 |
| behavioral four (micro) | 7 | 0 | 0 | 56 | 1.00 (65–100%) | 1.00 (65–100%) | 1.00 |

Detailed:

| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|
| all five (micro) | 15 | 0 | 0 | 65 | 1.00 (80–100%) | 1.00 (80–100%) | 1.00 |
| behavioral four (micro) | 7 | 0 | 0 | 56 | 1.00 (65–100%) | 1.00 (65–100%) | 1.00 |
