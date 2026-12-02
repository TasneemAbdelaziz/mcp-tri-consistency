# RQ2 corrected by RQ1 (data/results/scan_v2)

Labels: round2_eval_tasneem_only.xlsx (18 final tools). Lenient.
true rate = flagged rate x precision / recall; 95% interval from Jeffreys posteriors (Monte Carlo).

| Family | tools where it applies | flagged | precision (tp/tp+fp) | recall (tp/tp+fn) | corrected rate | 95% interval |
|---|---|---|---|---|---|---|
| closedworld | 14,400 | 1,069 | 0/2 | 0/0 | - | no true positive in the labels |
| nondestructive | 7,277 | 867 | 0/1 | 0/2 | - | no true positive in the labels |
| readOnly | 19,142 | 1,349 (7.0%) | 3/3 (1.00) | 3/5 (0.60) | 11.7% | 5.0-30.5% |

A family's rate is among the tools where its hint is explicit (e.g. openWorldHint=false).
Families overlap within a tool, so they are not summed into one tool-level rate.
