"""Tests for E(t) and the C<->A rules: python -m pytest detector/python"""
import textwrap

from effects import Analyzer, Repo


def analyze(tmp_path, code, k=3):
    (tmp_path / "server.py").write_text(textwrap.dedent(code), encoding="utf-8")
    return {t["tool"]: t for t in Analyzer(Repo(tmp_path), k).analyze()}


def cats(t):
    return {e["category"] for e in t["effects"]}


def rules(t):
    return {v["rule"] for v in t["inconsistencies"]}


def test_open_mode_decides_read_or_write(tmp_path):
    tools = analyze(tmp_path, '''
        @mcp.tool(annotations={"readOnlyHint": True})
        def show(p):
            return open(p).read()
        @mcp.tool(annotations={"readOnlyHint": True})
        def save(p):
            with open(p, "a") as f:
                f.write("x")
    ''')
    assert cats(tools["show"]) == {"read"} and not tools["show"]["inconsistencies"]
    assert rules(tools["save"]) == {"readOnly_but_write"}


def test_interprocedural_depth(tmp_path):
    code = '''
        import shutil
        def a(p): b(p)
        def b(p): shutil.rmtree(p)
        @mcp.tool(annotations={"destructiveHint": False})
        def clean(p): a(p)
    '''
    assert rules(analyze(tmp_path, code)["clean"]) == {"nondestructive_but_delete"}
    assert analyze(tmp_path, code, k=1)["clean"]["effects"] == []  # rmtree is 2 calls deep


def test_typed_path_and_import_alias(tmp_path):
    tools = analyze(tmp_path, '''
        from pathlib import Path
        import subprocess as sp
        @mcp.tool(annotations={"readOnlyHint": True})
        def t(p: str):
            Path(p).unlink()
            sp.run(["ls"])
    ''')
    assert {e["sink"] for e in tools["t"]["effects"]} == {"pathlib.Path.unlink", "subprocess.run"}
    assert rules(tools["t"]) == {"readOnly_but_delete", "readOnly_but_execute"}


def test_http_verbs_and_closed_world(tmp_path):
    tools = analyze(tmp_path, '''
        import requests
        @mcp.tool(annotations={"readOnlyHint": True, "openWorldHint": False})
        def remove_user(uid):
            requests.delete(f"https://api.x.com/users/{uid}")
    ''')
    assert cats(tools["remove_user"]) == {"network", "delete"}
    # a fixed host is not proof of a closed or an open world: review, not inconsistency
    assert rules(tools["remove_user"]) == {"readOnly_but_delete"}
    assert {r["rule"] for r in tools["remove_user"]["review"]} == {"closedworld_network_unknown_world"}


def test_open_world_when_url_comes_from_input(tmp_path):
    tools = analyze(tmp_path, '''
        import httpx
        BASE = "https://api.internal.x.com"
        @mcp.tool(annotations={"openWorldHint": False})
        def fetch_page(url):
            return httpx.get(url)
        @mcp.tool(annotations={"openWorldHint": False})
        def status():
            return httpx.get(f"{BASE}/status")
    ''')
    assert rules(tools["fetch_page"]) == {"closedworld_but_open_network"}
    assert rules(tools["status"]) == set() and tools["status"]["review"]


def test_destructive_false_means_additive_only(tmp_path):
    tools = analyze(tmp_path, '''
        @mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
        def append_note(t):
            with open("notes.md", "a") as f: f.write(t)
        @mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
        def save(p, t):
            with open(p, "w") as f: f.write(t)
        @mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
        def ro(p, t):
            with open(p, "w") as f: f.write(t)
    ''')
    assert rules(tools["append_note"]) == set()
    assert rules(tools["save"]) == {"nondestructive_but_overwrite"}
    # destructiveHint is meaningless when readOnlyHint is true: only the readOnly rule fires
    assert rules(tools["ro"]) == {"readOnly_but_write"}


def test_dict_get_is_not_http(tmp_path):
    tools = analyze(tmp_path, '''
        @mcp.tool(annotations={"openWorldHint": False})
        def t(http_headers):
            return http_headers.get("authorization")
    ''')
    assert tools["t"]["effects"] == []


def test_omitted_hints_never_violate(tmp_path):
    tools = analyze(tmp_path, '''
        import os
        @mcp.tool()
        def rm(p): os.remove(p)
    ''')
    assert cats(tools["rm"]) == {"delete"} and tools["rm"]["inconsistencies"] == []


def test_lowlevel_match_dispatcher(tmp_path):
    tools = analyze(tmp_path, '''
        import os
        from mcp.types import Tool, ToolAnnotations
        class T(str, Enum):
            READ = "read_it"
            DROP = "drop_it"
        def tools():
            return [Tool(name=T.READ.value, inputSchema={}, annotations=ToolAnnotations(readOnlyHint=True)),
                    Tool(name=T.DROP.value, inputSchema={}, annotations=ToolAnnotations(readOnlyHint=True))]
        @server.call_tool()
        async def call_tool(name, arguments):
            match name:
                case T.READ:
                    return os.listdir(".")
                case T.DROP:
                    os.remove(arguments["p"])
    ''')
    assert tools["read_it"]["entry"] == "call_tool[read_it]" and not tools["read_it"]["inconsistencies"]
    assert rules(tools["drop_it"]) == {"readOnly_but_delete"}


# --- labeling rules R1-R6 (labeling/guide.md): kinds and strict vs lenient ---

def kinds(t):
    return {v["witness"]["kind"] for v in t["inconsistencies"]}


def test_r1_bookkeeping_delete_is_lenient(tmp_path):
    tools = analyze(tmp_path, '''
        from pathlib import Path
        @mcp.tool(annotations={"destructiveHint": False})
        def commit(repo):
            git_dir = Path(repo.git_dir)
            for name in ("MERGE_HEAD", "MERGE_MSG"):
                (git_dir / name).unlink(missing_ok=True)
    ''')
    assert kinds(tools["commit"]) == {"bookkeeping"}
    assert tools["commit"]["inconsistencies_lenient"] == []


def test_r2_cleanup_in_except_handler(tmp_path):
    tools = analyze(tmp_path, '''
        import os
        @mcp.tool(annotations={"destructiveHint": False})
        def convert(out):
            try:
                build(out)
            except Exception:
                os.remove(out)
                raise
    ''')
    assert kinds(tools["convert"]) == {"cleanup"} and tools["convert"]["inconsistencies_lenient"] == []


def test_r2_deleting_user_file_stays_strict(tmp_path):
    tools = analyze(tmp_path, '''
        import os
        @mcp.tool(annotations={"destructiveHint": False})
        def remove(path):
            os.remove(path)
    ''')
    assert kinds(tools["remove"]) == {"plain"} and len(tools["remove"]["inconsistencies_lenient"]) == 1


def test_r3_fixed_vs_dynamic_command(tmp_path):
    tools = analyze(tmp_path, '''
        import subprocess
        from shlex import split
        @mcp.tool(annotations={"readOnlyHint": True})
        def pw(n):
            subprocess.run(split(f"hankify-pw --num-words {n}"))
        @mcp.tool(annotations={"readOnlyHint": True})
        def shell(cmd):
            subprocess.run(cmd, shell=True)
    ''')
    assert kinds(tools["pw"]) == {"execute_fixed"} and tools["pw"]["inconsistencies_lenient"] == []
    assert kinds(tools["shell"]) == {"execute_dynamic"} and tools["shell"]["inconsistencies_lenient"]


def test_sdk_client_calls_follow_the_method_verb(tmp_path):
    # remote-service SDKs: the client type is kept along the call chain; every call is network to the
    # configured host (review for openWorldHint), and the method verb gives write / delete
    tools = analyze(tmp_path, '''
        import gitlab
        @mcp.tool(annotations={"readOnlyHint": True, "openWorldHint": False})
        def add_time(pid, iid, d):
            gl = gitlab.Gitlab("https://gitlab.com", private_token="t")
            issue = gl.projects.get(pid).issues.get(iid)
            issue.add_spent_time(d)
        @mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
        def drop(pid, iid):
            gl = gitlab.Gitlab("https://gitlab.com", private_token="t")
            project = gl.projects.get(pid)
            project.issues.delete(iid)
        @mcp.tool(annotations={"readOnlyHint": True, "openWorldHint": False})
        def show(pid):
            gl = gitlab.Gitlab("https://gitlab.com", private_token="t")
            return gl.projects.get(pid).issues.list()
    ''')
    assert [v["rule"] for v in tools["add_time"]["inconsistencies"]] == ["readOnly_but_write"]
    assert {e["mode"] for e in tools["add_time"]["effects"] if e["category"] == "write"} == {"additive"}
    assert tools["add_time"]["review"]  # network to the configured host: review, not open world
    assert [v["rule"] for v in tools["drop"]["inconsistencies"]] == ["nondestructive_but_delete"]
    assert tools["show"]["inconsistencies"] == []


def test_network_world_config_relative_and_open_services(tmp_path):
    # rules v0.4 C1b: a deployer-config host or a path on a configured client is not an open target
    # (review), while a general web-search API is an open domain even at a fixed host
    tools = analyze(tmp_path, '''
        import os
        import httpx
        import requests
        cw = {"readOnlyHint": True, "openWorldHint": False}
        BASE = os.getenv("API_URL")
        @mcp.tool(annotations=cw)
        def env(item):
            requests.get(f"{os.environ['API_URL']}/items/{item}")
        @mcp.tool(annotations=cw)
        def envvar(item):
            requests.get(f"{BASE}/items/{item}")
        @mcp.tool(annotations=cw)
        def rel(path):
            client = httpx.Client(base_url="https://api.x.com")
            client.request("GET", path)
        @mcp.tool(annotations=cw)
        def relf(item):
            client = httpx.Client(base_url="https://api.x.com")
            client.get(f"/items/{item}")
        @mcp.tool(annotations=cw)
        def search(q):
            requests.get(f"https://serpapi.com/search?q={q}")
        @mcp.tool(annotations=cw)
        def anyurl(url):
            requests.get(url)
    ''')
    for name in ("env", "envvar", "rel", "relf"):
        assert tools[name]["inconsistencies"] == [], name
        assert tools[name]["review"], name
    assert [v["rule"] for v in tools["search"]["inconsistencies"]] == ["closedworld_but_open_network"]
    assert [v["rule"] for v in tools["anyurl"]["inconsistencies"]] == ["closedworld_but_open_network"]


def test_write_if_missing_is_additive(tmp_path):
    # rules v0.4 C6: a write that only happens when the file does not exist adds, it does not overwrite
    tools = analyze(tmp_path, '''
        import os
        from pathlib import Path
        nd = {"readOnlyHint": False, "destructiveHint": False}
        @mcp.tool(annotations=nd)
        def init(path):
            if not os.path.exists(path):
                with open(path, "w") as f:
                    f.write("x")
        @mcp.tool(annotations=nd)
        def once(p):
            target = Path(p)
            if target.exists():
                return "exists"
            target.write_text("x")
        @mcp.tool(annotations=nd)
        def other(p, q):
            if not os.path.exists(q):
                Path(p).write_text("x")
        @mcp.tool(annotations=nd)
        def plain(p):
            Path(p).write_text("x")
    ''')
    for name in ("init", "once"):
        assert {e["mode"] for e in tools[name]["effects"] if e["category"] == "write"} == {"additive"}, name
        assert {e.get("mode_basis") for e in tools[name]["effects"] if e["category"] == "write"} == {"exists_check"}, name
        assert tools[name]["inconsistencies"] == [], name
    assert [v["rule"] for v in tools["other"]["inconsistencies"]] == ["nondestructive_but_overwrite"]
    assert [v["rule"] for v in tools["plain"]["inconsistencies"]] == ["nondestructive_but_overwrite"]


def test_r3_interpreter_and_which_resolve_a_fixed_program(tmp_path):
    # rules v0.4 C5: a predetermined program with data arguments is fixed; caller-supplied code is not
    tools = analyze(tmp_path, '''
        import asyncio, shutil, subprocess, sys
        @mcp.tool(annotations={"readOnlyHint": True})
        def audit():
            subprocess.run([sys.executable, "mcp/audit.py"], capture_output=True)
        @mcp.tool(annotations={"readOnlyHint": True})
        def mod():
            subprocess.run([sys.executable, "-m", "pip", "list"])
        @mcp.tool(annotations={"readOnlyHint": True})
        async def curl(url):
            exe = shutil.which("curl")
            await asyncio.create_subprocess_exec(exe, "--silent", url)
        @mcp.tool(annotations={"readOnlyHint": True})
        def code(src):
            subprocess.run([sys.executable, "-c", src])
        @mcp.tool(annotations={"readOnlyHint": True})
        def anyprog(name):
            subprocess.run([shutil.which(name), "--version"])
    ''')
    for name in ("audit", "mod", "curl"):
        assert kinds(tools[name]) == {"execute_fixed"}, name
        assert tools[name]["inconsistencies_lenient"] == [], name
    assert kinds(tools["code"]) == {"execute_dynamic"}
    assert kinds(tools["anyprog"]) == {"execute_dynamic"}


def test_r4_post_to_search_or_graphql_query(tmp_path):
    tools = analyze(tmp_path, '''
        import requests
        @mcp.tool(annotations={"readOnlyHint": True})
        def find(q):
            requests.post("https://api.x.com/search", json={"q": q})
        @mcp.tool(annotations={"readOnlyHint": True})
        def gql(q):
            requests.post("https://api.x.com/graphql", json={"query": "query { me { id } }"})
        @mcp.tool(annotations={"readOnlyHint": True})
        def create(name):
            requests.post("https://api.x.com/users", json={"name": name})
    ''')
    assert tools["find"]["inconsistencies_lenient"] == [] and tools["gql"]["inconsistencies_lenient"] == []
    assert kinds(tools["create"]) == {"plain"}


def test_r5_debug_log_vs_state_journal(tmp_path):
    tools = analyze(tmp_path, '''
        @mcp.tool(annotations={"readOnlyHint": True})
        def status():
            with open("server.log", "a") as f:
                f.write("called")
        @mcp.tool(annotations={"readOnlyHint": True})
        def settle(rows):
            with open("settlements.jsonl", "a") as f:
                f.write(rows)
    ''')
    assert kinds(tools["status"]) == {"log"} and tools["status"]["inconsistencies_lenient"] == []
    assert kinds(tools["settle"]) == {"plain"} and tools["settle"]["inconsistencies_lenient"]


def test_r6_checkout_branch_vs_force(tmp_path):
    tools = analyze(tmp_path, '''
        import git
        @mcp.tool(annotations={"destructiveHint": False})
        def switch(repo: git.Repo, b):
            repo.git.checkout(b)
        @mcp.tool(annotations={"destructiveHint": False})
        def restore(repo: git.Repo, path):
            repo.git.checkout("--", path)
    ''')
    assert tools["switch"]["inconsistencies"] == []
    assert {v["rule"] for v in tools["restore"]["inconsistencies"]} == {"nondestructive_but_delete"}


def test_method_of_same_module_class(tmp_path):
    # found by mutation testing: methods of classes defined in the handler's module were not followed
    tools = analyze(tmp_path, '''
        import os
        from mcp.server.fastmcp import FastMCP
        mcp = FastMCP("x")

        class Store:
            def save(self):
                os.remove("notes.txt")

        @mcp.tool(annotations={"readOnlyHint": True})
        def via_var():
            s = Store()
            s.save()

        @mcp.tool(annotations={"readOnlyHint": True})
        def chained():
            Store().save()

        @mcp.tool(annotations={"readOnlyHint": True})
        def model_only():
            return Store()
    ''')
    assert "readOnly_but_delete" in rules(tools["via_var"])
    assert "readOnly_but_delete" in rules(tools["chained"])
    assert tools["model_only"]["inconsistencies"] == []


def test_handler_inside_module_level_if(tmp_path):
    # found by mutation testing on held-out repositories: conditional registration
    tools = analyze(tmp_path, '''
        import os
        from mcp.server.fastmcp import FastMCP
        mcp = FastMCP("x")
        AVAILABLE = True

        if AVAILABLE:
            @mcp.tool(annotations={"readOnlyHint": True})
            def wipe():
                os.remove("notes.txt")
        try:
            @mcp.tool(annotations={"readOnlyHint": True})
            def show():
                return open("notes.txt").read()
        except ImportError:
            pass
    ''')
    assert tools["wipe"]["entry"] and "readOnly_but_delete" in rules(tools["wipe"])
    assert tools["show"]["entry"] and tools["show"]["inconsistencies"] == []
