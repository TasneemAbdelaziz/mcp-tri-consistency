"""Build the tri-consistency version of the paper (structure of MCP_Tri_Consistency_Revised_V3).

Source: paper/tri/paper.md (all sections and the reference list); title, abstract and keywords below.
Reuses build_ieee.py (HTML + PDF) and build_latex.py (IEEE Access LaTeX) with other sources and outputs.
Outputs: paper/tri/paper_tri.html, paper/tri/paper_tri.pdf, paper/tri/latex/main.tex
Usage: python paper/build_tri.py
"""
from pathlib import Path

import build_ieee
import build_latex

HERE = Path(__file__).resolve().parent
TRI = HERE / "tri"

TITLE = "Behavioral Tri-Consistency Analysis of Model Context Protocol Servers"
SHORT = "Behavioral Tri-Consistency of MCP Servers"

ABSTRACT = """The Model Context Protocol (MCP) lets Large Language Model (LLM) agents call external software
tools. Each tool exposes a natural-language description and machine-readable annotations. The code
determines the actual behavior. Disagreement among these artifacts misleads clients about state
modification, destructive updates and external interaction. The present paper investigates behavioral
tri-consistency among tool descriptions, annotations and source code. The proposed model combines
structured claim extraction from descriptions with a bounded interprocedural static analysis of code.
The static analysis covers Python and TypeScript/JavaScript servers. Frozen rules compare the inferred
effects with explicit annotation claims. The evaluation combines independent human labels, sandboxed
execution, the maintainers' reference servers and mutation testing. On an independent evaluation set,
read-only violations are detected with precision 1.00 and recall 0.60. Mutation testing on two
repository sets found every injected effect within the call depth, without false alarms. A random sample
of 5,000 repositories yields 32,350 annotated tools. At least 9.8% of these tools contradict their code.
Among tools whose handler the detector resolves, the rate is 11.0%. Inconsistencies affect 23.3% of
repositories. Version history shows that 87.3% of inconsistencies exist when the annotation is written.
On labeled tools, the code diverges in 10 of 11 three-way disagreements. Descriptions and annotations
agree with each other. The released detector, rules and labels support consistency checks in continuous
integration and at registries."""

INDEX_TERMS = ("Empirical software engineering, large language model agents, Model Context Protocol, "
               "semantic effect extraction, software security, static analysis, tool annotations, "
               "tri-consistency")

ORDER = ["Introduction", "Related work", "Problem formulation", "Dataset construction",
         "Proposed tri-consistency framework", "Experimental methodology", "Results",
         "Discussion and implications", "Threats to validity", "Conclusion"]


def main():
    for mod in (build_ieee, build_latex):
        mod.TITLE, mod.ABSTRACT, mod.INDEX_TERMS = TITLE, ABSTRACT, INDEX_TERMS
    build_ieee.SOURCES = [TRI / "paper.md"]
    build_ieee.ORDER = ORDER
    build_ieee.OUT_HTML = TRI / "paper_tri.html"
    build_ieee.OUT_PDF = TRI / "paper_tri.pdf"
    build_latex.OUT = TRI / "latex" / "main.tex"
    build_latex.SHORT = SHORT
    build_latex.UNICODE.update({"⟨": r"$\langle$", "⟩": r"$\rangle$", "ă": r"\u{a}", "ä": r"\"{a}"})
    build_ieee.main()
    build_latex.main()


if __name__ == "__main__":
    main()
