"""Regression tests for the phase-2 worklist variant: python -m pytest scripts/bottomup_poc"""
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "detector/python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from effects import Analyzer, Repo  # noqa: E402
from effects_v4dev import Worklist, site  # noqa: E402


def write(tmp_path, code, name="server.py"):
    p = tmp_path / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(textwrap.dedent(code), encoding="utf-8")


def wl(tmp_path):
    an = Worklist(Repo(tmp_path))
    return {t["tool"]: t for t in an.analyze(census=True)}, an


def v3(tmp_path, k=3):
    return {t["tool"]: t for t in Analyzer(Repo(tmp_path), k).analyze()}


def rules(t):
    return {v["rule"] for v in t["inconsistencies_lenient"]}


def chain(n, sink="shutil.rmtree(p)"):
    lines = ["import shutil"] + [f"def h{i}(p): h{i + 1}(p)" for i in range(n)] + [f"def h{n}(p): {sink}"]
    return "\n".join(lines) + "\n"


def test_deep_chain_found_without_depth_bound(tmp_path):
    write(tmp_path, chain(8) + '@mcp.tool(annotations={"destructiveHint": False})\ndef clean(p): h0(p)\n')
    tools, an = wl(tmp_path)
    assert rules(tools["clean"]) == {"nondestructive_but_delete"}
    assert not rules(v3(tmp_path)["clean"])  # nine calls deep: beyond k = 3
    assert not an.stats["incomplete"]


def test_same_result_as_v3_with_large_k_on_acyclic_code(tmp_path):
    write(tmp_path, chain(4, 'open(p, "w").write("x")') + chain(2).replace("h", "g") + '''
@mcp.tool(annotations={"readOnlyHint": True})
def a(p):
    h0(p)
    g0(p)
@mcp.tool(annotations={"readOnlyHint": True})
def b(p): return open(p).read()
''')
    tools, _ = wl(tmp_path)
    ref = v3(tmp_path, k=50)
    for name in ("a", "b"):
        assert {site(e) for e in tools[name]["effects"]} == {site(e) for e in ref[name]["effects"]}
        assert rules(tools[name]) == rules(ref[name])


def test_mutual_recursion_terminates_and_propagates(tmp_path):
    write(tmp_path, '''
import os
def f(p, n):
    if n: g(p, n - 1)
def g(p, n):
    f(p, n)
    os.remove(p)
@mcp.tool(annotations={"destructiveHint": False})
def t(p): f(p, 3)
''')
    tools, an = wl(tmp_path)
    assert rules(tools["t"]) == {"nondestructive_but_delete"}
    assert not an.stats["incomplete"]


def test_self_recursion(tmp_path):
    write(tmp_path, '''
import shutil
def walk(p):
    walk(p + "/x")
    shutil.rmtree(p)
@mcp.tool(annotations={"destructiveHint": False})
def t(p): walk(p)
''')
    assert rules(wl(tmp_path)[0]["t"]) == {"nondestructive_but_delete"}


def test_shared_helper_reaches_every_caller(tmp_path):
    write(tmp_path, chain(5) + '''
@mcp.tool(annotations={"destructiveHint": False})
def one(p): h0(p)
@mcp.tool(annotations={"destructiveHint": False})
def two(p): h2(p)
''')
    tools, _ = wl(tmp_path)
    assert rules(tools["one"]) == rules(tools["two"]) == {"nondestructive_but_delete"}


def test_negative_control_reads_only(tmp_path):
    write(tmp_path, chain(6, "return open(p).read()") + '@mcp.tool(annotations={"readOnlyHint": True})\ndef r(p): return h0(p)\n')
    tools, _ = wl(tmp_path)
    assert not rules(tools["r"]) and {e["category"] for e in tools["r"]["effects"]} == {"read"}


def test_nested_helper_in_factory(tmp_path):
    write(tmp_path, '''
import os
def make(mcp):
    def helper(p):
        os.remove(p)
    @mcp.tool(annotations={"destructiveHint": False})
    def t(p):
        helper(p)
''')
    assert rules(wl(tmp_path)[0]["t"]) == {"nondestructive_but_delete"}


def test_parameter_dependent_mode_matches_v3(tmp_path):
    write(tmp_path, '''
def save(p, mode):
    with open(p, mode) as f:
        f.write("x")
def deep1(p, m): deep2(p, m)
def deep2(p, m): save(p, m)
@mcp.tool(annotations={"destructiveHint": False})
def t(p): deep1(p, "a")
''')
    tools, _ = wl(tmp_path)
    ref = v3(tmp_path, k=50)
    assert {site(e) for e in tools["t"]["effects"]} == {site(e) for e in ref["t"]["effects"]}


def test_census_names_untyped_receiver_and_callback(tmp_path):
    write(tmp_path, '''
import asyncio
def make(hub):
    async def invoke(x):
        return await asyncio.to_thread(hub.call, x)
    @mcp.tool(annotations={"readOnlyHint": True})
    async def t(x):
        return await invoke(x)
def other(api):
    api.update(1)
@mcp.tool(annotations={"readOnlyHint": True})
def u(api): other(api)
''')
    _, an = wl(tmp_path)
    reasons = {g[0] for gaps in an.census_calls.values() for g in gaps}
    assert "callback through a known wrapper" in reasons and "receiver: untyped parameter" in reasons


def test_package_under_hyphenated_folder(tmp_path):
    write(tmp_path, "import os\ndef purge(p): os.remove(p)\n", "packages/my-core/my_core/ops.py")
    write(tmp_path, "", "packages/my-core/my_core/__init__.py")
    write(tmp_path, '''
from my_core.ops import purge
@mcp.tool(annotations={"destructiveHint": False})
def t(p): purge(p)
''', "packages/my-mcp/my_mcp/server.py")
    assert rules(wl(tmp_path)[0]["t"]) == {"nondestructive_but_delete"}


def test_census_names_reexport(tmp_path):
    write(tmp_path, "import os\ndef purge(p): os.remove(p)\n", "core/ops.py")
    write(tmp_path, "from core.ops import purge\n", "api/policy.py")
    write(tmp_path, '''
from api.policy import purge
@mcp.tool(annotations={"destructiveHint": False})
def t(p): purge(p)
''', "server.py")
    _, an = wl(tmp_path)
    reasons = {g[0] for gaps in an.census_calls.values() for g in gaps}
    assert "re-export, followable to a repository function" in reasons


def test_census_v2_separates_constructors_and_semaphore(tmp_path):
    write(tmp_path, "class Boom(Exception):\n    pass\n", "core/errors.py")
    write(tmp_path, '''
import asyncio
from core.errors import Boom
def n(): return 3
def f(x):
    s = asyncio.Semaphore(n())
    raise Boom(x)
@mcp.tool(annotations={"readOnlyHint": True})
def t(x): f(x)
''', "server.py")
    _, an = wl(tmp_path)
    reasons = {(g[3], g[0]) for gaps in an.census_calls.values() for g in gaps}
    assert ("Boom", "constructor of a class") in reasons
    assert not any(r == "callback through a known wrapper" for _, r in reasons)
