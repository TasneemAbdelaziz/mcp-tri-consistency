# Execution oracle: batch report

Candidates: 321 tools in 120 repos (92 flagged by v1 strict).

## Feasibility (furthest stage per tool)

| stage | tools |
|---|---|
| start_failed | 120 |
| ran_rejected | 61 |
| no_spec | 44 |
| ran_ok | 41 |
| fetch_failed | 26 |
| tool_not_listed | 14 |
| build_failed | 9 |
| no_record | 3 |
| built | 3 |

## Oracle effects of the tools that ran (lenient; at least one accepted call: status ok, no error text)

| column | yes | no | unsure |
|---|---|---|---|
| writes | 2 | 22 | 6 |
| deletes | 0 | 27 | 3 |
| executes | 2 | 28 | 0 |

## Detector against the oracle

| detector | mode | rule | applies | unresolved | tp | fp | fn | tn | precision | recall |
|---|---|---|---|---|---|---|---|---|---|---|
| v1 | strict | M2 | 8 | 4 | 0 | 0 | 0 | 4 | nan | nan |
| v1 | lenient | M2 | 8 | 4 | 0 | 0 | 0 | 4 | nan | nan |
| v1 | strict | M2b | 8 | 4 | 0 | 0 | 0 | 4 | nan | nan |
| v1 | lenient | M2b | 8 | 4 | 0 | 0 | 0 | 4 | nan | nan |
| v1 | strict | M3 | 22 | 2 | 1 | 0 | 1 | 18 | 1.00 | 0.50 |
| v1 | lenient | M3 | 22 | 3 | 0 | 0 | 1 | 18 | nan | 0.00 |
| v2 | strict | M2 | 8 | 4 | 0 | 0 | 0 | 4 | nan | nan |
| v2 | lenient | M2 | 8 | 4 | 0 | 0 | 0 | 4 | nan | nan |
| v2 | strict | M2b | 8 | 4 | 0 | 0 | 0 | 4 | nan | nan |
| v2 | lenient | M2b | 8 | 4 | 0 | 0 | 0 | 4 | nan | nan |
| v2 | strict | M3 | 22 | 2 | 1 | 0 | 1 | 18 | 1.00 | 0.50 |
| v2 | lenient | M3 | 22 | 3 | 0 | 0 | 1 | 18 | nan | 0.00 |

## Time limits, over every attempted container run

| measure | count |
|---|---|
| tool runs logged (all attempts, retries included) | 240 |
| ended at the internal container limit (600 s) | 6 |
| ended at the outer host limit (900 s) | 0 |
| server start-up hit its limit (120 s) | 5 |
| calls in saved records | 577 |
| calls that hit the per-call limit (60 s) | 0 |

Runs at the internal limit before the instrumented harness left no record, so their calls are unknown: WeatherPal-AI/MCP-handle/firecrawl_scrape, WeatherPal-AI/MCP-handle/gmail_read_email, WeatherPal-AI/MCP-handle/monday_get_board_items_by_name.


## Disagreements (v1 strict)

| repo | tool | rule | kind | oracle writes/mode/deletes |
|---|---|---|---|---|
| sandraschi/bookmarks-mcp | metadata_browser_ui | M3 | fn | yes/additive/no |
