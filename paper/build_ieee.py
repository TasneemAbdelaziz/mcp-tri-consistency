"""The paper draft as a manuscript in the IEEE Access layout: title, authors, abstract and index
terms across the page, body in two columns, sections I, II, ... with A, B, ... subsections,
references numbered [1], [2], ... in order of first citation (IEEE style). No journal branding,
DOI or dates: this is a manuscript, not a published article.

Sources: paper/intro_background.md, paper/draft_sections.md (section order as in build_pdf.py),
abstract and index terms below.
Usage: python paper/build_ieee.py  ->  paper/paper_ieee.html, paper/paper_ieee.pdf
"""
import re
import subprocess
from pathlib import Path

import markdown

from build_pdf import sections

HERE = Path(__file__).resolve().parent

TITLE = "When Read-Only Isn&rsquo;t: Side-Effect Annotations That Contradict the Code in MCP Servers"
AUTHORS = "TASNEEM ABDELAZIZ, MENNA SAMY, AND MOHAMMED ELKHOLY"
AFFIL = "Alamein International University, Matrouh Governorate, Egypt"
CORRESP = "Corresponding author: [Name] ([e-mail])"

ABSTRACT = """Large language model (LLM) agents interact with their environment through tools. The Model Context
Protocol (MCP) has become a common interface for exposing such tools. Besides its code and a
natural-language description, each MCP tool carries annotations. These machine-readable hints declare a
tool read-only, non-destructive, idempotent or closed-world. Clients rely on them to decide which calls
require human confirmation. However, annotations are written manually, and no mechanism verifies them
against the code. This paper investigates whether the code and the annotations of MCP tools are
consistent. We present a static detector for Python and TypeScript/JavaScript MCP servers. It traces
each tool handler to file, process and network sinks. It then maps the detected effects to the hints
under explicit, frozen rules. We evaluate the detector against human labels and against an execution
oracle based on sandboxed runs. Mutation testing with 1,029 injected effects needs no human labels.
It revealed one resolution gap. After its fix, every effect within the call depth is found, without false alarms. On servers written by the MCP maintainers, the detector misses no
inconsistency, but all its flags are false positives. On an independent evaluation set, readOnlyHint
violations are detected with precision 1.00 and recall 0.60. We sample 5,000
repositories and analyze 32,350 annotated tools at pinned commits. Of these tools, 9.8% exhibit at least
one inconsistency (95% confidence interval: 9.5&ndash;10.1%). Inconsistencies affect 23.3% of
repositories, and the rate remains between 9.0% and 12.6% across rule variants. Version-history
analysis shows that 87.3% of inconsistencies exist when the annotation is first written. Only 12.7%
result from subsequent code changes. Copying annotation tuples across tools does not explain the
inconsistencies. On labeled tools, comparing code, descriptions and annotations together shows that the code
diverges, not the declarations. Descriptions never contradict their annotations but omit most of the code's
effects. We release the dataset, detector, rules, labels and scripts. These artifacts enable
consistency checks in continuous integration and at registries."""

# IEEE index terms: alphabetical, lower case except proper names
INDEX_TERMS = ("Code&ndash;annotation consistency, dynamic analysis, empirical software engineering, "
               "large language model (LLM) agents, mining software repositories, Model Context Protocol (MCP), "
               "software security, static analysis, tool annotations")

# sources, section order and outputs (build_tri.py overrides these for the tri-consistency version)
SOURCES = [HERE / "intro_background.md", HERE / "draft_sections.md"]
ORDER = ["Introduction", "Related work", "Dataset", "Approach", "Labeling", "Results", "Threats",
         "Discussion", "Conclusion"]
OUT_HTML = HERE / "paper_ieee.html"
OUT_PDF = HERE / "paper_ieee.pdf"


def load_body():
    """body (sections in ORDER) and the References block, from all SOURCES"""
    secs = {}
    for src in SOURCES:
        secs.update(sections(src))
    pick = lambda prefix: next(v for k, v in secs.items() if re.sub(r"^\d+\.\s*", "", k).startswith(prefix))
    return "\n\n".join(pick(p) for p in ORDER), pick("References")


ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI",
         "XVII", "XVIII", "XIX", "XX", "XXI", "XXII", "XXIII", "XXIV"]


def clean_title(t):
    return re.sub(r"\s*\((?:to fill|draft|skeleton[^)]*|checked[^)]*)\)\s*$", "", t).strip()


def main():
    body, refs_block = load_body()
    ncap = [0]

    def caption(m):  # "Table: caption" before a table -> IEEE caption "TABLE N" + text
        ncap[0] += 1
        text = re.sub(r"`([^`]*)`", r"<code>\1</code>", m.group(1).strip())
        return f'<p class="tcap">TABLE {ROMAN[ncap[0] - 1]}<br>{text}</p>\n\n'
    body = re.sub(r"(?m)^Table: (.*)\n", caption, body)

    # references: key -> text; numbered by first citation in the body (uncited ones at the end)
    entries = re.findall(r"(?ms)^- \*\*\[([^\]]+)\]\*\*\s*(.*?)(?=^- \*\*\[|\Z)", refs_block)
    texts = {k: " ".join(v.split()) for k, v in entries}
    order_keys = []
    for m in re.finditer(r"\[([A-Za-z][\w-]*)\]", body):
        if m.group(1) in texts and m.group(1) not in order_keys:
            order_keys.append(m.group(1))
    order_keys += [k for k in texts if k not in order_keys]
    num = {k: i + 1 for i, k in enumerate(order_keys)}
    body = re.sub(r"\[([A-Za-z][\w-]*)\]", lambda m: f"[{num[m.group(1)]}]" if m.group(1) in num else m.group(0), body)

    # headings: '## 5. Approach: ...' -> 'V. APPROACH: ...'; '### 5.2 X' -> 'B. X'
    def h2(m):
        n = int(m.group(1))
        return f"## {ROMAN[n - 1]}. {clean_title(m.group(2)).upper()}"
    body = re.sub(r"(?m)^## (\d+)\. (.*)$", h2, body)
    body = re.sub(r"(?m)^### \d+\.(\d+)\.? (.*)$", lambda m: f"### {chr(64 + int(m.group(1)))}. {m.group(2).upper()}", body)
    # run-in subheadings '**5.3 Comparison.** text' -> IEEE subsection 'C. COMPARISON' + paragraph
    body = re.sub(r"(?m)^\*\*\d+\.(\d+) ([^*]+?)\.?\*\*\s*",
                  lambda m: f"### {chr(64 + int(m.group(1)))}. {m.group(2).upper()}\n\n", body)
    body = re.sub(r"(?m)^---+\s*$", "", body)
    # cross-references in IEEE form: 'Section 4' -> 'Section IV', 'Section 1.2' -> 'Section I-B'
    body = re.sub(r"\bSection (\d+)\.(\d+)\b", lambda m: f"Section {ROMAN[int(m.group(1)) - 1]}-{chr(64 + int(m.group(2)))}", body)
    body = re.sub(r"\bSection (\d+)\b", lambda m: f"Section {ROMAN[int(m.group(1)) - 1]}", body)

    # lists right under a sentence and 3-space nested items (Python-Markdown needs a blank line / 4 spaces)
    item = re.compile(r"^\s*([-*+]|\d+\.)\s")
    out = []
    for line in body.splitlines():
        m = re.match(r"^( {1,3})(?=\S)", line)  # list items and their paragraphs: 4 spaces
        if m:
            line = "    " + line[len(m.group(1)):]
        prev = out[-1] if out else ""
        if item.match(line) and prev.strip() and not item.match(prev) and not prev.lstrip().startswith("|") \
                and not (prev.startswith(" ") and line.startswith(" ")):
            out.append("")
        out.append(line)
    html_body = markdown.markdown("\n".join(out), extensions=["tables", "fenced_code", "sane_lists"])

    # wide tables span both columns
    def table(m):
        t = m.group(0)
        head = re.search(r"<tr>(.*?)</tr>", t, re.S)
        cols = len(re.findall(r"<th", head.group(1))) if head else 0
        return t.replace("<table>", f'<table class="{"wide" if cols > 3 else "narrow"}">', 1)
    html_body = re.sub(r"<table>.*?</table>", table, html_body, flags=re.S)
    refs_html = "\n".join(f'<li><span class="rn">[{num[k]}]</span> {markdown.markdown(texts[k])[3:-4]}</li>'
                          for k in order_keys)

    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>Manuscript (IEEE Access layout)</title>
<style>
@page {{ size: 8.5in 11in; margin: 0.75in 0.6in 0.8in 0.6in;
  @bottom-center {{ content: counter(page); font: 8pt "Times New Roman", serif; color: #444; }} }}
:root {{ --accent: #00629b; }}
body {{ font-family: "Times New Roman", Times, serif; font-size: 9.6pt; line-height: 1.2; color: #000; margin: 0; }}
.band {{ height: 6px; background: var(--accent); margin-bottom: 14px; }}
.runhead {{ font: italic 8pt "Times New Roman", serif; color: #555; text-align: right; margin-bottom: 10px; }}
h1.title {{ font-family: Arial, Helvetica, sans-serif; font-size: 20pt; font-weight: normal; line-height: 1.15;
  color: var(--accent); margin: 0 0 12px; }}
.authors {{ font-family: Arial, Helvetica, sans-serif; font-size: 10pt; font-weight: bold; margin: 0 0 6px; }}
.affil, .corresp {{ font-size: 8.5pt; margin: 0 0 3px; }}
.abstract {{ border-top: 1px solid var(--accent); border-bottom: 1px solid var(--accent); padding: 8px 0;
  margin: 12px 0 14px; font-size: 9pt; text-align: justify; }}
.abstract b.lbl {{ font-family: Arial, Helvetica, sans-serif; color: var(--accent); font-size: 8.5pt; letter-spacing: .3px; }}
.abstract p {{ margin: 0 0 6px; }}
.note {{ font-size: 8pt; color: #555; margin: 0 0 12px; }}
.cols {{ column-count: 2; column-gap: 0.25in; text-align: justify; hyphens: auto; }}
.cols p {{ margin: 0 0 5px; text-indent: 1em; }}
.tcap {{ text-align: center; font-size: 8pt; text-indent: 0 !important; margin: 8px 0 3px; font-variant: small-caps; }}
.cols h2 + p, .cols h3 + p, .cols ul + p, .cols ol + p, .cols table + p {{ text-indent: 0; }}
h2 {{ font-family: Arial, Helvetica, sans-serif; font-size: 9pt; font-weight: bold; color: var(--accent);
  margin: 12px 0 5px; letter-spacing: .2px; break-after: avoid; }}
h3 {{ font-family: Arial, Helvetica, sans-serif; font-size: 8.6pt; font-weight: bold; color: var(--accent);
  margin: 9px 0 4px; break-after: avoid; }}
ul, ol {{ margin: 2px 0 6px; padding-left: 1.3em; }}
li {{ margin: 1px 0; }}
table {{ border-collapse: collapse; font-size: 7.6pt; margin: 6px 0 8px; width: 100%; break-inside: avoid; text-align: left; }}
table.wide {{ column-span: all; }}
th, td {{ border-top: 0.6px solid #000; border-bottom: 0.6px solid #000; padding: 2px 4px; vertical-align: top;
  word-break: break-word; }}
th {{ font-weight: bold; }}
code {{ font-family: Consolas, "Courier New", monospace; font-size: 8pt; }}
pre {{ font-size: 7.5pt; white-space: pre-wrap; }}
.refs {{ font-size: 8pt; list-style: none; padding: 0; text-align: left; }}
.refs li {{ margin: 0 0 3px; padding-left: 2.4em; text-indent: -2.4em; word-break: break-word; }}
.rn {{ display: inline-block; width: 2.2em; text-indent: 0; }}
</style></head><body>
<div class="band"></div>
<div class="runhead">Manuscript in IEEE Access format &middot; working draft</div>
<h1 class="title">{TITLE}</h1>
<p class="authors">{AUTHORS}</p>
<p class="affil">{AFFIL}</p>
<p class="corresp">{CORRESP}</p>
<div class="abstract">
<p><b class="lbl">ABSTRACT</b> {" ".join(ABSTRACT.split())}</p>
<p><b class="lbl">KEYWORDS</b> {INDEX_TERMS}</p>
</div>
<p class="note">Draft.
The corresponding author is a placeholder.</p>
<div class="cols">
{html_body}
<h2>REFERENCES</h2>
<ol class="refs">
{refs_html}
</ol>
</div>
</body></html>"""
    out_html = OUT_HTML
    out_html.write_text(html, encoding="utf-8")
    browser = next(p for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                               r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"] if Path(p).exists())
    pdf = OUT_PDF
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", out_html.as_uri()], check=True, timeout=120, capture_output=True)
    print(pdf, pdf.stat().st_size, "refs:", len(order_keys))


if __name__ == "__main__":
    main()
