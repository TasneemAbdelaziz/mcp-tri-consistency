# Replication guide

Paper: *When Read-Only Isn't: Side-Effect Annotations That Contradict the Code in MCP Servers*
(T. AbdElaziz, M. Samy, M. Elkholy, Alamein International University).

Every number in the paper comes from a file listed here. Large outputs are not in git; they are in
the archive deposit (`replication_large/`, see the last section), each with a SHA-256 checksum.

## Environment

| Component | Version used | Needed for |
|---|---|---|
| Python | 3.12 | everything (`pip install -r requirements.txt`) |
| Node.js | 24 | the TypeScript/JavaScript detector (`detector/ts`, `npm ci`) |
| Docker | 28 | the execution oracle only (`oracle/`) |
| GitHub token (read-only) | — | data collection and downloads (`GITHUB_TOKEN`) |

Repositories are analyzed at pinned commits, so results do not depend on the date of the rerun,
except for repositories deleted since (reported as "gone").

## Rules and labels

| Item | File |
|---|---|
| Frozen labeling rules v1.0 | `labeling/adjudication_v1/rules_v1.0_FROZEN.md` (+ `rules_v0.4*.md`, `mapping_v0.4.md`, `labeling/guide.md`) |
| Code labels, development set (40) | `labeling/c_labels_v1/c_eval_40_{tasneem,menna}_done.xlsx` |
| Description labels, development set (40) | `labeling/d_labels_v1/d_eval_40_{tasneem,menna}_done.xlsx` |
| Adjudication, development set (LLM-proposed; consensus of both annotators after discussion, 2026-12-07) | `labeling/adjudication_v1/adjudication_40_proposed.xlsx` |
| Evaluation set (Round 2, 20 tools, one annotator) | `labeling/round2_v1/c_round2_20_tasneem_done.xlsx` |
| D(t) extraction pilot (81 tools, model output) | `labeling/da_claims_v02/` |

## From scripts to results

| Paper result | Command | Output |
|---|---|---|
| Dataset (51,473 repositories) | `scripts/registry_packages.py`, `scripts/github_code_search.py`, `scripts/census.py`, `scripts/build_dataset.py` | `data/processed/dataset_repos.csv` |
| Scan sample, detector v1 | `python scripts/scan_repos.py` | `data/results/scan/` (archive), `data/results/scan_manifest.csv` |
| Detector v2 at the same commits | `python scripts/rescan_pinned.py --out data/results/scan_v2 --all` | `data/results/scan_v2/` (archive) |
| Repositories with snake_case hints | `python scripts/rescan_pinned.py --out data/results/scan_v2_nohints <repos>` | `data/results/scan_v2_nohints/` (archive) |
| Detector unit tests | `python -m pytest detector/python`; `cd detector/ts && npm test` | — |
| RQ1, development set | `python scripts/eval_rq1_c.py --workbook labeling/adjudication_v1/adjudication_40_proposed.xlsx --scan data/results/scan_v2` | console |
| RQ1, evaluation set | `python scripts/eval_rq1_c.py --workbook labeling/round2_v1/round2_eval_tasneem_only.xlsx --scan data/results/scan_v2` | `data/results/rq1_round2_eval_tasneem_only.txt` |
| RQ1, execution oracle (sample) | `python oracle/select_tools.py`; `python oracle/batch.py`; `python oracle/batch_report.py` | `oracle/batch/report.md` |
| RQ1, reference benchmark | `python oracle/reference.py scan`, `run`, `report` | `oracle/reference/report.md` |
| RQ1, mutation testing | `python scripts/mutation_test.py --per 15`; then `python scripts/mutation_gap_check.py` | `data/results/mutation_report.md`, `data/results/mutation/mutants.jsonl`, manual review `data/results/mutation_gap_review.md`; v2 run in `data/results/mutation_report_v2.md` |
| RQ1, mutation testing on a second (holdout) set of hosts | `python scripts/fetch_mutation_repos.py --need 15`; `python scripts/mutation_test.py --work data/tmp/mutation_work --tag holdout --per 15` | `data/results/mutation_report_holdout.md`, `data/results/mutation_holdout/`, `data/results/mutation_holdout_repos.csv` |
| Detector v3 rescan (same pinned commits) | `python scripts/rescan_pinned.py --out data/results/scan_v3_rescan <repos in data/results/scan_v3_repos.txt>`; `python scripts/merge_v3.py`; `python scripts/compare_v2_v3.py`; `python scripts/rq2_prevalence.py --scan data/results/scan_v3 --out data/results/rq2_v3.md` | `data/results/rq2_v2_v3.md`, `data/results/rq2_v3.md`, `data/results/scan_v3_rescan_manifest.csv` |
| RQ2, repository-clustered intervals, handler-only ablation, witness depth | `python scripts/rq2_cluster_ablation.py --scan data/results/scan_v2` | `data/results/rq2_cluster_ablation.md` |
| Round 2 change audit | (manual, from git history and the run logs) | `labeling/round2_v1/change_audit.md` |
| Replacement candidates for the tri-consistency sample | `python scripts/round2_replacements.py --need delete=2 execute=1 network=1` | `data/results/round2_replacements.md` |
| Idempotence feasibility | `python oracle/idempotence.py run` | `oracle/idempotence/report.md` |
| Time-limit sensitivity | `python oracle/timeout_check.py run` | `oracle/timeout_check/report.md` |
| RQ2, prevalence and variants | `python scripts/rq2_prevalence.py --scan data/results/scan_v2 --out data/results/rq2_v2.md` | `data/results/rq2_v2.md` |
| RQ2, v1 vs v2 | `python scripts/compare_v1_v2.py --out data/results/rq2_v1_v2_common.md` | `data/results/rq2_v1_v2_common.md` |
| RQ2, corrected prevalence | `python scripts/corrected_prevalence.py --scan data/results/scan_v2 --workbook ...` | `data/results/rq2_corrected_*.md` |
| RQ3, version history | `python scripts/rq3_git_history.py`; `python scripts/rq3_v2.py` | `data/results/rq3_summary.txt`, `data/results/rq3_v2_summary.md` |
| RQ3, reformatting check | `python scripts/rq3_reformat_check.py` | `data/results/rq3_reformat_summary.md` |
| RQ4, D↔A | `python scripts/eval_da.py` | `data/results/rq_da_40.md` |
| RQ4, tri-consistency | `python scripts/eval_tri.py` | `data/results/rq_tri_40.md` |
| RQ4, independent 20-tool sample: A at pinned commits | `python scripts/rq4_sample20_A.py` | `data/results/rq4_sample20_A.md`, `.csv` |
| RQ4, independent 20-tool sample (model-generated labels, frozen protocol in `data/rq4_sample20/inputs/`) | `python scripts/rq4_sample20.py`; sensitivity `--no-trace-rule --out data/results/rq_tri_sample20_notrace.md` | `data/results/rq_tri_sample20.md`, `data/results/rq_tri_sample20_notrace.md` |
| Description extraction with prompt 0.2 on 40 dev tools, and description mutation testing (model outputs from fresh sub-agents in `labeling/d_validation_v1/*_outputs/`) | `python scripts/d_validation.py build`; run the frozen prompt on each `*_inputs/batch_*.jsonl`; `python scripts/d_validation.py validate`; `python scripts/d_validation.py score` | `data/results/d_extraction_dev40.md`, `d_extraction_dev40_unseen.md`, `d_mutation.md` |
| Description extraction vs development reference (criteria frozen before scoring) | `python scripts/eval_d_extraction.py` | `data/results/d_extraction_dev.md` |
| RQ4 large-scale: scan the registry-linked repositories | `SCAN_RESULTS=data/results/scan_registry SCAN_MANIFEST=data/results/scan_registry_manifest.csv SCAN_WORK=data/tmp/scan_registry python scripts/scan_repos.py --dataset data/corpus_d/registry_repos.csv --workers 6` (3 download errors retried once with `--workers 1`) | `data/results/scan_registry/`, `data/results/scan_registry_manifest.csv` |
| RQ4 alignment feasibility study (registry-first), model-assisted tri-consistency (D from `data/corpus_d/D_current.jsonl`) | `python scripts/rq4_corpus.py` | `data/results/rq_tri_corpus.md` |
| Source-code-first coverage | `python scripts/coverage_code_first.py` | `data/results/coverage_code_first.md` |
| RQ4 source-code-first sample, 500 tools (model outputs from fresh sub-agents in `labeling/tri_sample500_v1/outputs/`) | `python scripts/tri_sample500.py build`; run prompt DA v0.2 on each `inputs/batch_*.jsonl`; `python scripts/tri_sample500.py validate`; `python scripts/tri_sample500.py analyse` | `data/results/rq_tri_sample500.md` |
| Post hoc: description-witnessed detection | `python scripts/tri_sample500_posthoc.py` | `data/results/rq_tri_sample500_posthoc.md` |
| Post hoc: coverage-aware sensitivity | `python scripts/disagreement.py coverage` | `data/results/rq_tri_sample500_coverage.md` |
| Post hoc: evidence-based disagreement analysis (analyst and description-check outputs from fresh sub-agents in `labeling/disagreement_v1/outputs/`) | `python scripts/disagreement.py build`; run `prompt_code_analyst.txt` on each `inputs/analyst_*.jsonl` and `prompt_d_check.txt` on `inputs/d_check.jsonl`; `python scripts/disagreement.py validate`; `python scripts/disagreement.py classify` | `data/results/disagreement_analysis.md` |
| Post hoc: call-depth sensitivity | `python scripts/depth_sensitivity.py mutation`; `python scripts/depth_sensitivity.py report` | `data/results/depth_sensitivity.md`, `data/results/depth_sensitivity/` |
| Extended C–D model and second independent sample (model outputs in `labeling/cd_v1/sample_b/outputs/`) | `python scripts/cd_extended.py build`; run prompt DA v0.2 on each `sample_b/inputs/batch_*.jsonl`; `python scripts/cd_extended.py validate`; `python scripts/cd_extended.py analyse` | `data/results/rq_tri_sample500b.md`, `data/results/rq_cd_extended.md` |
| RQ1, mutation testing, final holdout (after the v3 freeze) | `python scripts/fetch_mutation_repos.py --seed 2028 --scan data/results/scan_v3 --dest data/tmp/mutation_work_final --list data/results/mutation_final_repos.csv --exclude-list data/results/mutation_holdout_repos.csv`; `python scripts/mutation_test.py --work data/tmp/mutation_work_final --tag final --per 15` | `data/results/mutation_report_final.md` |
| D(t) pilot | `python labeling/da_claims_v02/build_pilot81.py` | `labeling/da_claims_v02/pilot_81_*` |
| D(t) pilot, second model run and agreement (model-generated, unreviewed) | `python labeling/da_claims_v02/second_run/verify_pilot.py` | `data/results/d_pilot_81.txt`, `labeling/da_claims_v02/second_run/` |

## Paper

| Output | Command |
|---|---|
| IEEE Access-style PDF | `python paper/build_ieee.py` → `paper/paper_ieee.pdf` |
| LaTeX for the IEEE Access template | `python paper/build_latex.py` → `paper/latex/main.tex` (see `paper/latex/README.md`) |
| Style checks | `python paper/check_sentences.py` (no sentence over 20 words), `python paper/check_latex.py` |
| Tri-consistency version (template V3): figures | `python paper/tri/figures/make_figures.py` → `paper/tri/figures/fig1.*`, `fig2.*` (needs Chrome or Edge) |
| Tri-consistency version: PDF and LaTeX | `python paper/build_tri.py` → `paper/tri/paper_tri.pdf`, `paper/tri/latex/main.tex` (+ `latex/figures/`) |
| Tri-consistency version: checks | `python paper/check_tri.py` (editing rules), `python paper/check_tri_numbers.py` (numbers against result files), `python paper/check_latex.py paper/tri/latex/main.tex` |

## Large outputs (not in git)

`python scripts/package_large_outputs.py` writes `replication_large/` with `scan_v1.zip`,
`scan_v2.zip`, `oracle_batch.zip`, `oracle_reference.zip`, `round2_sources.zip`,
`SHA256SUMS.txt` and `CONTENTS.md`. Deposit these archives (for example on Zenodo) and cite the DOI.
Verify a download with `sha256sum -c SHA256SUMS.txt`.

## Known limitations of the artifacts

- The development-set adjudications were proposed by an LLM; both annotators discussed them and reached consensus (2026-12-07).
- The evaluation set was labeled by one annotator; two of its 20 repositories were deleted upstream.
- The execution oracle needs Docker and runs only servers that start without credentials.
