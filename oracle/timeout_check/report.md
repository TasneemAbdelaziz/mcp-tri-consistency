# Time-limit sensitivity

| repository | tool | limit hit before | before | after (new limit) | container s | initialize s | calls (ok) | max call s | detail |
|---|---|---|---|---|---|---|---|---|---|
| dipseth/google_workspace_fastmcp2 | draft_gmail_message | start-up 120 s | start_failed | start_failed (init 240 s) | 275.2 |  | 0 (0) |  | TimeoutError:  / server stderr: lib/python3.11/site-packages/httpx2/_config.py", line 35,  |
| dipseth/google_workspace_fastmcp2 | start_google_auth | start-up 120 s | start_failed | start_failed (init 240 s) | 527.2 |  | 0 (0) |  | TimeoutError:  / server stderr: lib/python3.11/site-packages/httpx2/_config.py", line 35,  |
| wcnoname5/spotify-ai-analytics | sync_history | start-up 120 s | start_failed | start_failed (init 240 s) | 165.7 |  | 0 (0) |  | McpError: Connection closed / server stderr:                                   │
│ ❱ 167 │ |
| WeatherPal-AI/MCP-handle | gmail_read_email | container 600 s | no_record | no_record (container 1800 s) | 1813.6 |  | 0 (0) |  |  |
| WeatherPal-AI/MCP-handle | firecrawl_scrape | container 600 s | no_record | no_record (container 1800 s) | 1800.6 |  | 0 (0) |  |  |
| WeatherPal-AI/MCP-handle | monday_get_board_items_by_name | container 600 s | no_record | no_record (container 1800 s) | 1800.7 |  | 0 (0) |  |  |
