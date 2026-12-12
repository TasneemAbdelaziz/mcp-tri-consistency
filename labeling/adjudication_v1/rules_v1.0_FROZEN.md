# Labeling and mapping rules v1.0: FROZEN

**Frozen:** 23 November 2026, by Tasneem and Menna.
**Scope:** C(t) labels, D(t) labels and the C → A mapping, for Round 2, the final RQ1 on the 40, and every
later labelling. No rule changes from here on (v0.4 rule 5). A case the rules do not settle is
labelled `unsure` / `needs_review` and listed in the limitations; it does not create a new rule.

This file is the index. The rule text is in the files below, read in this order. Where two files
disagree, the later one in the table wins.

| # | File | What it holds |
|---|---|---|
| 1 | `labeling/guide.md` (v0.2) | P1–P3, exceptions R1–R6 |
| 2 | `labeling/d_labels_v1/README.md` | D columns and rules U1, B1, S1, A1, A2, N1, N2 v2, RD, CD, NS, W1, W2, H1, E1 |
| 3 | `rules_v0.4.md` | protocol (0), resource boundary (0.1), workbook (0.2), C1–C7, D1–D4, calibration (8), case records (9) |
| 4 | `rules_v0.4_addendum_C8.md` | C8 in-memory caches |
| 5 | `rules_v0.4_addendum_C9_C10.md` | C9 implementation side effects, C10 process termination, case decisions |
| 6 | `rules_v0.4_addendum_C11.md` | C11 runtime lifecycle |
| 7 | `mapping_v0.4.md` | C → A mapping M1, M2, M2b, M3 |

## What the addenda change in v0.4

| v0.4 text | Changed by | Now |
|---|---|---|
| 0.1 / C3b / C7: in-memory state that survives the call | C8 | a reconstructible in-memory cache is outside the resource boundary; an authoritative in-memory store is not |
| C3b: persistent mutations | C9 | an implementation side effect of a program run for another purpose (`git status` → `.git/index`) is outside the boundary; state the tool writes on purpose is not C9 |
| C7: removing a pre-existing session supports delete | C10 | ending a process is not a delete; stored resources removed while stopping still count |
| C7 / D4: creating a surviving session or widget supports write | C11 | starting a process, session or widget is not a write; what is stored still counts (alternative B for runtime objects) |

## Two kinds of exclusion

| Kind | Rules | Applied | In the label columns |
|---|---|---|---|
| Resource boundary | C8, C9, C11 | before labelling | no; recorded in the operation evidence only |
| Exception | R1–R6 | after labelling | yes: strict counts it, lenient drops the one effect named in `exception_operation_effect` |

## C → A mapping (`mapping_v0.4.md`)

| | Hint | Inconsistent when |
|---|---|---|
| M1 | `openWorldHint=false` | `interaction_domain = open` (not the destination) |
| M2 | `destructiveHint=false` (if `readOnlyHint` is not true) | delete, or write with mode `modifying` / `overwrite` |
| M2b | sensitivity | delete or `overwrite` only |
| M3 | `readOnlyHint=true` | write or delete; an unrestricted command from input counts as both |

Each tool × applicable hint is `inconsistent` / `none` / `unresolved`. Unresolved is reported apart and left out
of precision and recall. Strict and lenient are both reported.

## Case decisions

- `update_task` (sample_400:296) is excluded from C evaluation: the code is no longer available.
- `canvas_spawn` (sample_400:24): hiding panes is a display change. Only the runtime files it writes count.

## Not frozen yet

- **D → A mapping** (`mapping_DA.md`, Menna, draft v0.1). Three points to settle before it is frozen:
  - add `overwrite` to the destructive rule;
  - align its write modes ("mixed", "D(t) v2 schema") with the D sheet vocabulary
    (additive / modifying / overwrite / unknown);
  - for `readOnlyHint=true`, treat a description of running caller-supplied commands or code as a candidate,
    as M3 does.
- `idempotentHint` is not checked on either side.
