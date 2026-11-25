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
SKIP = {"node_modules", "__pycache__", ".npm", ".cache", ".venv", "venv"}
TRACE = Path("/out/trace.log")


def seed():
    """a small, fixed workspace that path-like inputs point into"""
    for d in (WORK / "notes", WORK / "data", HOME):
        d.mkdir(parents=True, exist_ok=True)
    (WORK / "notes" / "n1.md").write_text("# note one\nhello\n")
    (WORK / "data" / "items.json").write_text('[{"id": "1", "name": "first"}]\n')
    (WORK / "a.txt").write_text("alpha\n")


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


def records(path):
    """record-level view of a data file: JSON -> {pointer: canonical json}, SQLite -> {table/rowid: row}"""
    p = Path(path)
    try:
        if p.suffix == ".json" and p.stat().st_size <= 2_000_000:
            out = {}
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
            walk(json.loads(p.read_text()), "")
            return out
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
    for p in out["modified"]:
        before = (views or {}).get(p)
        after = records(p)
        if before is not None and after is not None:
            out["records"][p] = record_diff(before, after)
    return out


def data_views():
    """record views of every data file under the watched roots, before a call"""
    out = {}
    for root in ROOTS:
        if not root.exists():
            continue
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP]
            for f in files:
                v = records(Path(dirpath) / f) if f.endswith((".json", ".db", ".sqlite", ".sqlite3")) else None
                if v is not None:
                    out[str(Path(dirpath) / f)] = v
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


def value(name, schema, relative=False):
    """one input value from a JSON schema property, by type, format, pattern and name"""
    if "anyOf" in schema or "oneOf" in schema:
        opts = [o for o in schema.get("anyOf", schema.get("oneOf", [])) if o.get("type") != "null"]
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
        return False
    if t == "array":
        return [value(name, schema.get("items", {"type": "string"}), relative)] if schema.get("minItems") else []
    if t == "object":
        return {k: value(k, v, relative) for k, v in schema.get("properties", {}).items() if k in schema.get("required", [])}
    if schema.get("format") in FORMATS:
        return FORMATS[schema["format"]]
    if "email" in n:
        return FORMATS["email"]
    if schema.get("pattern"):
        return from_pattern(schema["pattern"])
    if any(k in n for k in ("path", "file", "dir", "folder")):
        folder = "dir" in n or "folder" in n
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
    """variants: required-only and all properties, each with absolute and relative paths"""
    props = schema.get("properties", {}) or {}
    req = schema.get("required", []) or []
    out = []
    for rel in (False, True):
        for keys in (req, list(props)):
            v = {k: value(k, props[k], rel) for k in keys if k in props}
            if v not in out:
                out.append(v)
    return out


def rejected(status, text):
    """the server refused the input itself (validation), so another variant is worth trying"""
    return status != "ok" and bool(re.search(r"validation|invalid|required|must be|use a relative|not found|denied",
                                             text or "", re.I))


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


async def run(spec, out):
    seed()
    env = {"HOME": str(HOME), "PATH": os.environ["PATH"], "TMPDIR": "/tmp", **spec.get("env", {})}
    params = StdioServerParameters(
        command="strace",
        args=["-f", "-tt", "-s", "256", "-e", "trace=%file,%process,%network", "-o", str(TRACE), *spec["command"]],
        cwd=spec["cwd"], env=env)
    record = {"spec": spec, "calls": []}
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await asyncio.wait_for(s.initialize(), 120)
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
                        try:
                            res = await asyncio.wait_for(s.call_tool(t.name, args), 60)
                            text = " ".join(getattr(c, "text", "") for c in res.content)
                            status = "error_result" if res.isError else "ok"
                        except Exception as e:  # noqa: BLE001
                            text, status = type(e).__name__, "exception"
                        capture_ids(text, re.sub(r"^.*?(add|create|new|init|save|write|record|insert)_?", "", t.name.lower()).rstrip("s"))
                        record["warmup"].append({"tool": t.name, "status": status, "result": text[:200]})
                        if not rejected(status, text) and '"success":false' not in text.replace(" ", ""):
                            break
            record["ids_captured"] = IDS[-5:]
            await asyncio.sleep(1)  # let start-up writes settle before the first snapshot
            for args in spec.get("calls") or inputs(tool.inputSchema or {}):
                before = snapshot()
                views = data_views()
                t0 = time.time()
                try:
                    res = await asyncio.wait_for(s.call_tool(tool.name, args), 60)
                    text = " ".join(getattr(c, "text", "") for c in res.content)[:500]
                    status = "error_result" if res.isError else "ok"
                except Exception as e:  # noqa: BLE001
                    text, status = f"{type(e).__name__}: {e}"[:500], "exception"
                await asyncio.sleep(0.5)
                t1 = time.time()
                record["calls"].append({"args": args, "status": status, "result": text,
                                        "fs": diff(before, snapshot(), views), "syscalls": syscalls(t0, t1)})
    return record


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    try:
        record = asyncio.run(run(spec, Path(a.out)))
    except Exception as e:  # noqa: BLE001
        record = {"spec": spec, "error": f"{type(e).__name__}: {e}"[:1000]}
    Path(a.out, "record.json").write_text(json.dumps(record, indent=1))
    print(json.dumps({k: record.get(k) for k in ("error", "tools_listed")}))


if __name__ == "__main__":
    main()
