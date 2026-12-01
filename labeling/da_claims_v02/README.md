# D->A claim extraction, prompt v0.2 / schema 2.1 (pilot, 8 census tools)

- `inputs.jsonl`, `prompt_DA_v02.txt`, `claims_schema_DA_v02.json`: as received (1 Dec 2026).
- `claims_claude_run1.jsonl`: **model output (Claude), not human labels.** Extracted from the
  description text only, following the prompt; no annotations, code, schemas or tool names were used.
  Mark it as LLM proposals in any comparison with human labels.
- Check: `python scripts/validate_da_claims.py labeling/da_claims_v02/inputs.jsonl labeling/da_claims_v02/claims_claude_run1.jsonl`
  (schema, exact-substring evidence, tool_id order, needs_review rule). Result: 8 of 8 pass.

Notes for the prompt authors:
- The files say v0.2 while the schema requires schema_version "2.1".
- A denied write must still carry a write mode (the schema requires one); the prompt's illustration uses "unknown".
- Only census_v2:7 needs review: network by "path or URL" is uncertain, domain bounded to published Tandem docs.
