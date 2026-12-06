"""Check that the key numbers stated in the paper appear in the result files they come from.

Each entry: a number as written in the paper, the result file, and the text expected in that file.
Usage: python paper/check_numbers.py   (exit code 1 if any number is missing in the paper or its source)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
paper = "\n".join((ROOT / "paper" / f).read_text(encoding="utf-8") for f in ("intro_background.md", "draft_sections.md", "build_ieee.py"))
CHECKS = [
    # (in the paper, source file, in the source)
    ("9.8%", "data/results/rq2_v2.md", "3,176/32,350 (9.8%)"),
    ("9.5–10.1", "data/results/rq2_v2.md", "9.5-10.1%"),
    ("23.3%", "data/results/rq2_v2.md", "503/2,163 (23.3%)"),
    ("12.6%", "data/results/rq2_v2.md", "4,080/32,350 (12.6%)"),
    ("9.0%", "data/results/rq2_v2.md", "2,921/32,350 (9.0%)"),
    ("32,350", "data/results/rq2_v2.md", "32,350 in 2,163 repos"),
    ("11.0% (95% CI 10.7–11.4)", "data/results/rq2_v1_v2_common.md", "3,497/31,766 (11.0%, CI 10.7-11.4)"),
    ("349", "data/results/rq2_v1_v2_common.md", "| flagged -> clean | 349 |"),
    ("11.9% of 7,277", "data/results/rq2_v2.md", "867/7,277 (11.9%)"),
    ("7.4% of 14,400", "data/results/rq2_v2.md", "1,069/14,400 (7.4%)"),
    ("7.0% of 19,142", "data/results/rq2_v2.md", "1,349/19,142 (7.0%)"),
    ("87.3%", "data/results/rq3_v2_summary.md", "| born | 2621 | 87.3% |"),
    ("12.7%", "data/results/rq3_v2_summary.md", "| drift | 380 | 12.7% |"),
    ("1,384", "data/results/rq3_v2_summary.md", "1384 of 2621 born pairs"),
    ("48 of 458", "data/results/rq3_v2_summary.md", "48 of 458 (10.5%)"),
    ("409 of 1,618", "data/results/rq3_v2_summary.md", "409 of 1618 (25.3%)"),
    ("Only 56 of them (12%)", "data/results/rq3_reformat_summary.md", "| 53 (14%)"),
    ("242 (75%)", "oracle/batch/report.md", "| start_failed | 120 |"),
    ("78 annotated tools", "oracle/reference/report.md", "Annotated tools: 78; flagged by the detector (strict): 12."),
    ("| M3 (`readOnlyHint=true`) | lenient | 3 | 0 | 2 | 3 | 2 | 1.00 | 0.60 |", "data/results/rq1_round2_eval_tasneem_only.txt", "M3         10       5      2   3   0   2   3       1.00   0.60"),
    ("9.7% (6.7–15.5%)", "data/results/rq2_corrected_pooled.md", "9.7% | 6.7-15.5%"),
    ("11.7% (5.0–30.5%)", "data/results/rq2_corrected_round2.md", "11.7% | 5.0-30.5%"),
    ("| all hints | 51 | 33 | 10 | 0 | 1 | 7 |", "data/results/rq_tri_40.md", "| all hints | 51 | 33 | 10 | 0 | 1 | 7 |"),
    ("| all effects | 51 | 18 | 4 | 29 | 0 |", "data/results/rq_tri_40.md", "| all effects | 51 | 18 | 4 | 29 | 0 |"),
    ("706 of 792 positive mutants (89%)", "data/results/mutation_report_v2.md", "706/792 (89%)"),
    ("| negative mutants (false alarms) | 0 of 43 | 0 of 36 |", "data/results/mutation_report.md", "| negative (false alarm) | 0/79 (0%) |"),
    ("1,029 valid mutants, 77 discarded", "data/results/mutation_report.md", "Mutants run: 1029 valid; invalid or errors: 77"),
    ("| behind four or five helpers | 0 of 86 | 0 of 72 |", "data/results/mutation_report_v2.md", "Beyond the bound (d4, d5): 0/158 (0%)"),
    ("8 of 958 annotated Python handlers (0.8%)", "data/results/mutation_report.md", "958; handler instantiates a same-module class: 8 (0.8%)"),
    ("none has an effect", "data/results/mutation_gap_review.md", "Result: 0 of 8 handlers have an effect hidden behind the gap."),
    ("kills all 792 mutants within the call depth", "data/results/mutation_report.md", "792/792 (100%)"),
    ("0 of 86 (v3: 86 of 86)", "data/results/mutation_report.md", "| obj | 43/43 (100%)"),
    ("675 available repositories with Python tools", "data/results/rq2_v2_v3.md", "675 rescanned"),
    ("No lenient verdict changed", "data/results/rq2_v2_v3.md", "lenient verdicts changed: 0"),
    ("first 81 census descriptions", "data/results/d_pilot_81.txt", "Pilot: 81 tools"),
    ("112 claims and flagged 24 tools", "data/results/d_pilot_81.txt", "112 first-run claims"),
    ("67 of 81 tools (82.7%)", "data/results/d_pilot_81.txt", "agreement 67/81 (effect, polarity)"),
    ("60 of 81 (74.1%)", "data/results/d_pilot_81.txt", "60/81 (structured)"),
    ("flagged 24 tools for review", "data/results/d_pilot_81.txt", "needs_review 24/81 first run"),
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
    print(f"{status:30} {in_paper[:45]:45} <- {src}")
print(f"\n{len(CHECKS) - bad} of {len(CHECKS)} numbers match their sources")
sys.exit(1 if bad else 0)
