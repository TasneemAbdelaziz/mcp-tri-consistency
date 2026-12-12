# Round 2 change audit: did any evaluation tool cause a rule or detector change?

Answer: **no**. No rule or detector change after the set was drawn came from a Round 2 tool.

Built from git history, workbook metadata and the scans. There is no separate changelog file.
Git history is the changelog.

## Freeze points

| What | Commit | Date (+0200) | Evidence |
|---|---|---|---|
| Rules v0.4 adopted (decided on the 40 development tools) | 936d24a | 2026-11-21 15:55 | `labeling/adjudication_v1/rules_v0.4.md` |
| C→A mapping frozen (M1–M3, M2b) | 4003608 | 2026-11-21 16:56 | `labeling/adjudication_v1/mapping_v0.4.md` |
| Round 2 set of 20 drawn (seed 2026); C11 added | eef6e3b | 2026-11-21 18:10 | `labeling/round2_v1/README.md`, `round2_20_key.csv` |
| C9 applied as written in its addendum, before labelling | 2047823 | 2026-11-21 21:50 | `rules_v0.4_addendum_C9_C10.md` |
| **Rules v1.0 FROZEN** (v0.4 + C8–C11, approved by both annotators) | 73ca5dd | 2026-11-23 00:27 | `labeling/adjudication_v1/` |
| **Detector v2 complete** (last v2 fix) | 20e5698 | 2026-11-23 07:49 | `detector/` |
| Round 2 C labels completed (workbook last modified) | — | 2026-12-02 10:53 UTC | `c_round2_20_tasneem_done.xlsx`, docProps/core.xml |
| Round 2 evaluation committed | 36d72b6 | 2026-12-02 13:17 | `data/results/rq1_round2_eval_tasneem_only.txt` |

No rule file changed after 73ca5dd (`git log -- labeling/adjudication_v1 labeling/guide.md`).

## Every detector change after the set was drawn, and its trigger

| Commit | Date | Change | Trigger (not Round 2) |
|---|---|---|---|
| edc4d21 | 11-21 21:07 | v2 fix 1: process-result methods are not executions; fixed programs | rules v0.4 C5, from the 40 |
| 38daee8 | 11-23 00:39 | v2 fix 2: write-if-missing and append flags are additive | rules v0.4 C6, from the 40 |
| 3e5fb5c | 11-23 07:47 | v2 fix 3: deployer-config hosts to review; web-search hosts open | rules v0.4 C1b, from the 40 |
| 20e5698 | 11-23 07:49 | v2 fix 4: remote-service SDK clients keep their type | recall on the 40 |
| 0bd9a3c | 12-01 14:14 | snake_case hint names (FastMCP 3) | FastMCP's own annotation tests |
| 0d0161c, later v3 | 12-03 on | same-module classes, conditional registration, TS wrappers | mutation testing |

## Per-tool check: detector verdicts on the 20 tools

The strict verdict of every Round 2 tool is **identical in v1, v2 and v3**. A fix driven by a Round 2
case would have changed that case's verdict. The RQ1 tables for v1 and v2 on this set are identical
(`data/results/rq1_round2_eval_tasneem_only.txt`).

| tool_id | repo / tool | v1 = v2 = v3 | caused a change? |
|---|---|---|---|
| sample_400:84 | chenhuirong04-ui/gci-platform-shell / create_invoice_draft | none | no |
| sample_400:80 | pnnl/nepa-mcp / get_blm_land_use_plans_in_roi | readOnly_but_write | no |
| sample_400:12 | styam-intergrated-services/academic-hub-ng / list_my_programme_catalog | closedworld_but_open_network | no |
| sample_400:167 | ni-c/rustpad-mcp / append_to_document | none | no |
| sample_400:100 | Pars1fal0/Parsitasks / apply_nutrition_plan | none | no |
| sample_400:82 | gowthusaidatta/Utsav / upload_image | nondestructive_but_delete | no |
| sample_400:286 | konditori/kondis / start_activity_import | nondestructive (delete, modifying, overwrite) | no |
| sample_400:383 | guihousun/GeoSentinel / clip_raster | nondestructive_but_delete | no |
| sample_400:133 | xyonium/officecli-mcp / officecli_edit | none | no |
| sample_400:159 | FlorianBruniaux/claude-code-ultimate-guide / read_section | readOnly_but_write | no |
| sample_400:17 | mcpware/claude-code-organizer / audit_security | readOnly (execute, write) | no |
| sample_400:387 | AndStrel/trading / get_positions | v1 only (repo deleted before v2) | no |
| sample_400:386 | bmccarn/tracecheck / tracecheck_review | readOnly_but_execute | no |
| sample_400:248 | OpenMario/OpenMario / get_salaries_from_link | none | no |
| sample_400:255 | Auto-Tournament/auto-tournament / skin_drop | closedworld_but_open_network | no |
| sample_400:390 | Tapiocapioca/memvid-mcp / memvid_facts | readOnly_but_execute | no |
| sample_400:226 | ApparelHub-AI/apparelhub-mcp / verify_mockup_quality | readOnly (delete, execute, write) | no |
| sample_400:240 | omnidotdev/arbor-api / create_pull_request | none | no |
| sample_400:90 | stakwork/aws-advisor / instance_probe | readOnly (delete, write) | no |
| sample_400:166 | andreasronge/ptc-web / page_read | none | no |

## Caveats

- The set was drawn at 18:10 on 21 Nov, and rules v1.0 was formally frozen on 23 Nov. The
  changes in between (C9 wording, C8–C11 approval, v2 fixes 1–4) came from the 40 development tools.
  The README told annotators not to change a rule during the round.
- The labelling date comes from workbook metadata (last modified 2 Dec). There is no per-cell
  timestamp, so it cannot prove when each cell was filled. The identical verdicts are the stronger evidence.
- Count: the C–A evaluation used **18** tools: 20 minus 2 not adjudicated (repositories deleted).
  A separate count of **17** belongs to Menna's tri-consistency sample. It is 17 of the 20 Round 2
  tools; 3 were replaced because their owners overlap the calibration set. Two of the 17 are
  sample_400:383 and sample_400:387. Both repositories are deleted, so the new sample excludes them too.
