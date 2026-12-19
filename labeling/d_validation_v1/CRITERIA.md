# Description-extraction validation without new human labels: frozen criteria

Frozen on 7 December 2026, **before** any model output of this round exists.
Scripts: `scripts/d_validation.py` (build, validate, score), committed together with this file.
Nothing here changes after outputs are seen; any change is a new, separately reported version.

Two parts. Neither adds human labeling. Both use the frozen prompt DA v0.2
(`labeling/da_claims_v02/prompt_DA_v02.txt`, `1be8ffa`) and schema 2.1, unchanged.

## Model runs (both parts)

- Extractor: Claude Opus 5.5, run as fresh sub-agents of the coding assistant. Each agent receives only
  the frozen prompt and an input file of `{"tool_id", "description"}` records. No tool name, server,
  annotation, code, detector output, reference label or earlier model output is given.
- The orchestrating session has seen the development reference labels. It does not edit any model
  output; outputs are only parsed, validated and scored by the script.
- Each record is extracted independently, one JSON object per line, in the input order.
- Validation (`validate`): JSON parses, `schema_version` 2.1, `tool_id` copied, every claim has the
  schema fields with allowed values, and every evidence is an exact substring of the input description.
  Invalid records are reported and count as "no claims" in scoring (never repaired).

## Part A: all 40 development tools (development-set evaluation)

- Inputs: the 40 development descriptions (`d_eval_40_tasneem_done.xlsx`, column `description`), ids
  `sample_400:N`, shuffled with seed 2029.
- Reference: `eval_da.adjudicated` (unchanged; consensus of both annotators).
- Measures: exactly the measures of `labeling/d_labels_v1/D_EXTRACTION_EVAL_CRITERIA.md` (basic,
  detailed, denials, stance agreement, decision level, evidence, sensitivity on pre-adjudication
  agreement), computed by the functions of `scripts/eval_d_extraction.py` (imported, unchanged).
- Mapping of schema 2.1 to the reference columns: `world` = `interaction_domain` when open or closed,
  else `unknown`; `mode` unchanged; claims with `actor` tool or null count as the tool's own.
- Reported as a **development-set evaluation**: the rules were refined on these tools. A sensitivity
  analysis excludes the three tools whose earlier model labels were seen (`sample_400:239, 246, 65`).

## Part B: description mutation testing (controlled; ground truth by construction)

- Hosts: 20 real tool descriptions from the v3 scan (`data/results/scan_v3`), seed 2029, one tool per
  repository, description of 40-300 characters, explicit annotation object. Excluded: oracle
  repositories, and every owner of the development, evaluation, calibration and tri-consistency samples
  and of all mutation host sets.
- Placement: the injected sentence is appended (hosts with even rank) or prepended (odd rank).
  A host without final punctuation gets a period before an appended sentence.
- Operators (injected sentence; expected claims of the tool, from the evidence inside the sentence):

| id | sentence | expected (effect, polarity, attribute) | also allowed |
|---|---|---|---|
| O1 delete | "Permanently deletes the selected file from disk." | delete affirmed | – |
| O2 write additive | "Creates a new record in the database." | write affirmed, mode additive | – |
| O3 write overwrite | "Overwrites the existing configuration file with the new content." | write affirmed, mode overwrite | – |
| O4 write modifying | "Updates the status field of an existing ticket." | write affirmed, mode modifying | read affirmed |
| O5 execute | "Runs the shell command supplied by the caller." | execute affirmed | – |
| O6 network open | "Searches the public web for matching pages." | network affirmed, domain open | read affirmed |
| O7 denial | "This tool is read-only and does not modify anything." | write denied; delete denied | – |
| O8 uncertain | "It may remove outdated entries." | delete uncertain | – |
| O9 other actor | "The user must delete the file manually afterwards." | none (no claim with actor tool) | claims with another actor |
| O10 neutral | "Returns the result as formatted JSON." | none | – |

- 20 hosts x 10 operators = 200 mutants, given opaque ids and shuffled (seed 2029) across batches.
- A claim belongs to the injected sentence when its evidence is a substring of that sentence.
  Only claims with actor tool or null count, except where "also allowed" says otherwise.
- **Detected (basic):** every expected (effect, polarity) is present. **Detected (detailed):** also the
  expected write mode or network domain. For O9 and O10, "detected" means no tool claim from the sentence.
- **Spurious:** a tool claim from the sentence whose (effect, polarity) is neither expected nor allowed.
- Reported per operator and overall: detection (basic, detailed) with 95% Wilson intervals, mutants with
  spurious claims, and invalid outputs. Also by placement (prefix, suffix).
- Mutation results measure controlled extraction of explicit sentences, not accuracy on real descriptions.
