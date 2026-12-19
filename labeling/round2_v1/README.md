# Round 2: 20 new tools under the frozen rules

Made by `scripts/make_round2_20.py` (seed 2026). It checks whether the rules decided while
adjudicating the 40 are clear enough for two people to agree on new tools (rules v0.4 section 8).

| File | Who |
|---|---|
| `d_round2_20_tasneem.xlsx`, `c_round2_20_tasneem.xlsx` | Tasneem |
| `d_round2_20_menna.xlsx`, `c_round2_20_menna.xlsx` | Menna |
| `round2_20_key.csv` | analysis only: **do not open while labelling** |

## Rules (frozen for this round)

- `labeling/adjudication_v1/rules_v0.4.md`
- addenda `rules_v0.4_addendum_C8.md` (in-memory caches), `rules_v0.4_addendum_C9_C10.md`
  (implementation side effects; process termination is not delete), `rules_v0.4_addendum_C11.md`
  (starting a process or widget is not a write)
- `labeling/guide.md` (P1–P3, R1–R6), `labeling/d_labels_v1/README.md` (D columns and rules)
- the mapping to inconsistencies: `labeling/adjudication_v1/mapping_v0.4.md`

Do not change a rule during the round. Write any case the rules do not settle in `notes` and mark it
(`needs_review = yes` in D, `unsure` in C); it is discussed after both have finished.

## Order and blindness (as for the 40)

1. The D sheet first, from the description only.
2. Wait a day or two, then the C sheet, from the code only.
3. Do not look at annotations, detector output, the key file or the other annotator's sheets.
   Do not discuss these 20 until both are done.

## C sheet: the notes cell

It is pre-filled with the fields of v0.4 C1b and 0.2. Fill them for every tool:

```
destination_source: hardcoded | deployer_config | tool_input | fetched_data | mixed | unresolved
interaction_domain: open | closed | unresolved      <- needed for openWorldHint (mapping M1)
domain_boundary: <what collection of entities>
domain_evidence: <pinned link #L + why>
exception_operation_effect: <e.g. "R2 cleanup -> delete of tmp/out.json created in this call">
```

The label columns hold the **unadjusted** effect (v0.4 0.1). An exception goes in `special_case`, and
the one effect it covers goes in `exception_operation_effect`.

Two kinds of exclusion are applied at different points (`mapping_v0.4.md`):
- **Never put in the label columns** (resource boundary): C8 reconstructible in-memory caches, C9
  implementation side effects, and C11 starting a process or widget. Example of C9: `git status`
  refreshing `.git/index`. Mention them in notes only.
- **Put in the label columns, then exempted** (exceptions R1–R6): e.g. narrow R1, bookkeeping the tool
  writes on purpose with no application payload: `writes = yes` + `special_case = R1 bookkeeping`
  + `exception_operation_effect: R1 -> write`.

State the tool writes on purpose is never C9.

## Selection and exposure

The 20 come from the 400-tool sample, excluding the 40 and every owner that appears in them, with
5 per detector stratum (execute / delete / network / other) and one tool per owner.
- **10** come from the 100-tool set: no description proposal was ever made for them.
- **10** come from the other 300. Claude description proposals exist for these
  (`d_rest_300_claude_proposals.xlsx`); the delete and execute strata needed them.

If you have opened that file, say so: it is recorded as prior exposure and reported.
The set measures agreement, not prevalence.
