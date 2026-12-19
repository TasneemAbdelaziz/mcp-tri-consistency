"""Structural checks of paper/latex/main.tex without a LaTeX installation: environments balanced,
braces balanced, every \\ref has a \\label, every \\cite has a \\bibitem, no raw special characters.

Usage: python paper/check_latex.py
"""
import re
import sys
from pathlib import Path

import sys
t = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "latex" / "main.tex").read_text(encoding="utf-8")
problems = []
envs = sorted(set(re.findall(r"\\begin\{(\w+\*?)\}", t)))
for env in envs:
    b, e = t.count("\\begin{" + env + "}"), t.count("\\end{" + env + "}")
    if b != e:
        problems.append(f"environment {env}: {b} begin vs {e} end")
depth = 0
for i, ch in enumerate(t):
    if ch in "{}" and (i == 0 or t[i - 1] != "\\"):
        depth += 1 if ch == "{" else -1
        if depth < 0:
            problems.append("brace underflow near: " + t[max(0, i - 60):i])
            break
if depth:
    problems.append(f"unbalanced braces: depth {depth}")
refs = set(re.findall(r"\\ref\{([^}]+)\}", t))
labels = set(re.findall(r"\\label\{([^}]+)\}", t))
if refs - labels:
    problems.append(f"undefined refs: {sorted(refs - labels)}")
cites = {k.strip() for c in re.findall(r"\\cite\{([^}]+)\}", t) for k in c.split(",")}
bib = set(re.findall(r"\\bibitem\{([^}]+)\}", t))
if cites - bib:
    problems.append(f"undefined cites: {sorted(cites - bib)}")
body = t.split("\\maketitle", 1)[1]
in_table = False
for line in body.splitlines():
    if line.startswith("\\begin{tabular}"):
        in_table = True
    elif line.startswith("\\end{tabular}"):
        in_table = False
    for m in re.finditer(r"(?<!\\)[%#_]|(?<!\\)&", line):
        if m.group(0) == "&" and in_table:
            continue
        if "\\url{" in line:
            continue
        problems.append("raw special character: " + line[max(0, m.start() - 40):m.start() + 20])
print(f"environments: {', '.join(f'{e} x{t.count(chr(92) + 'begin{' + e + '}')}' for e in envs)}")
print(f"sections {t.count(chr(92) + 'section{')}, subsections {t.count(chr(92) + 'subsection{')}, "
      f"tables {t.count(chr(92) + 'begin{table')}, cites {len(cites)}, bibitems {len(bib)}, refs {len(refs)}")
print("\n".join(problems) if problems else "no structural problems found")
sys.exit(1 if problems else 0)
