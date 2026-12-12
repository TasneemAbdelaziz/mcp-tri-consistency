"""The paper as LaTeX for the official IEEE Access template (Overleaf: "IEEE Access LaTeX template").

Same sources and section order as build_ieee.py (intro_background.md, draft_sections.md; title, authors,
abstract and keywords from build_ieee.py). Produces paper/latex/main.tex:
  * ieeeaccess document class commands: \\history, \\doi, \\title, \\author, \\address, \\markboth,
    \\corresp, abstract and keywords environments, \\titlepgskip, \\maketitle, \\EOD
  * sections with labels; "Section 4" and "Section 1.2" in the sources become \\ref cross-references
  * citations as \\cite, numbered by first citation; references as a thebibliography list (no BibTeX run)
  * Markdown tables as tables (wide ones span both columns), lists as itemize / enumerate
The class file (ieeeaccess.cls) and logos come with IEEE's template, not with this file.

Usage: python paper/build_latex.py   ->  paper/latex/main.tex
"""
import re
from pathlib import Path

import build_ieee
from build_ieee import ABSTRACT, AFFIL, AUTHORS, CORRESP, INDEX_TERMS, TITLE
from build_pdf import sections

HERE = Path(__file__).resolve().parent
OUT = HERE / "latex" / "main.tex"
SHORT = "When Read-Only Isn't"
STYLE = "access"  # "access": ieeeaccess.cls; "ieeetran": IEEEtran journal draft (template V3, booktabs rules)

UNICODE = {"↔": r"$\leftrightarrow$", "→": r"$\rightarrow$", "–": "--", "—": "---", "κ": r"$\kappa$",
           "×": r"$\times$", "≤": r"$\le$", "≥": r"$\ge$", "…": r"\ldots{}", "’": "'", "‘": "`", "“": "``", "”": "''",
           "±": r"$\pm$", "≈": r"$\approx$", "\u00a0": "~"}
HTML = {"&rsquo;": "'", "&ndash;": "--", "&mdash;": "---", "&harr;": r"$\leftrightarrow$", "&amp;": "&"}


def esc(s):
    """escape LaTeX specials in plain text (not in commands produced here)"""
    s = s.replace("\\", r"\textbackslash{}")
    for ch in "&%$#_{}":
        s = s.replace(ch, "\\" + ch)
    s = s.replace("~", r"\textasciitilde{}").replace("^", r"\textasciicircum{}")
    return s


def unicode(s):
    for k, v in UNICODE.items():
        s = s.replace(k, v)
    return s


def inline(s, cites):
    """inline Markdown -> LaTeX: `code`, **bold**, *italic*, [Key] citations"""
    out = []
    for i, part in enumerate(re.split(r"(`[^`]*`)", s)):
        if i % 2:  # inline code
            out.append(r"\texttt{" + esc(part[1:-1]) + "}")
            continue
        keys = []

        def cite(m):
            keys.append(m.group(1))
            return f"\x00CITE{len(keys) - 1}\x00"
        part = re.sub(r"\[([A-Za-z][\w-]*)\]", lambda m: cite(m) if m.group(1) in cites else m.group(0), part)
        part = esc(part)
        part = re.sub(r'"([^"]+)"', r"``\1''", part)  # LaTeX quotation marks
        part = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", part)
        part = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\\emph{\1}", part)
        part = re.sub(r"\x00CITE(\d+)\x00", lambda m: r"~\cite{" + keys[int(m.group(1))] + "}", part)
        part = part.replace(" ~\\cite", "~\\cite")
        out.append(part)
    s = "".join(out)
    # cross-references: Section 4 / Section 1.2 -> \ref
    s = re.sub(r"Section (\d+)\.(\d+)", r"Section~\\ref{sec:\1.\2}", s)
    s = re.sub(r"Section (\d+)(?![\d.])", r"Section~\\ref{sec:\1}", s)
    return unicode(s)


def table(lines, cites, caption=None):
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines]
    head, body = rows[0], [r for r in rows[2:]]
    n = len(head)
    wide = n > 3
    env = "table*" if wide else "table"
    width = r"\textwidth" if wide else r"\columnwidth"
    first = 0.30 if n > 2 else 0.5
    rest = (0.95 - first) / max(1, n - 1)
    spec = "".join([f"p{{{first:.2f}{width}}}"] + [f">{{\\raggedright\\arraybackslash}}p{{{rest:.2f}{width}}}"] * (n - 1))
    cap = [r"\caption{" + inline(caption, cites) + "}"] if caption else []
    top, mid, bot = (r"\toprule", r"\midrule", r"\bottomrule") if STYLE == "ieeetran" else (r"\hline",) * 3
    bold = (lambda h: h) if STYLE == "ieeetran" else (lambda h: r"\textbf{" + h + "}")
    out = [f"\\begin{{{env}}}[!t]", r"\centering", *cap, r"\footnotesize", f"\\begin{{tabular}}{{{spec}}}", top,
           " & ".join(bold(inline(h, cites)) for h in head) + r" \\", mid]
    for r in body:
        r = (r + [""] * n)[:n]
        out.append(" & ".join(inline(c, cites) for c in r) + r" \\")
    out += [bot, r"\end{tabular}", f"\\end{{{env}}}"]
    return out


def body_to_latex(md, cites):
    out, para, stack = [], [], []
    lines = md.splitlines()
    i = 0
    caption = None

    def flush():
        if para:
            out.append(inline(" ".join(x.strip() for x in para), cites))
            out.append("")
            para.clear()

    def close_lists(level=-1):
        while stack and stack[-1][1] > level:
            out.append(f"\\end{{{stack.pop()[0]}}}")

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        m2 = re.match(r"^## (\d+)\. (.*)$", line)
        m3 = re.match(r"^### (\d+)\.(\d+) (.*)$", line)
        runin = re.match(r"^\*\*(\d+)\.(\d+) ([^*]+?)\.?\*\*\s*(.*)$", line)
        if m2 or m3 or runin:
            flush(); close_lists()
            if m2:
                title = re.sub(r"\s*\((?:to fill|draft|skeleton[^)]*)\)\s*$", "", m2.group(2))
                out += [f"\\section{{{inline(title, cites)}}}", f"\\label{{sec:{m2.group(1)}}}", ""]
            else:
                g = m3 or runin
                out += [f"\\subsection{{{inline(g.group(3), cites)}}}", f"\\label{{sec:{g.group(1)}.{g.group(2)}}}", ""]
                if runin and runin.group(4):
                    para.append(runin.group(4))
            i += 1
            continue
        mf = re.match(r"^Figure(\*?): ([^|]+)\|(.*)$", s)
        if mf:  # figure: one column, or both columns with "Figure*:"
            flush(); close_lists()
            env = "figure*" if mf.group(1) else "figure"
            width = r"\textwidth" if mf.group(1) else r"\columnwidth"
            name = mf.group(2).strip()
            out += [f"\\begin{{{env}}}[!t]", r"\centering",
                    f"\\includegraphics[width={width}]{{figures/{name}.pdf}}",
                    f"\\caption{{{inline(mf.group(3).strip(), cites)}}}", f"\\label{{fig:{name}}}",
                    f"\\end{{{env}}}", ""]
            i += 1
            continue
        if s.startswith("Table: "):  # caption of the table that follows
            flush(); close_lists()
            caption = s[7:].strip()
            i += 1
            continue
        if s.startswith("|"):
            flush(); close_lists()
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i]); i += 1
            out += table(block, cites, caption) + [""]
            caption = None
            continue
        item = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if item:
            flush()
            level = len(item.group(1).replace("\t", "    ")) // 2
            kind = "enumerate" if item.group(2)[0].isdigit() else "itemize"
            if not stack or level > stack[-1][1]:
                out.append(f"\\begin{{{kind}}}")
                stack.append((kind, level))
            else:
                close_lists(level)
                if stack and stack[-1][0] != kind:
                    out.append(f"\\end{{{stack.pop()[0]}}}")
                    out.append(f"\\begin{{{kind}}}")
                    stack.append((kind, level))
            text = [item.group(3)]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r"^\s*([-*+]|\d+\.)\s", lines[i]) \
                    and not lines[i].strip().startswith("|") and lines[i].startswith(" "):
                text.append(lines[i].strip()); i += 1
            out.append(r"\item " + inline(" ".join(text), cites))
            continue
        if not s or re.match(r"^---+$", s):
            flush()
            if not s and stack:
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                nxt = lines[j] if j < len(lines) else ""
                if not (re.match(r"^\s*([-*+]|\d+\.)\s", nxt) or (nxt.startswith("    ") and stack)):
                    close_lists()
            i += 1
            continue
        if stack and line.startswith("    "):  # a paragraph inside a list item
            out.append(inline(s, cites)); i += 1
            continue
        close_lists()
        para.append(line)
        i += 1
    flush(); close_lists()
    return "\n".join(out)


def html(s):
    for k, v in HTML.items():
        s = s.replace(k, v)
    return s


def main():
    body, refs_block = build_ieee.load_body()
    entries = re.findall(r"(?ms)^- \*\*\[([^\]]+)\]\*\*\s*(.*?)(?=^- \*\*\[|\Z)", refs_block)
    texts = {k: " ".join(v.split()) for k, v in entries}
    order_keys = []
    for m in re.finditer(r"\[([A-Za-z][\w-]*)\]", body):
        if m.group(1) in texts and m.group(1) not in order_keys:
            order_keys.append(m.group(1))
    order_keys += [k for k in texts if k not in order_keys]

    def ref_text(t):
        t = re.sub(r"(https?://\S+)", lambda m: "\x00URL" + m.group(1).rstrip(".") + "\x00", t)
        parts = re.split(r"\x00URL(.*?)\x00", t)
        return "".join(r"\url{" + p + "}" if i % 2 else unicode(esc(p.replace("`", ""))) for i, p in enumerate(parts))

    title = html(TITLE)
    authors = [n.strip().title().replace("Abdelaziz", "AbdElaziz") for n in re.split(r",\s*(?:AND\s+)?|\s+AND\s+", AUTHORS) if n.strip()]
    author_tex = ", ".join(r"\uppercase{" + n + "}" for n in authors[:-1]) + r", and \uppercase{" + authors[-1] + "}"
    corresp = CORRESP.replace("[Name] ([e-mail])", "[Name] (e-mail: [e-mail])")
    tex = [
        r"\documentclass{ieeeaccess}",
        r"\usepackage{cite}",
        r"\usepackage{amsmath,amssymb,amsfonts}",
        r"\usepackage{graphicx}",
        r"\usepackage{textcomp}",
        r"\usepackage{array}",
        r"\usepackage{url}",
        r"\begin{document}",
        r"\history{Date of publication xxxx 00, 0000, date of current version xxxx 00, 0000.}",
        r"\doi{10.1109/ACCESS.2017.DOI}",
        "",
        r"\title{" + esc(title).replace("--", "--") + "}",
        r"\author{" + author_tex + "}",
        r"\address{" + esc(AFFIL) + "}",
        "",
        r"\markboth{" + authors[0].split()[-1] + r" \headeretal: " + SHORT + "}{" + authors[0].split()[-1] + r" \headeretal: " + SHORT + "}",
        "",
        r"\corresp{" + esc(corresp) + ".}",
        "",
        r"\begin{abstract}",
        unicode(esc(html(" ".join(ABSTRACT.split())))),
        r"\end{abstract}",
        "",
        r"\begin{keywords}",
        unicode(esc(html(INDEX_TERMS))),
        r"\end{keywords}",
        "",
        r"\titlepgskip=-21pt",
        "",
        r"\maketitle",
        "",
        body_to_latex(body, set(texts)),
        "",
        r"\begin{thebibliography}{00}",
        *[r"\bibitem{" + k + "} " + ref_text(texts[k]) for k in order_keys],
        r"\end{thebibliography}",
        "",
        r"\EOD",
        "",
        r"\end{document}",
    ]
    if STYLE == "ieeetran":
        names = [n.replace("AbdElaziz", "Abdelaziz") for n in authors]
        tex = [
            r"\documentclass[journal]{IEEEtran}",
            r"\usepackage{cite}",
            r"\usepackage{amsmath,amssymb,amsfonts}",
            r"\usepackage{graphicx}",
            r"\usepackage{textcomp}",
            r"\usepackage{array}",
            r"\usepackage{booktabs}",
            r"\usepackage{url}",
            r"\begin{document}",
            "",
            r"\title{" + esc(title) + "}",
            r"\author{" + ", ".join(names[:-1]) + ", and " + names[-1]
            + r"\thanks{" + unicode(esc(html(build_ieee.AFFIL_NOTE))) + "}}",
            "",
            r"\markboth{" + unicode(html(build_ieee.RUNHEAD)) + "}{" + unicode(html(build_ieee.RUNHEAD)) + "}",
            "",
            r"\maketitle",
            "",
            r"\begin{abstract}",
            unicode(esc(html(" ".join(ABSTRACT.split())))),
            r"\end{abstract}",
            "",
            r"\begin{IEEEkeywords}",
            unicode(esc(html(INDEX_TERMS))) + ".",
            r"\end{IEEEkeywords}",
            "",
            body_to_latex(body, set(texts)),
            "",
            r"\begin{thebibliography}{00}",
            *[r"\bibitem{" + k + "} " + ref_text(texts[k]) for k in order_keys],
            r"\end{thebibliography}",
            "",
            r"\end{document}",
        ]
    OUT.parent.mkdir(exist_ok=True)
    text = "\n".join(tex) + "\n"
    OUT.write_text(text, encoding="utf-8")
    left = sorted({c for c in text if ord(c) > 127})
    print(OUT, len(text.splitlines()), "lines; non-ASCII characters left:", "".join(left) or "none")


if __name__ == "__main__":
    main()
