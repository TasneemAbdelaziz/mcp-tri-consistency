# Review before remote inference

Scope note. Amendment 2 at 496c17e now specifies client checks and replacement. This report and checker apply only to the original draw at 14177d5. The 34 candidates are not the revised sample.

Reviewed the original [draw at 14177d5](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/tree/14177d5/data/results/remote_poc/holdout) against the protocol at 4386d21. This is a post-draw eligibility audit. No outcomes were used to select rows. The draw, rules, model and paper remain unchanged.

The draw log reports 992 eligible repositories and 1,424 excluded owners. The 40-repository cap yielded 43 locations across 16 contributing repositories. The recorded owners do not overlap the committed exclusion lists or development operations. This check cannot recover untracked local exclusions or prove service-level independence.

| Stratum | Planned | Drawn | Likely ineligible | Remaining candidates |
|---|---:|---:|---:|---:|
| GET | 15 | 15 | 8 | 7 |
| PUT or PATCH | 10 | 2 | 0 | 2 |
| DELETE | 10 | 1 | 0 | 1 |
| POST | 15 | 15 | 1 | 14 |
| SDK | 10 | 10 | 0 | 10 |
| Total | 60 | 43 | 9 | 34 |

The 34 candidates are provisional. No accuracy estimate follows from these counts.

## Decisions to document before inference

- h03 reads request.session. h24–h26, h31 and h39–h41 read Python dictionaries. None of the eight marked calls sends an HTTP GET. Using all 15 as remote controls would distort the false-alarm denominator.
- h20 registers an inbound POST route. The marked call does not send an outbound POST.
- h06 wraps a possibly cached balance query. h21 configures an RPC client. Establish transport and the remote boundary before considering either eligible.
- h12 and h13 have identical call expressions at separate locations. h08 and h10 appear to represent the wrapper and caller of enableTag. Preserve location IDs and group related operations in a sensitivity analysis.
- h09, h10 and h33–h35 retain schema text through .describe(). This is a possible cue, not proof of label leakage. Inspect both model views and record any redaction as a new version.

Preserve all 43 rows and publish reasons alongside any exclusion. Freeze an eligibility amendment before running inference. Report the original draw and the eligible subset separately. Keep unknown effects unresolved. A replacement draw needs its own protocol. Do not tune the validator on this sample.

## Reproduce

From Week 5 run python remote_checks.py /path/to/tasneem --holdout on 14177d5. Exit 2 denotes a partial draw. The script checks matching IDs and marked lines, excludes unexpected model-input fields, checks source pins against the log and lists heuristic flags. The h08/h10 relationship comes from separate code inspection. No hidden labels or holdout predictions are produced.
