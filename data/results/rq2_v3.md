# RQ2 prevalence and sensitivity (data/results/scan_v3)

Tools with explicit annotations: 32,353 in 2,163 repos.
Detector output only (candidate inconsistencies); read with RQ1 precision and recall.
95% CI: Wilson, tools treated as independent (repos cluster tools, so the true interval is wider).

| Variant | Tools inconsistent | 95% CI | Repos with one | readOnly | nondestructive | closedworld |
|---|---|---|---|---|---|---|
| main | 3,218/32,353 (9.9%) | 9.6-10.3% | 509/2,163 (23.5%) | 1,379/19,143 (7.2%) | 877/7,279 (12.0%) | 1,073/14,403 (7.4%) |
| strict | 4,163/32,353 (12.9%) | 12.5-13.2% | 614/2,163 (28.4%) | 2,148/19,143 (11.2%) | 1,099/7,279 (15.1%) | 1,073/14,403 (7.4%) |
| m3_aligned | 3,218/32,353 (9.9%) | 9.6-10.3% | 509/2,163 (23.5%) | 1,379/19,143 (7.2%) | 877/7,279 (12.0%) | 1,073/14,403 (7.4%) |
| m2b | 2,961/32,353 (9.2%) | 8.8-9.5% | 469/2,163 (21.7%) | 1,379/19,143 (7.2%) | 587/7,279 (8.1%) | 1,073/14,403 (7.4%) |
| config_open | 3,518/32,353 (10.9%) | 10.5-11.2% | 521/2,163 (24.1%) | 1,379/19,143 (7.2%) | 877/7,279 (12.0%) | 1,392/14,403 (9.7%) |
| toctou | 3,228/32,353 (10.0%) | 9.7-10.3% | 510/2,163 (23.6%) | 1,379/19,143 (7.2%) | 887/7,279 (12.2%) | 1,073/14,403 (7.4%) |
| owner_cap | 3,217/32,331 (10.0%) | 9.6-10.3% | 508/2,159 (23.5%) | 1,379/19,134 (7.2%) | 876/7,271 (12.0%) | 1,073/14,395 (7.5%) |

Variants: see the docstring of scripts/rq2_prevalence.py. `toctou` and `config_open` only differ
from `main` on detector v2 output (v1 records no mode_basis and no config/relative world).
