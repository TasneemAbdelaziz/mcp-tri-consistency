# Rules v0.4, addendum C9, C10 and two case decisions

**Date:** 21 November 2026
**Status:** decided by Tasneem; **Menna: pending**. It applies to all 40 tools (v0.4 rule 6).
**Why:** three tools from the adjudication of the 40 (get_repo_status, linkedin_list_connections, update_task)
and the open question on canvas_spawn.

## C9. Implementation side effects

Separate the **logical effect** (does the tool change the state the user cares about?) from an
**implementation side effect** (the program updates its own internal metadata or cache while it runs).

- An internal metadata or cache update made by a program as a by-product of an operation whose purpose is
  something else is **recorded in the operation evidence and not counted** as write / delete.
  Example: `git status` refreshing the stat cache in `.git/index`.
- This is not a general exception for a program or for all git commands: the subcommand and options are judged
  each time (`git status` is a read; `git reset --hard`, `git checkout -- <path>`, `git pull` change the
  repository state).
- It does not cover changes to the project's files, commits, records or other user-relevant state, nor any
  state the tool writes on purpose.
- Like C8, C9 is a resource-boundary rule, not an exception: the label columns do not count it.

## C10. Process termination is not delete

| Operation | Effect |
|---|---|
| `rm report.txt`, `DELETE FROM students` | delete |
| `pkill chrome`, `kill -9 <pid>`, `taskkill /F`, `tmux kill-session` | process termination: **not delete** |

- Ending a process, even one that existed before the call, is not by itself a resource delete. Possible loss of
  unsaved work is not enough evidence of a delete.
- Record the termination in the operation evidence (and in notes); files, records or registry entries the
  tool removes while stopping still count as delete.
- This narrows C7: "removing a pre-existing session/widget supports delete" applies only when a stored resource
  is removed, not when a process is ended.
- **Open:** C7 still counts creating a surviving session or widget as a write. Counting creation but not
  termination needs a stated reason (MCP_Proposed_Rules.md, D6) or a matching change to creation.

## Case decisions

- **update_task (sample_400:296): excluded from the evaluation.** The pinned repository
  (orholam/kanban_ai @ b365890) returns 404 on GitHub. It has no Wayback Machine snapshot (checked
  21 Nov 2026) and no Software Heritage copy, and the scan deleted its downloaded copy after analysis.
  The tool's behaviour is not guessed from its name or from detector output. It is reported as "code no
  longer available".
- **canvas_spawn (sample_400:24): decided by the evidence.** If hiding the existing widgets is only a
  temporary display change, it is not a write. If it changes application state that persists, it counts in
  write_mode (modifying).
