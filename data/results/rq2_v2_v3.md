# Detector v2 vs v3 (same pinned commits)

v3 changes only the Python analysis: methods of classes defined in the handler's own module are
followed (`x = C(); x.m()`, `C().m()`). The gap was found by mutation testing
(`data/results/mutation_report_v2.md` -> `data/results/mutation_report.md`).

Rescan: the 680 repositories with Python tools (`data/results/scan_v3_py_repos.txt`), at the same
pinned commits; 675 rescanned, 4 deleted upstream and 1 failed download (these keep v2 records).
Merge: `python scripts/merge_v3.py`; prevalence: `python scripts/rq2_prevalence.py --scan data/results/scan_v3 --out data/results/rq2_v3.md`.

| Measure | v2 | v3 |
|---|---|---|
| Annotated tools | 32,350 | 32,353 |
| Inconsistent, lenient | 3,176 (9.8%, CI 9.5-10.1) | 3,179 (9.8%, CI 9.5-10.2) |
| Inconsistent, strict | 4,080 (12.6%) | 4,086 (12.6%) |
| Repositories with one (lenient) | 503 (23.3%) | 504 (23.3%) |
| readOnlyHint=true flagged | 1,349/19,142 (7.0%) | 1,350/19,143 (7.1%) |
| destructiveHint=false flagged | 867/7,277 (11.9%) | 867/7,279 (11.9%) |
| openWorldHint=false flagged | 1,069/14,400 (7.4%) | 1,072/14,403 (7.4%) |
| Range across rule variants | 9.0-12.6% | 9.0-12.6% |

On the 17,617 Python tools present in both versions:
- lenient verdicts changed: 0 (689 flagged in both);
- strict rule sets changed: 5 tools; 3 tools newly flagged in strict mode only, through bookkeeping
  writes (R1) inside class methods (ocm-mcp-server); 2 already-flagged tools gained further rules;
- tools with additional detected effects: 47.

The 3 tools found only by v3 (RishiMadhavan-ui/hackmidwest-2026, services/mcp-store) are not due to
the fix: that folder uses snake_case hints, while the repository's other folder uses camelCase, so the
v2 snake_case rescan (repositories without camelCase hints only) skipped it. All 3 are flagged.
