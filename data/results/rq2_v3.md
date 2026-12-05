# RQ2 prevalence and sensitivity (data/results/scan_v3)

Tools with explicit annotations: 32,353 in 2,163 repos.
Detector output only (candidate inconsistencies); read with RQ1 precision and recall.
95% CI: Wilson, tools treated as independent (repos cluster tools, so the true interval is wider).

| Variant | Tools inconsistent | 95% CI | Repos with one | readOnly | nondestructive | closedworld |
|---|---|---|---|---|---|---|
| main | 3,179/32,353 (9.8%) | 9.5-10.2% | 504/2,163 (23.3%) | 1,350/19,143 (7.1%) | 867/7,279 (11.9%) | 1,072/14,403 (7.4%) |
| strict | 4,086/32,353 (12.6%) | 12.3-13.0% | 609/2,163 (28.2%) | 2,093/19,143 (10.9%) | 1,077/7,279 (14.8%) | 1,072/14,403 (7.4%) |
| m3_aligned | 3,179/32,353 (9.8%) | 9.5-10.2% | 504/2,163 (23.3%) | 1,350/19,143 (7.1%) | 867/7,279 (11.9%) | 1,072/14,403 (7.4%) |
| m2b | 2,924/32,353 (9.0%) | 8.7-9.4% | 465/2,163 (21.5%) | 1,350/19,143 (7.1%) | 579/7,279 (8.0%) | 1,072/14,403 (7.4%) |
| config_open | 3,479/32,353 (10.8%) | 10.4-11.1% | 516/2,163 (23.9%) | 1,350/19,143 (7.1%) | 867/7,279 (11.9%) | 1,391/14,403 (9.7%) |
| toctou | 3,189/32,353 (9.9%) | 9.5-10.2% | 505/2,163 (23.3%) | 1,350/19,143 (7.1%) | 877/7,279 (12.0%) | 1,072/14,403 (7.4%) |
| owner_cap | 3,178/32,331 (9.8%) | 9.5-10.2% | 503/2,159 (23.3%) | 1,350/19,134 (7.1%) | 866/7,271 (11.9%) | 1,072/14,395 (7.4%) |

Variants: see the docstring of scripts/rq2_prevalence.py. `toctou` and `config_open` only differ
from `main` on detector v2 output (v1 records no mode_basis and no config/relative world).
