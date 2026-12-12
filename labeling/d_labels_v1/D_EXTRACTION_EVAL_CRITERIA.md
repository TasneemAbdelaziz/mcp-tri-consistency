# Description-extraction evaluation: frozen criteria (development set)

Frozen on 7 December 2026, **before** the sealed model output was opened for scoring.
Implementation: `scripts/eval_d_extraction.py`, committed together with this file before the run.
Nothing here changes after the results are seen; any change is a new, separately reported version.

## Disclosure

To learn the output format, the generator script `sealed/claude_eval_100.py` was read before this
freeze. The script holds the model labels inline, so the labels of its first eight tools were seen.
Three of them are development tools (`sample_400:239`, `246`, `65`). The criteria below are generic
and were not tuned to any tool.

## Data

- **Model output (sealed):** `sealed/d_eval_100_claude_SEALED.xlsx`, written 30 October 2026 by Claude in chat,
  from the server, tool name and description only, under the README rules frozen on 29 October 2026.
  It predates the human labels (finished 20 November 2026). It was not produced with prompt DA v0.2.
- **Reference:** the development-set description labels. Both annotators labeled the 40 tools blind
  (`d_eval_40_tasneem_done.xlsx`, `d_eval_40_menna_done.xlsx`). Where they disagreed, an LLM proposed a
  decision; both annotators discussed every proposed decision and reached consensus (7 December 2026).
  The reference is `eval_da.adjudicated`: Tasneem's rows, with each disagreeing (tool, effect) replaced
  by the consensus row (`adjudication_40_proposed.xlsx`, sheet `D_description`, rows marked final).
- **Tools:** the 33 development tools that are also in the 100-tool set. The other 7
  (`sample_400:242, 280, 281, 284, 310, 316, 377`) were drawn from the other 300 tools when the
  development set replaced the 100-tool plan; the model never labeled them.
- This is a **development-set evaluation**: the rules were refined on these tools after the model ran.

## Units and stance

- Unit: (tool, effect) for the five effects read, write, delete, execute, network (33 x 5 = 165 units).
- Only claims about the tool's own behavior count (actor tool or empty), as in `eval_tri`.
- Stance of a unit: affirmed > denied > uncertain > not_stated (precedence of `eval_tri.description_stance`).

## Measures

1. **Basic extraction** (positive = stance affirmed): TP, FP, FN, TN; precision, recall, F1, with 95% Wilson
   intervals for precision and recall. Per effect, micro-averaged over all five effects, and over the four
   behavioral effects (write, delete, execute, network).
2. **Denials** (positive = stance denied): the same counts and measures, micro over all effects.
3. **Stance agreement:** 4-class accuracy and Cohen's kappa over the 165 units.
4. **Detailed extraction** (positive = affirmed with the rule-relevant attribute): write needs the same write
   mode, network the same world, using the most severe value among the affirmed claims
   (overwrite > modifying > additive > unknown/empty; open > unknown/empty > closed). Read, delete and
   execute need no attribute. When both affirm but the attribute differs, the unit counts as one FN and one FP.
   Precision, recall and F1 as in 1.
5. **Decision level:** DM1, DM2, DM2b and DM3 verdicts of `eval_da.decide`, model claims vs reference claims,
   with A from `eval_da.annotations` (v2 scan; v1 when absent). Agreement on applicable decisions, and
   contradictions found by each side.
6. **Evidence:** share of model claims (not not_stated) whose evidence is an exact substring of the description.
7. **Sensitivity:** measures 1 and 4 on the units where the two annotators agreed before adjudication
   (no LLM-proposed decision involved).

## Addendum after the run (coverage fact, criteria unchanged)

The sealed output covers 50 of the 100 tools: the model run stopped after the first 50
(`claude_eval_100.py` holds only the block "1-50"). The 33 development tools of the 100-tool set therefore
reduce to **17** with model output. The 23 development tools without output are:
- 7 never in the 100-tool set: `sample_400:242, 280, 281, 284, 310, 316, 377`;
- 16 in the 100-tool set but after the first 50: `sample_400:18, 26, 44, 78, 131, 145, 170, 178, 192, 227,
  257, 269, 291, 308, 319, 392`.
No measure, unit or rule changed. The script output was renamed from `d_extraction_dev33.md` to
`d_extraction_dev.md` and now lists both groups.
