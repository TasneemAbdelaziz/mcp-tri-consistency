"""Try the remote census on ONE server: connect anonymously, call tools/list, print each tool and its annotations.
Uses the same code as scripts/census.py (inspect_target). It never calls a tool.

Usage:
  python scripts/census_one.py NAME_IN_REGISTRY          e.g. io.github.gustavoatar/remodeleriq
  python scripts/census_one.py --url URL [--sse]         any remote MCP endpoint
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import census as C  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def target_from_registry(name):
    for it in json.load(open(ROOT / "data/raw/census_v2/registry_snapshot.json", encoding="utf-8")):
        s = it["server"]
        if s["name"] == name and s.get("remotes"):
            r = C._pick_remote(s["remotes"]) or s["remotes"][0]
            return C.Target(s["name"], s.get("version", ""), r["type"], r["url"], C._remote_requires_auth(r))
    sys.exit(f"{name}: not in the registry snapshot, or it has no remote endpoint")


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "--url":
        t = C.Target(a[1], "", "sse" if "--sse" in a else "streamable-http", a[1], False)
    else:
        t = target_from_registry(a[0])
    print(f"server: {t.name}\nendpoint: {t.url} ({t.transport})\nsending anonymous initialize + tools/list ...\n")
    res = asyncio.run(C.inspect_target(t, timeout=20))
    if not res.ok:
        print(f"failed: {res.failure_reason} {res.detail or ''}")
        return
    print(f"{len(res.tools)} tools\n")
    for r in res.tools:
        hints = ", ".join(f"{k}={v}" for k, v in r.annotations.items())
        print(f"- {r.tool_name}\n    {(r.description or '').strip()[:200]}\n    {hints}")


if __name__ == "__main__":
    main()
