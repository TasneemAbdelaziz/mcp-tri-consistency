# RQ2: repository-clustered intervals and handler-only ablation (data/results/scan_v2)

Tools: 32,350 in 2,163 repositories. Cluster bootstrap over repositories, 2000 draws, seed 2026; percentile 95% interval.

| Measure | Flagged | Rate | 95% CI (clustered) |
|---|---|---|---|
| all | 3,176/32,350 | 9.8% | 8.2-11.6% |
| all_handler_only | 337/32,350 | 1.0% | 0.8-1.4% |
| readOnly | 1,349/19,142 | 7.0% | 5.5-8.7% |
| readOnly_handler_only | 116/19,142 | 0.6% | 0.3-0.9% |
| nondestructive | 867/7,277 | 11.9% | 9.2-15.2% |
| nondestructive_handler_only | 196/7,277 | 2.7% | 1.8-3.8% |
| closedworld | 1,069/14,400 | 7.4% | 5.1-9.9% |
| closedworld_handler_only | 29/14,400 | 0.2% | 0.1-0.3% |

Shortest witness call path per flagged tool (0 = effect in the handler body):

| Calls from the handler | Tools | Share |
|---|---|---|
| 0 | 337 | 10.6% |
| 1 | 811 | 25.5% |
| 2 | 1,153 | 36.3% |
| 3 | 875 | 27.6% |
