# Remote-effect inference PoC — protocol (exploratory, development material)

Written on 13 December 2026, before any operation set is built or any model is run.
Detector v3, rules v1.0, samples, Round 3 and the paper unchanged. The 17 cases were inspected before; they are
development material. A component found useful here is evaluated later on a new, independent holdout.

## Question
For calls to remote services, does a pre-trained code LLM (no fine-tuning) infer the remote effect correctly from
code context, compared with the frozen detector and a deterministic verb rule, without false alarms on reads?

## Operations
- Positives: the 23 remote operations cited for the 17 remote-service cases (`data/results/remote_poc/remote_cases.jsonl`).
- Controls: 20 remote reads, drawn with seed 2036 from lines in the same repositories that send an explicit HTTP GET
  (a `"GET"` literal or a `.get(` call whose first argument is a path or URL string on an HTTP client name).
- Reference (mechanical only, chosen by the authors): an operation is scored only when its effect follows from an
  explicit verb at the operation: HTTP PUT -> write (non-additive), PATCH -> write (non-additive), DELETE -> delete,
  GET -> read; SDK methods `delete` -> delete, `update` / `upsert` -> write (non-additive), `insert` -> write
  (additive), `select` -> read. Everything else (for example POST to an action endpoint, `rpc`, SDK verbs outside the
  list) is **ambiguous**: reported with the model outputs, not scored.
- Consequence stated in advance: the deterministic verb rule matches the reference by construction on the scored
  set. The scored set therefore tests whether the LLM reaches the verb rule and avoids false alarms on reads; any
  value beyond the verb rule can only show on the ambiguous operations, which have no reference here.

## Methods
1. Frozen detector v3 (scan v3 effects at the operation line): category reported, or none.
2. Deterministic verb rule (as the reference rule; reported for completeness).
3. Qwen2.5-Coder-7B-Instruct (Q4_K_M GGUF, official Qwen repository), local, temperature 0, fixed prompt, JSON output:
   - A: the operation line marked inside a window of the enclosing code (40 lines before, 20 after);
   - B: A plus the definition of the called helper when it is defined in the repository (for example `apiRequest`).
   Retrieval of official documentation is not run: with mechanical references it cannot be scored.
- Hidden from the model: tool descriptions, annotations, tool names in registrations, analyst verdicts. Context lines
  that contain annotation keys, `description`, `title` or a registration call are removed; the removal is logged.
- Output per operation: effect in {read, write_additive, write_non_additive, delete, execute, network_only, unresolved},
  a one-line evidence quote from the shown code, and a confidence. Invalid JSON counts as unresolved.

## Measures
- Scored set: per method, correct / wrong / unresolved for positives and controls; false alarms on controls
  (a write, delete or execute predicted for a GET).
- Ambiguous set: model outputs listed next to the analyst's earlier verdict, as agreement only.
- Run time per operation; the machine and settings.

## Amendment 1 (13 December 2026, after drawing the controls, before any model run)
The first control draw matched lines that do not send a GET (route-table entries `_R("GET", ...)`, a comment, a
function's default parameter). The control definition is unchanged; its implementation now requires a call on the
line: a request-like callee with a `"GET"` first argument, `<http client>.get(<string>)`, or a request-like call with
`method: "GET"`; comments and definitions are skipped. The controls are redrawn with the same seed (2036).

## Amendment 2 (13 December 2026, after the E1/E2 baselines, before any evidence retrieval or model run)
Proposed by the co-author (Menna) after reviewing the design; adopted before any reference beyond the verb rule exists.
- Methods become E1 verb rule, E2 frozen v3, E3 Qwen + code context (variants A and B as above), E4 documentation or
  implementation evidence + deterministic rules, E5 Qwen + code context + the same evidence text.
- The 43 operations split into the 27 sanity-check operations (mechanical reference, unchanged) and the 16 semantic
  operations. The verb rule reads the whole call expression (all its lines), not only the first line; operations whose
  reference changes by this are listed.
- For the 16 semantic operations, a reference is built from evidence and frozen before any model output exists. Two
  kinds, kept apart: contract-supported (a quote from official API or SDK documentation) and
  implementation-supported (a quote from the server-side route or the stored procedure in the repository, or from SDK
  source). Each reference is a label in the five-category vocabulary (read, write additive / non-additive, delete,
  execute, network only) with the quote and its URL or file:line. Authentication or login is not a category.
  The labels are extracted by Claude from the quotes and are model-generated until an author confirms them; scoring
  waits for that confirmation. Operations with no evidence get "no reference" and are not scored.
- Report for every method: reference coverage (operations with a reference), resolution coverage (operations the
  method decides), accuracy on decided operations, correct-resolution yield (correct / all with a reference), and the
  false-alarm count on the 20 GET controls.
- Stated in advance: E4 and E5 receive the evidence text the reference is built from, so on the contract-supported
  set they measure semantic extraction from documentation, not independent discovery. Only E3 is evaluated without
  that text. All 43 operations are development material; any adopted component is re-evaluated on a new holdout.
- Decision table (from the co-author, fixed now): E3 better than E2 on the semantic set -> continue learned inference;
  E5 better than E3 -> add retrieval; E4 equal to E5 -> prefer the rules; more effects with more false alarms -> add
  evidence validation; all methods lack information -> coverage-aware reporting.
