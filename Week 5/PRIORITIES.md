# Remote service analysis | 15 December 2026

## Decision

Keep the detector and paper results frozen. This diagnostic measures changes in flags on selected development cases. It cannot estimate accuracy or recovery. No new model inference ran.

## Tool-level comparison

The registration key links 23 development operations to 17 distinct Sample A tools in 13 repositories. The 20 GET controls and 57 holdout operations lack equivalent registration mappings. No combined tool count is available.

The replay uses the original description claims and the affected restrictive hint. It imports the frozen inconsistency and pattern functions from tasneem 6b5d387. It assumes the applicable hint from the recorded primary disagreement, with other hints unset. Any triggering operation flags the tool for that hint. A non-additive write maps to modifying. The replay leaves the original pattern unchanged when no new witness passes, including abstentions. This is a simulation on the selected pair per tool. The full scan and unrelated hints are outside this comparison.

| Variant | Changed to annotation diverges | Remained description diverges |
|---|---:|---:|
| Recorded v3 baseline, selected by construction | 0 | 17 |
| Full-call verb rule | 6 | 11 |
| Raw Qwen code only | 14 | 3 |
| Verb first and frozen code-only validation | 13 | 4 |
| Verb first and full normalized quote sensitivity | 12 | 5 |

The frozen code-only validator receives no reference quotes. The stricter variant requires the entire normalized model excerpt within the marked call when no verb decides. This post hoc check changes two operations. Only c26 changes the tool decision because other c71 calls still trigger the rule.

In c26, the model quoted a neighboring DELETE at line 322 for a POST to unlock at line 302. The shared prefix passed validation. See the [caller](https://github.com/takleb3rry/zitadel-mcp/blob/5e5a669870d2a716cc604d294edb8533cd581142/src/tools/users.ts#L302-L322) and [contract](https://github.com/zitadel/zitadel/blob/bbe2c5bfc19fdf122aaadd0b6d66f2979a856667/proto/zitadel/user/v2/user_service.proto#L704-L710). A plausible flag still has an incorrect witness. Full-span validation abstains on this operation. Even full text matches cannot certify semantics.

Raw Qwen produced three write/delete alarms on 20 GET controls. Both verb-first variants assign read to every GET by construction. The controls provide no independent accuracy estimate for the overrides.

## Work queue

1. **Author review and semantic accuracy.** The available workbook has 0/24 completed holdout entries. Twelve rows carry check-first notes. Two have no quote. The source audit matched 12 code fragments in four same-repository cases. These are source-location checks only. In h14, the router call appears on line 61 outside the cited 57–60 interval. The pipeline includes a trim after the append. Preserve both details for review. Reviewers should use the original workbook without seeing individual predictions. Record prior exposure and the timing deviation in QWEN_RESULTS.md. Run evaluate_qwen.py only with actual signed-off decisions for scoring.
2. **Package discovery.** A name-independent npm screen links default imports, local factories and one-hop wrappers to 19 Axios candidates in two repositories, across four locked versions. It requires consistent package declarations and npm lock entries. Lexical matching misses aliasing, dynamic calls, unsupported lock formats and Python. Transport metadata contributes zero additional behavioral matches.
3. **Contract retrieval.** A manually selected ZITADEL contract adds two development operations. The parser retains both POST and PUT for c18 and matches UnlockUser for c26. The combined union is 15/43 operations, comprising 11/23 original calls and 4/20 controls. Eight of 17 original tools have at least one candidate. These sources were inspected during development. The vendor revision is pinned for reproducibility. The actual deployed version remains unknown.
4. **Integration.** The tool-level simulation above uses saved code-only Qwen predictions. The retrieved sources were not fed to Qwen. Preserve operation witnesses before considering production integration.
5. **Ablation.** The four-way replay is complete on the selected tools. Pre-register any validator revisions before testing on fresh data.
6. **Larger comparison.** From 500 Sample B registrations, exclude owners represented in Sample A or either remote holdout draw. This leaves 497 tools in 346 repositories from 343 owners. benchmark_frame.json lists Sample B IDs and a digest. This previously studied sample supports exploratory evaluation only. No new scans ran. Next, link registrations to reachable operation sites and report missing handlers separately.
7. **Model comparison.** Pending an additional checkpoint and execution environment. Select the second model before reviewing results. Reuse identical code windows, prompt, JSON schema, budgets and validation. Report per-model abstentions, GET alarms, runtime and paired outcomes on confirmed references. Do not reuse decisions as labels.

## Reproduction

Run from Week 5 on Menna with the Python dependencies of tasneem and PyYAML. Use a clean tasneem worktree at 6b5d387 in ../../tas. Populate ../../cache per RETRIEVAL.md. For the source audit, clone the two repositories in priorities_summary.json review.source_links into ../../refs/<full-commit-sha> at those revisions. No sampled code is executed.

    python remote_priorities.py ../../tas ../../refs
    python discover_packages.py ../../cache
    python contract_pilot.py ../../cache ../../contracts --fetch
    python benchmark_frame.py ../../tas
    python test_priorities.py ../../tas ../../cache ../../refs ../../contracts

The contract download is optional with prepopulated files. SHA-256 checks apply in both modes. The upstream description loader produces file-handle warnings under unittest. All nine checks passed.
