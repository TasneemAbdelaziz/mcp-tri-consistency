# Remote operation evidence audit

This exploratory follow-up uses [the original protocol](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/blob/e18b197b4cd0069e433fb3aa724081b750919f70/scripts/remote_poc/PROTOCOL.md). All 43 operation lines match pinned source in 13 repositories. The original verb rule supplies 27 mechanical references, including 20 GET controls. Agreement with those references measures reproduction of the rule. It cannot establish model superiority.

| Original stratum | Operations | Implementation trace recorded | Still unverified here |
|---|---:|---:|---:|
| Verb reference | 27 | 1 | 26 |
| Ambiguous | 16 | 2 | 14 |
| Total | 43 | 3 | 40 |

I traced selected paths after inspecting the existing key. The script verifies the cited lines in Git objects. It does not discover paths automatically. These three examples support development and debugging. They do not provide a blinded test or an estimate of evidence availability. Unverified rows include unexamined implementations.

## What the code supports

- c01_0. Starting a task reaches a status transition to in_progress and an SQL update. Repeated starts may return early.
- c01_1. Patching a task reaches an SQL update. This example overlaps the mechanical set.
- c69_0. The order RPC matches the seven parameters in the migration. A successful path updates an order, deletes prior items and inserts replacements. Preserve multiple effects. Counting only one hides the deletion.

These are possible effects in pinned source. Deployment versions, runtime success and affected row counts remain unknown. [Row-level evidence](remote_audit.jsonl) links each step to its source.

## Baseline corrections before model evaluation

Two ambiguous rows (c71_0 and c71_2) contain PATCH on the next line. A baseline reading the entire call would cover 29 of 43 rows under the original mapping. This is a coverage calculation, not a validated accuracy gain. The login policy selects POST or PUT conditionally (c18_0). The ad helper call (c21_0) reaches the same POST site as c70_0. Keep related rows in the same split. No method alone proves the service effect.

For a future holdout, sample disjoint services and include both read and state-changing POST operations. Derive references from withheld implementation traces or isolated before/after state tests. Keep all reference evidence out of model inputs. Compare a full-call baseline, code context and retrieval on the same cases. Report coverage, abstentions, exact effect-set agreement and per-effect precision and recall. Score only independently verified effects and retain unknowns. No model ran in this audit.

## Reproduce

Run from Week 5 on Menna with Python 3.10+ and Git. Use a fresh cache outside the repository.

    git fetch origin tasneem
    python remote_audit.py ../../audit-cache --fetch > reproduced.jsonl
    python remote_audit.py ../../audit-cache > offline.jsonl
    git diff --no-index remote_audit.jsonl offline.jsonl

The input revision is pinned in remote_audit.py. The helper fetches repository snapshots without running sampled applications. Frozen v3, the original references and paper results remain unchanged.
