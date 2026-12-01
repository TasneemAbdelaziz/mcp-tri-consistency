"""List every sentence of the paper longer than a word limit (default 20).

Prose only: headings, table rows, code blocks and the reference list are skipped; list items count.
Markdown markup, inline code, citations ([4], [MCP-Tools]) and URLs are not counted as words.
The abstract (build_ieee.py ABSTRACT) is checked too.

Usage: python paper/check_sentences.py [--max 20]   (exit code 1 if any sentence is too long)
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ABBREV = ["e.g.", "i.e.", "et al.", "vs.", "Fig.", "cf.", "approx.", "No.", "pp.", "Sec."]


def prose(text):
    """paragraphs of prose (list items are their own paragraphs)"""
    text = text.split("## References")[0]
    text = text[text.find("\n## "):]  # the status note above the first section is not part of the paper
    text = re.sub(r"(?s)```.*?```", "", text)
    paras, cur = [], []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith(("#", "|", "---")):
            if cur:
                paras.append(" ".join(cur))
            cur = []
            continue
        if re.match(r"([-*+]|\d+\.)\s", s):
            if cur:
                paras.append(" ".join(cur))
            cur = [re.sub(r"^([-*+]|\d+\.)\s+", "", s)]
        else:
            cur.append(s)
    if cur:
        paras.append(" ".join(cur))
    return paras


def sentences(para):
    p = re.sub(r"^\*\*[^*]*\.\*\*\s*", "", para)  # run-in subheading ("**Unit of analysis.**") is a heading
    for i, a in enumerate(ABBREV):
        p = p.replace(a, f"\x00{i}\x00")
    p = re.sub(r"(\d)\.(\d)", "\\1\x01\\2", p)  # 10.9, 2025.06
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9*`\[(\"'])|(?<=[.!?][*\"')\]])\s+(?=[A-Z0-9*`\[(])", p)
    out = []
    for s in parts:
        for i, a in enumerate(ABBREV):
            s = s.replace(f"\x00{i}\x00", a)
        out.append(s.replace("\x01", "."))
    return out


def words(s):
    s = re.sub(r"`[^`]*`", "X", s)               # inline code = one word
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"\[[A-Za-z0-9][\w-]*(?:, ?[\w-]+)*\]", "", s)  # citations
    s = re.sub(r"[*_]", "", s)
    return [w for w in re.split(r"\s+", s) if re.search(r"[A-Za-z0-9]", w)]


def long_sentences(limit):
    out = []
    for name in ("intro_background.md", "draft_sections.md"):
        for para in prose((HERE / name).read_text(encoding="utf-8")):
            for s in sentences(para):
                n = len(words(s))
                if n > limit:
                    out.append((name, n, s))
    src = (HERE / "build_ieee.py").read_text(encoding="utf-8")
    m = re.search(r'ABSTRACT = """(.*?)"""', src, re.S)
    if m:
        for s in sentences(" ".join(m.group(1).split())):
            n = len(words(s))
            if n > limit:
                out.append(("abstract", n, s))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=20)
    a = ap.parse_args()
    bad = long_sentences(a.max)
    for name, n, s in bad:
        print(f"{name} [{n}] {s}")
    print(f"\n{len(bad)} sentences over {a.max} words")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
