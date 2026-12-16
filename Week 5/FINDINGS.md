# Remote effects on Sample B | completed Qwen replay

## Interpretation

The registered frame has 497 tools. Of 380 linked handlers, 84 contained candidate calls. The original screen also included 102 unresolved handlers and 15 missing sources. Absence of a matching call does not demonstrate safety. This analysis is exploratory and uses previously studied data. Neither the detector nor the paper changed.

The paired analysis covers all 84 original candidate tools and 104 applicable tool–hint pairs. Re-running v3 at tasneem 6b5d387 matched every registration by source blob, file, line and tool. The frozen description loader validated all 500 Sample B records before filtering. The replay adds possible write, delete and execution witnesses. It leaves network-domain decisions unchanged. It preserves existing flags and uses the original hint applicability and pattern rules.

## Comparison with v3

| Extension | Extra flagged pairs | Previously unflagged tools | Description to annotation divergence | No detected divergence to code divergence |
|---|---:|---:|---:|---:|
| Verb rule | 1 | 1 | 1 | 0 |
| Earlier chat pilot including verb rule | 4 | 4 | 4 | 0 |
| Verb rule plus Qwen with original validation | 16 | 14 | 6 | 10 |
| Verb rule plus Qwen with full normalized quote | 15 | 13 | 6 | 9 |

Two tools already had a different hint flagged. Two additional matched pairs (t206 and t394) already triggered the same conflict in v3. The original chat pilot identified six modifying-write candidates. Only four added a flag. Qwen and the pilot are separate runs.

## What the evidence supports

The six transitions from description divergence concern possible changes to existing state under destructiveHint=false. Review of the cited source and provider documentation supports all six tool-level concerns, with important differences in evidence quality.

- t211 and t233 reach database updates in JSON-SCADA. The settings function can insert or modify.
- t342 reaches Barion's transfer API. A transfer changes wallet balances.
- t355 matches an activity update route in the project's copy of provider notes. The verb rule alone flagged this case.
- t152 changes pipeline state. Qwen labeled cancellation as deletion.
- t474 changes shipping status. Qwen flagged token acquisition instead of the shipping call.

Four of six have a supporting operation and matching mode. Three of those four required Qwen beyond the verb rule. This is a targeted diagnostic. It is not a population accuracy estimate.

For the ten additional code-divergence flags, review found insufficient support for the predicted effects. These cases include a local process shutdown, two tools sharing a user lookup, and a POST for a time series. Ten unsupported flags do not establish ten false positives. Full quote validation removed only t216 among these ten. Require a trace to the operation that changes state before promoting a prediction. Review the source links in reviewed_flags.csv and evidence.csv.

## Inference and supplemental analysis

The frozen queue has 121 tool–call associations. Verb rules classified 38. Qwen2.5-Coder-7B-Instruct Q4_K_M processed 83 call-only prompts on CPU at temperature zero and seed 2036. No retrieved documents were provided to Qwen. The standard validator left one unresolved and the full normalized quote check left 14 unresolved. Both include network-only predictions, which give no remote state semantics. The run manifest identifies the verified model, prompt, inputs and Linux runtime. The earlier pilot used different judgments. The 17 development cases and the 57-operation holdout remain separate.

Of 15 inaccessible registrations, archive recovery supplied nine. One handler remained unresolved, three had no candidate, and five produced seven call associations. Exclude both t463 calls because processSessions is a local Map (src/index.ts line 83). The other four tools contributed five associations. The verb rule decided one and Qwen ran four more. In t324, the pinned caller sets paused to false before PATCH. The SDK issues PATCH and the provider documents a config update. This additional candidate is outside the original paired counts.

## Reproduction

Extract the bundle into a fresh directory. Use the tasneem checkout at 6b5d387 as tas with its Python dependencies. Run python compare_pair.py and python audit_predictions.py from the extracted directory to reproduce the tables offline. The included baseline rows are detector summaries. To rebuild those rows in a separate working copy, install the locked detector/ts npm dependencies and run paired.py with an empty runs/pairs directory. Archive access and availability can change. The Linux inference script additionally requires the verified llama.cpp release, model and release metadata under runs. No external services were invoked through the sampled applications.
