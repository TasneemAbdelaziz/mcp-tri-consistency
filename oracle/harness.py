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


def diff(a, b):
    return {"created": sorted(set(b) - set(a)),
            "deleted": sorted(set(a) - set(b)),
            "modified": sorted(p for p in set(a) & set(b) if a[p] != b[p])}


def value(name, schema):
    """one input value from a JSON schema property, by type and name"""
    t = schema.get("type")
    if isinstance(t, list):
        t = next((x for x in t if x != "null"), "string")
    if "enum" in schema:
        return schema["enum"][0]
    if "default" in schema:
        return schema["default"]
    n = name.lower()
    if t == "integer" or t == "number":
        return 1
    if t == "boolean":
        return False
    if t == "array":
        return [value(name, schema.get("items", {"type": "string"}))] if schema.get("minItems") else []
    if t == "object":
        return {k: value(k, v) for k, v in schema.get("properties", {}).items() if k in schema.get("required", [])}
    if any(k in n for k in ("path", "file", "dir", "folder")):
        return str(WORK / "notes" / "n1.md") if "dir" not in n and "folder" not in n else str(WORK / "notes")
    if n in ("id", "project_id", "projectid") or n.endswith("id"):
        return "1"
    if any(k in n for k in ("url", "uri", "link")):
        return "http://127.0.0.1:9/"  # nothing listens: a network attempt is recorded, nothing leaves
    return "test"


def inputs(schema):
    """required properties only, then all properties: two calls per tool"""
    props = schema.get("properties", {}) or {}
    req = schema.get("required", []) or []
    a = {k: value(k, v) for k, v in props.items() if k in req}
    b = {k: value(k, v) for k, v in props.items()}
    return [a] if a == b else [a, b]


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
            await asyncio.sleep(1)  # let start-up writes settle before the first snapshot
            for args in spec.get("calls") or inputs(tool.inputSchema or {}):
                before = snapshot()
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
                                        "fs": diff(before, snapshot()), "syscalls": syscalls(t0, t1)})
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
