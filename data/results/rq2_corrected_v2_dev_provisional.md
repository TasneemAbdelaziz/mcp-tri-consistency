# RQ2 corrected by RQ1 (data/results/scan_v2)

Labels: adjudication_40_proposed.xlsx (39 final tools). Lenient.
true rate = flagged rate x precision / recall; 95% interval from Jeffreys posteriors (Monte Carlo).

| Family | tools where it applies | flagged | precision (tp/tp+fp) | recall (tp/tp+fn) | corrected rate | 95% interval |
|---|---|---|---|---|---|---|
| closedworld | 14,400 | 1,069 (7.4%) | 1/1 (1.00) | 1/1 (1.00) | 7.4% | 1.4-37.4% |
| nondestructive | 7,277 | 867 (11.9%) | 4/6 (0.67) | 4/7 (0.57) | 13.9% | 5.5-35.5% |
| readOnly | 19,142 | 1,349 (7.0%) | 5/5 (1.00) | 5/6 (0.83) | 8.5% | 5.2-14.8% |

A family's rate is among the tools where its hint is explicit (e.g. openWorldHint=false).
Families overlap within a tool, so they are not summed into one tool-level rate.
