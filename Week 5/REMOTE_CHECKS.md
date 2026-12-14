# Remote inference development audit

Pinned tasneem revision 4386d21. Post hoc inspection of saved outputs only. No model was rerun.
Checked 43 input and key pairs and 95 saved outputs. 9 of 14 semantic operations have draft categories.

## Draft composition and predictions

Author confirmation is pending. The table compares raw predictions with drafts and does not certify accuracy.

| Operation | Draft mode | Code | Code + helper | Quote rule | Code + helper + quote |
|---|---|---|---|---|---|
| c01_0 | non_additive | write_non_additive | execute | unresolved | write_non_additive |
| c07_0 | non_additive | write_non_additive | write_non_additive | write_non_additive | write_non_additive |
| c14_0 | additive | write_additive | write_additive | write_additive | write_additive |
| c16_0 | non_additive | write_non_additive | write_non_additive | write_non_additive | write_non_additive |
| c18_0 | create_or_update | write_non_additive | write_non_additive | write_non_additive | write_non_additive |
| c21_0 | non_additive | write_non_additive | write_non_additive | write_non_additive | write_non_additive |
| c26_0 | non_additive | delete | delete | write_non_additive | write_non_additive |
| c48_0 | non_additive | write_additive | write_additive | write_non_additive | write_non_additive |
| c51_0 | create_or_update | write_additive | execute | write_non_additive | write_non_additive |

Draft categories: {'write': 9}

Raw E4 and E5 disagreement IDs: c01_0

Mechanical GET controls (20). State-changing predictions before V: 3. After V: 0. Explicit verbs override the model.

Removing the reference quote from code-only validation changed 0 semantic decisions.

## Interpretation for this revision

Every cited draft is a write. A constant write prediction reproduces all nine coarse categories.
The only E4/E5 difference is an E4 abstention on c01_0. Both methods receive the same text used to draft labels.
This comparison measures extraction from supplied text. It does not test retrieval or demonstrate generalization.

The coarse category also hides mistakes. On c48_0 the code-only prediction is additive while the draft says non-additive.
Two create-or-update drafts do not have a single unambiguous subtype. Avoid forcing either into a binary subtype.
For future evaluation report category frequencies and constant predictions beside the frozen metrics.
Keep GET controls separate from semantic negatives. A mixed set of documented reads and mutations is needed to measure discrimination.

## Reproduction

From the Menna repository root with a separate checkout of tasneem at 4386d21, run

    python "Week 5/remote_checks.py" ../tas

For a populated checkout containing data/results/remote_poc/holdout, run

    python "Week 5/remote_checks.py" ../tas --holdout

The second command checks owner exclusions available in the checkout, row counts, pins against the log,
unique sites, marked inputs, metadata patterns, strata and mechanical labels. It reports partial draws with exit code 2.
It does not verify seed replay, hidden local exclusions, semantic label validity or absence of every possible leak.
A fresh clone lacks ignored scan_v3 files. Do not draw from an empty directory.
Use the original draw log and paired inputs from the study machine. No holdout metrics are reported here.
