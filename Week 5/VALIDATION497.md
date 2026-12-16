# Remote effects | development audit and Sample B pilot

## Development review

The 17 selected Sample A tools represent 23 operations across 13 repositories. An AI-assisted review matched all 23 sites against pinned caller code. The review used the previous audit traces, SDK code, API contracts and documentation linked in review17.csv. Reviewers had access to prior results. A supported claim means a possible effect on a successful path. Deployment versions and actual execution remain unverified. The four unsupported cases (c09, c12, c49, c71) need service evidence. No author approval or independent holdout labels are implied.

All 13 supported tools have evidence for a conflicting effect on the selected hint. One requires a write for readOnlyHint=true. The other 12 require a modifying write or deletion under destructiveHint=false. A purely additive write does not trigger that rule. This positive-only design measures recovery. Overall classification accuracy, specificity and precision on a representative population remain unknown.

| Saved method | Flags among 17 selected | Flags on 13 supported positives | Matching triggering effect on 13 | Exact mode on 9 single-mode tools | Operation agreement with earlier analyst |
|---|---:|---:|---:|---:|---:|
| Verb | 6 | 4 | 4 | 2 | 9/23 |
| Qwen raw | 14 | 10 | 9 | 6 | 18/23 |
| Verb + Qwen + V | 13 | 9 | 8 | 5 | 17/23 |
| Full quote sensitivity | 12 | 8 | 8 | 5 | 16/23 |

Reference support covers 13/17 (76.5%). The hybrid flags 9/13 (69.2%) with one incorrect effect in c26. Matching at least one relevant effect gives 8/13 (61.5%). Matching the entire predicted mode set on nine tools with one reviewed target mode gives 5/9 (55.6%), or 5/8 among decided tools. One abstention (c07), three mismatches (c26, c48, c70). Mixed effects in c14, c18, c51 and c69 are excluded only from that single-mode metric. The 17/23 analyst agreement includes two abstentions as misses. Four unverified tools were flagged. Raw Qwen recovers more positives in this selection. These data cannot establish which variant has better overall accuracy.

## Sample B pilot

The frozen frame includes 497 registrations, 346 repositories and 343 owners. Of 395 pinned registration files, 382 were retrieved with blob checks. Thirteen failed retrieval after retry. No sampled service ran.

| Status | Tools |
|---|---:|
| Missing source | 15 |
| Handler unresolved, including parse failures | 102 |
| Linked handler without a matching call | 296 |
| Linked handler with candidate calls | 84 |

Python AST and Babel followed same-file calls. Name matching includes SDK-like methods and misses cross-file wrappers, aliases and dynamic calls. Python name shadowing and callbacks can introduce false links. Candidate calls include possible local operations. The screen is narrower than a full repository scan. Missing evidence provides no assurance of safety.

The 84 tools contain 121 tool–call associations at 118 distinct blob/line/callee combinations. Frozen verb rules decide 38 associations in 14 tools. The current chat model assessed the remaining 83 using call fragments, without descriptions or hints as inputs to the extraction script. The analyst had seen tool names during development. This exploratory pass supplied 48 predictions and left 35 unresolved. Combined counts are 72 reads, 6 modifying writes, 4 additive writes, 2 deletes, 2 executions and 35 abstentions. A total of 55 tools have a prediction, including 14 with a possible write, delete or execution. More predictions measure coverage only.

Post hoc, six modifying writes align with an affirmed modifying description span and conflict with an explicit destructiveHint=false. See candidates497.csv. Three come from the verb baseline and three from the chat model. GitLab and HighLevel document two matching routes. Documentation supports a possible modification, without establishing a change on every call. All six remain review candidates. No claim about incremental discoveries relative to detector v3 follows without a paired baseline scan.

Qwen has not run on Sample B. The Windows package uses the frozen prompt and request settings with shorter, call-only inputs. It reuses shared code from tasneem 6b5d387. Only a mock checked queue integrity, merging and restart behavior. No mock output was retained. The paper, frozen detector and signed holdout remain unchanged.

## Reproduction

Run audit17.py with the tasneem checkout path. For scan497.py and compare497.py supply that path and a directory of numbered source files. Index unique (repo, sha, file) triples in frame order from zero, fetch the exact blobs, and leave failed indices missing. screen497.jsonl records blob IDs. Use Python 3.10+ and Babel parser/traverse or Playwright's bundled Babel. Run replay497.py after scanning to reproduce the recorded judgments from the exact job digest, followed by compare497.py. The replay is a record of decisions, not a trained classifier. Inspect c70 in the specific ad caller context. A generic POST alone cannot determine an effect.
