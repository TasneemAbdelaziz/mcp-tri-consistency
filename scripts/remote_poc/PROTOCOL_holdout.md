# Remote-effect inference: independent holdout — protocol (written before any repository is drawn)

13 December 2026. Purpose: evaluate, on operations nobody has inspected, the components suggested by the
development PoC (`data/results/remote_poc_results.md`). Detector v3, rules, samples, Round 3 and the paper unchanged.

## Frozen before drawing
- Prompt `scripts/remote_poc/prompt_effect_v1.txt`, model and settings as in the development run.
- Evidence validation V, `scripts/remote_poc/validate.py` at this commit: (1) an explicit verb in the call expression
  decides; (2) otherwise the model answer is kept only if its quoted evidence starts at the operation (first 25
  normalised characters in the call expression) or in the given evidence text; else unresolved.
  V was designed after seeing the development results; on development data it is post hoc. Known weakness from
  development: a quote from a neighbouring call with the same prefix passes (c26_0).

## Repositories and operations
- Population: repositories of the scan_v3 corpus with at least one MCP tool, excluding every owner used in samples a,
  b, c, the D-validation set, Round 3 and the disagreement analysis (including the 17 remote-service cases).
- Repositories drawn with seed 2037 (one per owner), fetched at the scan's pinned commit, until the strata below fill;
  at most 3 operations per repository.
- Candidates are found by one fixed syntactic finder over non-test source files: HTTP client calls (fetch / axios /
  got / requests / httpx / a client `.get/.post/.put/.patch/.delete/.request(...)`) and SDK calls on client objects.
- Strata (60 operations): explicit GET 15, explicit PUT or PATCH 10, explicit DELETE 10 (mechanical reference),
  POST without further verb 15, SDK call without an HTTP verb 10 (semantic: reference needed).

## References
- Explicit-verb strata: mechanical, as in the development protocol.
- Semantic strata: evidence retrieved before any model run, from official vendor documentation or vendor SDK source,
  or from the server implementation in the same repository. MCP tool descriptions and annotations are never evidence.
  Claude drafts each label from its quote; **an author confirms every semantic label before scoring**. Operations
  without evidence get "no reference" and count against reference coverage.

## Methods and measures
E1 verb rule; E2 frozen v3; E3A Qwen + code window; E3A+V; E4 keyword rule on the evidence quote; E5 Qwen + code +
quote; E5+V. Per stratum: reference coverage, resolution coverage, accuracy on decided, correct yield; false alarms
(write / delete / execute) on explicit GETs for E3A **without V** (V decides those by the verb); run time.

## Decision (fixed now)
- Adopt "verb first, model for verb-less operations, with V" only if on the semantic strata E3A+V or E5+V decides at
  least half of the operations with a reference and is correct on at least 80% of those decided, and E3A without V
  shows its false-alarm rate on explicit GETs (reported, not a gate).
- Otherwise report the semantic gap as unresolved coverage (coverage-aware analysis).

## Amendment 1 (13 December 2026, from the co-author, before any repository is drawn)
- Additional measures for every method and stratum: overall correct coverage (correct / all operations with a
  reference), false positives and false negatives per effect category, and unresolved counts. The decision rule above
  stays, and overall correct coverage is reported next to it.
- Label provenance is reported in three classes: documentation- or implementation-supported (a quote exists; the
  label is drafted from the quote), author-confirmed (an author checked the draft), unresolved (no evidence). Model
  predictions (Claude or Qwen) are never ground truth; the Claude draft is a transcription of the quote, shown with it.
- The prefix-matching weakness of V is kept as is and reported; V is not tuned on holdout results.
- The nine development references and the holdout semantic reference sheet are shown to the authors before scoring.

## Amendment 2 (13 December 2026, from the co-author, after inspecting the draw, before any inference or reference work)
Reason. The first draw (commit 14177d5, kept unchanged) reached the 40-repository cap with 43 of 60 operations
(GET 15, PUT/PATCH 2, DELETE 1, POST 15, SDK 10). Inspection found operations outside the protocol's own definition
("HTTP client calls", "SDK calls on client objects"): eight GETs were dictionary lookups (three on a variable named
`got`), one POST was a route registration, one SDK call was an in-process cache. No model has seen any holdout
operation; no reference has been drafted. The change corrects eligibility only; it is not based on any result.

1. Eligibility (unchanged definition, now checked explicitly). An HTTP operation is an outgoing HTTP request whose
   client is identified: global `fetch`; an HTTP library module imported in the same file (axios, got, ky, requests,
   httpx, aiohttp, superagent, needle); a variable bound in the same file to such a library's client (e.g.
   `axios.create`, `httpx.AsyncClient`, `requests.Session`, `aiohttp.ClientSession`, including `with ... as`); or a
   request object with an explicit method literal and a url/path field. An SDK operation is an awaited method call on
   a client object bound in the same file (constructor, factory or typed declaration) whose service is remote.
   Excluded: dictionary or mapping lookups, server route registrations and decorators, in-process caches and stores.
   Missing documentation is never a reason to exclude; such operations stay and get reference "unresolved".
2. Finder. The candidate finder is corrected to check client identity as above. The correction is developed and
   tested on development repositories only (data/tmp/disagreement_work); no holdout repository is used for it.
3. Original operations. The 43 drawn operations are kept in the record. Each is audited against item 1; ineligible
   ones are excluded with a recorded reason. Eligible ones stay as drawn.
4. Replacement. The draw continues in the original seed-2037 repository order, after the 40th repository tried,
   with the corrected finder and the same per-repository cap (3) and per-stratum targets. Candidate shuffling in the
   continuation uses seed 20372. Repositories already tried are not revisited.
5. Revised caps: at most 40 additional repositories (80 in total), within the original 500 MB total download cap.
   If the cap is reached before all strata fill, the shortfall is reported; the sample is not expanded again.
6. Every exclusion, its reason, and its replacement are recorded (holdout/eligibility_audit.jsonl).
7. Before inference, a final eligibility audit of all operations is recorded. Audit judgments (eligible or not)
   are made by Claude from the code and are listed for the authors; they are not effect labels.
8. Frozen and unchanged: the model, the prompt, the evidence validator V, the measures and the decision rule; v3,
   the paper and Round 3.
