# RQ2 prevalence and sensitivity (data/results/scan_v2)

Tools with explicit annotations: 32,350 in 2,163 repos.
Detector output only (candidate inconsistencies); read with RQ1 precision and recall.
95% CI: Wilson, tools treated as independent (repos cluster tools, so the true interval is wider).

| Variant | Tools inconsistent | 95% CI | Repos with one | readOnly | nondestructive | closedworld |
|---|---|---|---|---|---|---|
| main | 3,176/32,350 (9.8%) | 9.5-10.1% | 503/2,163 (23.3%) | 1,349/19,142 (7.0%) | 867/7,277 (11.9%) | 1,069/14,400 (7.4%) |
| strict | 4,080/32,350 (12.6%) | 12.3-13.0% | 608/2,163 (28.1%) | 2,092/19,142 (10.9%) | 1,074/7,277 (14.8%) | 1,069/14,400 (7.4%) |
| m3_aligned | 3,176/32,350 (9.8%) | 9.5-10.1% | 503/2,163 (23.3%) | 1,349/19,142 (7.0%) | 867/7,277 (11.9%) | 1,069/14,400 (7.4%) |
| m2b | 2,921/32,350 (9.0%) | 8.7-9.3% | 464/2,163 (21.5%) | 1,349/19,142 (7.0%) | 579/7,277 (8.0%) | 1,069/14,400 (7.4%) |
| config_open | 3,475/32,350 (10.7%) | 10.4-11.1% | 516/2,163 (23.9%) | 1,349/19,142 (7.0%) | 867/7,277 (11.9%) | 1,387/14,400 (9.6%) |
| toctou | 3,186/32,350 (9.8%) | 9.5-10.2% | 504/2,163 (23.3%) | 1,349/19,142 (7.0%) | 877/7,277 (12.1%) | 1,069/14,400 (7.4%) |
| owner_cap | 3,175/32,328 (9.8%) | 9.5-10.2% | 502/2,159 (23.3%) | 1,349/19,133 (7.1%) | 866/7,269 (11.9%) | 1,069/14,392 (7.4%) |

Variants: see the docstring of scripts/rq2_prevalence.py. `toctou` and `config_open` only differ
from `main` on detector v2 output (v1 records no mode_basis and no config/relative world).
