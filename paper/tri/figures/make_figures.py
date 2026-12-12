"""Figures 1 and 2 of the tri-consistency paper as SVG, converted to PDF with headless Chrome/Edge.

Fig. 1: the three comparison dimensions. Fig. 2: the proposed framework.
Usage: python paper/tri/figures/make_figures.py  ->  fig1.svg/.pdf, fig2.svg/.pdf next to this file
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLUE, BLUE_F = "#2b6cb0", "#e3eefa"
TEAL, TEAL_F = "#2c7a7b", "#ddf3ef"
GRAY, GRAY_F = "#4a5568", "#f1f3f5"
FONT = 'font-family="Arial, Helvetica, sans-serif"'


def box(x, y, w, h, lines, stroke, fill, size=11, bold_first=True):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>']
    n = len(lines)
    for i, t in enumerate(lines):
        ty = y + h / 2 + (i - (n - 1) / 2) * (size + 3) + size * 0.35
        weight = ' font-weight="bold"' if (i == 0 and bold_first) else ""
        sz = size if i == 0 else size - 1.5
        out.append(f'<text x="{x + w / 2}" y="{ty:.1f}" text-anchor="middle" font-size="{sz}"{weight} {FONT} fill="#1a202c">{t}</text>')
    return "\n".join(out)


def arrow(x1, y1, x2, y2, color="#4a5568"):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.3" marker-end="url(#ah)"/>'


DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" fill="#4a5568"/></marker></defs>')


def fig1():
    w, h = 360, 240
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">', DEFS]
    a, d, c = (180, 38), (68, 196), (292, 196)
    for (x1, y1), (x2, y2) in ((a, d), (a, c), (d, c)):
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{GRAY}" stroke-width="1.4" marker-start="url(#ah)" marker-end="url(#ah)"/>')
    s.append(box(a[0] - 62, a[1] - 22, 124, 44, ["A(t)", "Annotations"], BLUE, BLUE_F))
    s.append(box(d[0] - 58, d[1] - 22, 116, 44, ["D(t)", "Description"], TEAL, TEAL_F))
    s.append(box(c[0] - 62, c[1] - 22, 124, 44, ["C(t)", "Implementation"], BLUE, BLUE_F))
    for x, y, t in ((96, 112, "D–A"), (264, 112, "C–A"), (180, 214, "C–D")):
        s.append(f'<rect x="{x - 20}" y="{y - 11}" width="40" height="16" fill="white"/>')
        s.append(f'<text x="{x}" y="{y + 1}" text-anchor="middle" font-size="11" font-weight="bold" {FONT} fill="{GRAY}">{t}</text>')
    s.append(f'<text x="180" y="132" text-anchor="middle" font-size="11" font-style="italic" {FONT} fill="#1a202c">Behavioral</text>')
    s.append(f'<text x="180" y="146" text-anchor="middle" font-size="11" font-style="italic" {FONT} fill="#1a202c">tri-consistency</text>')
    s.append("</svg>")
    return w, h, "\n".join(s)


def fig2():
    w, h = 720, 430
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">', DEFS]
    s.append(box(10, 8, 700, 30, ["MCP tool artifacts: matched tool identity and pinned commit"], GRAY, GRAY_F, 12))
    cols = [(20, TEAL, TEAL_F), (255, BLUE, BLUE_F), (490, BLUE, BLUE_F)]
    rows = [
        (["Description D(t)"], ["Annotations A(t)"], ["Source code C(t)"]),
        (["Structured claim extraction", "effect, polarity, actor, evidence"],
         ["Hint extraction", "value, explicitness, applicability"],
         ["AST, handler and call graph", "bounded traversal, k = 3"]),
        (["Description effect records", "rules D1–D4"],
         ["Applicable annotation claims", "explicit restrictive hints"],
         ["Sink matching and effects", "category, mode, target, path"]),
    ]
    ys, bh, bw = [56, 106, 168], 44, 210
    for r, (y, row) in enumerate(zip(ys, rows)):
        for (x, st, fi), lines in zip(cols, row):
            s.append(box(x, y, bw, bh if r else 32, lines, st, fi))
    for x, *_ in cols:
        s.append(arrow(x + bw / 2, 38, x + bw / 2, 55))
        s.append(arrow(x + bw / 2, 88, x + bw / 2, 105))
        s.append(arrow(x + bw / 2, 150, x + bw / 2, 167))
        s.append(arrow(x + bw / 2, 212, x + bw / 2, 229))
    s.append(box(10, 230, 700, 28, ["Shared effect vocabulary and evidence representation"], GRAY, GRAY_F, 12))
    comps = [(["D–A comparison", "D→A mapping"], TEAL, TEAL_F), (["C–A comparison", "mapping M1–M3"], BLUE, BLUE_F),
             (["C–D comparison", "disclosure of code effects"], TEAL, TEAL_F)]
    for (x, *_), (lines, st, fi) in zip(cols, comps):
        s.append(arrow(x + bw / 2, 258, x + bw / 2, 275))
        s.append(box(x, 276, bw, 44, lines, st, fi))
        s.append(arrow(x + bw / 2, 320, x + bw / 2, 337))
    s.append(box(10, 338, 700, 30, ["Evidence-linked verdicts: contradiction / no detected contradiction / unresolved / not applicable"], GRAY, GRAY_F, 11.5))
    s.append(arrow(360, 368, 360, 385))
    s.append(box(10, 386, 700, 34, ["Evaluation: human labels, execution oracle, reference servers, mutation testing"], GRAY, "#ffffff", 11.5))
    s.append("</svg>")
    return w, h, "\n".join(s)


def browser():
    for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]:
        if Path(p).exists():
            return p
    raise SystemExit("no Chrome or Edge found")


def main():
    for name, (w, h, svg) in (("fig1", fig1()), ("fig2", fig2())):
        (HERE / f"{name}.svg").write_text(svg, encoding="utf-8")
        html = HERE / f"_{name}.html"
        html.write_text(f"<!doctype html><html><head><style>@page {{ size: {w}px {h}px; margin: 0 }} "
                        f"html, body {{ margin: 0; padding: 0 }} svg {{ display: block }}</style></head><body>{svg}</body></html>",
                        encoding="utf-8")
        subprocess.run([browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={HERE / f'{name}.pdf'}", html.as_uri()], check=True, timeout=120, capture_output=True)
        html.unlink()
        print(HERE / f"{name}.pdf")


if __name__ == "__main__":
    main()
