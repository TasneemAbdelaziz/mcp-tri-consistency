"""Run the execution oracle over oracle/batch/candidates.csv, with install and start commands
inferred from each repo (no per-server hand-written spec).

Per repo:
  1. fetch the full repo at the pinned v1 commit (fetch.py)
  2. infer the spec:
     TS/JS   entry = the source file that creates a stdio transport (nearest to the tool's file);
             install with the repo's package manager at the lockfile's directory (npm / pnpm / yarn);
             bundle the entry with esbuild (--packages=external --keep-names) next to the entry, so
             coverage offsets refer to the text that runs; fallback: tsx on the source
     Python  entry = a file that builds a FastMCP / Server and runs it (stdio, not HTTP-only);
             venv with uv, Python from requires-python, dependencies as of the commit date;
             run as a module when the entry uses relative imports
     env     variables the code reads get neutral values: paths -> /work, database URLs -> a SQLite
             file in /work, keys / tokens -> "test" (the sandbox has no network anyway)
  3. build: install WITH network, commit the image
  4. run every selected tool of the repo, one fresh container each, WITHOUT network; if the server
     does not start, retry once with /work as its argument
  5. remove the repo's image (disk)
Every stage's outcome goes to oracle/batch/status.jsonl (append; done tools are skipped on rerun).
A failure is a feasibility result, not an error.

Usage: python oracle/batch.py [--limit N] [--only owner/repo ... [--redo]] [--retry start_failed ...]
"""
import argparse
import csv
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch as F  # noqa: E402
import run as R  # noqa: E402

BASE = "mcp-oracle:0.2"
B = HERE / "batch"
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "out", ".next", "test", "tests", "__tests__", "examples", "venv", ".venv"}


def files(root, exts):
    for p in root.rglob("*"):
        if p.suffix in exts and p.is_file() and not (set(p.relative_to(root).parts[:-1]) & SKIP_DIRS):
            if p.stat().st_size < 400_000:
                yield p


def read(p):
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def env_for(texts):
    names = set()
    pat = (r"process\.env\.([A-Z][A-Z0-9_]+)|process\.env\[['\"]([A-Z][A-Z0-9_]+)['\"]\]"
           r"|os\.(?:environ\.get|getenv)\(\s*['\"]([A-Z][A-Z0-9_]+)['\"]|os\.environ\[['\"]([A-Z][A-Z0-9_]+)['\"]\]")
    for t in texts:
        for groups in re.findall(pat, t):
            names.add(next(g for g in groups if g))
    for t in texts:  # const { A, B } = process.env
        for block in re.findall(r"\{([^{}]{1,400})\}\s*=\s*process\.env", t):
            names |= set(re.findall(r"\b([A-Z][A-Z0-9_]{2,})\b", block))
    env = {}
    for n in sorted(names):
        if n in ("HOME", "PATH", "TMPDIR", "NODE_ENV", "PORT", "HOST", "DEBUG", "LOG_LEVEL", "PYTHONPATH", "NODE_OPTIONS",
                 "NODE_V8_COVERAGE") or n.startswith(("ORACLE_", "MCP_TRANSPORT", "TRANSPORT")):
            continue
        if re.search(r"DATABASE_URL|DB_URL|SQLITE", n):
            env[n] = "file:/work/data/app.db" if "URL" in n else "/work/data/app.db"
        elif re.search(r"FILE", n):  # MEMORY_FILE_PATH is a file, not a folder
            env[n] = "/work/data/store.json"
        elif re.search(r"PATH|DIR|ROOT|FOLDER|HOME|WORKSPACE|VAULT|NOTES|DATA|STORE|CWD", n):
            env[n] = "/work"
        elif re.search(r"KEY|TOKEN|SECRET|PASSWORD|AUTH", n):
            env[n] = "test"
    return env


def node_spec(src, rec):
    pkg = src / (rec.get("package_root") or ".")
    tool_file = src / rec["file"]
    cands = [p for p in files(pkg, {".ts", ".mts", ".js", ".mjs", ".cjs", ".tsx"})
             if re.search(r"StdioServerTransport|server/stdio", t := read(p)) and not p.name.endswith(".d.ts")]
    if not cands:
        return None, "no stdio entry"
    def score(p):
        t = read(p)
        common = len(Path(*p.relative_to(src).parts[:-1]).parts) - len(set(p.relative_to(src).parts) ^ set(tool_file.relative_to(src).parts))
        return (".connect(" in t, p.stem in ("index", "main", "server", "cli", "stdio"), common, -len(p.parts))
    entry = max(cands, key=score)
    # install where the lockfile is (workspace root), else the package root
    root = pkg
    for d in [pkg, *pkg.parents]:
        if any((d / f).exists() for f in ("pnpm-lock.yaml", "yarn.lock", "package-lock.json", "bun.lockb")):
            root = d
            break
        if d == src:
            break
    if (root / "pnpm-lock.yaml").exists():
        install = "pnpm install --no-frozen-lockfile"
    elif (root / "yarn.lock").exists():
        install = "yarn install"
    else:
        install = "(npm ci --no-audit --no-fund || npm install --no-audit --no-fund || npm install --no-audit --no-fund --legacy-peer-deps)"
    pj = {}
    for d in [entry.parent, *entry.parents]:
        if (d / "package.json").exists():
            try:
                pj = json.loads(read(d / "package.json"))
            except ValueError:
                pj = {}
            break
        if d == src:
            break
    esm = pj.get("type") == "module" or entry.suffix in (".mjs", ".mts")
    rel_entry = "/app/" + entry.relative_to(src).as_posix()
    bundle = str(Path(rel_entry).parent / (".oracle-entry." + ("mjs" if esm else "cjs"))).replace("\\", "/")
    rel_root = "/app/" + root.relative_to(src).as_posix() if root != src else "/app"
    build = (f"cd {rel_root} && {install} && cd {Path(rel_entry).parent.as_posix()} && "
             f"(esbuild {rel_entry} --bundle --platform=node --format={'esm' if esm else 'cjs'} --packages=external "
             f"--keep-names --target=node22 --log-level=error --outfile={bundle} || echo ORACLE_BUNDLE_FAILED)")
    texts = [read(p) for p in files(pkg, {".ts", ".js", ".mjs", ".cjs"})]
    return {"install": build, "cwd": "/app/" + pkg.relative_to(src).as_posix() if pkg != src else "/app",
            "command": ["node", bundle], "fallback_command": ["tsx", rel_entry],
            "env": env_for(texts), "entry": rel_entry}, ""


def py_spec(src, rec, date):
    pkg = src / (rec.get("package_root") or ".")
    cands = []
    for p in files(pkg, {".py"}):
        t = read(p)
        if not re.search(r"FastMCP\(|Server\(|MCPServer\(", t) or not re.search(r"\.run\(|stdio_server|run_stdio", t):
            continue
        http_only = re.search(r"transport\s*=\s*['\"](sse|streamable-http|http)['\"]", t) and "stdio" not in t
        if http_only:
            continue
        cands.append(p)
    if not cands:
        return None, "no stdio entry"
    tool_file = src / rec["file"]
    def score(p):
        t = read(p)
        return ("__main__" in t, p == tool_file, p.parent == tool_file.parent, -len(p.parts))
    entry = max(cands, key=score)
    t = read(entry)
    rel = entry.relative_to(pkg)
    base = pkg / "src" if rel.parts[0] == "src" else pkg
    py = "3.11"
    m = re.search(r"requires-python\s*=\s*['\"][^0-9]*3\.(\d+)", read(pkg / "pyproject.toml"))
    if m and int(m.group(1)) > 11:
        py = f"3.{m.group(1)}"
    venv = "/app/.venv-run"
    uv = "/opt/harness/bin/uv"
    if (pkg / "pyproject.toml").exists():
        deps = "-e ."
    elif (pkg / "requirements.txt").exists():
        deps = "-r requirements.txt"
    else:
        deps = "mcp"
    cwd = "/app/" + pkg.relative_to(src).as_posix() if pkg != src else "/app"
    install = (f"cd {cwd} && {uv} venv {venv} --python {py} && "
               f"({uv} pip install --python {venv}/bin/python --exclude-newer {date} {deps} || "
               f"{uv} pip install --python {venv}/bin/python --exclude-newer {date} mcp) && "
               f"{uv} pip install --python {venv}/bin/python coverage==7.6.1")
    scripts = re.findall(r"^\s*['\"]?([\w.-]+)['\"]?\s*=\s*['\"]([\w.]+:[\w.]+)['\"]",
                         read(pkg / "pyproject.toml").split("[project.scripts]", 1)[1].split("\n[", 1)[0], re.M) \
        if "[project.scripts]" in read(pkg / "pyproject.toml") else []
    pick = sorted(scripts, key=lambda s: ("mcp" not in s[0].lower() and "server" not in s[0].lower(), len(s[0])))
    in_package = (entry.parent / "__init__.py").exists()
    if pick:  # the console script the project declares
        command = [f"{venv}/bin/python", "--call", pick[0][1]]
    elif re.search(r"^\s*from\s+\.", t, re.M) or (in_package and entry.name != "__init__.py"):
        mod = ".".join(entry.relative_to(base).with_suffix("").parts)
        command = [f"{venv}/bin/python", "-m", mod]
    else:
        command = [f"{venv}/bin/python", "/app/" + entry.relative_to(src).as_posix()]
    env = env_for([read(p) for p in files(pkg, {".py"})])
    env["PYTHONPATH"] = ":".join(dict.fromkeys(["/app/" + base.relative_to(src).as_posix() if base != src else "/app", cwd]))
    return {"install": install, "cwd": cwd, "command": command, "env": env,
            "entry": "/app/" + entry.relative_to(src).as_posix()}, ""


def env_value(n):
    """a neutral value for an environment variable, by its name"""
    if re.search(r"DATABASE_URL|DB_URL", n):
        return "file:/work/data/app.db"
    if re.search(r"SQLITE|DB_PATH|DB_FILE", n):
        return "/work/data/app.db"
    if re.search(r"FILE", n):  # MEMORY_FILE_PATH is a file, not a folder
        return "/work/data/store.json"
    if re.search(r"PATH|DIR|ROOT|FOLDER|HOME|WORKSPACE|VAULT|NOTES|DATA|STORE|CWD|REPO", n):
        return "/work"
    if re.search(r"_IDS?$|GUILD|CHANNEL|ACCOUNT|ORG|PROJECT|TEAM|USER", n):
        return "1"
    if re.search(r"URL|ENDPOINT|HOST|BASE", n):
        return "http://127.0.0.1:9/"
    return "test"


PATHISH = re.compile(r"root|repo|dir|path|vault|workspace|folder|notes|data|base|home|project|cwd", re.I)


def adapt(detail, cmd, env):
    """after a failed start, what the server's own message asks for: environment variables it names
    ("set DISCORD_BOT_TOKEN and DISCORD_GUILD_ID") and a path option its usage line shows
    ("usage: server.py [--repo REPO]", "required option '--root <dir>'"); None if nothing new"""
    err = detail.split("server stderr:", 1)[-1]
    new_env = dict(env)
    for n in re.findall(r"\b([A-Z][A-Z0-9]*_[A-Z0-9_]{2,})\b", err):
        if n not in new_env and not n.startswith(("ORACLE_", "NODE_", "PYTHON")):
            new_env[n] = env_value(n)
    new_cmd = [c for c in cmd if c != "/work"]
    # a subcommand the CLI offers ("choose from 'serve', ...", "{serve,download,status}"): the one that serves
    choices = re.findall(r"choose from ([^)]+)\)", err) + re.findall(r"\{([\w,-]+)\}", err)
    names = [c.strip(" '\"") for block in choices for c in block.split(",")]
    sub = next((n for pref in ("stdio", "mcp", "serve", "server", "run", "start") for n in names if n == pref), None)
    if sub and sub not in new_cmd:
        new_cmd.append(sub)
    # options the CLI says are required ("the following arguments are required: --db, --store")
    req = re.search(r"arguments are required: ([^\n]+)", err)
    for flag in re.findall(r"--[a-z][\w-]*", req.group(1) if req else ""):
        if flag not in new_cmd:
            name = flag[2:].upper().replace("-", "_")
            new_cmd += [flag, "/work/data/app.db" if re.search(r"DB|SQLITE", name) else env_value(name)]
    opts = re.findall(r"(--[a-z][\w-]*)[ =]\[?<?([A-Za-z_]+)", err)
    for flag, _ in opts:
        if PATHISH.search(flag) and flag not in new_cmd:
            new_cmd += [flag, "/work"]
            break
    if new_env == env and new_cmd == cmd:
        return None
    return new_cmd, new_env


def log(row):
    if row.get("tool") and LAST_RUN:
        row = row | LAST_RUN
    with open(B / "status.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row | {"time": time.strftime("%Y-%m-%d %H:%M:%S")}) + "\n")
    print(row.get("repo"), row.get("tool", ""), row["stage"], (row.get("detail") or "")[:120].replace("\n", " "), flush=True)


def safe(name):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name)[:80]


def build(spec, key):
    img = R.image_of(key)
    name = img + "-build"
    R.sh(["docker", "rm", "-f", name], 60)
    src = str(HERE / "work" / key / "src")
    code, out = R.sh(["docker", "run", "--name", name, "-v", f"{src}:/src:ro", BASE, "bash", "-lc",
                      f"cp -a /src/. /app && ({spec['install']})"], 2400)
    if code:
        R.sh(["docker", "rm", "-f", name], 60)
        return None, out
    R.sh(["docker", "commit", name, img], 900)
    R.sh(["docker", "rm", "-f", name], 60)
    return img, out


CONTAINER_TIMEOUT = 600   # seconds inside the container (coreutils timeout); the host waits 300 s longer
INIT_TIMEOUT = 120        # seconds for the MCP initialize handshake
LAST_RUN = {}             # exit code and wall time of the latest container, added to its status line
EXTRA_SPEC = {}           # extra harness settings for an experiment (e.g. {"repeat": True} for idempotence)


def run_tool(spec, key, tool, img, command, env=None):
    out = B / "out" / key / safe(tool)
    out.mkdir(parents=True, exist_ok=True)
    s = {"command": command, "cwd": spec["cwd"], "tool": tool, "env": spec["env"] if env is None else env, "calls": None,
         "sinks": R.sinks(key, tool), "init_timeout": INIT_TIMEOUT} | EXTRA_SPEC
    (out / "spec.json").write_text(json.dumps(s), encoding="utf-8")
    name = f"oracle-run-{abs(hash((key, tool))) % 10**8}"
    t_start = time.time()
    R.sh(["docker", "rm", "-f", name], 60)
    code, log_ = R.sh(["docker", "run", "--rm", "--name", name, "--network", "none", "--cap-add", "SYS_PTRACE",
                       "--security-opt", "seccomp=unconfined", "--memory", "3g", "--pids-limit", "512",
                       "-v", f"{out}:/out", "-v", f"{out / 'spec.json'}:/spec.json:ro",
                       "-v", f"{HERE / 'harness.py'}:/opt/harness/harness.py:ro",
                       "-v", f"{HERE / 'covhook.cjs'}:/opt/harness/covhook.cjs:ro",
                       "-v", f"{HERE / 'pycov.py'}:/opt/harness/pycov.py:ro",
                       img, "timeout", str(CONTAINER_TIMEOUT), "/opt/harness/bin/python", "/opt/harness/harness.py",
                       "--spec", "/spec.json", "--out", "/out"], CONTAINER_TIMEOUT + 300)
    LAST_RUN.clear()
    LAST_RUN.update({"exit_code": code, "container_s": round(time.time() - t_start, 1)})
    if code == 124 and "ORACLE_TIMEOUT" in log_:
        R.sh(["docker", "rm", "-f", name], 60)  # the hung container
        return "timeout_outer", f"no answer within {CONTAINER_TIMEOUT + 300} s (host limit)"
    rec_p = out / "record.json"
    if not rec_p.exists():
        return "no_record", log_[-400:]
    rec = json.loads(rec_p.read_text(encoding="utf-8"))
    if rec.get("partial"):  # the harness was stopped before its final write: the internal limit
        ok = sum(c["status"] == "ok" for c in rec.get("calls", []))
        return "timeout_inner", f"stopped at {CONTAINER_TIMEOUT} s after {len(rec.get('calls', []))} calls ({ok} ok)"
    if rec.get("error"):
        return ("tool_not_listed" if "not listed" in rec["error"] else "start_failed"), rec["error"][:400]
    ok = sum(c["status"] == "ok" for c in rec.get("calls", []))
    return ("ran_ok" if ok else "ran_rejected"), f"{ok}/{len(rec.get('calls', []))} calls ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--redo", action="store_true", help="run the --only repos again even if done")
    ap.add_argument("--retry", nargs="*", metavar="STAGE",
                    help="run again the repos whose last result was one of these stages (e.g. start_failed build_failed)")
    a = ap.parse_args()
    if sys.platform == "win32":  # no idle sleep while the batch runs
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    rows = list(csv.DictReader(open(B / "candidates.csv", encoding="utf-8")))
    done = set()
    if (B / "status.jsonl").exists() and not a.redo:
        for line in open(B / "status.jsonl", encoding="utf-8"):
            r = json.loads(line)
            if r.get("tool"):
                done.add((r["repo"], r["tool"]))
            elif r["stage"] in ("no_spec", "fetch_failed", "build_failed"):
                done.add((r["repo"], "*"))
    repos = list(dict.fromkeys(r["repo"] for r in rows))
    if a.retry:
        last = {}
        for line in open(B / "status.jsonl", encoding="utf-8"):
            r = json.loads(line)
            last[(r["repo"], r.get("tool") or "*")] = r["stage"]
        again = {rp for (rp, _), st in last.items() if st in a.retry}
        repos = [r for r in repos if r in again]
        done = {d for d in done if d[0] not in again}
    if a.only:
        repos = [r for r in repos if r in a.only]
    for n, repo in enumerate(repos[:a.limit] if a.limit else repos):
        tools = [r for r in rows if r["repo"] == repo and (repo, r["tool"]) not in done]
        if not tools or (repo, "*") in done:
            continue
        key = tools[0]["key"]
        try:
            if not (HERE / "work" / key / "date.txt").exists():
                F.fetch(repo)
        except Exception as e:  # noqa: BLE001
            log({"repo": repo, "stage": "fetch_failed", "detail": f"{type(e).__name__}: {e}"})
            continue
        src = HERE / "work" / key / "src"
        rec = json.loads(open(R.SCANS["v1"] / f"{key}.jsonl", encoding="utf-8").readline())
        date = (HERE / "work" / key / "date.txt").read_text().strip()
        spec, why = (py_spec(src, rec, date) if tools[0]["lang"] == "python" else node_spec(src, rec))
        if not spec:
            log({"repo": repo, "stage": "no_spec", "detail": why})
            continue
        (B / "out" / key).mkdir(parents=True, exist_ok=True)
        (B / "out" / key / "inferred.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
        img, out = build(spec, key)
        if not img:
            log({"repo": repo, "stage": "build_failed", "detail": out[-600:]})
            continue
        bundle_failed = "ORACLE_BUNDLE_FAILED" in out
        log({"repo": repo, "stage": "built", "detail": "bundle failed, tsx fallback" if bundle_failed else spec["entry"]})
        commands = [spec["fallback_command"]] if bundle_failed else [spec["command"]]
        if spec.get("fallback_command") and not bundle_failed:
            commands.append(spec["fallback_command"])
        commands += [c + ["/work"] for c in list(commands)]
        good = None  # (command, env) that started the server, reused for the repo's other tools
        for i, t in enumerate(tools):
            if i and good is None and stage == "start_failed":
                # same server: it did not start for the first tool with any command, so it will not now
                log({"repo": repo, "tool": t["tool"], "stage": "start_failed", "detail": "same server as " + tools[0]["tool"],
                     "command": cmd, "env_added": sorted(set(env) - set(spec["env"]))})
                continue
            for cmd, env in ([good] if good else [(c, spec["env"]) for c in commands]):
                stage, detail = run_tool(spec, key, t["tool"], img, cmd, env)
                for _ in range(2):  # follow what the server's error message asks for
                    nxt = adapt(detail, cmd, env) if stage == "start_failed" else None
                    if not nxt:
                        break
                    cmd, env = nxt
                    stage, detail = run_tool(spec, key, t["tool"], img, cmd, env)
                if stage != "start_failed":
                    good = good or (cmd, env)
                    break
            log({"repo": repo, "tool": t["tool"], "stage": stage, "detail": detail, "command": cmd,
                 "env_added": sorted(set(env) - set(spec["env"]))})
        R.sh(["docker", "rmi", "-f", img], 300)


if __name__ == "__main__":
    main()
