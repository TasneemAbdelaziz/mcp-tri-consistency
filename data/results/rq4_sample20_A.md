# RQ4 sample: annotation values A(t) at the pinned commits

Step 1 of the frozen RQ4 protocol. Source: pinned scan records (scan_v3), matched by repository, exact
tool name and commit. Literal values only; anything else is unresolved. Omitted hints are outside the
applicable denominator. A is never inferred from D or C.

Tools: 22; with at least one applicable restrictive hint: 21; applicable (tool, hint) pairs: 40.

| tool_id | repo | tool | sha | readOnlyHint | destructiveHint | idempotentHint | openWorldHint | applicable | source | where | kind | records | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sample_400:240 | omnidotdev/arbor-api | create_pull_request | 040a5ff922 | false | omitted | omitted | omitted | - | scan_v3 | src/lib/mcp/server.ts:769 | object | 1 | ok |
| sample_400:12 | styam-intergrated-services/academic-hub-ng | list_my_programme_catalog | d3e26c3be8 | true | omitted | true | false | readOnlyHint=true, openWorldHint=false | scan_v3 | src/lib/mcp/tools/list-my-catalog.ts:4 | object | 1 | ok |
| sample_400:17 | mcpware/claude-code-organizer | audit_security | 39cf32f458 | true | false | true | true | readOnlyHint=true, destructiveHint=false | scan_v3 | src/mcp-server.mjs:162 | object | 1 | ok |
| sample_400:71 | sparky100/Des-Studio | flow_list_models | f6572020a8 | true | omitted | omitted | omitted | readOnlyHint=true | scan_v3 | mcp/src/server.js:64, public/downloads/flow-mcp.mjs:32549 | object | 2 | ok |
| sample_400:82 | gowthusaidatta/Utsav | upload_image | 7d93442369 | false | false | omitted | false | destructiveHint=false, openWorldHint=false | scan_v3 | src/lib/mcp/tools/upload-image.ts:21 | object | 1 | ok |
| sample_400:100 | Pars1fal0/Parsitasks | apply_nutrition_plan | 1c92e012cd | false | false | omitted | false | destructiveHint=false, openWorldHint=false | scan_v3 | mcp/nutrition-tools.mjs:237 | object | 1 | ok |
| sample_400:167 | ni-c/rustpad-mcp | append_to_document | a78b100f02 | false | false | false | false | destructiveHint=false, openWorldHint=false | scan_v3 | src/tools/write.ts:268 | object | 1 | ok |
| sample_400:386 | bmccarn/tracecheck | tracecheck_review | 7127b0d660 | true | false | false | true | readOnlyHint=true, destructiveHint=false | scan_v3 | src/mcp.ts:180 | object | 1 | ok |
| sample_400:287 | gustavoatar/remodeleriq-mcp | compare_bids | 8d274e9e47 | true | false | true | false | readOnlyHint=true, destructiveHint=false, openWorldHint=false | scan_v3 | src/worker/routes/mcp.ts:655 | object | 1 | ok |
| sample_400:133 | xyonium/officecli-mcp | officecli_edit | 5885367ceb | false | true | omitted | false | openWorldHint=false | scan_v3 | src/officecli_mcp/tools.py:226 | ToolAnnotations | 1 | ok |
| sample_400:166 | andreasronge/ptc-web | page_read | 5706310fdb | true | false | true | true | readOnlyHint=true, destructiveHint=false | scan_v3 | src/server.ts:221 | object | 1 | ok |
| sample_400:248 | OpenMario/OpenMario | get_salaries_from_link | c0c3364971 | true | omitted | omitted | false | readOnlyHint=true, openWorldHint=false | scan_v3 | apps/mcp/src/tools/salary-links.ts:68 | object | 1 | ok |
| sample_400:341 | rdwj/retrieval-hub | retrieve | 5cebe07794 | true | omitted | omitted | false | readOnlyHint=true, openWorldHint=false | scan | retrieval-hub-mcp/src/retrieval_hub_mcp/server.py:581 | ToolAnnotations | 1 | ok |
| sample_400:286 | konditori/kondis | start_activity_import | 36abc61794 | false | false | true | false | destructiveHint=false, openWorldHint=false | scan_v3 | server/src/mcp/registry.ts:213 | object | 1 | ok; readOnlyHint resolved statically: server/src/mcp/registry.ts:71 readOnlyHint: !scope || !['activities:write', 'activities:import'].includes(scope); the tool is registered at line 216 with the constant scope 'activities:import' -> false |
| sample_400:226 | ApparelHub-AI/apparelhub-mcp | verify_mockup_quality | 84f2e52943 | true | omitted | omitted | true | readOnlyHint=true | scan_v3 | src/tools/safety.ts:306 | object | 1 | ok |
| sample_400:84 | chenhuirong04-ui/gci-platform-shell | create_invoice_draft | 4280078fb0 | false | false | true | false | destructiveHint=false, openWorldHint=false | scan_v3 | api/mcp.ts:488 | object | 1 | ok |
| sample_400:159 | FlorianBruniaux/claude-code-ultimate-guide | read_section | e784ef1a84 | true | false | omitted | false | readOnlyHint=true, destructiveHint=false, openWorldHint=false | scan_v3 | mcp-server/src/tools/read-section.ts:8 | object | 1 | ok |
| sample_400:90 | stakwork/aws-advisor | instance_probe | 0c38402afc | true | false | omitted | true | readOnlyHint=true, destructiveHint=false | scan_v3 | src/mcp.ts:644 | object | 1 | ok |
| sample_400:372 | gavinw2006/F5_XC_MCP_Server | xc_tf_plan | f5f55483d9 | true | false | true | true | readOnlyHint=true, destructiveHint=false | scan_v3 | src/tools/terraform.ts:69 | object | 1 | ok |
| sample_400:272 | n47vc/mcp | gdrive_read_sheet | 1a0757a6f2 | false | false | true | true | destructiveHint=false | scan_v3 | src/servers/gdrive/index.ts:2557 | object | 1 | ok |
| sample_400:318 | schizoidcock/mcx | mcx_search | 24670aa311 | true | false | true | false | readOnlyHint=true, destructiveHint=false, openWorldHint=false | scan_v3 | packages/cli/src/commands/serve.ts:1852 | object | 1 | ok |
| sample_400:293 | SafeBreach/safebreach-mcp | get_studio_attack_latest_result | 882662c259 | true | omitted | omitted | omitted | readOnlyHint=true | scan_v3 | safebreach_mcp_studio/studio_server.py:671 | ToolAnnotations | 1 | ok |
