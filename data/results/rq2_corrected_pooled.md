# RQ2 corrected by RQ1 (data/results/scan_v2)

Labels: round2_eval_tasneem_only.xlsx, adjudication_40_proposed.xlsx (57 final tools). Lenient.
true rate = flagged rate x precision / recall; 95% interval from Jeffreys posteriors (Monte Carlo).

| Family | tools where it applies | flagged | precision (tp/tp+fp) | recall (tp/tp+fn) | corrected rate | 95% interval |
|---|---|---|---|---|---|---|
| closedworld | 14,400 | 1,069 (7.4%) | 1/3 (0.33) | 1/1 (1.00) | 2.5% | 0.4-21.2% |
| nondestructive | 7,277 | 867 (11.9%) | 4/7 (0.57) | 4/9 (0.44) | 15.3% | 5.5-42.4% |
| readOnly | 19,142 | 1,349 (7.0%) | 8/8 (1.00) | 8/11 (0.73) | 9.7% | 6.7-15.5% |

A family's rate is among the tools where its hint is explicit (e.g. openWorldHint=false).
Families overlap within a tool, so they are not summed into one tool-level rate.
