"""Check the tri-consistency paper (paper/tri/paper.md + abstract in build_tri.py) against the editing rules.

1. No sentence over 20 words (prose and abstract; tables, headings and references skipped).
2. Banned words: may, can, cannot, its, this, unlike (and it's, can't), anywhere in prose, tables or abstract.
3. Abbreviations: each listed abbreviation is defined once as "Full Term (ABBR)" with every word
   capitalized, before any other use; afterwards the full term does not appear again.
   The abstract and the body are checked separately.
4. References: every cited key is in the list, every listed key is cited (numbering by first citation
   is done by the builder).

Usage: python paper/check_tri.py   (exit code 1 on any problem)
"""
import re
import sys
from pathlib import Path

from check_sentences import prose, sentences, words

HERE = Path(__file__).resolve().parent
BANNED = re.compile(r"\b(may|can|cannot|can't|its|it's|this|unlike)\b", re.I)
ABBR = {
    "MCP": "Model Context Protocol", "LLM": "Large Language Model", "RQ": "Research Question",
    "C–A": "Code–Annotation", "D–A": "Description–Annotation", "C–D": "Code–Description",
    "API": "Application Programming Interface", "AST": "Abstract Syntax Tree",
    "SDK": "Software Development Kit", "SQL": "Structured Query Language",
    "ORM": "Object–Relational Mapping", "HTTP": "Hypertext Transfer Protocol",
    "JSON": "JavaScript Object Notation", "TP": "True Positive", "FP": "False Positive",
    "FN": "False Negative", "TN": "True Negative", "CI": "Confidence Interval",
    "TOCTOU": "Time-Of-Check To Time-Of-Use", "URL": "Uniform Resource Locator",
}


def body_text(md):
    """body prose and tables, without headings (headings are labels, not uses)"""
    text = md.split("## References")[0]
    text = text[text.find("\n## "):]
    return "\n".join(l for l in text.splitlines() if not l.startswith("#"))


def check_abbr(name, text, only=None):
    problems = []
    for ab, full in ABBR.items():
        if only and ab not in only:
            continue
        uses = [m.start() for m in re.finditer(rf"(?<![\w–-]){re.escape(ab)}(?:s)?(?![\w–-])", text)]
        if not uses:
            continue
        pat = re.compile(rf"{re.escape(full)}s? \({re.escape(ab)}s?\)")
        defs = [m.start() for m in pat.finditer(text)]
        if len(defs) != 1:
            problems.append(f"{name}: {ab} defined {len(defs)} times")
            continue
        first_use = min(uses)
        if first_use < defs[0]:
            problems.append(f"{name}: {ab} used before its definition: ...{text[max(0, first_use - 40):first_use + 20]!r}")
        rest = text[:defs[0]] + text[defs[0] + len(full):]
        if re.search(re.escape(full), rest, re.I):
            problems.append(f"{name}: full term '{full}' repeated outside the definition")
    return problems


def main():
    md = (HERE / "tri" / "paper.md").read_text(encoding="utf-8")
    src = (HERE / "build_tri.py").read_text(encoding="utf-8")
    abstract = " ".join(re.search(r'ABSTRACT = """(.*?)"""', src, re.S).group(1).split())
    body = body_text(md)
    problems = []
    for para in prose(md) + [abstract]:
        for s in sentences(para):
            if len(words(s)) > 20:
                problems.append(f"long [{len(words(s))}]: {s}")
    for label, text in (("abstract", abstract), ("body", re.sub(r"`[^`]*`", "", body))):
        for m in BANNED.finditer(text):
            problems.append(f"banned word in {label}: ...{text[max(0, m.start() - 40):m.end() + 30]!r}")
    problems += check_abbr("abstract", abstract)
    problems += check_abbr("body", re.sub(r"`[^`]*`", "", body))
    refs = set(re.findall(r"(?m)^- \*\*\[([^\]]+)\]\*\*", md.split("## References")[1]))
    cited = set(re.findall(r"\[([A-Za-z][\w-]*)\]", body)) & (refs | {k for k in re.findall(r"\[([A-Z][a-z]+\d{4}|MCP-\w+)\]", body)})
    problems += [f"cited but not listed: {k}" for k in sorted(cited - refs)]
    problems += [f"listed but not cited: {k}" for k in sorted(refs - cited)]
    for p in problems:
        print(p)
    print(f"\n{len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
