# TypeScript and JavaScript bottom-up pilot

Exploratory analysis of the published disagreement audit. All 53 TS/JS registrations from 47 repositories matched uniquely by file, line and tool name at the pinned commits. The sample includes selected disagreements and controls. These counts describe flags on that subset. Accuracy and prevalence require separate evaluation.

| Variant | Tools with lenient flags | Depth cases with a cited local effect |
| --- | ---: | ---: |
| v3 k=3 | 13/53 | 0/3 |
| v3 k=7 | 15/53 | 1/3 |
| Bottom-up | 15/53 | 1/3 |

All 53 tools have identical sets of lenient rule IDs under k=7 and bottom-up. Neither method establishes the behavior of a remote service. Both newly flagged paths use name-based resolution and require review.

- c08, get_inbox. Three directory creation sites in src/session/store.ts lines 39–41 become reachable at depth four. Session initialization explains the read-only flag.
- c32, fortnox_update_invoice. A token-file overwrite at src/auth/fileTokenStore.ts line 49 matches the audited write at depth five. This evidence concerns credential persistence. It does not establish how the invoice changes.
- c61, link_tasks. Neither deeper variant reaches the audited database effects. The audit chain crosses a command dispatcher and an injected repository.
- c62, track_price. Neither deeper variant reaches the credential-file rename. An existing network flag persists.

The three depth cases come from the primary disagreement audit after excluding extraction errors. A hit requires the same file, line and category for at least one cited local effect. Null indicates a case outside that test. maxDepth is the longest retained witness length, with -1 for no effects.

## Algorithm and checks

For each entry, the existing detector enumerates direct sinks and one-hop calls. A reverse worklist propagates summaries back to callers until no new evidence appears. Each summary retains a shortest path per effect identity, including the name-resolution flag. Duplicate suppression bounds cycles. The graph is rebuilt per entry to isolate wrapper arguments.

All 11 controlled checks pass on both the Menna and v3 detectors. At depths 0–3 both methods flag four writes. At depths 4–8 bottom-up flags five writes and k=3 flags zero. Other checks cover recursion, shortest paths and unreachable writes. All 27 original v3 TS tests pass.

## Reproduction

Use a clean checkout of Menna. Run from the repository root with Node.js 24, Python 3 and Git. The comparison uses the pinned v3 checkout because Menna carries an earlier detector. The manifest records the TS/JS subset of labeling/disagreement_v1 matched to labeling/tri_sample500_v1/sample_key.jsonl. No sampled application is executed.

    git fetch origin tasneem
    git worktree add --detach ../ts-v3 36df5e3cc55762a6ad0a386f2260ecb44173bfd9
    mkdir -p "../ts-v3/Week 5"
    cp "Week 5/"{bottom_up.js,bottom_up.test.js,compare_ts.js,ts_cases.json} "../ts-v3/Week 5/"
    npm ci --prefix ../ts-v3/detector/ts --ignore-scripts
    python "Week 5/fetch_ts.py" ../ts-cache
    node --test "../ts-v3/Week 5/bottom_up.test.js"
    node "../ts-v3/Week 5/compare_ts.js" ../ts-cache > reproduced.jsonl

The copy command uses Bash brace expansion. Compare JSON records by case ID against ts_results.jsonl.
