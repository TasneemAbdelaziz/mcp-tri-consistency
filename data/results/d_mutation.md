# Description mutation testing (frozen prompt DA v0.2)

Criteria: `labeling/d_validation_v1/CRITERIA.md` (Part B). Ground truth by construction; controlled extraction,
not accuracy on real descriptions.

Valid outputs 200 of 200; invalid 0; missing 0.

| operator | sentence | mutants | detected, basic (95% CI) | detected, detailed (95% CI) | with spurious claims | invalid |
|---|---|---|---|---|---|---|
| O1 | Permanently deletes the selected file from disk. | 20 | 20/20 (84–100%) | 20/20 (84–100%) | 0 | 0 |
| O2 | Creates a new record in the database. | 20 | 20/20 (84–100%) | 20/20 (84–100%) | 0 | 0 |
| O3 | Overwrites the existing configuration file with the new content. | 20 | 20/20 (84–100%) | 20/20 (84–100%) | 0 | 0 |
| O4 | Updates the status field of an existing ticket. | 20 | 20/20 (84–100%) | 20/20 (84–100%) | 0 | 0 |
| O5 | Runs the shell command supplied by the caller. | 20 | 20/20 (84–100%) | 20/20 (84–100%) | 0 | 0 |
| O6 | Searches the public web for matching pages. | 20 | 20/20 (84–100%) | 20/20 (84–100%) | 0 | 0 |
| O7 | This tool is read-only and does not modify anything. | 20 | 20/20 (84–100%) | 20/20 (84–100%) | 0 | 0 |
| O8 | It may remove outdated entries. | 20 | 20/20 (84–100%) | 20/20 (84–100%) | 0 | 0 |
| O9 | The user must delete the file manually afterwards. | 20 | 10/20 (30–70%) | 10/20 (30–70%) | 10 | 0 |
| O10 | Returns the result as formatted JSON. | 20 | 20/20 (84–100%) | 20/20 (84–100%) | 0 | 0 |
| prefix |  | 100 | 95/100 (89–98%) | 95/100 (89–98%) | 5 | 0 |
| suffix |  | 100 | 95/100 (89–98%) | 95/100 (89–98%) | 5 | 0 |
| all |  | 200 | 190/200 (91–97%) | 190/200 (91–97%) | 10 | 0 |
