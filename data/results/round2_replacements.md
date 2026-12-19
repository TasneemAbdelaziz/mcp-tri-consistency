# Replacement candidates for the tri-consistency sample

Same pools and seeded draw as `scripts/make_round2_20.py` (seed 2026). Candidates are the next tools
in that draw order whose owner is new (not development, calibration, Round 2 or earlier replacements)
and whose tool is present with a resolved handler in the latest scan (scan_v3, pinned commits).

## delete (need 2)

| Rank | tool_id | repo | tool | pool | v1 categories | v1 strict | pinned sha | proposed |
|---|---|---|---|---|---|---|---|---|
| 1 | sample_400:372 | gavinw2006/F5_XC_MCP_Server | xc_tf_plan | other_300 | delete, write | readOnly_but_delete; readOnly_but_write | f5f55483d9 | yes |
| 2 | sample_400:272 | n47vc/mcp | gdrive_read_sheet | other_300 | delete, network | nondestructive_but_delete | 1a0757a6f2 | yes |
| 3 | sample_400:53 | AKAICH00/ios-simulator-mcp-server | ios_screenshot | other_300 | delete, read | readOnly_but_delete | 7ed59e234d | reserve |
| 4 | sample_400:161 | schizoidcock/mcx | mcx_find | other_300 | delete | readOnly_but_delete | 24670aa311 | reserve |
| 5 | sample_400:51 | youyayouyayouya/flake-doctor | import_ci_failure_bundle | other_300 | delete, read, write | nondestructive_but_delete; nondestructive_but_overwrite | 90deeae483 | reserve |

## execute (need 1)

| Rank | tool_id | repo | tool | pool | v1 categories | v1 strict | pinned sha | proposed |
|---|---|---|---|---|---|---|---|---|
| 1 | sample_400:318 | schizoidcock/mcx | mcx_search | other_300 | execute, read | readOnly_but_execute | 24670aa311 | yes |
| 2 | sample_400:48 | yagyaanshK/reclip | download_media | other_300 | delete, execute, read, write | nondestructive_but_delete | c505e22c0b | reserve |
| 3 | sample_400:136 | kdkavanagh/esphome-mcp | validate_device_configuration | other_300 | execute | readOnly_but_execute | 48e0c87a6a | reserve |
| 4 | sample_400:79 | koosbcom/jev-delegate | search_and_rank | other_300 | execute, network, read, write | readOnly_but_execute; readOnly_but_write | 56d6d08215 | reserve |
| 5 | sample_400:328 | 360madden/riftreader | get_movement_execution_preflight | other_300 | execute, read, write | readOnly_but_execute; readOnly_but_write | 4da67f9288 | reserve |

## network (need 1)

| Rank | tool_id | repo | tool | pool | v1 categories | v1 strict | pinned sha | proposed |
|---|---|---|---|---|---|---|---|---|
| 1 | sample_400:293 | SafeBreach/safebreach-mcp | get_studio_attack_latest_result | eval_100 | network, write | readOnly_but_write | 882662c259 | yes |
| 2 | sample_400:173 | plagtech/spraay-x402-mcp | spraay_defi_positions | eval_100 | network | - | 327cfc7fcf | reserve |
| 3 | sample_400:139 | AKAICH00/ios-simulator-mcp-server | ios_find_element | eval_100 | network | - | 7ed59e234d | reserve |
| 4 | sample_400:32 | gabrielmahia/mpesa-mcp | mpesa_sim_swap_query | eval_100 | network, write | readOnly_but_write | d3bc85f1c7 | reserve |
| 5 | sample_400:222 | bhonick/lunchmoney-readonly-mcp | create_manual_crypto | eval_100 | network, write | - | a737d0e9e2 | reserve |

Proposed: sample_400:372, sample_400:272, sample_400:318, sample_400:293

## Checks (6 Dec 2026)

- Every candidate above: pinned commit returns HTTP 200 from the GitHub API (`/repos/{repo}/commits/{sha}`).
- Owners of the four proposed tools differ from each other, from the development set (40),
  the calibration set (30), every Round 2 tool and the replacements 341, 287 and 71.
- Reserves share an owner in two cases: 161 (schizoidcock) cannot join with 318; 53 and 139 (AKAICH00) exclude each other.
- Prior exposure, as recorded for Round 2: tools from the other_300 pool (372, 272, 318) have Claude
  description proposals in `d_rest_300_claude_proposals.xlsx`. Tool 293 (eval_100) has none.
