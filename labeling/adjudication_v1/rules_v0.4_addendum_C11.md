# Rules v0.4, addendum C11: creating a process, session or widget

**Date:** 21 November 2026
**Status:** APPROVED by Tasneem and Menna (23 Nov 2026); first chosen by Claude at Tasneem's request (21 Nov 2026) to resolve the open point in addendum C10.
It applies to all 40 tools (v0.4 rule 6).

## The problem

C7 counted *creating* a surviving session or widget as a write. C10 then decided that *ending* a
process is not a delete. Counting creation and not termination needs a stated reason
(MCP_Proposed_Rules.md, D6: "Do not silently combine the alternatives").

## C11. Runtime lifecycle is not write / delete

- Starting a process, session, pane or widget is **not** a write by itself, just as ending one is not a
  delete (C10). Both are **runtime lifecycle** effects: record them in the operation evidence and in notes.
- What the tool **stores** while starting or stopping still counts: config or runtime files, registry entries,
  database rows (write); stored resources removed (delete).
- Execution is labeled separately (C5): starting a program is still `executes`.
- In-memory **data** (a map holding the only copy of a document id, a pending sign-in) is not covered by C11.
  It falls under C8.
- D side: "Spawn a widget" or "a tmux session is killed" alone is not a write / delete claim. Write it in notes.

This replaces the runtime part of C7 and D4 (alternative A) with the proposal's alternative B for runtime
objects: "Creating or terminating runtime objects alone is insufficient to establish stored-data write/delete.
[...] Describe runtime lifecycle effects in notes."

**Reason:** termination and creation are treated the same way, and the write/delete labels then mean one
thing, stored state. The cost: a tool whose only lasting change is a running process is not "not read-only"
under these labels. The notes keep those cases visible, so the paper can report them separately.

## Effect on the 40

| Tool | Side | Before | After |
|---|---|---|---|
| canvas_spawn (24) | D, write | affirmed ("Spawn an interactive terminal widget ...") | not_stated (note: runtime widget creation) |
| canvas_spawn (24) | C, write | yes (additive): widget + runtime files | yes (additive): runtime files only, so no label change |
| claude_stop (185) | D, delete | not_stated (C10) | unchanged |

No other C label rested on runtime creation alone. The in-memory maps of upload_document (319) and
teams_auth_complete (392) are data, so C8 decides them.
