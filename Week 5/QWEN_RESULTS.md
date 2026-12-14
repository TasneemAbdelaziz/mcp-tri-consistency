# Qwen holdout replay

The archive identified in qwen_summary.json contains 86 requests on 57 operations from 29 repositories. The evaluator rebuilt the prompts at tasneem 6b5d387, checked every ID and prompt digest, and reproduced every validation decision. Run metadata reports the expected model digest. The archive cannot authenticate the actual executable. No new inference was performed.

## Resolution coverage

| Input and rule | Resolved | Denominator |
|---|---:|---:|
| E1 explicit verbs | 33 | 57 |
| E3A with V | 53 | 57 |
| E3A with V on POST | 12 | 15 |
| E3A with V on SDK | 8 | 9 |
| E3A with V on operations with quotes | 19 | 22 |
| E4 keywords on quotes | 12 | 22 |
| E5 with V on operations with quotes | 17 | 22 |

V overrides Qwen on 33 explicit verbs. Of the other 24, one accepted output says network_only. Requiring a specific read, write, delete or execute prediction leaves 19/24. This extra calculation is exploratory. All 24 raw answers reported high confidence, including four that failed V. Raw E3A produced 11 reads and four network_only decisions on 15 GETs, with zero write, delete or execute alarms.

## Paired findings

On 22 matched operations, 12 decisions stayed identical including one shared abstention. E5 gained two decisions and lost four. Four other labels changed. Two changed write subtype (h02, h04), one changed read to additive write (h11), and one changed network_only to modifying write (h15). E5 supplies the helper when present and the same quote used to draft the reference. This comparison cannot isolate the quote or measure automatic retrieval. After masking schema strings, only h10 changed, from modifying to additive write. The seven masked requests reuse existing operations.

A post hoc replay retained E1 wherever available and took validated E3A on the remaining 24 operations. All 57 decisions matched E3A with V. Summed recorded model time fell from 1,569.2 to 707.0 seconds (54.9% reduction). This estimate excludes startup and rule overhead. A fresh timed deployment is still needed.

## Scoring status

No semantic accuracy or adoption claim. The protocol requires author confirmation before scoring. Workbook instructions additionally request confirmation before inference. Inference preceded recorded confirmation in the available files. Document this timing deviation. Keep the reviewer blind to individual predictions where possible and disclose any prior exposure. Preserve the original workbook. Show reviewers both sheets and obtain decisions on all 24 holdout rows, including no-reference rows. Two operations lack quotes. Keep any newly sourced evidence in a separate follow-up.

## Reproduce

From Week 5, use Python 3.10+, httpx and openpyxl. Use a clean tasneem checkout at 6b5d387 or the bundled tas snapshot. Keep raw results private. Use fresh output names.

    python evaluate_qwen.py tas Qwen_results.zip replay.json
    python test_evaluate_qwen.py tas Qwen_results.zip
    python evaluate_qwen.py tas Qwen_results.zip scored.json --review reviewed.xlsx

The last command checks the Holdout (B) sheet against the original workbook, including evidence, labels and IDs. It requires a decision and initials per row. Only an actual author can supply these. Write subtypes are pooled for category scoring. Unavailable predictions count as abstentions in reference-based metrics and as missing in availability counts. False negatives include abstentions. Thresholds apply to the pooled semantic set with confirmed references. E2 requires separate detector output and is absent from this archive. No frozen detector or manuscript changes.
