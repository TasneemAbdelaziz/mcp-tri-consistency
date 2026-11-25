# Execution oracle: where we stopped (25 Nov 2026)

**Goal.** Build the C(t) ground truth by running the tools, not by human labelling. Each tool runs
in a Docker sandbox under `strace`, called with inputs generated from its `inputSchema`. We record:
- the filesystem diff (created = additive, existing changed = modifying/overwrite, removed = delete);
- the programs it runs (execve);
- its network attempts (connect).

**Truth table rule** (coverage, still to add):

| Sink line | Effect | Decision |
|---|---|---|
| ran | appeared | TP confirmed |
| ran | did not appear | FP confirmed |
| did not run | — | unresolved, excluded |
| not flagged | appeared | FN confirmed |

openWorldHint is not decided by execution (a host is not open/closed by itself).

## Done
- `fetch.py`: downloads a repo at its pinned v1 commit, complete, into `oracle/work/<key>/src`.
  These 5 are fetched:

  | id | repo | tool | why |
  |---|---|---|---|
  | sample_400:29 | devbyanuwat/mcp-todo-server | todo_delete_project | direct delete |
  | sample_400:284 | gkrisz22/ai_context | record_note | detector FN (atomic replace) |
  | sample_400:308 | oogxdd/type (apps/notes-mcp) | write_memory | clear overwrite |
  | sample_400:62 | baselhusam/daily-hub | list_habits | detector FN (SQLite WAL), readOnly=true |
  | sample_400:242 | Play-New/bending-spoons-ontology (mcp/server.py) | run_audit | strict FP, fixed execute |

- `Dockerfile`: node:22-bookworm + python3 + strace + git + sqlite3, and a harness venv (mcp 1.9.4, coverage).
- `harness.py`: in the container it seeds /work, starts the server under strace, calls the tool
  (required-only args, then all args), and writes `/out/record.json` (fs diff, syscalls, result).
- Docker Desktop works on this machine (8 CPUs, 12 GB).

## Next
1. **Build the image.** The first build failed: the base image download was cut off (network).
   Run: `docker pull node:22-bookworm`, then `docker build -t mcp-oracle:0.1 oracle`.
2. A per-server spec (install, build, start command, cwd) and `run.py` on the host:
   - mounts `oracle/work/<key>/src` at /app and an /out dir;
   - runs with `--cap-add SYS_PTRACE --network none`.
3. Run the 5 and compare with their human labels (adjudication_40_proposed.xlsx), as a first check
   that execution reaches the same truth.
4. Then add coverage:
   - Python: `coverage run`;
   - Node: `NODE_V8_COVERAGE`.

   And a path filter for the boundary rules (C9 `.git/index`, R1 logs, R2 temp files created and
   deleted within the call).
5. If it works: scale to a sample of ~50–80 locally runnable tools.

## Also pending (outside the oracle)
- The v2 rescan stopped at 1,417 of ~2,836 repos. Resume with `run_rescan_v2_small.cmd` and
  `run_rescan_v2_large.cmd`.
- Decision pending: a v2.1 fix (atomic replace = overwrite, SQL PRAGMA as a write). It needs a rescan
  from zero.
- Push of the local commits on branch `tasneem`: waits for Tasneem's yes.
