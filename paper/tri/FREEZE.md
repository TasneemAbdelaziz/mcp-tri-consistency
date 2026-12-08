# Frozen versions used for the reported results

Everything evaluated after a freeze date ran on the version listed here. A change to any item is a new version,
reported separately as a sensitivity analysis. Hashes are SHA-256 of the file in this repository.

| Item | Version | Frozen at | Commit | SHA-256 |
|---|---|---|---|---|
| Labeling rules (D vocabulary, C1–C11, addenda) | v1.0 | 2026-11-23 | `73ca5dd` | `58b9ae79d955db31…` (`labeling/adjudication_v1/rules_v1.0_FROZEN.md`) |
| C–A mapping M1–M3 (+ M2b sensitivity) | v0.4 | 2026-11-21 (adopted in the v1.0 freeze) | `2047823` | `2fa1d61154c6ea3d…` (`labeling/adjudication_v1/mapping_v0.4.md`) |
| Static detector (Python + TS/JS) | v3 final | 2026-12-06 | `da1eab9` | tracked files unchanged since this commit |
| Sink catalog, Python | v3 | 2026-12-06 | `da1eab9` | `79e875e5ee815d54…` (`detector/sinks/python.yaml`) |
| Sink catalog, TypeScript | v3 | 2026-12-06 | `da1eab9` | `38d7c96556a774c6…` (`detector/sinks/typescript.yaml`) |
| Description extraction prompt | DA v0.2 | 2026-12-01 | `1be8ffa` | `14361757190f4ace…` (`labeling/da_claims_v02/prompt_DA_v02.txt`) |
| Claim schema | DA v0.2 | 2026-12-01 | `1be8ffa` | `1fa9369c1e201f83…` (`labeling/da_claims_v02/claims_schema_DA_v02.json`) |
| C–A evaluator | – | 2026-11-25 | `9f9e9dd` | `c8f8c54dc454e30f…` (`scripts/eval_rq1_c.py`) |
| D–A evaluator (DM1–DM3) | – | 2026-12-02 | `155e124` | `f86ff77edbbfdbf0…` (`scripts/eval_da.py`) |
| Tri-consistency evaluator | – | 2026-12-02 | `ee4be89` | `09bdf1d15d2fd129…` (`scripts/eval_tri.py`) |
| RQ4 automated protocol (20-tool sample) | v1.0 | 2026-12-07 | Menna branch `185885c` | `Week 4/RQ4_Automated_Protocol_FROZEN.md` |
| Description-extraction validation criteria (dev 40 with prompt 0.2; description mutation) | v1 | 2026-12-07 | `78edcd7` (before any model run) | `labeling/d_validation_v1/CRITERIA.md`, `scripts/d_validation.py` |
| Description-extraction evaluation criteria | v1 | 2026-12-07 | `6850314` (before the sealed output was opened) | `labeling/d_labels_v1/D_EXTRACTION_EVAL_CRITERIA.md`, `scripts/eval_d_extraction.py` |
| Source-code-first tri-consistency protocol (500-tool simple random sample, seed 2030) | v1 | 2026-12-08 | `43e62a0` (before any model output) | `labeling/tri_sample500_v1/PROTOCOL.md`, `scripts/tri_sample500.py` |
| Follow-up protocol, post hoc (evidence-based disagreement analysis, seed 2031; coverage-aware CA-1..CA-3; call depth k = 1, 3, 5, 7) | v1 | 2026-12-08 | `1bd053b` (before any of its outputs) | `labeling/disagreement_v1/PROTOCOL.md`, prompts, `scripts/disagreement.py`, `scripts/depth_sensitivity.py` |
| Extended model: C–D rules CD1–CD5 and second independent 500-tool sample (seed 2032) | v1 | 2026-12-08 | `8d70dad` (before the sample was drawn) | `labeling/cd_v1/PROTOCOL.md`, `scripts/cd_extended.py` |

## What each result used

| Result | Data | Detector | Rules |
|---|---|---|---|
| RQ1 evaluation set (18 tools) | drawn after the rules freeze (seed 2026) | v1 = v2 = v3 verdicts | v1.0 |
| RQ1 development set (40 tools) | used to refine rules and v2 | v2 | v1.0 (refined on this set) |
| Mutation testing, first set | oracle repositories | v2 and v3 | – |
| Mutation testing, holdout | seed 2027 | v3 (the wrapper fix came from this set) | – |
| Mutation testing, final holdout | seed 2028, after the v3 freeze; excludes earlier hosts and sample owners | v3 frozen, no change after the run | – |
| RQ2, RQ3 | 5,000 repositories at pinned commits | v2 headline, v3 robustness | v1.0 |
| RQ4 development (39 tools) | development set | v2 | v1.0, DM1–DM3 |
| RQ4 independent sample (20 tools) | Round 2 sample with 7 recorded replacements | v3 | v1.0 + RQ4 protocol v1.0 |
| Description extraction, prompt 0.2 (40 tools; 37 unseen) and mutation (200 mutants, 20 new hosts, seed 2029) | development set; scan v3 hosts | – | validation criteria v1 |
| Description-extraction evaluation (17 tools) | development set; sealed model output of 30 Oct 2026 | – | criteria v1 (development-set evaluation) |
| RQ4 alignment feasibility study (registry-first), model-assisted | 3,617 census records with model D (corpus checkpoint, unreviewed); 99 registry repositories scanned 7 Dec 2026 at HEAD, SHA recorded | v3 frozen | v1.0, DM1–DM3, unchanged evaluators |
| RQ4 source-code-first sample (500 tools) | 20,662-tool population from scan v3, owners of other samples excluded; seed 2030 | v3 frozen | v1.0, DM1–DM3, unchanged evaluators; protocol `43e62a0` |
| Post-hoc follow-ups of the 500-tool sample | same sample; 30 control pairs (seed 2031); final-holdout mutation hosts | v3 frozen (only `--k` varied) | protocol `1bd053b`, defined after the sample results |
| Extended C–D model and replication (second 500 tools) | 10,103-tool population without the first sample's repositories; seed 2032 | v3 frozen | v1.0 + CD1–CD5; protocol `8d70dad` |

Check the detector: `git diff --quiet da1eab9 HEAD -- detector && echo unchanged`.
