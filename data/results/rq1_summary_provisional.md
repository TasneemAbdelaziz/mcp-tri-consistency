# RQ1 (C↔A detector), provisional results on the 40 evaluation tools

**Date:** 21 November 2026. **Status: PROVISIONAL.** The adjudicated labels were *proposed by Claude*
under rules v0.4 + addenda C8–C11 and have not yet been reviewed by the annotators. C8–C11 still need
Menna's approval, and C11 still needs both annotators to confirm it. Do not report these numbers as final.

## 1. Agreement before adjudication (independent labels; kept as is, rule 0.4)

**D (description), 200 tool × effect pairs** (`rq1_d_agreement_40.txt`)

| Question | Agreement | κ |
|---|---|---|
| affirmed by the tool (the input to D↔A) | 0.94 | **0.84** |
| uncertain | 0.93 | 0.17 |
| denied, unconditional | 0.99 | 0.89 |
| denied, conditional | 0.98 | 0.00 (3 cases) |

**C (code), 40 tools** (`rq1_c_agreement_40.txt`)

| Column | Agreement | κ |
|---|---|---|
| executes | 0.88 | 0.77 |
| write_mode (both writes = yes) | 0.82 | 0.73 |
| deletes | 0.85 | 0.58 |
| writes | 0.70 | 0.48 |
| network | 0.45 | 0.30 |
| could_not_trace | 0.80 | 0.16 |

The decision under the frozen mapping (lenient), from the original labels:
- M2 κ = 0.43 (n = 12).
- M3 κ = 0.32 (n = 22).
- M1 cannot be computed: the original sheets have no interaction domain.

## 2. Adjudication

- **Rules:** `rules_v0.4.md`, plus addenda C8 (in-memory caches), C9 (implementation side effects),
  C10 (process termination is not delete) and C11 (starting a process or widget is not a write).
- **Mapping:** `mapping_v0.4.md` (M1 openWorld, M2 destructive, M2b sensitivity, M3 readOnly).
- **Procedure:** a model (Claude) inspected every tool's pinned code, with both original labels visible and
  without annotations or detector output. Annotation literals inside some handler files could not be
  avoided; they were not used. Every row's `reviewers_date` records this.
- **Outcome:**
  - 39 of 40 final.
  - 1 excluded: update_task. Its repository is gone (404) and there is no archive copy.
  - In D, all 19 disagreements are final.

How often each annotator matches the proposed final C labels (39 tools):

| | writes | write_mode | deletes | executes | network | could_not_trace |
|---|---|---|---|---|---|---|
| Tasneem | 28 | 28 | 33 | 34 | **20** | 33 |
| Menna | 34 | 32 | 37 | 38 | **37** | 37 |

- **Network:** most of the gap is C1a. A host taken from unrestricted deployer configuration counts as
  `open target`, which was Menna's reading.
- **D:** the final claim follows Menna in 13 of the 19 and Tasneem in 5.
- **Caveat:** the proposer saw both originals, so anchoring on the more detailed notes is possible.

## 3. Detector against the proposed labels (39 tools)

| | tp | fp | fn | Precision | Recall |
|---|---|---|---|---|---|
| strict (unadjusted) | 13 | 10 | 3 | **0.57** | **0.81** |
| lenient (exception-adjusted) | 8 | 10 | 2 | **0.44** | **0.80** |

| Rule (lenient) | Applies | Inconsistent | Precision | Recall | Main false-positive source |
|---|---|---|---|---|---|
| M1 openWorld | 18 | 1 | 0.25 | 1.00 | the detector judges the destination; the rule judges the interaction domain (C1b) |
| M2 destructive | 11 | 5 | 0.50 | 0.60 | file-level `writeFile` = overwrite; the labels judge the record (C6), e.g. write-if-missing |
| M2b (delete/overwrite only) | 11 | 4 | 0.25 | 0.25 | as M2 |
| M3 readOnly | 22 | 4 | 0.50 | 1.00 | fixed programs that only read (`git status`, an audit script, a fetch helper) classified as dynamic execution |

- The detector rarely misses an inconsistency (recall about 0.8). About half of its findings are false, and
  the causes are specific and fixable.
- Small counts: 1–22 tools per rule; the 40 were enriched for rare effects, so these are not
  population rates.
- The same 40 shaped the rules (v0.4, C8–C11), which is development exposure (v0.4 8.6). A detector fix
  must be measured on other tools.

## 4. Next

1. The annotators review `adjudication_40_proposed.xlsx`, and Menna approves C8–C11.
2. **Round 2** (`labeling/round2_v1/`): 20 new tools, labelled independently under the frozen rules.
   `compare_c_labels.py` and `compare_d_labels.py` give κ, including the M1–M3 decisions.
3. Final RQ1 = `eval_rq1_c.py` on the reviewed workbook.
