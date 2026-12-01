"""Run the execution oracle for the servers in oracle/servers.json.

Per server:
  1. build: copy the repo (oracle/work/<key>/src, read-only mount) into a container, install and
     build WITH network, and commit the result as image oracle-<key>
  2. run:   the harness in a fresh container from that image, WITHOUT network
     (--network none), with ptrace allowed for strace; output in oracle/out/<key>/record.json

A server whose build fails is recorded and skipped; that is a feasibility result, not an error.

Usage: python oracle/run.py [--only sample_400:29 ...] [--rebuild]
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "mcp-oracle:0.1"


def sh(args, timeout):
    """run a command; a hang past `timeout` is a result (code 124), not a crash of the whole batch"""
    try:
        p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"") + (e.stderr or b"")
        out = out.decode("utf-8", "replace") if isinstance(out, bytes) else out
        return 124, (out + f"\nORACLE_TIMEOUT after {timeout}s")[-3000:]
    return p.returncode, (p.stdout + p.stderr)[-3000:]


def image_of(key):
    return "oracle-" + re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-")


def build(s, key, rebuild):
    img = image_of(key)
    if not rebuild and sh(["docker", "image", "inspect", img], 30)[0] == 0:
        return img, "cached"
    name = img + "-build"
    sh(["docker", "rm", "-f", name], 60)
    src = str(HERE / "work" / key / "src")
    date = (HERE / "work" / key / "date.txt").read_text().strip()  # dependencies as of the pinned commit
    install = s["install"].replace("{date}", date)
    code, log = sh(["docker", "run", "--name", name, "-v", f"{src}:/src:ro", BASE, "bash", "-lc",
                    f"cp -a /src/. /app && cd /app && ({install})"], 1800)
    if code:
        sh(["docker", "rm", "-f", name], 60)
        return None, log
    sh(["docker", "commit", name, img], 600)
    sh(["docker", "rm", "-f", name], 60)
    return img, "built"


ROOT = HERE.parent
SCANS = {"v1": ROOT / "data" / "results" / "scan", "v2": ROOT / "data" / "results" / "scan_v2"}


def sinks(key, tool):
    """the detector's effects for the tool (v1 and v2, same pinned commit), one entry per call site,
    with the function that contains the call site (last callee on the effect's path)"""
    out, seen = [], {}
    for ver, d in SCANS.items():
        f = d / f"{key}.jsonl"
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r.get("tool") != tool:
                continue
            for e in r.get("effects", []):
                k = (e.get("category"), e.get("sink"), e.get("file"), e.get("line"), e.get("mode"), e.get("kind"))
                if k in seen:
                    out[seen[k]]["versions"].append(ver)
                    continue
                path = e.get("path") or []
                seen[k] = len(out)
                out.append({"i": len(out), "category": e.get("category"), "sink": e.get("sink"), "file": e.get("file") or r["file"],
                            "line": e.get("line"), "mode": e.get("mode"), "kind": e.get("kind"),
                            "func": path[-1].split(":")[1] if path and path[-1].count(":") >= 2 else None,
                            "versions": [ver]})
    return out


def run(s, key, img):
    out = HERE / "out" / key
    out.mkdir(parents=True, exist_ok=True)
    spec = {k: s[k] for k in ("command", "cwd", "tool") if k in s} | {"env": s.get("env", {}), "calls": s.get("calls"),
                                                                     "sinks": sinks(key, s["tool"])}
    (out / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
    code, log = sh(["docker", "run", "--rm", "--network", "none", "--cap-add", "SYS_PTRACE",
                    "--security-opt", "seccomp=unconfined", "-v", f"{out}:/out", "-v", f"{out / 'spec.json'}:/spec.json:ro",
                    "-v", f"{HERE / 'harness.py'}:/opt/harness/harness.py:ro",
                    "-v", f"{HERE / 'covhook.cjs'}:/opt/harness/covhook.cjs:ro",
                    "-v", f"{HERE / 'pycov.py'}:/opt/harness/pycov.py:ro",
                    img, "/opt/harness/bin/python", "/opt/harness/harness.py", "--spec", "/spec.json", "--out", "/out"], 900)
    return code, log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--rebuild", action="store_true")
    a = ap.parse_args()
    servers = json.loads((HERE / "servers.json").read_text(encoding="utf-8"))
    status = []
    for s in servers:
        if a.only and s["id"] not in a.only:
            continue
        key = s["repo"].replace("/", "__")
        if s.get("skip"):
            status.append({"id": s["id"], "repo": s["repo"], "stage": "skipped", "detail": s["skip"]})
            continue
        img, log = build(s, key, a.rebuild)
        if not img:
            status.append({"id": s["id"], "repo": s["repo"], "stage": "build_failed", "detail": log[-600:]})
            print(s["id"], "build failed")
            continue
        code, log = run(s, key, img)
        rec = HERE / "out" / key / "record.json"
        ok = rec.exists() and "error" not in json.loads(rec.read_text(encoding="utf-8"))
        status.append({"id": s["id"], "repo": s["repo"], "stage": "ran" if ok else "run_failed", "detail": log[-600:]})
        print(s["id"], "ran" if ok else "run failed", log.strip().splitlines()[-1][:200] if log.strip() else "")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "status.json").write_text(json.dumps(status, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
