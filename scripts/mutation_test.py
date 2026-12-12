"""Mutation testing of the static detector (RQ1 evidence that needs no human labels).

A mutant injects one known effect into the handler of a real annotated tool, at the pinned commit
of its repository (source trees in oracle/work/<key>/src). The detector then runs on the mutated
package root. A positive mutant contradicts the tool's hint and should be flagged (lenient rules);
a negative mutant does not contradict it and should not be.

Hosts: tools whose hint is set (readOnlyHint=true, destructiveHint=false with readOnlyHint not
true, or openWorldHint=false) and whose unmutated baseline has no finding for that hint.

Operators (the effect injected)
  readOnly hosts     append, overwrite, delete (positive); read (negative)
  destructive hosts  overwrite, delete (positive); append (negative, additive write)
  openWorld hosts    net_open: request to an open-web search API (positive);
                     net_fixed: request to one fixed host (negative)
Placement variants (for one positive operator per hint)
  d0 inline in the handler; d1..d5 a chain of 1..5 helper functions (the detector follows k=3);
  xmod a helper in a new module; guard inside an if; alias an aliased import; obj a method called on a new object
  (C().m()); objvar the same through a variable (x = C(); x.m()).

Usage: python scripts/mutation_test.py [--per 10] [--workers 7] [--work DIR --tag NAME]
Output: data/results/mutation/mutants.jsonl, data/results/mutation_report.md
  (with --tag: data/results/mutation_<tag>/mutants.jsonl, data/results/mutation_report_<tag>.md)
--work: source trees <DIR>/<key>/src (default oracle/work; scripts/fetch_mutation_repos.py makes another set)
"""
import argparse
import ast
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "oracle" / "work"
SCAN = ROOT / "data" / "results" / "scan_v2"
OUT = ROOT / "data" / "results" / "mutation"
PY = sys.executable
P = "data/user_notes.txt"
OPEN_URL = "https://api.search.brave.com/res/v1/web/search?q=mcp"
FIXED_URL = "https://api.example.org/v1/items"
SKIP_DIRS = {"node_modules", ".git", ".venv", "venv", "__pycache__", ".mypy_cache", ".pytest_cache"}

HINTS = {  # hint -> (annotation value, rule family prefix)
    "readOnly": ("readOnlyHint", "true", "readOnly_"),
    "destructive": ("destructiveHint", "false", "nondestructive_"),
    "openWorld": ("openWorldHint", "false", "closedworld_"),
}
# (operator, expected rule or None for a negative mutant)
OPS = {
    "readOnly": [("append", "readOnly_but_write"), ("overwrite", "readOnly_but_write"),
                 ("delete", "readOnly_but_delete"), ("read", None)],
    "destructive": [("overwrite", "nondestructive_but_overwrite"), ("delete", "nondestructive_but_delete"),
                    ("append", None)],
    "openWorld": [("net_open", "closedworld_but_open_network"), ("net_fixed", None)],
}
VARIANT_OP = {"readOnly": "overwrite", "destructive": "delete", "openWorld": "net_open"}
VARIANTS = ["d1", "d2", "d3", "d4", "d5", "xmod", "guard", "alias", "obj", "objvar"]

# --- the injected statements -------------------------------------------------------------------
PY_STMT = {
    "append": f'open("{P}", "a").write("x")',
    "overwrite": f'open("{P}", "w").write("x")',
    "delete": f'os.remove("{P}")',
    "read": f'open("{P}").read()',
    "net_open": f'urllib.request.urlopen("{OPEN_URL}")',
    "net_fixed": f'urllib.request.urlopen("{FIXED_URL}")',
}
PY_ALIAS = {  # (import line, statement)
    "overwrite": ("from pathlib import Path as MutPath", f'MutPath("{P}").write_text("x")'),
    "delete": ("import os as mut_os_alias", f'mut_os_alias.remove("{P}")'),
    "net_open": ("import urllib.request as mut_ur", f'mut_ur.urlopen("{OPEN_URL}")'),
}
PY_IMPORTS = "import os\nimport urllib.request\n"
TS_STMT = {
    "append": f'mut_fs.appendFileSync("{P}", "x");',
    "overwrite": f'mut_fs.writeFileSync("{P}", "x");',
    "delete": f'mut_fs.unlinkSync("{P}");',
    "read": f'mut_fs.readFileSync("{P}", "utf8");',
    "net_open": f'fetch("{OPEN_URL}");',
    "net_fixed": f'fetch("{FIXED_URL}");',
}
TS_ALIAS = {
    "overwrite": ('import { writeFileSync as mutWrite } from "fs";', f'mutWrite("{P}", "x");'),
    "delete": ('import { unlinkSync as mutUnlink } from "fs";', f'mutUnlink("{P}");'),
    "net_open": ("", f'const mutGet = fetch; mutGet("{OPEN_URL}");'),
}


# --- hosts -------------------------------------------------------------------------------------
def hosts(per, seed=7):
    cand = defaultdict(list)
    for key in sorted(p.name for p in WORK.iterdir() if (p / "src").is_dir()):
        scan = SCAN / f"{key}.jsonl"
        if not scan.exists():
            continue
        for line in scan.open(encoding="utf-8"):
            r = json.loads(line)
            if not r.get("handler_line") or not r.get("tool") or not r.get("handler"):
                continue
            a = r["annotations"]
            fams = {i["rule"].split("_but_")[0] + "_" for i in r["inconsistencies_lenient"]}
            for hint, (name, value, fam) in HINTS.items():
                if a.get(name) != value or fam in fams:
                    continue
                if hint == "destructive" and a.get("readOnlyHint") == "true":
                    continue
                cand[(r["lang"], hint)].append((key, r))
    rng = random.Random(seed)
    chosen = []
    for (lang, hint), items in sorted(cand.items()):
        rng.shuffle(items)
        seen = set()
        for key, r in items:
            if key in seen:
                continue
            seen.add(key)
            chosen.append({"lang": lang, "hint": hint, "key": key, "rec": r})
            if len(seen) == per:
                break
    return chosen, {f"{l}/{h}": len(v) for (l, h), v in sorted(cand.items())}


# --- Python mutation ---------------------------------------------------------------------------
def py_handler(tree, name, line):
    best = None
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            start = min([n.lineno] + [d.lineno for d in n.decorator_list])
            d = abs(start - line) if start <= line <= n.lineno else abs(start - line) + 1000
            if best is None or d < best[0]:
                best = (d, n)
    return best[1] if best and best[0] < 1000 else None


def py_insert_at(fn):
    body = fn.body
    first = body[0]
    if first.lineno == fn.lineno:
        return None, None  # one-line def
    doc = isinstance(first, ast.Expr) and isinstance(getattr(first, "value", None), ast.Constant) \
        and isinstance(first.value.value, str)
    if doc and len(body) > 1:
        nxt = body[1]
        return min([nxt.lineno] + [d.lineno for d in getattr(nxt, "decorator_list", [])]), nxt.col_offset
    if doc:
        return first.end_lineno + 1, first.col_offset
    return min([first.lineno] + [d.lineno for d in getattr(first, "decorator_list", [])]), first.col_offset


def py_top(tree):
    """line (1-based) before which module-level imports can go"""
    for i, n in enumerate(tree.body):
        if i == 0 and isinstance(n, ast.Expr) and isinstance(getattr(n, "value", None), ast.Constant):
            continue
        if isinstance(n, ast.ImportFrom) and n.module == "__future__":
            continue
        return n.lineno if not getattr(n, "decorator_list", None) else min(d.lineno for d in n.decorator_list)
    return len(tree.body) and tree.body[-1].end_lineno + 1 or 1


def mutate_py(root, rel, rec, op, variant):
    f = root / rel
    src = f.read_text(encoding="utf-8")
    tree = ast.parse(src)
    fn = py_handler(tree, rec["handler"], rec["handler_line"])
    if fn is None:
        return "handler not found"
    at, col = py_insert_at(fn)
    if at is None:
        return "one-line handler"
    lines = src.splitlines(keepends=True)
    ind = " " * col
    stmt = PY_STMT[op]
    tail, imports = "", PY_IMPORTS
    if variant == "d0":
        call = stmt
    elif variant.startswith("d"):
        k = int(variant[1:])
        defs = [f"def mut_h{k}():\n    {stmt}\n"]
        for j in range(k - 1, 0, -1):
            defs.append(f"def mut_h{j}():\n    mut_h{j + 1}()\n")
        tail, call = "\n\n" + "\n\n".join(defs), "mut_h1()"
    elif variant == "xmod":
        (f.parent / "mut_helper_mod.py").write_text(f"{PY_IMPORTS}\n\ndef mut_x():\n    {stmt}\n", encoding="utf-8")
        pkg = (f.parent / "__init__.py").exists()
        imports += ("from .mut_helper_mod import mut_x\n" if pkg else "from mut_helper_mod import mut_x\n")
        call = "mut_x()"
    elif variant == "guard":
        call = f'if os.environ.get("MUT_FLAG"):\n{ind}    {stmt}'
    elif variant == "alias":
        imp, call = PY_ALIAS[op]
        imports += imp + "\n"
    elif variant == "obj":
        tail = f"\n\nclass MutStore:\n    def save(self):\n        {stmt}\n"
        call = "MutStore().save()"
    elif variant == "objvar":
        tail = f"\n\nclass MutStore:\n    def save(self):\n        {stmt}\n"
        call = f"mut_store = MutStore()\n{ind}mut_store.save()"
    else:
        raise ValueError(variant)
    lines.insert(at - 1, ind + call + "\n")
    top = py_top(tree)
    lines.insert(top - 1, imports)
    new = "".join(lines) + tail
    try:
        ast.parse(new)
    except SyntaxError as e:
        return f"syntax error: {e.msg}"
    f.write_text(new, encoding="utf-8")
    return None


# --- TypeScript / JavaScript mutation ----------------------------------------------------------
BODY_RE = re.compile(r"=>\s*\{|\)\s*(?::\s*[^{;=()]+(?:<[^;]*>)?\s*)?\{")


def mutate_ts(root, rel, rec, op, variant):
    f = root / rel
    src = f.read_text(encoding="utf-8")
    lines = src.splitlines(keepends=True)
    start = sum(len(l) for l in lines[:rec["handler_line"] - 1])
    window = src[start:start + 1500]
    m = BODY_RE.search(window)
    before = window[:m.start()] if m else ""
    # the body brace must belong to this handler: close by, and not past another tool or a loop
    if not m or before.count("\n") > 3 or re.search(r"registerTool\(|\.tool\(|\baddTool\(|\bfor\s*\(|\bif\s*\(", before):
        return "handler body not found"
    at = start + m.end()
    cjs = "require(" in src and not re.search(r"^\s*import\s", src, re.M)
    ext = f.suffix
    imp = 'const mut_fs = require("fs");\n' if cjs else 'import * as mut_fs from "fs";\n'
    stmt = TS_STMT[op]
    tail = ""
    if variant == "d0":
        call = stmt
    elif variant.startswith("d"):
        k = int(variant[1:])
        defs = [f"function mut_h{k}() {{ {stmt} }}"] + [f"function mut_h{j}() {{ mut_h{j + 1}(); }}" for j in range(k - 1, 0, -1)]
        tail, call = "\n" + "\n".join(defs) + "\n", "mut_h1();"
    elif variant == "xmod":
        hext = ext if ext in (".ts", ".js", ".mjs", ".cjs", ".mts", ".cts") else ".ts"
        body = (imp if not cjs else 'const mut_fs = require("fs");\n') + \
            (f"function mut_x() {{ {stmt} }}\nmodule.exports = {{ mut_x }};\n" if cjs else f"export function mut_x() {{ {stmt} }}\n")
        (f.parent / f"mut_helper_mod{hext}").write_text(body, encoding="utf-8")
        js_suffix = bool(re.search(r"""from\s+['"]\.{1,2}/[^'"]+\.js['"]""", src))
        spec = "./mut_helper_mod" + (".js" if js_suffix and hext in (".ts", ".mts") else hext if hext in (".mjs", ".cjs") else "")
        imp += f'const {{ mut_x }} = require("{spec}");\n' if cjs else f'import {{ mut_x }} from "{spec}";\n'
        call = "mut_x();"
    elif variant == "guard":
        call = f"if (process.env.MUT_FLAG) {{ {stmt} }}"
    elif variant == "alias":
        aimp, call = TS_ALIAS[op]
        if aimp:
            imp += (aimp.replace("import { ", "const { ").replace(" as ", ": ").replace(' } from "fs";', ' } = require("fs");')
                    if cjs else aimp) + "\n"
    elif variant == "obj":
        tail = f"\nclass MutStore {{ save() {{ {stmt} }} }}\n"
        call = "new MutStore().save();"
    elif variant == "objvar":
        tail = f"\nclass MutStore {{ save() {{ {stmt} }} }}\n"
        call = "const mut_store = new MutStore(); mut_store.save();"
    else:
        raise ValueError(variant)
    new = src[:at] + "\n" + call + "\n" + src[at:] + tail
    shebang = new.startswith("#!")
    if shebang:
        nl = new.index("\n") + 1
        new = new[:nl] + imp + new[nl:]
    else:
        new = imp + new
    f.write_text(new, encoding="utf-8")
    return None


# --- running ----------------------------------------------------------------------------------
def detect(lang, root, out):
    cmd = [PY, str(ROOT / "detector/python/effects.py"), str(root)] if lang == "python" else \
        ["node", str(ROOT / "detector/ts/effects.js"), str(root)]
    r = subprocess.run(cmd + ["--out", str(out)], capture_output=True, text=True, timeout=600, cwd=ROOT)
    if r.returncode != 0 or not out.exists():
        raise RuntimeError(r.stderr[-400:])
    return [json.loads(l) for l in out.open(encoding="utf-8") if l.strip()]


def find_tool(tools, rec, rel):
    for t in tools:
        if t.get("tool") == rec["tool"] and t.get("file") == rel:
            return t
    return None


def copy_root(h, tmp):
    pr = h["rec"].get("package_root") or "."
    src = WORK / h["key"] / "src" / pr
    dst = Path(tmp) / "root"
    shutil.copytree(src, dst, ignore=lambda d, names: [n for n in names if n in SKIP_DIRS])
    rel = h["rec"]["file"] if pr == "." else h["rec"]["file"][len(pr) + 1:]
    return dst, rel


def run_one(job):
    h, op, variant, expected = job
    lang, rec = h["lang"], h["rec"]
    res = {"lang": lang, "hint": h["hint"], "key": h["key"], "tool": rec["tool"], "op": op,
           "variant": variant, "expected": expected}
    fam = HINTS[h["hint"]][2]
    with tempfile.TemporaryDirectory(prefix="mut_") as tmp:
        try:
            root, rel = copy_root(h, tmp)
            if op is None:  # baseline
                t = find_tool(detect(lang, root, Path(tmp) / "o.jsonl"), rec, rel)
                res["status"] = "ok" if t else "tool missing"
                res["baseline_rules"] = sorted({i["rule"] for i in t["inconsistencies_lenient"]}) if t else []
                return res
            err = (mutate_py if lang == "python" else mutate_ts)(root, rel, rec, op, variant)
            if err:
                res["status"] = "invalid: " + err
                return res
            t = find_tool(detect(lang, root, Path(tmp) / "o.jsonl"), rec, rel)
        except Exception as e:  # noqa: BLE001
            res["status"] = "error: " + str(e)[:200]
            return res
    if t is None:
        res["status"] = "invalid: tool missing after mutation"
        return res
    rules = sorted({i["rule"] for i in t["inconsistencies_lenient"] if i["rule"].startswith(fam)})
    strict = sorted({i["rule"] for i in t["inconsistencies"] if i["rule"].startswith(fam)})
    res.update(status="ok", rules=rules, rules_strict=strict,
               detected=(expected in rules) if expected else bool(rules),
               review=len(t.get("review") or []))
    return res


def report(rows, pool):
    ok = [r for r in rows if r["status"] == "ok" and r["op"] is not None]
    inv = Counter(r["status"] for r in rows if r["op"] is not None and r["status"] != "ok")
    pos = [r for r in ok if r["expected"]]
    neg = [r for r in ok if not r["expected"]]

    def rate(rs):
        k = sum(r["detected"] for r in rs)
        return f"{k}/{len(rs)} ({100 * k / len(rs):.0f}%)" if rs else "-"
    L = ["# Mutation testing of the static detector", "",
         "Each mutant injects one known effect into the handler of a real annotated tool, at its pinned",
         "commit. Positive mutants contradict the hint (should be flagged, lenient rules); negative",
         "mutants do not (should not be flagged). Generated by `scripts/mutation_test.py`.", "",
         f"Host pool (tools with the hint set and a clean baseline): {pool}", "",
         f"Mutants run: {len(ok)} valid; invalid or errors: {sum(inv.values())} {dict(inv)}", "",
         "## Overall", "", "| mutants | flagged |", "|---|---|",
         f"| positive (killed = detected) | {rate(pos)} |",
         f"| negative (false alarm) | {rate(neg)} |", "",
         "## Positive mutants inline (d0), by hint, operator and language", "",
         "| hint | operator | Python | TS/JS | all |", "|---|---|---|---|---|"]
    for hint, ops in OPS.items():
        for op, exp in ops:
            if not exp:
                continue
            sel = [r for r in pos if r["hint"] == hint and r["op"] == op and r["variant"] == "d0"]
            L.append(f"| {hint} | {op} | {rate([r for r in sel if r['lang'] == 'python'])} | "
                     f"{rate([r for r in sel if r['lang'] == 'ts'])} | {rate(sel)} |")
    L += ["", "## Positive mutants by placement (operator per hint: " +
          ", ".join(f"{h} {o}" for h, o in VARIANT_OP.items()) + ")", "",
          "| placement | Python | TS/JS | all |", "|---|---|---|---|"]
    for v in ["d0"] + VARIANTS:
        sel = [r for r in pos if r["variant"] == v and r["op"] == VARIANT_OP[r["hint"]]]
        L.append(f"| {v} | {rate([r for r in sel if r['lang'] == 'python'])} | "
                 f"{rate([r for r in sel if r['lang'] == 'ts'])} | {rate(sel)} |")
    L += ["", "## Negative mutants (false alarms)", "", "| hint | operator | Python | TS/JS | all |", "|---|---|---|---|---|"]
    for hint, ops in OPS.items():
        for op, exp in ops:
            if exp:
                continue
            sel = [r for r in neg if r["hint"] == hint and r["op"] == op]
            L.append(f"| {hint} | {op} | {rate([r for r in sel if r['lang'] == 'python'])} | "
                     f"{rate([r for r in sel if r['lang'] == 'ts'])} | {rate(sel)} |")
    within = [r for r in pos if r["variant"] in ("d0", "d1", "d2", "d3", "guard", "alias", "obj", "objvar", "xmod")]
    L += ["", f"Positive mutants within the analysis bound (d0-d3, xmod, guard, alias, obj, objvar): {rate(within)}",
          f"Beyond the bound (d4, d5): {rate([r for r in pos if r['variant'] in ('d4', 'd5')])}", "",
          "## Survivors (positive mutants not flagged)", "", "| lang | hint | op | variant | repo | tool | rules |", "|---|---|---|---|---|---|---|"]
    for r in sorted((r for r in pos if not r["detected"]), key=lambda r: (r["variant"], r["lang"], r["hint"])):
        L.append(f"| {r['lang']} | {r['hint']} | {r['op']} | {r['variant']} | {r['key']} | {r['tool']} | {', '.join(r['rules']) or '-'} |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per", type=int, default=10)
    ap.add_argument("--workers", type=int, default=7)
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--work", default=None)
    ap.add_argument("--tag", default=None)
    a = ap.parse_args()
    global WORK, OUT
    if a.work:
        WORK = ROOT / a.work
    if a.tag:
        OUT = ROOT / "data" / "results" / f"mutation_{a.tag}"
    report_file = ROOT / "data/results" / (f"mutation_report_{a.tag}.md" if a.tag else "mutation_report.md")
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "mutants.jsonl"
    chosen, pool = hosts(a.per)
    if not a.report_only:
        with ThreadPoolExecutor(a.workers) as ex:
            base = list(ex.map(run_one, [(h, None, None, None) for h in chosen]))
        good = []
        for h, b in zip(chosen, base):
            fam = HINTS[h["hint"]][2]
            if b["status"] == "ok" and not any(x.startswith(fam) for x in b["baseline_rules"]):
                good.append(h)
        print(f"hosts: {len(chosen)} chosen, {len(good)} with a clean baseline", flush=True)
        jobs = []
        for h in good:
            for op, exp in OPS[h["hint"]]:
                jobs.append((h, op, "d0", exp))
            op = VARIANT_OP[h["hint"]]
            exp = dict(OPS[h["hint"]])[op]
            jobs += [(h, op, v, exp) for v in VARIANTS]
        rows = list(base)
        with ThreadPoolExecutor(a.workers) as ex, out.open("w", encoding="utf-8") as fo:
            for b in base:
                fo.write(json.dumps(b | {"op": None}) + "\n")
            for i, r in enumerate(ex.map(run_one, jobs), 1):
                rows.append(r)
                fo.write(json.dumps(r) + "\n")
                fo.flush()
                if i % 25 == 0:
                    print(f"{i}/{len(jobs)}", flush=True)
    else:
        rows = [json.loads(l) for l in out.open(encoding="utf-8")]
    text = report(rows, pool)
    report_file.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
