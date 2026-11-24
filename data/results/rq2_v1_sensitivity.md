# RQ2 prevalence and sensitivity (data/results/scan)

Tools with explicit annotations: 33,021 in 2,204 repos.
Detector output only (candidate inconsistencies); read with RQ1 precision and recall.
95% CI: Wilson, tools treated as independent (repos cluster tools, so the true interval is wider).

| Variant | Tools inconsistent | 95% CI | Repos with one | readOnly | nondestructive | closedworld |
|---|---|---|---|---|---|---|
| main | 3,700/33,021 (11.2%) | 10.9-11.5% | 542/2,204 (24.6%) | 1,533/19,517 (7.9%) | 908/7,457 (12.2%) | 1,389/14,560 (9.5%) |
| strict | 4,586/33,021 (13.9%) | 13.5-14.3% | 631/2,204 (28.6%) | 2,281/19,517 (11.7%) | 1,103/7,457 (14.8%) | 1,389/14,560 (9.5%) |
| m3_aligned | 3,700/33,021 (11.2%) | 10.9-11.5% | 542/2,204 (24.6%) | 1,533/19,517 (7.9%) | 908/7,457 (12.2%) | 1,389/14,560 (9.5%) |
| m2b | 3,456/33,021 (10.5%) | 10.1-10.8% | 509/2,204 (23.1%) | 1,533/19,517 (7.9%) | 621/7,457 (8.3%) | 1,389/14,560 (9.5%) |
| config_open | 3,700/33,021 (11.2%) | 10.9-11.5% | 542/2,204 (24.6%) | 1,533/19,517 (7.9%) | 908/7,457 (12.2%) | 1,389/14,560 (9.5%) |
| toctou | 3,700/33,021 (11.2%) | 10.9-11.5% | 542/2,204 (24.6%) | 1,533/19,517 (7.9%) | 908/7,457 (12.2%) | 1,389/14,560 (9.5%) |
| owner_cap | 3,699/32,999 (11.2%) | 10.9-11.6% | 541/2,200 (24.6%) | 1,533/19,508 (7.9%) | 907/7,449 (12.2%) | 1,389/14,552 (9.5%) |

Variants: see the docstring of scripts/rq2_prevalence.py. `toctou` and `config_open` only differ
from `main` on detector v2 output (v1 records no mode_basis and no config/relative world).
