# Editing report: tri-consistency version (template V3)

Source `paper/tri/paper.md`; abstract and keywords in `paper/build_tri.py`.
Outputs: `paper/tri/paper_tri.pdf` (preview), `paper/tri/latex/main.tex` (IEEE Access, for Overleaf).
Checks: `python paper/check_tri.py` (rules: 0 problems), `python paper/check_tri_numbers.py` (51 of 51),
`python paper/check_latex.py paper/tri/latex/main.tex` (no structural problems).

## 1. Abbreviations

Abstract (defined independently): MCP, LLM.

| Abbreviation | Full term | Section of first use (body) |
|---|---|---|
| LLM | Large Language Model | I |
| MCP | Model Context Protocol | I |
| RQ | Research Question | I-C |
| C–A | Code–Annotation | I-C |
| API | Application Programming Interface | I-D (Table II) |
| D–A | Description–Annotation | III-B |
| C–D | Code–Description | III-B |
| AST | Abstract Syntax Tree | V-A |
| SDK | Software Development Kit | V-A |
| SQL | Structured Query Language | V-B |
| ORM | Object–Relational Mapping | V-B |
| HTTP | Hypertext Transfer Protocol | V-B |
| JSON | JavaScript Object Notation | V-C |
| TP | True Positive | VI-D |
| FP | False Positive | VI-D |
| FN | False Negative | VI-D |
| TN | True Negative | VI-D |
| TOCTOU | Time-Of-Check To Time-Of-Use | VI-E |
| CI | Confidence Interval | VII-B |
| URL | Uniform Resource Locator | IX |

## 2. Citation mapping (template V3 → present version)

| Old | Reference | New |
|---|---|---|
| [1] | MCP specification 2025-06-18, Server – Tools | [1] |
| [2] | Hasan et al., ACM TOSEM 2026 | [4] |
| [3] | MCP specification 2025-03-26, Key changes | [2] |
| [4] | MCP specification 2025-06-18, schema.ts | [3] |
| [5] | Invariant Labs, tool poisoning | [6] |
| [6] | Hou et al., arXiv 2025 | [5] |
| [7] | Radosevich and Halloran, arXiv 2025 | [7] |
| [8] | WHYPER | [11] |
| [9] | AutoCog | [12] |
| [10] | CHABADA | [13] |
| [11] | PoliCheck | [14] |
| [12] | iComment | [15] |
| [13] | Wen et al., ICPC 2019 | [16] |
| [14] | Panthaplackel et al., AAAI 2021 | [17] |
| [15] | FlowDroid | [18] |
| [16] | ToolEmu (Ruan et al., ICLR 2024) | [8] |
| [17] | AgentDojo (NeurIPS 2024) | [9] |
| [18] | InjecAgent (Findings of ACL 2024) | [10] |
| [19] | Felt et al., CCS 2011 | removed: never cited in the template text |
| [20] | Sălcianu and Rinard, VMCAI 2005 | [19] |
| [21] | Papi et al., ISSTA 2008 | [20] |
| [22] | PyCG, ICSE 2021 | [21] |
| [23] | Feldthaus et al., ICSE 2013 | [22] |
| [24] | Rogan and Gladen, 1978 | removed: the correction uses precision and recall, not Rogan–Gladen |

The seven references new to the project ([8]–[10], [19]–[22]) were checked on 6 Dec 2026 against
the publisher or proceedings pages. Pages added for InjecAgent: 10471–10506.

## 3. Checklist

- [x] Zero occurrences of "may", "can", "its", "this", "unlike" (also "cannot", "it's") in the abstract, body and tables
- [x] Every abbreviation defined once (abstract and body separately) and used alone afterwards
- [x] References numbered sequentially by first appearance (the builder numbers them; 22 cited, 22 listed)
- [x] Reference list order matches the in-text numbering
- [x] No sentence over 20 words
- [x] Every key number traced to a result file (51 checks)

## 4. Content changes relative to the template (decisions to confirm)

1. **New results filled in.** Every TBD now holds a verified number:
   - RQ1: evaluation set, oracle, reference benchmark, mutation testing on both sets, pilot;
   - RQ2: v2 headline, v3 robustness, coverage (9.8% all tools, 11.0% resolved handlers), clustered intervals, ablation, sensitivity;
   - RQ3: v2 results.
2. **RQ4 is tri-consistency**, not agent impact. The template's own note asks to remove an unfinished agent experiment.
3. **Development adjudication.** The template says both annotators reviewed the LLM labels. The project records show no review, so the text says the labels are unreviewed.
4. **Ablation.** The template's planned table (TBD) became measured results: handler-only (1.0% vs 9.8%), witness depth, depth bound by mutation. Call depths k = 1 and k = 5 were not run.
5. **F1** is not reported. Precision and recall with raw counts are.
6. **Figures 1 and 2** (three comparison dimensions, framework architecture) are not drawn. The builder has no figure support. Draw them in Overleaf, or ask for SVG versions.
7. **Corrected count.** v2 same-commit origins are 1,384 of 2,621 born pairs. The earlier text wrongly used 3,001. Fixed in both versions.
8. **Scan accounting.** The 47 unaccounted repositories lost their connection during download and were not retried. Table III now sums to 5,000.
9. Still open: corresponding author name and e-mail.
