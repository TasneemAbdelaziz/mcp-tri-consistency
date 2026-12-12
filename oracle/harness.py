"""Execution oracle, run INSIDE the sandbox container: start one MCP server under strace,
call one tool with generated inputs, and record what actually happened.

For each call:
  - filesystem diff of the watched roots (created / modified / deleted, sizes, hashes)
  - syscalls between the call's start and end (strace -f -tt): execve with argv, connect
    targets, unlink / rename / open-for-write
  - the tool's result (truncated)

Inputs are generated from the tool's inputSchema (no hand-written inputs), in a seeded
workspace, so the oracle needs no human judgment. The server's other tools are not called.

Usage (in the container):
  /opt/harness/bin/python /opt/harness/harness.py --spec /spec.json --out /out
spec.json: {"command": [...], "cwd": "/app/...", "tool": "name", "env": {...}, "calls": [optional fixed args]}
"""
import argparse
import asyncio
import hashlib
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

WORK = Path("/work")
HOME = Path("/home/run")
ROOTS = [WORK, HOME, Path("/app"), Path("/tmp")]
SKIP = {"node_modules", "__pycache__", ".npm", ".cache", ".venv", "venv", ".venv-run", ".git", ".pnpm-store"}
TRACE = Path("/out/trace.log")


def seed():
    """a small, fixed workspace that path-like inputs point into"""
    for d in (WORK / "notes", WORK / "data", HOME):
        d.mkdir(parents=True, exist_ok=True)
    (WORK / "notes" / "n1.md").write_text("# note one\nhello\n")
    (WORK / "data" / "items.json").write_text('[{"id": "1", "name": "first"}]\n')
    (WORK / "a.txt").write_text("alpha\n")
    # the workspace is also a git repository with one commit, for git-like tools (.git changes are C9)
    import shutil
    import subprocess
    if shutil.which("git"):
        g = ["git", "-C", str(WORK), "-c", "user.name=oracle", "-c", "user.email=oracle@example.com"]
        subprocess.run(["git", "init", "-q", str(WORK)], capture_output=True)
        subprocess.run(g + ["add", "-A"], capture_output=True)
        subprocess.run(g + ["commit", "-q", "-m", "seed"], capture_output=True)


def snapshot():
    out = {}
    for root in ROOTS:
        if not root.exists():
            continue
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP]
            for f in files:
                p = Path(dirpath) / f
                if p == TRACE or str(p).startswith("/tmp/strace"):
                    continue
                try:
                    data = p.read_bytes() if p.stat().st_size <= 5_000_000 else b""
                    out[str(p)] = (p.stat().st_size, hashlib.sha1(data).hexdigest())
                except OSError:
                    pass
    return out


JSON_EXT = (".json", ".jsonl", ".ndjson")
BEFORE_TEXT = {}  # text of each JSON-like data file before the call (diffed in one consistent mode)


def json_lines(text):
    """the text is JSON Lines: every non-empty line is a JSON value on its own"""
    lines = [x for x in (text or "").splitlines() if x.strip()]
    try:
        for x in lines:
            json.loads(x)
    except ValueError:
        return False
    return bool(lines)


def json_view(text, jsonl):
    """{pointer: canonical json}: a JSON document walked by pointer, or JSON Lines one record per line
    (keyed by its identity fields when present, else by its content)"""
    out = {}
    if jsonl:
        for line in text.splitlines():
            if line.strip():
                o = json.loads(line)
                ident = {k: o[k] for k in ("type", "name", "id", "from", "to", "relationType") if isinstance(o, dict) and k in o}
                out["/" + json.dumps(ident or o, sort_keys=True)] = json.dumps(o, sort_keys=True)
        return out
    def walk(o, ptr):
        if isinstance(o, list):
            for i, x in enumerate(o):
                key = x.get("id", i) if isinstance(x, dict) else i
                out[f"{ptr}/{key}"] = json.dumps(x, sort_keys=True)
                if isinstance(x, dict):
                    walk_dict(x, f"{ptr}/{key}")
        elif isinstance(o, dict):
            walk_dict(o, ptr)
    def walk_dict(d, ptr):
        for k, v in d.items():
            if isinstance(v, (list, dict)):
                walk(v, f"{ptr}/{k}")
    walk(json.loads(text), "")
    return out


def records(path, jsonl=None):
    """record-level view of a data file: JSON / JSON Lines -> {pointer: canonical json},
    SQLite -> {table/rowid: row}; jsonl=None tries JSON first, then JSON Lines"""
    p = Path(path)
    try:
        if p.suffix in JSON_EXT and p.stat().st_size <= 2_000_000:
            text = p.read_text()
            if jsonl is None:
                try:
                    return json_view(text, False)
                except ValueError:
                    return json_view(text, True)
            return json_view(text, jsonl)
        if p.read_bytes()[:16] == b"SQLite format 3\x00":
            import sqlite3
            con = sqlite3.connect(f"file:{p}?mode=ro&immutable=1", uri=True)
            out = {}
            for (t,) in con.execute("select name from sqlite_master where type='table'"):
                for row in con.execute(f'select rowid, * from "{t}" limit 20000'):
                    out[f"{t}/{row[0]}"] = repr(row[1:])
            con.close()
            return out
    except Exception:  # noqa: BLE001
        return None
    return None


def record_diff(before, after):
    """records removed / added / changed between two record views (deepest pointers only)"""
    leaf = lambda d: {k for k in d if not any(o != k and o.startswith(k + "/") for o in d)}
    removed = sorted(k for k in set(before) - set(after))
    added = sorted(k for k in set(after) - set(before))
    changed = sorted(k for k in leaf(after) & set(before) if before[k] != after[k])
    return {"removed": removed[:50], "added": added[:50], "changed": changed[:50]}


def diff(a, b, views=None):
    out = {"created": sorted(set(b) - set(a)),
           "deleted": sorted(set(a) - set(b)),
           "modified": sorted(p for p in set(a) & set(b) if a[p] != b[p])}
    out["records"] = {}
    # a new data file with no records is an initialised store (schema / empty JSON): bookkeeping, rule R1
    out["created_records"] = {}
    for p in out["created"]:
        if p.endswith((".json", ".jsonl", ".ndjson", ".db", ".sqlite", ".sqlite3")):
            r = records(p)
            if r is not None:
                out["created_records"][p] = len(r)
    for p in out["modified"]:
        before = (views or {}).get(p)
        after = records(p)
        bt = BEFORE_TEXT.get(p)
        if p.endswith(JSON_EXT) and bt is not None:
            try:
                at = Path(p).read_text()
                # one file, one reading: JSON Lines on both sides when both are line-by-line JSON and one
                # has several lines (a one-line JSON Lines store also parses as plain JSON)
                mode = json_lines(bt) and json_lines(at) and max(len(bt.strip().splitlines()), len(at.strip().splitlines())) > 1
                before, after = json_view(bt, mode), json_view(at, mode)
            except (OSError, ValueError):
                pass
        if before is not None and after is not None:
            out["records"][p] = record_diff(before, after)
    return out


def data_views():
    """record views of every data file under the watched roots, before a call"""
    out = {}
    BEFORE_TEXT.clear()
    for root in ROOTS:
        if not root.exists():
            continue
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP]
            for f in files:
                path = Path(dirpath) / f
                v = records(path) if f.endswith(JSON_EXT + (".db", ".sqlite", ".sqlite3")) else None
                if v is not None:
                    out[str(path)] = v
                if f.endswith(JSON_EXT):
                    try:
                        BEFORE_TEXT[str(path)] = path.read_text() if path.stat().st_size <= 2_000_000 else None
                    except OSError:
                        pass
    return out


IDS = []  # ids returned by the warm-up calls; id-like inputs use the latest one
AUTH_LIKE = re.compile(r"(^|_|-)(login|log_in|signin|sign_in|auth|authenticate|connect|select|use|switch)($|_|-)", re.I)
DOC = {}  # property name -> example value documented by the server (tool description, "e.g. 'x'")
CREATE_LIKE = re.compile(r"(^|_|-)(create|add|new|init|initialize|setup|save|write|record|insert)($|_|-)", re.I)


def capture_ids(text, kind=""):
    """(kind, id) pairs from a result: {"project": {"id": x}} gives ("project", x), "projectId": x too"""
    def walk(o, ctx):
        if isinstance(o, dict):
            for k, v in o.items():
                kl = k.lower()
                if kl == "id" and isinstance(v, (str, int)):
                    IDS.append((ctx, str(v)))
                elif re.fullmatch(r"([a-z]+)_?id", kl) and isinstance(v, (str, int)):
                    IDS.append((re.fullmatch(r"([a-z]+)_?id", kl).group(1), str(v)))
                else:
                    walk(v, kl.rstrip("s"))
        elif isinstance(o, list):
            for x in o:
                walk(x, ctx)
    try:
        walk(json.loads(text), kind)
    except (ValueError, TypeError):
        for m in re.finditer(r'"?(?:id|[a-z]+_id|[a-z]+Id)"?\s*[:=]\s*"?([A-Za-z0-9_\-]{1,64})"?', text or ""):
            IDS.append((kind, m.group(1)))


TRUTHY = [False]  # booleans default to false; the read-before-write step sets them true
READ_LIKE = re.compile(r"^(read|get|show|view|fetch|load|open|inspect)_?", re.I)
VERB = re.compile(r"^(write|update|set|save|put|edit|modify|delete|remove|create|add|read|get|show|view|fetch|load|open|inspect)_?", re.I)
FIELDS = {}  # token-like values the server returned (revision, etag, cursor...), for chained calls
TOKEN_KEY = re.compile(r"(revision|rev|version|etag|sha|hash|token|cursor|handle|checksum)$")


def capture_fields(text):
    """per key, the shallowest value in the result (the document's own revision, not a nested one)"""
    try:
        level, got = [json.loads(text)], {}
    except (ValueError, TypeError):
        return
    while level:
        nxt = []
        for o in level:
            items = o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else []
            for k, v in items:
                if isinstance(k, str) and isinstance(v, (str, int)) and not isinstance(v, bool) and TOKEN_KEY.search(k.lower()):
                    got.setdefault(k.lower(), v)
                if isinstance(v, (dict, list)):
                    nxt.append(v)
        level = nxt
    FIELDS.update(got)


def chained(name):
    """expectedRevision / prior_etag / revision -> a value of that key returned earlier"""
    n = name.lower()
    base = re.sub(r"^(expected|prior|previous|current|last|old|base|if_?match)_?", "", n)
    for k in (n, base):
        if TOKEN_KEY.search(k) and k in FIELDS:
            return FIELDS[k]
    return None


def pick_id(name):
    """the latest captured id whose kind matches the parameter (project_id -> a project's id)"""
    want = re.sub(r"_?id$", "", name.lower())
    for kind, v in reversed(IDS):
        if want and kind == want:
            return v
    return IDS[-1][1] if IDS else "1"


FORMATS = {"email": "test@example.com", "uuid": "00000000-0000-4000-8000-000000000001",
           "date": "2026-01-01", "date-time": "2026-01-01T00:00:00Z", "uri": "http://127.0.0.1:9/",
           "url": "http://127.0.0.1:9/", "hostname": "localhost"}


def from_pattern(pattern):
    """a string matching a regex pattern (hypothesis), deterministic"""
    try:
        from hypothesis import strategies as st
        from hypothesis import find, settings, HealthCheck
        return find(st.from_regex(pattern, fullmatch=True), lambda s: True,
                    settings=settings(database=None, suppress_health_check=list(HealthCheck), max_examples=50))
    except Exception:  # noqa: BLE001
        return "test"


DEFS = {}  # $defs / definitions of the schema being filled


def deref(schema):
    """resolve local $ref (#/$defs/X, #/definitions/X) and merge allOf"""
    for _ in range(10):
        ref = schema.get("$ref") if isinstance(schema, dict) else None
        if not ref:
            break
        target = DEFS.get(ref.split("/")[-1], {})
        schema = {**target, **{k: v for k, v in schema.items() if k != "$ref"}}
    if isinstance(schema, dict) and "allOf" in schema:
        merged = {k: v for k, v in schema.items() if k != "allOf"}
        for part in schema["allOf"]:
            part = deref(part)
            merged["properties"] = {**merged.get("properties", {}), **part.get("properties", {})}
            merged["required"] = merged.get("required", []) + part.get("required", [])
            merged.update({k: v for k, v in part.items() if k not in ("properties", "required")})
        schema = merged
    return schema


def value(name, schema, relative=False):
    """one input value from a JSON schema property, by type, format, pattern and name"""
    schema = deref(schema)
    if "anyOf" in schema or "oneOf" in schema:
        opts = [deref(o) for o in schema.get("anyOf", schema.get("oneOf", [])) if deref(o).get("type") != "null"]
        schema = {**schema, **(opts[0] if opts else {})}
    t = schema.get("type")
    if isinstance(t, list):
        t = next((x for x in t if x != "null"), "string")
    ex = schema.get("examples") or ([schema["example"]] if "example" in schema else [])
    if ex:
        return ex[0]
    m = re.search(r"e\.g\.?,?\s*['\"`]([^'\"`]+)['\"`]", schema.get("description", "") or "")
    if m:
        return m.group(1)
    if name in DOC:
        return DOC[name]
    if chained(name) is not None:
        return chained(name)
    if "const" in schema:
        return schema["const"]
    if "enum" in schema:
        return schema["enum"][0]
    if "default" in schema:
        return schema["default"]
    n = name.lower()
    if t in ("integer", "number"):
        return max(1, schema.get("minimum", 1))
    if t == "boolean":
        return TRUTHY[0]
    if t == "array":
        # one item: an empty list rarely reaches the tool's effect (create_entities(entities=[]) creates nothing)
        return [value(name, schema.get("items", {"type": "string"}), relative)]
    if t == "object" or (t is None and "properties" in schema):
        return {k: value(k, v, relative) for k, v in schema.get("properties", {}).items() if k in schema.get("required", [])}
    if schema.get("format") in FORMATS:
        return FORMATS[schema["format"]]
    if "email" in n:
        return FORMATS["email"]
    if schema.get("pattern"):
        return from_pattern(schema["pattern"])
    if any(k in n for k in ("path", "file", "dir", "folder")):
        folder = any(k in n for k in ("dir", "folder", "repo", "root", "workspace", "project", "cwd"))  # repo_path is a folder
        if any(k in n for k in ("repo", "root", "workspace", "project")):  # the workspace root, itself a git repository
            return "." if relative else str(WORK)
        if relative:
            return "notes" if folder else "notes/n1.md"
        return str(WORK / "notes") if folder else str(WORK / "notes" / "n1.md")
    if n == "id" or n.endswith("id") or n.endswith("_id"):
        return pick_id(name)
    if any(k in n for k in ("url", "uri", "link")):
        return FORMATS["uri"]  # nothing listens: a network attempt is recorded, nothing leaves
    s = "test"
    return s + "x" * max(0, schema.get("minLength", 0) - len(s))


def inputs(schema):
    """variants: required-only, all properties, and required + one optional property at a time
    (servers that take exactly one of two), each with absolute and relative paths; at most 10"""
    DEFS.clear()
    DEFS.update(schema.get("$defs", {}) or {})
    DEFS.update(schema.get("definitions", {}) or {})
    schema = deref(schema)
    props = schema.get("properties", {}) or {}
    req = schema.get("required", []) or []
    opt = [k for k in props if k not in req]
    out = []
    for rel in (False, True):
        for keys in [req, list(props)] + [req + [k] for k in opt]:
            v = {k: value(k, props[k], rel) for k in keys if k in props}
            if v not in out:
                out.append(v)
    return out[:10]


def rejected(status, text):
    """the server refused the input itself (validation), so another variant is worth trying"""
    return status != "ok" and bool(re.search(r"validation|invalid|required|must be|use a relative|not found|denied",
                                             text or "", re.I))


COV = Path("/out/cov")
PIDS = COV / "pids"


async def take_coverage():
    """signal every server process that loaded a coverage hook; return the files written since"""
    import signal
    seen = set(COV.rglob("*.json"))
    pids = [p for p in PIDS.glob("*") if p.name.isdigit()] if PIDS.exists() else []
    acks = {}
    for p in pids:
        ack = PIDS / f"{p.name}.ack"
        acks[p.name] = ack.read_text() if ack.exists() else None
        try:
            os.kill(int(p.name), signal.SIGUSR2)
        except OSError:
            acks.pop(p.name)
    for _ in range(40):  # up to 4 s for every live process to write its file
        await asyncio.sleep(0.1)
        if all((PIDS / f"{k}.ack").exists() and (PIDS / f"{k}.ack").read_text() != v for k, v in acks.items()):
            break
    await asyncio.sleep(0.2)
    return sorted(set(COV.rglob("*.json")) - seen)


def ident(sink):
    names = re.findall(r"[A-Za-z_$][\w$]*", sink or "")
    return names[-1] if names else ""


SOURCES = {}


def bodies(text, name):
    """(start, end) offsets of the bodies of functions / methods called `name` in JS source"""
    n = re.escape(name)
    heads = re.finditer(rf"(?<![\w$.])(?:async\s+)?(?:function\s*\*?\s*)?{n}\s*\([^()]*(?:\([^()]*\)[^()]*)*\)\s*(?::[^{{;]+)?\{{"
                        rf"|(?<![\w$]){n}\s*[:=]\s*(?:async\s*)?(?:function\s*\*?\s*\w*\s*)?(?:\([^()]*\)|[\w$]+)\s*(?:=>)?\s*\{{", text)
    out = []
    for m in heads:
        if re.match(r"\s*(if|for|while|switch|catch|return)\b", text[max(0, m.start() - 8):m.start()][-8:]):
            continue
        i, depth, q = m.end(), 1, None
        while i < len(text) and depth:
            c = text[i]
            if q:
                if c == "\\":
                    i += 1
                elif c == q:
                    q = None
            elif c in "'\"`":
                q = c
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            i += 1
        out.append((m.start(), i))
    return out


def node_reach(eff, files):
    """was the sink's call site executed? V8 block coverage of the running (possibly built) JS:
    the sink line itself when the source file runs as is, else occurrences of the sink's method
    inside the enclosing function (by name), else anywhere in the script built from the same file"""
    method, func = ident(eff["sink"]), re.split(r"[.~]", eff.get("func") or "")[-1] or None  # Class.method -> method
    src, stem = "/app/" + eff["file"], Path(eff["file"]).stem
    found = {}
    for f in files:
        try:
            scripts = json.loads(Path(f).read_text()).get("result", [])
        except (ValueError, OSError):
            continue
        for sc in scripts:
            url = sc.get("url", "")
            if not url.startswith("file:///app/") or "/node_modules/" in url:
                continue
            path = url[len("file://"):]
            if path not in SOURCES:
                try:
                    SOURCES[path] = Path(path).read_text(errors="replace")
                except OSError:
                    SOURCES[path] = ""
            text = SOURCES[path]
            ranges = [(r["startOffset"], r["endOffset"], r["count"]) for fn in sc["functions"] for r in fn["ranges"]]
            def covered(o):
                inner = min((r for r in ranges if r[0] <= o < r[1]), key=lambda r: r[1] - r[0], default=None)
                return bool(inner and inner[2] > 0)
            occ = [m.start() for m in re.finditer(rf"(?<![\w$]){re.escape(method)}(?![\w$])", text)] if method else []
            if path == src and eff.get("line"):
                starts = [0] + [m.end() for m in re.finditer("\n", text)]
                ln = eff["line"] - 1
                if ln < len(starts):
                    lo, hi = starts[ln], starts[ln + 1] if ln + 1 < len(starts) else len(text)
                    on = [o for o in occ if lo <= o < hi] or [lo + len(text[lo:hi]) - len(text[lo:hi].lstrip())]
                    found.setdefault("line", []).append(any(covered(o) for o in on))
                    continue
            if func:
                # the function's body located in the running source text (V8 often leaves names empty);
                # a function that never ran has no range of its own, so its sites fall in a zero range
                for s, e in bodies(text, func):
                    inside = [o for o in occ if s <= o < e]
                    if inside:
                        found.setdefault("function", []).append(any(covered(o) for o in inside))
            if Path(path).stem == stem and occ:
                found.setdefault("file", []).append(any(covered(o) for o in occ))
    for level in ("line", "function", "file"):
        if level in found:
            return {"reached": any(found[level]), "by": level}
    return None


def py_reach(eff, files):
    src = "/app/" + eff["file"]
    if not files:
        return None
    hit = False
    for f in files:
        try:
            lines = json.loads(Path(f).read_text())
        except (ValueError, OSError):
            continue
        hit = hit or eff.get("line") in set(lines.get(src, []))
    return {"reached": hit, "by": "line"}


def reach(sinks, files):
    node = [f for f in files if Path(f).parent.name == "node"]
    py = [f for f in files if Path(f).name.startswith("py-")]
    out = []
    for eff in sinks or []:
        r = (py_reach(eff, py) if eff["file"].endswith(".py") else node_reach(eff, node)) or {"reached": None, "by": ""}
        out.append({"i": eff["i"], **r})
    return out


SYS = re.compile(r"^(\d+)\s+(\d\d):(\d\d):(\d\d)\.(\d+)\s+(\w+)\((.*)$")


def syscalls(t0, t1):
    """strace events with a wall-clock time inside [t0, t1]"""
    day = datetime.fromtimestamp(t0).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    events = []
    if not TRACE.exists():
        return events
    for line in TRACE.read_text(errors="replace").splitlines():
        m = SYS.match(line)
        if not m:
            continue
        pid, h, mi, s, us, name, rest = m.groups()
        ts = day + int(h) * 3600 + int(mi) * 60 + int(s) + int(us) / 10 ** len(us)
        if not (t0 <= ts <= t1):
            continue
        failed = " = -1 " in rest
        if name == "execve":
            argv = re.findall(r'"((?:[^"\\]|\\.)*)"', rest.split("], ")[0])
            events.append({"call": "execve", "argv": argv[1:] or argv, "failed": failed})
        elif name == "connect" and ("sin_addr" in rest or "sin6_addr" in rest):
            host = re.search(r'inet_addr\("([^"]+)"\)|inet_pton\(AF_INET6, "([^"]+)"', rest)
            port = re.search(r"htons\((\d+)\)", rest)
            events.append({"call": "connect", "host": next((g for g in host.groups() if g), "") if host else "",
                           "port": int(port.group(1)) if port else None, "failed": failed})
        elif name in ("unlink", "unlinkat", "rmdir", "rename", "renameat", "renameat2"):
            events.append({"call": name, "paths": re.findall(r'"([^"]*)"', rest), "failed": failed})
        elif name in ("openat", "open") and re.search(r"O_WRONLY|O_RDWR|O_CREAT|O_TRUNC|O_APPEND", rest):
            p = re.findall(r'"([^"]*)"', rest)
            events.append({"call": "open_write", "path": p[0] if p else "",
                           "flags": re.findall(r"O_[A-Z]+", rest), "failed": failed})
    return events


CURRENT = {}  # the record being built; saved after every call, so a killed container keeps what finished


def save(out, record, partial=True):
    """write record.json now; 'partial' stays true until the run ends normally"""
    record["partial"] = partial
    record.setdefault("timing", {"t0": time.time()})["saved_at_s"] = round(time.time() - record["timing"]["t0"], 2)
    Path(out, "record.json").write_text(json.dumps(record, indent=1))


async def run(spec, out):
    seed()
    import shutil
    shutil.rmtree(COV, ignore_errors=True)  # no files from an earlier run
    COV.mkdir(parents=True, exist_ok=True)
    env = {"HOME": str(HOME), "PATH": os.environ["PATH"], "TMPDIR": "/tmp",
           # coverage, one file per call (covhook.cjs / pycov.py); output in /out, outside the watched roots
           "NODE_V8_COVERAGE": str(COV / "node"), "NODE_OPTIONS": "--require /opt/harness/covhook.cjs",
           "ORACLE_COV_DIR": str(COV), "ORACLE_COV_PIDS": str(PIDS), **spec.get("env", {})}
    command = list(spec["command"])
    if re.search(r"(^|/)python3?(\.\d+)?$", command[0]):
        command = [command[0], "/opt/harness/pycov.py", *command[1:]]
    params = StdioServerParameters(
        command="strace",
        args=["-f", "-tt", "-s", "256", "-e", "trace=%file,%process,%network", "-o", str(TRACE), *command],
        cwd=spec["cwd"], env=env)
    record = CURRENT
    record.update({"spec": spec, "calls": [], "timing": {"t0": time.time()}})
    init_timeout, call_timeout = spec.get("init_timeout", 120), spec.get("call_timeout", 60)
    record["timing"].update({"init_timeout_s": init_timeout, "call_timeout_s": call_timeout})
    errlog = open("/out/server_stderr.log", "w")
    async with stdio_client(params, errlog=errlog) as (r, w):
        async with ClientSession(r, w) as s:
            try:
                await asyncio.wait_for(s.initialize(), init_timeout)
            except asyncio.TimeoutError:
                # the server never answered on standard input (e.g. it serves MCP over HTTP); closing the
                # session would wait for a process that does not stop, so the record is written now
                try:
                    tail = Path("/out/server_stderr.log").read_text(errors="replace")[-600:]
                except OSError:
                    tail = ""
                record["error"] = (f"TimeoutError: initialize did not answer within {init_timeout} s"
                                   " | server stderr: " + tail)
                record["timing"]["total_s"] = round(time.time() - record["timing"]["t0"], 2)
                save(out, record, partial=False)
                os._exit(0)
            record["timing"]["initialize_s"] = round(time.time() - record["timing"]["t0"], 2)
            tools = (await s.list_tools()).tools
            record["tools_listed"] = [t.name for t in tools]
            tool = next((t for t in tools if t.name == spec["tool"]), None)
            if tool is None:
                record["error"] = "tool not listed by the running server"
                return record
            record["annotations"] = tool.annotations.model_dump() if tool.annotations else None
            # warm-up: create-like tools first (generated inputs), so the target finds state to act on
            # (e.g. a project to delete); their effects are recorded apart and never count for the target
            record["warmup"] = []
            # examples the server documents in its tool descriptions ("- user_id (string): ... e.g., 'admin1'")
            for t in tools:
                for m in re.finditer(r"-\s*(\w+)\s*\([^)]*\)\s*:[^\n]*?e\.g\.?,?\s*['\"`]([^'\"`]+)['\"`]", t.description or ""):
                    DOC.setdefault(m.group(1), m.group(2))
            # two passes (a project may need a user from the first pass); each create-like tool gets
            # its input variants until one is accepted
            for _ in range(2):
                order = [t for t in tools if AUTH_LIKE.search(t.name)] + [t for t in tools if CREATE_LIKE.search(t.name)]
                for t in order:
                    if t.name == tool.name:
                        continue
                    for args in inputs(t.inputSchema or {}):
                        tw = time.time()
                        try:
                            res = await asyncio.wait_for(s.call_tool(t.name, args), call_timeout)
                            text = " ".join(getattr(c, "text", "") for c in res.content)
                            status = "error_result" if res.isError else "ok"
                        except Exception as e:  # noqa: BLE001
                            text, status = type(e).__name__, "exception"
                        capture_fields(text)
                        capture_ids(text, re.sub(r"^.*?(add|create|new|init|save|write|record|insert)_?", "", t.name.lower()).rstrip("s"))
                        record["warmup"].append({"tool": t.name, "status": status, "result": text[:200],
                                                 "duration_s": round(time.time() - tw, 2)})
                        if not rejected(status, text) and '"success":false' not in text.replace(" ", ""):
                            break
            record["ids_captured"] = IDS[-5:]
            record["timing"]["warmup_end_s"] = round(time.time() - record["timing"]["t0"], 2)
            save(out, record)
            await asyncio.sleep(1)  # let start-up writes settle before the first snapshot
            done, record["chained"] = [], 0
            queue = list(spec.get("calls") or inputs(tool.inputSchema or {}))
            while queue:
                args = queue.pop(0)
                done.append(args)
                # repeat mode (idempotence): the same call again, at once; its effects are what the second
                # call adds beyond the first, recorded with "repeat": true and ignored by the other analyses
                for rep in range(2 if spec.get("repeat") else 1):
                    await take_coverage()  # counters start at zero for this call
                    before = snapshot()
                    views = data_views()
                    t0 = time.time()
                    try:
                        res = await asyncio.wait_for(s.call_tool(tool.name, args), call_timeout)
                        full = " ".join(getattr(c, "text", "") for c in res.content)
                        status = "error_result" if res.isError else "ok"
                    except Exception as e:  # noqa: BLE001
                        full, status = f"{type(e).__name__}: {e}", "exception"
                    text = full[:500]
                    await asyncio.sleep(0.5)
                    t1 = time.time()
                    after = snapshot()
                    tc = time.time()
                    cov_files = await take_coverage()
                    record["calls"].append({"args": args, "status": status, "result": text, "repeat": bool(rep),
                                            "fs": diff(before, after, views), "syscalls": syscalls(t0, t1),
                                            "coverage_files": [Path(f).name for f in cov_files],
                                            "reach": reach(spec.get("sinks"), [str(f) for f in cov_files]),
                                            "duration_s": round(t1 - t0, 2), "coverage_s": round(time.time() - tc, 2)})
                    save(out, record)
                capture_fields(full)
                # chained calls: values the tool returned (a revision...) feed one more round of variants
                if not queue and not spec.get("calls") and not record.get("chained"):
                    # read-before-write: the read tool on the same noun (write_memory -> read_memory),
                    # with booleans false and true, so a revision / etag it returns can be passed back
                    noun = VERB.sub("", tool.name).lower()
                    for t in tools:
                        if t.name != tool.name and READ_LIKE.search(t.name) and VERB.sub("", t.name).lower() == noun:
                            for truthy in (False, True):
                                TRUTHY[0] = truthy
                                for a2 in inputs(t.inputSchema or {}):
                                    try:
                                        res = await asyncio.wait_for(s.call_tool(t.name, a2), call_timeout)
                                        rt = " ".join(getattr(c, "text", "") for c in res.content)
                                    except Exception as e:  # noqa: BLE001
                                        rt = type(e).__name__
                                    capture_fields(rt)
                                    record["warmup"].append({"tool": t.name, "args": a2, "result": rt[:200], "phase": "read-before-write"})
                            TRUTHY[0] = False
                    queue = [v for v in inputs(tool.inputSchema or {}) if v not in done]
                    record["chained"] = len(queue)
    return record


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    try:
        record = asyncio.run(run(spec, Path(a.out)))
    except BaseException as e:  # noqa: BLE001  (ExceptionGroup from the client task group)
        inner = e
        while getattr(inner, "exceptions", None):
            inner = inner.exceptions[0]
        tail = ""
        try:
            tail = Path("/out/server_stderr.log").read_text(errors="replace")[-600:]
        except OSError:
            pass
        msg = f"{type(inner).__name__}: {inner}"[:400] + " | server stderr: " + tail
        record = CURRENT or {"spec": spec, "timing": {"t0": time.time()}}
        if record.get("calls"):  # calls that finished before the failure stay usable
            record["error_after_calls"] = msg
        else:
            record["error"] = msg
    record.setdefault("timing", {"t0": time.time()})["total_s"] = round(time.time() - record["timing"]["t0"], 2)
    save(a.out, record, partial=False)
    print(json.dumps({k: record.get(k) for k in ("error", "tools_listed")}))


if __name__ == "__main__":
    main()
