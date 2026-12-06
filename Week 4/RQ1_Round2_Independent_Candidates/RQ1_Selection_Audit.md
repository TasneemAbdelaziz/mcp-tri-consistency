# RQ1 Round 2 selection and independence checks

The candidate set contains 20 tools from 20 distinct repositories and owners. Seventeen are retained from the documented Round 2 list. Three were replaced because their owners appeared in the C calibration set. No tool, repository, owner or normalized exact description overlaps the available development and calibration records under the checks below.

This is a candidate set for an independent evaluation. The saved Round 2 workbook contains prior C labels, and their use during rule refinement could not be determined from the files. Reuse independent C labels only when their provenance confirms they were produced blind and did not inform any rule changes. The workbook is not included with the labeling files. Repository forks, near-duplicate code, unmapped census owners, and undocumented prior review remain unverified.

## Replacements

| Removed ID | Calibration owner | Replacement ID | Replacement repository |
|---|---|---|---|
| `sample_400:80` | pnnl | `sample_400:341` | rdwj/retrieval-hub |
| `sample_400:255` | auto-tournament | `sample_400:287` | gustavoatar/remodeleriq-mcp |
| `sample_400:390` | tapiocapioca | `sample_400:71` | sparky100/Des-Studio |

Replacement pool: the repository’s reserved 100-tool list, after excluding prior Round 2 tools and owners, the known development and calibration IDs and owners, duplicate descriptions, and rows missing a description, a pinned definition or handler, or an explicit behavioral hint. The three replacement rows have blank annotation cells in both original C labeling templates. The pool was sorted by numeric sample ID, then shuffled with Python Random(2026). Each replacement uses the removed row’s original sample_400_key.csv sampling stratum.

The original 400-tool sampling strata differ from the V3 detector-effect strata (execute, delete, network, none). The per-tool v1 effect export for Round 2 was unavailable. The revised list therefore does not establish five tools per detector-effect stratum. Check against the saved v1 effects before claiming that allocation in the paper.

## Census calibration provenance

| Group | Census records | Records with a repository mapping |
|---|---:|---:|
| D workflow pilot | 20 | 15 |
| D calibration | 30 | 24 |
| D prompt pilot | 81 | 42 |
| Census adjudication | 30 | 24 |

All rows in these groups were checked for normalized exact-description overlap. Owner checks used the recorded server-to-repository mapping where present.

## Selected tools

| ID | Repository | Tool | Pinned commit |
|---|---|---|---|
| `sample_400:240` | omnidotdev/arbor-api | `create_pull_request` | `040a5ff9222e` |
| `sample_400:12` | styam-intergrated-services/academic-hub-ng | `list_my_programme_catalog` | `d3e26c3be859` |
| `sample_400:17` | mcpware/claude-code-organizer | `audit_security` | `39cf32f458a4` |
| `sample_400:71` | sparky100/Des-Studio | `flow_list_models` | `f6572020a832` |
| `sample_400:82` | gowthusaidatta/Utsav | `upload_image` | `7d9344236936` |
| `sample_400:100` | Pars1fal0/Parsitasks | `apply_nutrition_plan` | `1c92e012cd37` |
| `sample_400:167` | ni-c/rustpad-mcp | `append_to_document` | `a78b100f0241` |
| `sample_400:386` | bmccarn/tracecheck | `tracecheck_review` | `7127b0d6601c` |
| `sample_400:287` | gustavoatar/remodeleriq-mcp | `compare_bids` | `8d274e9e478b` |
| `sample_400:133` | xyonium/officecli-mcp | `officecli_edit` | `5885367ceb34` |
| `sample_400:166` | andreasronge/ptc-web | `page_read` | `5706310fdb1d` |
| `sample_400:248` | OpenMario/OpenMario | `get_salaries_from_link` | `c0c3364971aa` |
| `sample_400:341` | rdwj/retrieval-hub | `retrieve` | `5cebe0779443` |
| `sample_400:286` | konditori/kondis | `start_activity_import` | `36abc617943f` |
| `sample_400:383` | guihousun/GeoSentinel | `clip_raster` | `dcc839f1e873` |
| `sample_400:226` | ApparelHub-AI/apparelhub-mcp | `verify_mockup_quality` | `84f2e52943b9` |
| `sample_400:387` | AndStrel/trading | `get_positions` | `d4360bd24242` |
| `sample_400:84` | chenhuirong04-ui/gci-platform-shell | `create_invoice_draft` | `4280078fb08e` |
| `sample_400:159` | FlorianBruniaux/claude-code-ultimate-guide | `read_section` | `e784ef1a84a3` |
| `sample_400:90` | stakwork/aws-advisor | `instance_probe` | `0c38402afc3f` |

## Sources

- Original Round 2 file `c_round2_20.xlsx`, SHA-256 `1f5ad94d8d07a927d4149a1d365f782b944b6ac59fb37493d712a268e4680973`.
- Sample key `labeling/sample_v1/sample_400_key.csv`, SHA-256 `ff6991e636b8089b5df23f83f593cd2435d9efc425740d82388240316d4fc532`.
- C calibration key `labeling/sample_v1/calibration_30_key.csv`, SHA-256 `89b8d4e30b0a559a1c5391addbf17b3cab49b0e352c6fdfe07857c3e6a5707ef`.
- Development set cross-checked between the 40-row C workbook and the repository’s `d_eval_40_key.csv`.
- Repository source for the development key and reserved 100 IDs, `origin/tasneem` at `02a74336cc3cb7c71bd32448b6c3c75f1d8c1235`.
