"""Key numbers of the tri-consistency paper (paper/tri/paper.md + abstract) against their result files.

Each entry: text as written in the paper, result file, text expected in that file.
Usage: python paper/check_tri_numbers.py   (exit code 1 if any number is missing in the paper or its source)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
paper = (ROOT / "paper/tri/paper.md").read_text(encoding="utf-8") + (ROOT / "paper/build_tri.py").read_text(encoding="utf-8")
R = "data/results/"
CHECKS = [
    # RQ2, detector v2
    ("3,176 of 32,350 tools (9.8%)", R + "rq2_v2.md", "3,176/32,350 (9.8%)"),
    ("The Wilson interval is 9.5–10.1%", R + "rq2_v2.md", "9.5-10.1%"),
    ("503 of 2,163 repositories (23.3%)", R + "rq2_v2.md", "503/2,163 (23.3%)"),
    ("| strict | 4,080 | 12.6% |", R + "rq2_v2.md", "4,080/32,350 (12.6%)"),
    ("| M2b | 2,921 | 9.0% |", R + "rq2_v2.md", "2,921/32,350 (9.0%)"),
    ("| config-open | 3,475 | 10.7% |", R + "rq2_v2.md", "3,475/32,350 (10.7%)"),
    ("| TOCTOU | 3,186 | 9.8% |", R + "rq2_v2.md", "3,186/32,350 (9.8%)"),
    ("| owner-cap | 3,175 | 9.8% |", R + "rq2_v2.md", "3,175/32,328 (9.8%)"),
    ("7.0% of `readOnlyHint=true` tools", R + "rq2_v2.md", "1,349/19,142 (7.0%)"),
    ("11.9% for `destructiveHint=false`", R + "rq2_v2.md", "867/7,277 (11.9%)"),
    ("7.4% for `openWorldHint=false`", R + "rq2_v2.md", "1,069/14,400 (7.4%)"),
    # coverage and v3
    ("3,176 of 28,999 (11.0%)", R + "rq2_v2_v3.md", "3,176/28,999 = 11.0%"),
    ("no handler for 3,351 tools (10.4%)", R + "rq2_v2_v3.md", "unanalyzed: 3,351 (10.4%)"),
    ("| tools flagged, lenient | 11.2% | 9.8% | 9.9% |", R + "rq2_v2_v3.md", "3,218/32,353 = 9.9%"),
    ("| tools without a resolved handler | – | 10.4% | 8.9% |", R + "rq2_v2_v3.md", "unanalyzed: 2,889 (8.9%)"),
    ("| tools flagged among resolved handlers | – | 11.0% | 10.9% |", R + "rq2_v2_v3.md", "3,218/29,464 = 10.9%"),
    ("| repositories flagged, lenient | 24.6% | 23.3% | 23.5% |", R + "rq2_v2_v3.md", "509/2,163 (23.5%)"),
    ("| tools flagged, strict | 13.9% | 12.6% | 12.9% |", R + "rq2_v2_v3.md", "4,163/32,353 = 12.9%"),
    ("resolves 462 more handlers", R + "rq2_v2_v3.md", "entry newly analyzed: 462"),
    ("flags 39 more tools", R + "rq2_v2_v3.md", "lenient new: 39"),
    ("23 come from one shared wrapper", R + "rq2_v2_v3.md", "hamzakammar/mcp-workspace: 23"),
    # clustered intervals and ablation
    ("The repository-clustered interval is 8.2–11.6%", R + "rq2_cluster_ablation.md", "| all | 3,176/32,350 | 9.8% | 8.2-11.6% |"),
    ("clustered CI 5.5–8.7%", R + "rq2_cluster_ablation.md", "| readOnly | 1,349/19,142 | 7.0% | 5.5-8.7% |"),
    ("(9.2–15.2%)", R + "rq2_cluster_ablation.md", "| nondestructive | 867/7,277 | 11.9% | 9.2-15.2% |"),
    ("(5.1–9.9%)", R + "rq2_cluster_ablation.md", "| closedworld | 1,069/14,400 | 7.4% | 5.1-9.9% |"),
    ("flags 337 tools (1.0%)", R + "rq2_cluster_ablation.md", "| all_handler_only | 337/32,350 | 1.0% |"),
    ("in the handler body for 10.6%", R + "rq2_cluster_ablation.md", "| 0 | 337 | 10.6% |"),
    ("one call away for 25.5%, two for 36.3% and three for 27.6%", R + "rq2_cluster_ablation.md", "| 3 | 875 | 27.6% |"),
    # v1
    ("v1 flagged 11.0% (95% Confidence Interval (CI) 10.7–11.4%)", R + "rq2_v1_v2_common.md", "3,497/31,766 (11.0%, CI 10.7-11.4)"),
    ("turned 349 flagged tools clean", R + "rq2_v1_v2_common.md", "| flagged -> clean | 349 |"),
    # corrected prevalence
    ("9.7% for `readOnlyHint` (6.7–15.5%)", R + "rq2_corrected_pooled.md", "9.7% | 6.7-15.5%"),
    ("11.7% (5.0–30.5%)", R + "rq2_corrected_round2.md", "11.7% | 5.0-30.5%"),
    # RQ1
    ("| M3 (`readOnlyHint=true`) | lenient | 3 | 0 | 2 | 3 | 2 | 1.00 | 0.60 |", R + "rq1_round2_eval_tasneem_only.txt",
     "M3         10       5      2   3   0   2   3       1.00   0.60"),
    ("flagged 12 of the 78 tools", "oracle/reference/report.md", "Annotated tools: 78; flagged by the detector (strict): 12."),
    ("killed 706 of 792 positive mutants", R + "mutation_report_v2.md", "706/792 (89%)"),
    ("1,029 valid mutants and 77 discarded", R + "mutation_report.md", "Mutants run: 1029 valid; invalid or errors: 77"),
    ("Detector v3 kills all 792", R + "mutation_report.md", "792/792 (100%)"),
    ("| negative mutants (false alarms) | 0 of 79 | 0 of 79 | 0 of 103 |", R + "mutation_report_holdout.md", "| negative (false alarm) | 0/103 (0%) |"),
    ("1,336 valid mutants and 211 discarded", R + "mutation_report_holdout.md", "Mutants run: 1336 valid; invalid or errors: 211"),
    ("kills all 1,027 positive mutants", R + "mutation_report_holdout.md", "1027/1027 (100%)"),
    ("1,028 valid mutants and 129 discarded", R + "mutation_report_final.md", "Mutants run: 1028 valid; invalid or errors: 129"),
    ("Frozen v3 kills all 791 positive mutants", R + "mutation_report_final.md", "791/791 (100%)"),
    ("| 0 of 103 | 0 of 79 |", R + "mutation_report_final.md", "| negative (false alarm) | 0/79 (0%) |"),
    ("first run produced 112 claims and flagged 24 tools", R + "d_pilot_81.txt", "112 first-run claims"),
    ("67 of 81 tools (82.7%)", R + "d_pilot_81.txt", "agreement 67/81 (effect, polarity)"),
    ("60 of 81 (74.1%)", R + "d_pilot_81.txt", "60/81 (structured)"),
    # RQ3
    ("| inconsistent since the annotation was written | 88.5% | 87.3% |", R + "rq3_v2_summary.md", "| born | 2621 | 87.3% |"),
    ("| code changed after the annotation (drift) | 11.5% | 12.7% |", R + "rq3_summary.txt", "drift share of classified 11.5%"),
    ("| 1,676 of 3,031 | 1,384 of 2,621 |", R + "rq3_v2_summary.md", "1384 of 2621 born pairs"),
    ("| 1,676 of 3,031 |", R + "rq3_summary.txt", "born 3031"),
    ("409 of 1,618 (25.3%)", R + "rq3_v2_summary.md", "409 of 1618 (25.3%)"),
    ("48 of 458 (10.5%)", R + "rq3_v2_summary.md", "48 of 458 (10.5%)"),
    # RQ4
    ("| all hints | 51 | 33 | 10 | 0 | 1 | 7 |", R + "rq_tri_40.md", "| all hints | 51 | 33 | 10 | 0 | 1 | 7 |"),
    ("| all effects | 51 | 18 | 4 | 29 | 0 |", R + "rq_tri_40.md", "| all effects | 51 | 18 | 4 | 29 | 0 |"),
    # RQ4, independent 20-tool sample (model-generated labels, scripts/rq4_sample20.py)
    ("| all hints | 29 | 11 | 5 | 0 | 1 | 12 |", R + "rq_tri_sample20.md", "| all hints | 29 | 11 | 5 | 0 | 1 | 12 |"),
    ("| `readOnlyHint=true` | 12 | 3 | 4 | 0 | 1 | 4 |", R + "rq_tri_sample20.md", "| `readOnlyHint=true` | 12 | 3 | 4 | 0 | 1 | 4 |"),
    ("| `destructiveHint=false` | 6 | 1 | 1 | 0 | 0 | 4 |", R + "rq_tri_sample20.md", "| `destructiveHint=false` | 6 | 1 | 1 | 0 | 0 | 4 |"),
    ("| `openWorldHint=false` | 11 | 7 | 0 | 0 | 0 | 4 |", R + "rq_tri_sample20.md", "| `openWorldHint=false` | 11 | 7 | 0 | 0 | 0 | 4 |"),
    ("one description divergence appears and nine pairs remain unresolved", R + "rq_tri_sample20_notrace.md", "| all hints | 29 | 13 | 5 | 1 | 1 | 9 |"),
    ("Descriptions state 13 of them (35%) and never mention 19 (51%)", R + "rq_tri_sample20.md", "| all effects | 37 | 13 | 2 | 19 | 3 | 5 |"),
    ("One claims a deletion that the code lacks", R + "rq_tri_sample20.md", "the code does not have): delete 1."),
    ("flags 4 of 7 read-only contradictions and none of 3 destructive ones", R + "rq_tri_sample20.md", "| `readOnlyHint=true` | 10 | 7 | 4 | 7 | 3 | 0 | 0 |"),
    ("none of 3 destructive ones", R + "rq_tri_sample20.md", "| `destructiveHint=false` | 5 | 3 | 1 | 1 | 3 | 1 | 0 |"),
    # description extraction, development set (scripts/eval_d_extraction.py, scripts/d_validation.py)
    ("| sealed output, 17 tools | basic | all five | 17 | 1 | 1 | 0.94 (0.74–0.99)", R + "d_extraction_dev.md", "| **all five (micro)** | 17 | 1 | 1 | 66 | 0.94 (74–99%) | 0.94 (74–99%) | 0.94 |"),
    ("| sealed output, 17 tools | detailed | all five | 15 | 3 | 3 | 0.83 (0.61–0.94)", R + "d_extraction_dev.md", "| **all five (micro)** | 15 | 3 | 3 | 66 | 0.83 (61–94%) | 0.83 (61–94%) | 0.83 |"),
    ("| prompt 0.2, 40 tools | basic | all five | 39 | 0 | 6 | 1.00 (0.91–1.00) | 0.87 (0.74–0.94) | 0.93 |", R + "d_extraction_dev40.md", "| **all five (micro)** | 39 | 0 | 6 | 155 | 1.00 (91–100%) | 0.87 (74–94%) | 0.93 |"),
    ("| 18 | 0 | 3 | 1.00 (0.82–1.00) | 0.86 (0.65–0.95) | 0.92 |", R + "d_extraction_dev40.md", "| **behavioral four (micro)** | 18 | 0 | 3 | 139 | 1.00 (82–100%) | 0.86 (65–95%) | 0.92 |"),
    ("| prompt 0.2, 37 unseen tools | basic | all five | 36 | 0 | 5 | 1.00 (0.90–1.00) | 0.88 (0.74–0.95) | 0.94 |", R + "d_extraction_dev40_unseen.md", "| **all five (micro)** | 36 | 0 | 5 | 144 | 1.00 (90–100%) | 0.88 (74–95%) | 0.94 |"),
    ("Four-class stance agreement is 0.94 (κ 0.87)", R + "d_extraction_dev40.md", "Accuracy 0.94; Cohen's kappa 0.87 over 200 units."),
    ("All 61 evidence spans are exact substrings", R + "d_extraction_dev40.md", "exact-substring evidence: 61 of 61."),
    ("All five denials in the reference are found", R + "d_extraction_dev40.md", "| all five (micro) | 5 | 0 | 0 | 195 |"),
    ("agree in 47 of 53 cases", R + "d_extraction_dev40.md", "| DM1 | 19 | 16 | 0 | 1 | 0 | 2 |"),
    ("Seventeen development tools have model output", R + "d_extraction_dev.md", "Tools with model output: 17 of 40."),
    ("| all | | 190 of 200 | 10 |", R + "d_mutation.md", "| all |  | 200 | 190/200 (91–97%) | 190/200 (91–97%) | 10 | 0 |"),
    ("| other actor | `The user must delete the file manually afterwards.` | 10 of 20 | 10 |", R + "d_mutation.md", "| O9 | The user must delete the file manually afterwards. | 20 | 10/20 (30–70%) | 10/20 (30–70%) | 10 | 0 |"),
    # RQ4 large-scale, model-assisted (scripts/rq4_corpus.py)
    ("| eligible tools | 27 |", R + "rq_tri_corpus.md", "| **eligible tools** | **27** |"),
    ("| excluded: no GitHub repository in the registry entry | 1,279 |", R + "rq_tri_corpus.md", "| excluded: no GitHub repository in the registry entry | 1279 |"),
    ("| excluded: no annotation in the repository code | 1,224 |", R + "rq_tri_corpus.md", "(no_hints) | 1224 |"),
    ("| excluded: tool name not registered in the code | 414 |", R + "rq_tri_corpus.md", "| excluded: tool name not registered in the code | 414 |"),
    ("| excluded: repository deleted or private | 382 |", R + "rq_tri_corpus.md", "(unreachable) | 382 |"),
    ("(other version) | 249 |", R + "rq_tri_corpus.md", "(other version) | 249 |"),
    ("| excluded: no readable annotation on the registration | 34 |", R + "rq_tri_corpus.md", "| excluded: no readable annotations in the code | 34 |"),
    ("several repositories of one server | 8 |", R + "rq_tri_corpus.md", "(identity ambiguous) | 8 |"),
    ("Twenty-one pairs are consistent, and five remain unresolved", R + "rq_tri_corpus.md", "| all hints | 26 | 21 | 0 | 0 | 0 | 5 |"),
    ("The detector resolves the handler of 24 eligible tools", R + "rq_tri_corpus.md", "Eligible tools with a resolved handler: 24."),
    ("network access in 24 handlers, and no description mentions it", R + "rq_tri_corpus.md", "| network | 24 | 0 | 0 | 24 | 0 |"),
    ("They come from four repositories", R + "rq_tri_corpus.md", "Repositories: 4; servers: 4."),
]
bad = 0
for in_paper, src, in_src in CHECKS:
    p_ok = in_paper in paper
    try:
        s_ok = in_src in (ROOT / src).read_text(encoding="utf-8")
    except OSError:
        s_ok = False
    status = "ok" if p_ok and s_ok else "MISSING " + ("in paper " if not p_ok else "") + ("in source" if not s_ok else "")
    bad += status != "ok"
    print(f"{status:30} {in_paper[:50]:50} <- {src}")
print(f"\n{len(CHECKS) - bad} of {len(CHECKS)} numbers match their sources")
sys.exit(1 if bad else 0)
