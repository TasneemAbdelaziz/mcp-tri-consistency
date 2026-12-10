# Round 3: 100 new tools, labeled by hand

Protocol: `PROTOCOL.md` (frozen). Made by `scripts/make_round3_100.py` (seed 2034).
The round measures how accurate the detector (code) and Claude's extractor (description) are on real tools.

## Your files

| Wave | Tasneem | Menna | Tools |
|---|---|---|---|
| 1 | `d_round3_w1_tasneem.xlsx`, `c_round3_w1_tasneem.xlsx` | `d_round3_w1_menna.xlsx`, `c_round3_w1_menna.xlsx` | 52 |
| 2 | `d_round3_w2_tasneem.xlsx`, `c_round3_w2_tasneem.xlsx` | `d_round3_w2_menna.xlsx`, `c_round3_w2_menna.xlsx` | 48 |

Do wave 1 first. Wave 1 alone is a complete sample, so it can be reported if wave 2 is not finished.
When a sheet is done, save it with `_done` added to the name (e.g. `d_round3_w1_tasneem_done.xlsx`).

**Do not open:** `round3_key.csv`, `model_inputs.jsonl`, the `model/` folder, or the other annotator's sheets.
They hold the stratum, the detector's finding and Claude's output; seeing them breaks the blindness.

## Rules (frozen, same as round 2)

- `labeling/adjudication_v1/rules_v1.0_FROZEN.md` and its mapping
- `labeling/guide.md` (P1–P3, R1–R6), `labeling/d_labels_v1/README.md` (D columns and rules)

Do not change a rule during the round. A case the rules do not settle goes in `notes`, marked
`needs_review = yes` (D) or `unsure` (C); it is discussed after both annotators finish the wave.

## Order and blindness

1. The D sheet first, from the description only.
2. At least one day later, the C sheet, from the code only (the links open the pinned commit).
3. Do not look at annotations, detector output or Claude's output. Do not discuss the tools until
   both of you have finished the wave.

## C sheet

As in round 2: fill the label columns with the **unadjusted** effect, put an exception in `special_case`,
and fill the pre-filled fields in `notes` (destination_source, interaction_domain, domain_boundary,
domain_evidence, exception_operation_effect). `interaction_domain` is needed for `openWorldHint`.
If the handler cannot be followed, set `could_not_trace = yes` and say where it stops.

## After a wave

`agreement → adjudication → precision/recall` follows the round-2 pipeline (`scripts/run_round2.py`),
adapted to these files. The adjudication workbook needs `reviewers_date` filled by you.
