# LaTeX version for IEEE Access

`main.tex` is generated from the Markdown sources by `python paper/build_latex.py` and checked by
`python paper/check_latex.py` (environments, braces, references, citations, special characters).
It has not been compiled on this machine, which has no LaTeX installation.

## Compile on Overleaf

1. Overleaf → New project → Templates → search "IEEE Access" → open the official IEEE Access LaTeX template.
2. Keep the template's class file (`ieeeaccess.cls`) and its logo and font files.
3. Replace the template's main `.tex` content with `main.tex` from this folder.
4. Compile with pdfLaTeX.

## Before submission

- `\corresp{...}`: replace `[Name]` and `[e-mail]` with the corresponding author.
- `\history` and `\doi` are the template's placeholders; IEEE fills them in.
- The tables have no captions yet. IEEE Access expects `\caption{...}` above each table.
- Regenerate `main.tex` after any change to the Markdown sources rather than editing it by hand.
