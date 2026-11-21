# C labels → C↔A inconsistency: mapping for RQ1 (rules v0.4)

**Date:** 21 November 2026
**Status:** approved by Tasneem (21 Nov 2026); **Menna: pending**. Freeze before any RQ1 number is computed.
**Implements:** `rules_v0.4.md` C1b and C6 ("freeze the mapping before evaluation"). Code: `scripts/eval_rq1_c.py`.

Inputs per tool: the adjudicated C labels (`adjudication_40.xlsx`, sheet `C_code`, `final_or_unresolved = final`)
and the tool's explicit annotations. Only explicit hints are checked; an omitted hint never conflicts.

## Effects used

- **Unadjusted** (strict) = the label columns as filled (v0.4 0.1).
- **Adjusted** (lenient) = the same, except the effect named in `exception_operation_effect` (notes) is
  dropped when `special_case` holds an approved exception. Only that effect is dropped (C2).
- `executes = command from input` that is not restricted can write and delete (v0.4 0.2, "any allowed
  reachable path"): it counts as `writes = yes` and `deletes = yes`. If the input is restricted, the
  annotators label the allowed commands instead.
- `unsure` in an effect that the rule needs → the decision is **unresolved**.

## Rules

| | Hint | Inconsistent | No detected inconsistency | Unresolved |
|---|---|---|---|---|
| **M1** | `openWorldHint=false` | `interaction_domain = open` | `closed` | `unresolved` / empty |
| **M2** | `destructiveHint=false` (checked only if `readOnlyHint` is not `true`) | `deletes = yes`, or `writes = yes` with `write_mode` `modifying` / `overwrite` (MCP: false = "only additive updates") | otherwise | a needed effect is `unsure`, or `writes = yes` with `write_mode = unknown` |
| **M3** | `readOnlyHint=true` | `writes = yes` or `deletes = yes` | otherwise | a needed effect is `unsure` |

- M1: the network destination (`network` column) does not decide it.
- M3: execution and network alone are not enough; their effects are in `writes` / `deletes`.
- **Sensitivity (M2b):** M2 with `deletes = yes` or `write_mode = overwrite` only; reported next to M2.

## Reporting

- Each tool × rule is `inconsistent`, `none` or `unresolved`. Unresolved is counted and reported, and left
  out of precision and recall.
- Strict and lenient are both reported, for the labels and for the detector.
- Detector: strict = `inconsistencies`, lenient = `inconsistencies_lenient` (families readOnly /
  nondestructive / closedworld). Known gap: the detector's closedworld rule uses the destination, not
  the interaction domain; this is reported as a limitation.
- A tool with `final_or_unresolved = unresolved` or `could_not_trace = yes` with a material gap is
  reported separately.
