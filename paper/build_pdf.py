"""Combine the two draft files into one paper (sections in paper order, renumbered) and print it
to PDF with headless Chrome / Edge.

Usage: python paper/build_pdf.py   ->  paper/paper_draft.html, paper/paper_draft.pdf
"""
import re
import subprocess
from datetime import date
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent


def sections(path):
    """'## N. Title' blocks of a draft file (the status note before the first one is dropped)"""
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"(?m)^(?=## )", text)
    out = {}
    for p in parts[1:]:
        title = p.splitlines()[0][3:].strip()
        out[title] = p.rstrip().rstrip("-").rstrip()
    return out


def renumber(block, new):
    """'## 8. Discussion' -> '## 9. Discussion'; '### 2.1' style subsections follow"""
    m = re.match(r"## (\d+)\. ", block)
    old = m.group(1) if m else None
    if old:
        block = re.sub(rf"(?m)^## {old}\. ", f"## {new}. ", block)
        block = re.sub(rf"(?m)^### {old}\.(\d+)", rf"### {new}.\1", block)
    return block


def main():
    a = sections(HERE / "intro_background.md")
    b = sections(HERE / "draft_sections.md")
    pick = lambda d, prefix: next(v for k, v in d.items() if re.sub(r"^\d+\.\s*", "", k).startswith(prefix))
    order = [(a, "Introduction"), (a, "Background"), (a, "Related work"), (b, "Dataset"), (b, "Approach"),
             (b, "Labeling"), (b, "Results"), (b, "Threats"), (a, "Discussion"), (a, "Conclusion")]
    body = [renumber(pick(d, p), i + 1) for i, (d, p) in enumerate(order)]
    body.append(pick(a, "References"))
    md = "\n\n".join(body)
    # Python-Markdown starts a list only after a blank line; the drafts put lists right under a sentence
    item = re.compile(r"^\s*([-*+]|\d+\.)\s")
    lines, out = md.splitlines(), []
    for i, line in enumerate(lines):
        m = re.match(r"^( {1,3})(?=\S)", line)  # list items and their paragraphs: 4 spaces
        if m:  # nested list items: Python-Markdown wants 4 spaces
            line = "    " + line[len(m.group(1)):]
        prev = out[-1] if out else ""
        if item.match(line) and prev.strip() and not item.match(prev) and not prev.lstrip().startswith("|") \
                and not (prev.startswith(" ") and line.startswith(" ")):
            out.append("")
        out.append(line)
    md = "\n".join(out)
    html_body = markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists"])
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>MCP annotations paper draft</title>
<style>
@page {{ size: A4; margin: 22mm 20mm; }}
body {{ font-family: "Times New Roman", Times, serif; font-size: 11pt; line-height: 1.42; color: #111; }}
h1.title {{ font-size: 19pt; text-align: center; margin: 0 0 6px; }}
p.meta {{ text-align: center; color: #555; font-size: 10pt; margin: 0 0 4px; }}
p.note {{ border: 1px solid #bbb; background: #f6f6f6; padding: 8px 10px; font-size: 9.5pt; }}
h2 {{ font-size: 14pt; margin: 20px 0 6px; border-bottom: 1px solid #999; padding-bottom: 2px; page-break-after: avoid; }}
h3 {{ font-size: 12pt; margin: 14px 0 4px; page-break-after: avoid; }}
table {{ border-collapse: collapse; margin: 8px 0; font-size: 9.5pt; width: 100%; page-break-inside: avoid; }}
th, td {{ border: 1px solid #888; padding: 3px 6px; vertical-align: top; text-align: left; }}
th {{ background: #eee; }}
code {{ font-family: Consolas, "Courier New", monospace; font-size: 9pt; background: #f2f2f2; padding: 0 2px; }}
pre {{ background: #f2f2f2; padding: 6px; font-size: 8.5pt; white-space: pre-wrap; }}
li {{ margin: 2px 0; }}
</style></head><body>
<h1 class="title">When Read-Only Isn&rsquo;t: Side-Effect Annotations That Contradict the Code in MCP Servers</h1>
<p class="meta">Working draft, {date.today():%d %B %Y}</p>
<p class="note"><b>Draft status.</b> [TBD] marks a number that changes after the detector v2 rescan, the
execution oracle and the reviewed adjudication; [Menna] marks the D(t), D&harr;A and RQ4 parts.
References were checked against their publisher pages or the specification source; unverifiable
claims were removed. The title is a working title.</p>
{html_body}
</body></html>"""
    out_html = HERE / "paper_draft.html"
    out_html.write_text(html, encoding="utf-8")
    browser = next(p for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                               r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"] if Path(p).exists())
    pdf = HERE / "paper_draft.pdf"
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", out_html.as_uri()], check=True, timeout=120,
                   capture_output=True)
    print(pdf, pdf.stat().st_size)


if __name__ == "__main__":
    main()
