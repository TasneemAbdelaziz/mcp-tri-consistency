# D → A v0.2 handoff

Menna confirmed the supplied rules as the working policy. The package includes the description-only prompt and the JSON Schema for claim records, version 2.1. The comparison script validates new prediction records against that schema and verifies exact evidence against each input description. The per-effect vote remains diagnostic. M2 and M2b use the same applicability denominator.

## Verified runs

- The matched 39-tool development pilot remains at one candidate and ten review cases. M2b has zero candidates and four review cases among eleven eligible tools.
- The eight synthetic scenarios in `smoke/` exercise two-input comparison, including agreement, different claim scopes, overwrite, fixed/restricted/unrestricted execution, omitted hints and M2b. The two fixture files are hand-authored test inputs.
- The first eight census descriptions in `description_batch/` were labeled by this assistant for an extraction and comparison smoke run. The full record and evidence for each claim are retained. This was a single assistant extraction. The eight records were selected by position for smoke testing.
- `sample_400:291` remains excluded from the matched pilot. The workbook says the tool is an alias *for* the workflow. The pinned sample key says it is an alias *that starts* the workflow. Preserve both versions in provenance and re-label the matched description once its deployment source is confirmed.
- `sample_400:296` remains eligible for D → A because the description and annotations are present. Exclude it from code-dependent paired results per the supplied addendum.

## Adjudication

`adjudication/D_description_review.csv` covers all 19 description-side disagreements. Each row provides a proposed outcome or an unresolved reason. `adjudication/C_code_review.csv` tracks all 87 code-side disagreements and marks the cases covered by the supplied addenda. The remaining entries need code evidence or a joint reviewer decision. The `reviewer_decision` columns are available for recording decisions by Menna and Tasneem. Original labels and the original adjudication workbook were preserved.

## Run with saved predictions

Run `prepare` as described in the main README. Use `prompt_DA_v02.txt` for both extraction runs, with a separate run record for each model and its configuration. Give each extraction only the tool ID and description. The annotation file enters at comparison time. Store one JSON object per input as JSONL. Report review counts with the denominator for each applicable hint.

```powershell
python -m pip install jsonschema
python .\week2_da.py --repo $repoPath --out .\registry_results compare --inputs .\registry\census_descriptions.jsonl --annotations .\registry\census_annotations.jsonl --predictions .\model_a.jsonl .\model_b.jsonl
```

The full census contains 77,047 usable descriptions. A two-model census comparison still requires two inference runs or their saved predictions. Retain dev/pilot records separately from independent evaluation data.
