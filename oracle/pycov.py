"""Run a Python MCP server under coverage.py; SIGUSR2 writes the lines executed since the last
signal (per file) to $ORACLE_COV_DIR/py-<pid>-<n>.json and starts counting again, so the harness
gets one coverage file per tool call.

Usage: <server python> /opt/harness/pycov.py script.py [args]   (or  -m module [args], or --call pkg.mod:func)
coverage is imported from the harness venv; the server's own packages come first on sys.path.
"""
import glob
import json
import os
import runpy
import signal
import sys

sys.path += glob.glob("/opt/harness/lib/python3*/site-packages")
import coverage  # noqa: E402

out = os.environ.get("ORACLE_COV_DIR", "/out/cov")
pids = os.environ.get("ORACLE_COV_PIDS", out + "/pids")
os.makedirs(pids, exist_ok=True)
open(f"{pids}/{os.getpid()}", "w").write("python")
cov = coverage.Coverage(data_file=f"{out}/.coverage-{os.getpid()}", branch=False, config_file=False)
n = [0]


def flush(*_):
    cov.stop()
    data = cov.get_data()
    lines = {f: sorted(data.lines(f) or []) for f in data.measured_files() if f.startswith("/app/")}
    n[0] += 1
    with open(f"{out}/py-{os.getpid()}-{n[0]}.json", "w") as f:
        json.dump(lines, f)
    cov.erase()
    cov.start()
    open(f"{pids}/{os.getpid()}.ack", "w").write(str(n[0]))


signal.signal(signal.SIGUSR2, flush)
sys.argv = sys.argv[1:]
cov.start()
if sys.argv[0] == "--call":  # a console-script entry point, "package.module:function"
    import importlib
    mod, _, fn = sys.argv[1].partition(":")
    sys.argv = [mod] + sys.argv[2:]
    obj = importlib.import_module(mod)
    for part in (fn or "main").split("."):
        obj = getattr(obj, part)
    res = obj()
    if asyncio_ := sys.modules.get("asyncio"):
        if asyncio_.iscoroutine(res):
            asyncio_.run(res)
elif sys.argv[0] == "-m":
    sys.argv = sys.argv[1:]
    runpy.run_module(sys.argv[0], run_name="__main__", alter_sys=True)
else:
    sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
    runpy.run_path(sys.argv[0], run_name="__main__")
