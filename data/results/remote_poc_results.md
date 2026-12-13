# Remote-effect inference PoC: results (exploratory, development material)

Protocol: `scripts/remote_poc/PROTOCOL.md` (with amendments 1 and 2, all committed before the model run).
Model: Qwen2.5-Coder-7B-Instruct, Q4_K_M GGUF (sha256 509287f7…894d3c, matches Hugging Face), llama.cpp b13171 CPU
build (sha256 matches the release), temperature 0, seed 2036, JSON schema output, prompt `prompt_effect_v1.txt`.
Machine: Intel i7-11370H, 4 threads, 24 GB RAM. No fine-tuning. Detector v3, rules, samples, Round 3 and the paper unchanged.

**Status of the references.** The 29 sanity-check references are mechanical (explicit verb). The 9 semantic
references are drafts extracted by Claude from documentation or repository quotes and are **not yet confirmed by an
author**; the semantic rows below are provisional until confirmation.

**Run note.** The first run stopped after 3 calls when the session hosting it ended; the runner resumes from its
output file, and the remaining 92 calls ran without error. No output was rerun or replaced.

Methods: E1 verb rule; E2 frozen v3 (effects on a path through the operation line); E3A Qwen + code window;
E3B E3A + the called helper's definition; E4 keyword rule on the evidence quote; E5 E3B + the evidence quote.

## Results
### sanity: positives (9)

| method | decided | correct | accuracy on decided | correct yield | false alarms (write/delete/execute on a GET) |
|---|---|---|---|---|---|
| E1 | 7/9 | 7 | 7/7 | 7/9 | — |
| E2 | 9/9 | 0 | 0/9 | 0/9 | — |
| E3A | 9/9 | 9 | 9/9 | 9/9 | — |
| E3B | 9/9 | 9 | 9/9 | 9/9 | — |

### sanity: GET controls (20)

| method | decided | correct | accuracy on decided | correct yield | false alarms (write/delete/execute on a GET) |
|---|---|---|---|---|---|
| E1 | 20/20 | 20 | 20/20 | 20/20 | 0 |
| E2 | 20/20 | 0 | 0/20 | 0/20 | 0 |
| E3A | 18/20 | 12 | 12/18 | 12/20 | 3 |
| E3B | 18/20 | 9 | 9/18 | 9/20 | 2 |

### semantic with a reference (9 of 14)

| method | decided | correct | accuracy on decided | correct yield | false alarms (write/delete/execute on a GET) |
|---|---|---|---|---|---|
| E1 | 0/9 | 0 | — | 0/9 | — |
| E2 | 9/9 | 0 | 0/9 | 0/9 | — |
| E3A | 9/9 | 8 | 8/9 | 8/9 | — |
| E3B | 9/9 | 6 | 6/9 | 6/9 | — |
| E4 | 8/9 | 8 | 8/8 | 8/9 | — |
| E5 | 9/9 | 9 | 9/9 | 9/9 | — |

### Semantic operations without a reference (not scored)

| op | analyst (earlier) | E2 | E3A | E3B |
|---|---|---|---|---|
| c70_0 | write modifying | network_only | write_additive | write_additive |
| c71_1 | write modifying | none | write_non_additive | write_non_additive |
| c09_0 | write modifying | none | write_non_additive | write_non_additive |
| c12_0 | write modifying | none | write_non_additive | write_non_additive |
| c69_0 | write modifying | none | write_non_additive | write_non_additive |

### Per operation (positives)

| op | reference | E2 | E3A | E3B | E4 | E5 |
|---|---|---|---|---|---|---|
| c51_0 | write create_or_update | none | write_additive | execute | write_non_additive | write_non_additive |
| c18_0 | write create_or_update | none | write_non_additive | write_non_additive | write_non_additive | write_non_additive |
| c21_0 | write non_additive | none | write_non_additive | write_non_additive | write_non_additive | write_non_additive |
| c49_0 | write_non_additive | none | write_non_additive | write_non_additive |  |  |
| c49_1 | write_non_additive | none | write_non_additive | write_non_additive |  |  |
| c71_0 | write_non_additive | none | write_non_additive | write_non_additive |  |  |
| c71_1 | — | none | write_non_additive | write_non_additive |  |  |
| c71_2 | write_non_additive | none | write_non_additive | write_non_additive |  |  |
| c14_0 | write additive | none | write_additive | write_additive | write_additive | write_additive |
| c42_0 | write_non_additive | network_only | write_non_additive | write_non_additive |  |  |
| c16_0 | write non_additive | none | write_non_additive | write_non_additive | write_non_additive | write_non_additive |
| c70_0 | — | network_only | write_additive | write_additive |  |  |
| c09_0 | — | none | write_non_additive | write_non_additive |  |  |
| c48_0 | write non_additive | none | write_additive | write_additive | write_non_additive | write_non_additive |
| c07_0 | write non_additive | none | write_non_additive | write_non_additive | write_non_additive | write_non_additive |
| c47_0 | delete | none | delete | delete |  |  |
| c12_0 | — | none | write_non_additive | write_non_additive |  |  |
| c26_0 | write non_additive | none | delete | delete | write_non_additive | write_non_additive |
| c69_0 | — | none | write_non_additive | write_non_additive |  |  |
| c69_1 | write_non_additive | none | write_additive | write_additive |  |  |
| c69_2 | delete | none | delete | delete |  |  |
| c01_0 | write non_additive | none | write_non_additive | execute | unresolved | write_non_additive |
| c01_1 | write_non_additive | none | write_non_additive | write_non_additive |  |  |

### Post hoc: mode-level agreement and evidence grounding (LLM methods)

Mode-level: additive vs non-additive also scored where the reference has a definite mode. Grounded: the quoted evidence is a substring of the operation's call expression (whitespace ignored) or of the given evidence text.

| method | mode-level correct / with a definite mode | evidence grounded at the operation |
|---|---|---|
| E3A | 13/16 | 34/43 |
| E3B | 12/16 | 34/43 |
| E5 | 7/7 | 9/9 |

Model calls: 95; seconds per call median 23.2, total 3570; prompt tokens median 975. Invalid JSON: 0.

The post hoc measures (mode-level agreement, evidence grounding) were defined after the run and are marked as such.

## Errors on the 20 GET controls (read by hand)
- Explicit GET labelled a write or a delete: g16 (`_request("GET", ...)` labelled delete, A and B), g11 (A: write).
- Wrong line: g09, the model quoted a neighbouring `axios.post(...)` instead of the marked `axios.get(...)` (A and B).
- Explicit GET labelled "network only": 6 (A) and 8 (B) answers; unresolved: 2 per variant.

## Reading against the decision table fixed in amendment 2
- E3 vs E2 on the semantic set: Qwen with code only decides 8 of 9 correctly; v3 reports no write or delete at
  any operation. The 23 operations were selected because v3 missed them, so E2 = 0 is by construction.
- E3 on reads is weak: 12 of 20 GET controls correct (A), 3 false alarms (15%), and 9 of 43 answers quote
  evidence that is not at the marked operation. "More effects with more false alarms" applies: evidence validation
  (for example, require the quoted fragment to be on the operation and agree with an explicit verb) is needed.
- The helper definition (E3B) did not help: 6 of 9 semantic and 9 of 20 controls, below E3A.
- E5 (9 of 9) is above E3A (8 of 9) by one operation; E4 keyword rules reach 8 of 9 on the same quotes. Where a
  documentation quote exists, the simple rule nearly matches the model, so "prefer the rules" applies. E4 and E5 read
  the text the reference was built from (stated in advance): this measures extraction, not discovery.
- Every positive in the semantic set is a write. A model that leans towards "write" for POSTs scores well there;
  the controls show that lean (false alarms). On the 5 operations without a reference it also answered "write".
- Cost: median 23 s per call on this CPU (total about 60 minutes for 95 calls).

## Limits
Nine semantic operations, all from cases inspected before (development material); references unconfirmed; one
model, one prompt; no read or delete positives in the semantic set. Nothing here supports a claim of accuracy;
it supports the next design step only, to be evaluated on a new holdout.
