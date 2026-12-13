"""Build the operation set of the remote-effect PoC (protocol: scripts/remote_poc/PROTOCOL.md).
Positives: the 23 cited remote operations. Controls: 20 explicit HTTP GETs from the same repositories (seed 2036).
Mechanical reference from the verb at the operation; context windows A and B with annotation/description lines removed.
Writes data/results/remote_poc/ops.jsonl (inputs, without reference) and ops_key.jsonl (reference, analyst verdict).
"""
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/results/remote_poc"
WORK = ROOT / "data/tmp/disagreement_work"
SEED = 2036
EXT = {".ts", ".tsx", ".js", ".mjs", ".cjs", ".py"}
SKIP = {"node_modules", "dist", "build", ".git", "test", "tests", "__tests__", "vendor"}
HIDE = re.compile(r"readOnlyHint|destructiveHint|openWorldHint|idempotentHint|annotations|description|\btitle\b|"
                  r"registerTool|server\.tool\(|mcp\.tool|@tool|addTool|setRequestHandler", re.I)
GET_CALLS = [  # amendment 1 (13 Dec, before any model run): an explicit GET must be sent by a call on that line
    re.compile(r"""\b\w*(request|req|call|fetch|send|http|api)\w*\s*(<[^>]*>)?\(\s*["']GET["']""", re.I),
    re.compile(r"""\b(axios|http\w*|client|api\w*|request|fetcher)\.get\(\s*[`'"]""", re.I),
    re.compile(r"""\b\w*(request|fetch|send|http|api)\w*\s*\([^)]*\{[^}]*method\s*:\s*["']GET["']""", re.I)]
COMMENT = re.compile(r"^\s*(#|//|\*|/\*)")
DEFINITION = re.compile(r"^\s*(export\s+)?(async\s+)?(def|function)\b")


def is_get(t):
    return not COMMENT.match(t) and not DEFINITION.match(t) and any(r.search(t) for r in GET_CALLS)


def verb_reference(code):
    c = code
    for pat, ref in ((r"""["']DELETE["']|\.delete\(""", "delete"), (r"""["']PATCH["']|\.patch\(""", "write_non_additive"),
                     (r"""["']PUT["']|\.put\(""", "write_non_additive"), (r"\.upsert\(|\.update\(", "write_non_additive"),
                     (r"\.insert\(", "write_additive"), (r"""["']GET["']|\.get\(\s*[`'"/]|\.select\(""", "read")):
        if re.search(pat, c):
            return ref
    return None


def call_expression(path, line, max_lines=12):
    """Amendment 2: the call starting at the operation line, through chained calls (.from(...).upsert(...)),
    up to the balanced closing parenthesis not followed by a further '.'."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()[line - 1: line - 1 + max_lines]
    text, depth, started = "", 0, False
    for i, t in enumerate(lines):
        for j, ch in enumerate(t):
            text += ch
            if ch == "(":
                depth, started = depth + 1, True
            elif ch == ")":
                depth -= 1
                if started and depth <= 0:
                    rest = t[j + 1:].strip() or (lines[i + 1].strip() if i + 1 < len(lines) else "")
                    if not rest.startswith("."):
                        return text
        text += "\n"
    return text


def window(path, line, before=40, after=20):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    lo, hi = max(0, line - 1 - before), min(len(lines), line + after)
    shown, removed = [], 0
    for i in range(lo, hi):
        t = lines[i]
        if i == line - 1:
            shown.append(f"{t}    // <<< OPERATION")
        elif HIDE.search(t):
            removed += 1
        else:
            shown.append(t)
    return "\n".join(shown), removed


def helper_definition(src, code):
    m = re.search(r"(?:await\s+)?([A-Za-z_][\w]*)\s*(?:<[^>]*>)?\s*\(", code.split("=", 1)[-1])
    if not m:
        return None, None
    name = m.group(1)
    if name in {"await", "return", "fetch", "axios", "if", "new"}:
        return name, None
    pat = re.compile(rf"(function\s+{name}\b|(const|let|var)\s+{name}\s*=|def\s+{name}\s*\(|\b{name}\s*\([^)]*\)\s*[:{{])")
    for p in sorted(src.rglob("*")):
        if p.suffix not in EXT or any(s in p.parts for s in SKIP) or not p.is_file():
            continue
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, t in enumerate(lines):
            if pat.search(t) and "await" not in t.split(name)[0][-8:]:
                body = [x for x in lines[i:i + 40] if not HIDE.search(x)]
                return name, f"// {p.relative_to(src).as_posix()}:{i + 1}\n" + "\n".join(body)
    return name, None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pos = [json.loads(x) for x in open(OUT / "remote_cases.jsonl", encoding="utf-8")]
    rng = random.Random(SEED)
    cand = []
    for repo in sorted({p["repo"] for p in pos}):
        src = WORK / repo.replace("/", "__") / "src"
        for p in sorted(src.rglob("*")):
            if p.suffix not in EXT or any(s in p.parts for s in SKIP) or not p.is_file():
                continue
            for i, t in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if is_get(t) and not HIDE.search(t):
                    cand.append({"repo": repo, "file": p.relative_to(src).as_posix(), "line": i, "code": t.strip()})
    controls = rng.sample(cand, min(20, len(cand)))
    ops, key = [], []
    for kind, items in (("positive", pos), ("control", controls)):
        for j, o in enumerate(items):
            oid = o.get("op_id") or f"g{j:02d}"
            src = WORK / o["repo"].replace("/", "__") / "src"
            a, removed = window(src / o["file"], o["line"])
            hname, hdef = helper_definition(src, o["code"])
            ops.append({"op_id": oid, "lang": "python" if o["file"].endswith(".py") else "ts", "context_a": a,
                        "helper": hname, "helper_definition": hdef})
            key.append({"op_id": oid, "kind": kind, "repo": o["repo"], "file": o["file"], "line": o["line"], "code": o["code"],
                        "reference": verb_reference(call_expression(src / o["file"], o["line"])) if kind == "positive" else "read",
                        "call_expression": call_expression(src / o["file"], o["line"]),
                        "analyst": (f"{o['analyst_category']} {o.get('analyst_mode') or ''}".strip() if kind == "positive" else None),
                        "context_lines_removed": removed})
    order = list(range(len(ops)))
    rng.shuffle(order)
    with open(OUT / "ops.jsonl", "w", encoding="utf-8") as f:
        for i in order:
            f.write(json.dumps(ops[i], ensure_ascii=False) + "\n")
    with open(OUT / "ops_key.jsonl", "w", encoding="utf-8") as f:
        for k in key:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    scored = [k for k in key if k["reference"]]
    print(f"positives {len(pos)}, controls {len(controls)} (from {len(cand)} GET lines); scored {len(scored)} "
          f"({sum(k['kind'] == 'positive' for k in scored)} positives); ambiguous {len(key) - len(scored)}; "
          f"helper definitions found {sum(bool(o['helper_definition']) for o in ops)}")
    for k in key:
        if k["kind"] == "positive":
            print(" ", k["op_id"], k["reference"], "|", k["code"][:80])


if __name__ == "__main__":
    main()
