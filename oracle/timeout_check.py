"""Sensitivity of the oracle results to its time limits.

Reruns, with longer limits and the instrumented harness (a record saved after every call, per-phase
timing), the tools whose run ended at a limit in the batch:
  start-up    the MCP initialize handshake hit 120 s      -> rerun with 240 s
  container   the harness was killed at the 600 s limit   -> rerun with 1,800 s
Each tool runs with the command and environment that the batch last used for it. Results go to
oracle/timeout_check/ (status.jsonl, out/...) and a comparison table to oracle/timeout_check/report.md.

Usage: python oracle/timeout_check.py [run|report]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batch as Bt  # noqa: E402
import run as R  # noqa: E402

OUT = HERE / "timeout_check"
CASES = [  # repo, tools, limit that was hit, new setting
    ("dipseth/google_workspace_fastmcp2", ["draft_gmail_message", "start_google_auth"], "start-up 120 s", {"init": 240}),
    ("wcnoname5/spotify-ai-analytics", ["sync_history"], "start-up 120 s", {"init": 240}),
    ("WeatherPal-AI/MCP-handle", ["gmail_read_email", "firecrawl_scrape", "monday_get_board_items_by_name"],
     "container 600 s", {"container": 1800}),
]


def last_status(repo, tool):
    rows = [json.loads(x) for x in open(HERE / "batch" / "status.jsonl", encoding="utf-8")]
    return next((r for r in reversed(rows) if r["repo"] == repo and r.get("tool") == tool), None)


def run():
    Bt.B = OUT
    OUT.mkdir(exist_ok=True)
    for repo, tools, hit, new in CASES:
        key = repo.replace("/", "__")
        spec = json.loads((HERE / "batch" / "out" / key / "inferred.json").read_text(encoding="utf-8"))
        img, log = Bt.build(spec, key)
        if not img:
            Bt.log({"repo": repo, "stage": "build_failed", "detail": log[-400:]})
            continue
        Bt.INIT_TIMEOUT = new.get("init", 120)
        Bt.CONTAINER_TIMEOUT = new.get("container", 600)
        for tool in tools:
            prev = last_status(repo, tool) or {}
            cmd = prev.get("command") or spec["command"]
            env = dict(spec["env"]) | {n: Bt.env_value(n) for n in prev.get("env_added", [])}
            stage, detail = Bt.run_tool(spec, key, tool, img, cmd, env)
            Bt.log({"repo": repo, "tool": tool, "stage": stage, "detail": detail, "command": cmd,
                    "limit_hit_before": hit, "init_timeout": Bt.INIT_TIMEOUT, "container_timeout": Bt.CONTAINER_TIMEOUT,
                    "stage_before": prev.get("stage")})
        R.sh(["docker", "rmi", "-f", img], 300)
    report()


def report():
    rows = [json.loads(x) for x in open(OUT / "status.jsonl", encoding="utf-8")] if (OUT / "status.jsonl").exists() else []
    lines = ["# Time-limit sensitivity", "",
             "| repository | tool | limit hit before | before | after (new limit) | container s | initialize s | calls (ok) | max call s | detail |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if not r.get("tool"):
            continue
        rec_p = OUT / "out" / r["repo"].replace("/", "__") / Bt.safe(r["tool"]) / "record.json"
        rec = json.loads(rec_p.read_text(encoding="utf-8")) if rec_p.exists() else {}
        calls = rec.get("calls", [])
        tm = rec.get("timing", {})
        new = f"init {r['init_timeout']} s" if r["limit_hit_before"].startswith("start") else f"container {r['container_timeout']} s"
        lines.append(f"| {r['repo']} | {r['tool']} | {r['limit_hit_before']} | {r.get('stage_before')} | {r['stage']} ({new}) | "
                     f"{r.get('container_s', '')} | {tm.get('initialize_s', '')} | {len(calls)} ({sum(c['status'] == 'ok' for c in calls)}) | "
                     f"{max((c.get('duration_s', 0) for c in calls), default='')} | {(r.get('detail') or '')[:90].replace('|', '/')} |")
    (OUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    {"run": run, "report": report}[sys.argv[1] if len(sys.argv) > 1 else "run"]()
