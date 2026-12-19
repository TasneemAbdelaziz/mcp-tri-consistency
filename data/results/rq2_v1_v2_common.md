# Detector v1 vs v2 on common repos (2,734 repos rescanned so far)

Tools with explicit annotations: v1 31,766, v2 32,350 (repos with such tools: v1 2,122, v2 2,163).
Same pinned commits; the difference is the detector only.

| Variant | v1 inconsistent | v2 inconsistent | v1 repos | v2 repos |
|---|---|---|---|---|
| main | 3,497/31,766 (11.0%, CI 10.7-11.4) | 3,176/32,350 (9.8%, CI 9.5-10.1) | 523/2,122 (24.6%) | 503/2,163 (23.3%) |
| strict | 4,324/31,766 (13.6%, CI 13.2-14.0) | 4,080/32,350 (12.6%, CI 12.3-13.0) | 611/2,122 (28.8%) | 608/2,163 (28.1%) |
| m3_aligned | 3,497/31,766 (11.0%, CI 10.7-11.4) | 3,176/32,350 (9.8%, CI 9.5-10.1) | 523/2,122 (24.6%) | 503/2,163 (23.3%) |
| m2b | 3,261/31,766 (10.3%, CI 9.9-10.6) | 2,921/32,350 (9.0%, CI 8.7-9.3) | 491/2,122 (23.1%) | 464/2,163 (21.5%) |
| config_open | 3,497/31,766 (11.0%, CI 10.7-11.4) | 3,475/32,350 (10.7%, CI 10.4-11.1) | 523/2,122 (24.6%) | 516/2,163 (23.9%) |
| toctou | 3,497/31,766 (11.0%, CI 10.7-11.4) | 3,186/32,350 (9.8%, CI 9.5-10.2) | 523/2,122 (24.6%) | 504/2,163 (23.3%) |
| owner_cap | 3,496/31,744 (11.0%, CI 10.7-11.4) | 3,175/32,328 (9.8%, CI 9.5-10.2) | 522/2,118 (24.6%) | 502/2,159 (23.3%) |

## Per hint family (main)

| Family | v1 | v2 |
|---|---|---|
| readOnly | 1,356/18,716 (7.2%) | 1,349/19,142 (7.0%) |
| nondestructive | 885/7,191 (12.3%) | 867/7,277 (11.9%) |
| closedworld | 1,386/14,112 (9.8%) | 1,069/14,400 (7.4%) |

## Tool-level change (main), 31,746 tools matched in both (4 only in v1, 588 only in v2)

| v1 -> v2 | Tools |
|---|---|
| clean -> clean | 28,250 |
| flagged -> clean | 349 |
| flagged -> flagged | 3,147 |

| Family | dropped by v2 | added by v2 |
|---|---|---|
| readOnly | 26 | 0 |
| nondestructive | 28 | 0 |
| closedworld | 316 | 0 |

## Effects behind flagged tools (main)

| Category | v1 | v2 |
|---|---|---|
| delete | 1,941 | 1,899 |
| execute | 1,569 | 772 |
| network | 4,181 | 3,689 |
| read | 11,972 | 11,679 |
| write | 9,422 | 10,617 |
