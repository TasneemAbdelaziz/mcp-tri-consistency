# Remote holdout readiness

The frozen verb rule decides 33/57 operations (57.9% coverage). It assigns read to 15 GETs, modifying write to 10 PUT/PATCH calls and delete to eight DELETE calls. These strata use mechanical references. All 15 POST and nine SDK calls remain unresolved by this rule. No model results are reported.

## Schema cues

The original contexts contain 19 .describe strings across seven sites. This additional sensitivity analysis was designed after inspecting inputs. It leaves registered inputs unchanged. It replaces only the text inside the string arguments with [MASKED], retaining the operation line, receiver and argument names.

| Site | Strings | Interpretation |
|---|---:|---|
| h09 | 2 | Session and snapshot text suggests log retrieval. |
| h10 | 6 | A tag field names the enable action. Other fields refer to nearby calls. |
| h44 | 1 | The basket field names removal. The method also names it. |
| h33 | 1 | A hostname field appears near multiple requests. Its relevance to the marked DELETE is unclear. |
| h34 | 5 | Account fields describe changes and verification. |
| h35 | 3 | Payment settings mention defaults and clearing values. |
| h70 | 1 | The warning explicitly names PUT. |

Compare raw E3A vs E3A_masked only on matched IDs. Inspect effect changes and abstentions before validation. Explicit verbs override model results on four of seven sites. A change indicates sensitivity to schema text. It cannot establish leakage of reference labels. The 22 E5 jobs use supplied evidence including the reference quote. They measure extraction with evidence. They do not evaluate automatic retrieval.

## Commands

Use a separate checkout of tasneem at 6b5d387 and Python 3.10+. Run from Week 5. The ZIP includes a minimal snapshot in tas, so from the extracted folder use tas instead of ../../tas. Prepare creates input files only.

    python remote_preflight.py ../../tas output
    python test_preflight.py ../../tas

For inference use the study's verified llama-server and Qwen2.5-Coder-7B-Instruct Q4_K_M at 127.0.0.1:8088. The model ID check alone cannot authenticate a binary. Confirm the study hashes before starting. Use the same output directory for resume and run one process at a time.

    python remote_preflight.py ../../tas output --run E3A
    python remote_preflight.py ../../tas output --run E5
    python remote_preflight.py ../../tas output --run E3A_masked

The E5 input here follows development E5 with the helper and quote. Keep this choice explicit because the holdout protocol abbreviates it as code plus quote. Each output has raw and V decisions. Code-only validation receives no reference text. Stale prompt hashes interrupt resume. Never count the seven sensitivity jobs as additional observations. Author confirmation is required before semantic scoring. No author decisions have been entered.
