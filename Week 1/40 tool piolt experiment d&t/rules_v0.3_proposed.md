# Labeling rules v0.3: adjudication of the 40 evaluation tools

**Date:** 21 November 2026
**Status:** PROPOSED. Each rule needs approval by Menna and Tasneem (table at the end).
**Sources:** `MCP_Proposed_Rules.md` (20 Nov), the rule questions in
`adjudication_40.xlsx` (sheet `rules`), `labeling/guide.md` v0.2 and
`labeling/d_labels_v1/README.md`. Where this file differs from
`MCP_Proposed_Rules.md`, the reason is given under **Changed**.

Once approved, these rules go into `guide.md` (C, v0.3) and the D README.

---

## 0. Protocol

1. **D** from the description only (evidence = an exact substring). **C** from the
   pinned code only. Annotations and expected results never enter either.
2. Original labels and the pre-adjudication kappa are kept and reported as they are.
3. A rule is never changed to raise kappa or to favour a result.
4. An approved rule is applied to **every** comparable case among the 40,
   including cases where both annotators already agreed.
5. A case the two cannot settle is marked `unresolved` and goes to a third person.
6. **Round 2.** These rules were written after seeing the 40, so they are tested
   on new data. Both label **20 new tools** from the 400-tool sample independently.
   Target kappa ≥ 0.7. Only then is the guide frozen.

**Sheet change (C):** `writes`, `deletes`, `executes` and `network` always hold the
**raw** effect, which is what the code does. `special_case` names the rule **and the
effect it covers**, for example `R2 → delete` or `R1 → write; R3 → execute`.
Raw labels give the strict view and exception-adjusted labels give the lenient
view. This is the same split the detector reports.

---

## C: what the code does

### C1. Network destination
| Label | When |
|---|---|
| `open target` | at least one path sends to a destination taken from the **tool's input** or from data it fetched (a URL argument, a search result, a link found in a fetched page) |
| `fixed host` | every path goes to a constant host or to a host set by the **deployer's configuration / env** (base URL, Supabase URL, GitLab URL). Write `configurable` in notes when it comes from config |
| `no` | no path communicates over the network |
| `unsure` | the network call or its destination cannot be found in the code |

- Mixed open and fixed paths: `open target`, with both in notes.
- A different path or query on the same host does not make it open.
- A remote database is network. It is usually `fixed host`.

**Changed:** the proposal counts unrestricted config as `open target`, and marks
the destination `unsure` when its restrictions cannot be traced. We do not, for
three reasons:
- **The spec.** It separates open from closed by the **domain** of entities the
  tool interacts with: web search is open, a memory store is closed. Being able to
  set the host in config does not make a domain open.
- **Who sets the config.** The deployer sets the config, not the agent or its
  input, so the config is trusted.
- **The effect on RQ2.** Almost every API client reads its base URL from env. Under
  the proposal, nearly every `openWorldHint=false` tool would be inconsistent.

The `configurable` note keeps the other reading available: RQ2 reports both
counts as a sensitivity analysis.

### C2. Exceptions cover one operation
R1–R6 apply to the exact operation they name (see the sheet change in 0). An
exception never hides another write, delete, execute or network effect of the tool.

### C3a. Delete is not also a write
A delete alone does not establish a write, and a commit after a DELETE is not one
either. Explicitly saving or rewriting a store that keeps the other records
(`saveData()` rewriting a JSON file) is an additional write, mode `modifying` (C6).

### C3b. Bookkeeping and temporary state
- **R1 is kept.** The tool's own bookkeeping is R1: state that only the tool itself
  reads and that holds no user data, such as schema setup (`ensureSchema`), its
  own cache, a manifest, or a state file.
- Persisted user data, and state that the user or other tools read, is a write.
- A file created and removed within one call falls under P3, so it is not a write.
  A file left behind after the call is a write.
- In every case the raw operation is recorded (C2).

**Changed:** the proposal says invisibility to the user is not enough for R1, and
that reuse by the same tool counts as a write. That would cancel R1 after we have
seen the data, which breaks rule 0.3. With raw labels recorded, anyone who rejects
R1 can still read the strict numbers.

### C4. Code that cannot be followed
- A visible CLI or process call means `executes` is labeled, never `could_not_trace`.
- **A well-known program** (git, ffmpeg, tsc): judge its other effects from the
  subcommand it runs, and say so in notes. For example, `git status` is a read only.
- **An unknown program or an external package:** look for its source at the pinned
  version. If it cannot be found, set `could_not_trace = yes`, and mark `unsure`
  only the effects that depend on it. Effects already seen in the visible code stay.

### C5. Execute (from the proposal, unchanged)
| Case | Label |
|---|---|
| fixed program or script, data arguments from input (`["git","status","--",path]`) | `fixed program` |
| caller-chosen program, a command string built from input, `shell=True` with input | `command from input` |
| a fixed interpreter running caller-supplied code (`python -c user_code`) | `command from input` |
| returns a command without running it | `no` |

### C6. Write mode
- **Level:** the **logical record** the user sees, not the storage file. Under P1,
  destructive means data that existed is lost. Rewriting a file while keeping its
  other records loses nothing.
- **Precedence** when a tool has several modes: overwrite > modifying > additive.
  Record the highest, and list the others in notes.
- If `writes = yes`, `write_mode` is never empty: use `unknown` when it is unclear.

**Changed:** the proposal left the level open. Note that the detector works at
file level (`writeFile` = overwrite), so this choice will lower its measured
precision. We report that as a detector limitation.

### C7. Runtime state: sessions, processes, widgets
A session, process or widget that **survives the call** is environment state:
- Creating one is a write (mode `additive`, scope `other` in D).
- Ending one that **existed before the call** (killing the user's Chrome, stopping a
  session) is a delete.
- Ending a process the tool started in the same call falls under P3.

This is the proposal's alternative A. We take it because the spec defines
`readOnlyHint` as "does not modify its environment". The same boundary applies in C and D.

---

## D: what the description claims

### D1. Affirmed or uncertain
- **`affirmed`:** the description states an action on the effect with the tool as
  the subject, such as "Scrapes …", "Fetches the page", "Update a remote SKILL.md",
  "runs under the server's interpreter", "Delete a track".
- **`uncertain`:** the text bears on the effect but does not say the tool does it,
  such as "Requires FFmpeg", "persistent workspace", a bare route `GET /x`, or a
  named service with an operation quota.
- **`not_stated`:** the text says nothing relevant. A service name alone is
  `not_stated` (rule N2).

This extends rule N2 v2 from network to all five effects.

### D2. Scope or condition
- A denial about **part of the resource** goes in `scope` (plus notes), with
  `condition` left empty. Example: "Supporting files are preserved" is a write and
  delete denial on the supporting files.
- `condition` is only for a state, time or input condition, such as "if dry_run",
  "when the field is absent" or "after upload".

### D3. Actor
Actions given to the user ("close them manually") or to another tool ("then call
analyze_document") are separate claims, with `actor = user` / `other_tool`. They do
not count as affirmed by the tool (rules A1/A2). The actor does not settle the
effect category on its own.

### D4. Runtime state
Same boundary as C7. Use `scope = other`, with a note such as "tmux session". A
session id alone does not establish creation.

---

## Approval

| Rule | Approved by Menna | Approved by Tasneem | Note |
|---|---|---|---|
| 0 Protocol + Round 2 | | | |
| Sheet change (raw + per-effect exception) | | | |
| C1 Network destination | | | changed from proposal |
| C2 Exceptions per operation | | | |
| C3a Delete is not a write | | | |
| C3b Bookkeeping / temporary | | | changed from proposal |
| C4 Untraceable code | | | |
| C5 Execute | | | |
| C6 Write mode (record level) | | | level chosen |
| C7 Runtime state (alternative A) | | | alternative chosen |
| D1 Affirmed vs uncertain | | | new |
| D2 Scope vs condition | | | new |
| D3 Actor | | | |
| D4 Runtime state | | | |

For each case decided under these rules, keep the original labels and write down
the rule applied, the evidence (a link or exact quote), the final label, the
reason and the date in `adjudication_40.xlsx`.
