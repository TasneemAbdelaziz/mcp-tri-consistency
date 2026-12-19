# Detector v1 vs v2 on common repos (1,417 repos rescanned so far)

Tools with explicit annotations: v1 16,302, v2 16,298 (repos with such tools: v1 1,105, v2 1,105).
Same pinned commits; the difference is the detector only.

| Variant | v1 inconsistent | v2 inconsistent | v1 repos | v2 repos |
|---|---|---|---|---|
| main | 1,500/16,302 (9.2%, CI 8.8-9.7) | 1,432/16,298 (8.8%, CI 8.4-9.2) | 254/1,105 (23.0%) | 242/1,105 (21.9%) |
| strict | 1,937/16,302 (11.9%, CI 11.4-12.4) | 1,893/16,298 (11.6%, CI 11.1-12.1) | 305/1,105 (27.6%) | 301/1,105 (27.2%) |
| m3_aligned | 1,500/16,302 (9.2%, CI 8.8-9.7) | 1,432/16,298 (8.8%, CI 8.4-9.2) | 254/1,105 (23.0%) | 242/1,105 (21.9%) |
| m2b | 1,415/16,302 (8.7%, CI 8.3-9.1) | 1,343/16,298 (8.2%, CI 7.8-8.7) | 243/1,105 (22.0%) | 229/1,105 (20.7%) |
| config_open | 1,500/16,302 (9.2%, CI 8.8-9.7) | 1,471/16,298 (9.0%, CI 8.6-9.5) | 254/1,105 (23.0%) | 247/1,105 (22.4%) |
| toctou | 1,500/16,302 (9.2%, CI 8.8-9.7) | 1,433/16,298 (8.8%, CI 8.4-9.2) | 254/1,105 (23.0%) | 242/1,105 (21.9%) |
| owner_cap | 1,500/16,302 (9.2%, CI 8.8-9.7) | 1,432/16,298 (8.8%, CI 8.4-9.2) | 254/1,105 (23.0%) | 242/1,105 (21.9%) |

## Per hint family (main)

| Family | v1 | v2 |
|---|---|---|
| readOnly | 725/9,598 (7.6%) | 706/9,595 (7.4%) |
| nondestructive | 336/3,590 (9.4%) | 327/3,590 (9.1%) |
| closedworld | 492/7,211 (6.8%) | 438/7,208 (6.1%) |

## Tool-level change (main), 16,282 tools matched in both (4 only in v1, 0 only in v2)

| v1 -> v2 | Tools |
|---|---|
| clean -> clean | 14,783 |
| flagged -> clean | 67 |
| flagged -> flagged | 1,432 |

| Family | dropped by v2 | added by v2 |
|---|---|---|
| readOnly | 19 | 0 |
| nondestructive | 9 | 0 |
| closedworld | 53 | 0 |

## Effects behind flagged tools (main)

| Category | v1 | v2 |
|---|---|---|
| delete | 225 | 224 |
| execute | 1,114 | 446 |
| network | 1,662 | 1,541 |
| read | 4,586 | 4,478 |
| write | 3,360 | 3,332 |
