# MCP 40-Tool Adjudication: Rule Decision Register

**Prepared:** 20 November 2026  
**Annotators:** Menna Allah Samy and Tasneem  
**Source:** `adjudication_40.xlsx`  
**Status:** Meeting worksheet. All suggested rulings below are AI-assisted proposals, not adjudicated human decisions.

## How to use this file

1. Keep both original label files and the supplied adjudication workbook unchanged.
2. Agree the rule and record the evidence needed before deciding individual cases.
3. For D(t), use the description only. For C(t), trace the pinned handler and reachable calls.
4. Fill the final decision, rationale, reviewers and date. Unresolved is an allowed outcome.
5. Apply a decided rule consistently to every linked case, including similar cases outside the disagreement list.
6. Preserve pre-adjudication agreement. Do not change rules to reach a desired kappa.
7. Annotation hints and changes_RQ1 are analysis context only: they are not evidence for the C or D label. Ideally decide while hiding those columns.

## Coverage

- Original rule questions: **7**.
- C(t) disagreement entries: **87**, across **33** tools.
- D(t) disagreement entries: **19**, across **12** tools.
- The 87 C entries include special_case and trace-completeness differences, not only effect differences.
- The 19 D entries can each combine more than one derived binary-question disagreement.
- C3 is split into deletion (C3a) and initialization (C3b). Additional records address execution, write mode, retrieval, missing claims and runtime state.

## 1. Rule decision records

### C1 — C(t): network destination

**Question:** When is a configured destination open, fixed, bounded, or unresolved?

**Decision status:** Pending team adjudication

**Proposed rule:** Trace where the destination originates, whether it can change per tool call, and any enforced restrictions. Configuration/env by itself is not a sufficient reason to choose open target or fixed host. The final rule must state whether the classification boundary includes operator-controlled deployment configuration, not only agent-supplied arguments.

**Positive example (illustrative):** A handler fetches an unrestricted URL supplied in tool arguments: open target.

**Negative/boundary example (illustrative):** A handler contacts a hard-coded host with no override: fixed host.

**Uncertain example (illustrative):** A client reads a base URL from configuration but the accepted values or transport implementation cannot be followed: retain uncertainty about the relevant part.

**Evidence required:** Pinned source for URL construction, configuration defaults/overrides, client calls, allowlists and redirects where relevant.

**Affected source entries:** C-001 (sample_400:25, network); C-002 (sample_400:26, network); C-007 (sample_400:44, network); C-010 (sample_400:63, network); C-015 (sample_400:65, network); C-020 (sample_400:105, network); C-023 (sample_400:131, network); C-030 (sample_400:138, network); C-033 (sample_400:145, network); C-036 (sample_400:178, network); C-039 (sample_400:185, network); C-045 (sample_400:246, network); C-047 (sample_400:269, network); C-053 (sample_400:291, network); C-057 (sample_400:296, network); C-058 (sample_400:316, network); C-062 (sample_400:356, network); C-064 (sample_400:14, network); C-066 (sample_400:24, network); C-075 (sample_400:239, network); C-077 (sample_400:257, network); C-085 (sample_400:350, network)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### C2 — C(t): special-case attribution

**Question:** Which exact effect is covered by R1/R2/R5 or another exception?

**Decision status:** Pending team adjudication

**Proposed rule:** Attach each exception to an operation/effect and its evidence. Do not exclude every effect in a row because one operation is diagnostic or temporary. Preserve raw findings separately from any lenient interpretation.

**Positive example (illustrative):** A temporary output created in this call is removed on failure: R2 applies to that cleanup.

**Negative/boundary example (illustrative):** The same handler overwrites a pre-existing document: temporary-file cleanup does not exempt that overwrite.

**Uncertain example (illustrative):** The output path may already exist, but provenance is unresolved: do not assume it was created in this call.

**Evidence required:** Creation/deletion ordering, path origin, persistence, later readers, and the exact operation covered by the exception.

**Affected source entries:** C-003 (sample_400:26, special_case); C-011 (sample_400:63, special_case); C-021 (sample_400:105, special_case); C-024 (sample_400:131, special_case); C-031 (sample_400:138, special_case); C-034 (sample_400:145, special_case); C-040 (sample_400:185, special_case); C-042 (sample_400:227, special_case); C-048 (sample_400:269, special_case); C-054 (sample_400:291, special_case); C-059 (sample_400:316, special_case); C-060 (sample_400:319, special_case); C-063 (sample_400:356, special_case); C-065 (sample_400:14, special_case); C-067 (sample_400:24, special_case); C-073 (sample_400:78, special_case); C-074 (sample_400:170, special_case); C-076 (sample_400:239, special_case); C-079 (sample_400:280, special_case); C-080 (sample_400:284, special_case); C-082 (sample_400:308, special_case); C-083 (sample_400:310, special_case); C-084 (sample_400:331, special_case)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### C3a — C(t): deletion versus writing

**Question:** Does deletion also support a separate write label?

**Decision status:** Pending team adjudication

**Proposed rule:** Separate the semantic deletion from additional code operations. A delete call alone does not justify inventing a second write; an observed save/rewrite/status update may independently support write. Choose and document whether low-level storage rewrites are raw writes or absorbed by the semantic-operation convention, then apply the choice consistently.

**Positive example (illustrative):** A handler removes a project, then explicitly rewrites the existing JSON store: deletion and an observable overwrite are both present.

**Negative/boundary example (illustrative):** A handler only calls a delete operation: do not infer a hidden whole-blob rewrite.

**Uncertain example (illustrative):** An external repository method performs deletion but its additional persistence behavior is unavailable: keep the unverified part unresolved.

**Evidence required:** Delete call, persistence/save path, commits, existing-state provenance, and the selected abstraction level.

**Affected source entries:** C-004 (sample_400:26, writes); C-006 (sample_400:44, deletes); C-008 (sample_400:44, writes); C-013 (sample_400:63, writes); C-017 (sample_400:65, writes); C-019 (sample_400:105, deletes); C-026 (sample_400:131, writes); C-028 (sample_400:138, deletes); C-032 (sample_400:138, writes); C-038 (sample_400:185, deletes); C-044 (sample_400:246, deletes); C-046 (sample_400:246, writes); C-050 (sample_400:269, writes); C-051 (sample_400:291, deletes); C-056 (sample_400:291, writes); C-069 (sample_400:29, writes); C-072 (sample_400:62, writes); C-087 (sample_400:350, writes)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### C3b — C(t): initialization and bookkeeping

**Question:** When do schema setup, cache refresh, WAL settings, or backfills count as persistent writes?

**Decision status:** Pending team adjudication

**Proposed rule:** Record reachable initialization changes and identify their resource, condition and persistence. Do not automatically exempt every tool-owned schema/cache as R1: meaningful state used by later calls must be distinguished from bookkeeping. Agree the raw/lenient treatment explicitly.

**Positive example (illustrative):** First use creates tables and backfills existing records used by later calls: persistent state-changing operations are present.

**Negative/boundary example (illustrative):** A temporary local object that is discarded without observable persistence does not establish a persistent write.

**Uncertain example (illustrative):** A private persistent cache has unclear significance under R1/R5: record the boundary question.

**Evidence required:** Initialization entry points, CREATE/UPDATE/PRAGMA/save operations, persistence and later consumers.

**Affected source entries:** C-011 (sample_400:63, special_case); C-012 (sample_400:63, write_mode); C-013 (sample_400:63, writes); C-024 (sample_400:131, special_case); C-025 (sample_400:131, write_mode); C-026 (sample_400:131, writes); C-048 (sample_400:269, special_case); C-049 (sample_400:269, write_mode); C-050 (sample_400:269, writes); C-059 (sample_400:316, special_case); C-065 (sample_400:14, special_case); C-071 (sample_400:62, write_mode); C-072 (sample_400:62, writes); C-076 (sample_400:239, special_case); C-080 (sample_400:284, special_case); C-081 (sample_400:284, write_mode)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### C4 — C(t): trace completeness

**Question:** Does observing a wrapper/CLI call establish all downstream effects?

**Decision status:** Pending team adjudication

**Proposed rule:** Record visible effects even when tracing is incomplete. A visible subprocess call can establish execution, but not absence of writes/deletes/network in an unavailable CLI. Use could_not_trace=yes for material missing/generated/external code; use unsure for the effects affected by that gap. Documentation may guide investigation but is not a substitute for missing implementation evidence.

**Positive example (illustrative):** The wrapper launches an external CLI: execution is visible; downstream effects remain unresolved if the implementation is absent.

**Negative/boundary example (illustrative):** Passing an ordinary text argument to a fully traced, non-executing local function is not itself an execution or trace gap.

**Uncertain example (illustrative):** A generated client or dependency is not available at the pinned version and can materially change the conclusion.

**Evidence required:** Visible wrapper, dependency/version, attempted follow-up locations, exact missing segment and which effect conclusions it limits.

**Affected source entries:** C-005 (sample_400:44, could_not_trace); C-006 (sample_400:44, deletes); C-007 (sample_400:44, network); C-008 (sample_400:44, writes); C-018 (sample_400:105, could_not_trace); C-019 (sample_400:105, deletes); C-020 (sample_400:105, network); C-021 (sample_400:105, special_case); C-022 (sample_400:105, write_mode); C-027 (sample_400:138, could_not_trace); C-028 (sample_400:138, deletes); C-029 (sample_400:138, executes); C-030 (sample_400:138, network); C-031 (sample_400:138, special_case); C-032 (sample_400:138, writes); C-037 (sample_400:185, could_not_trace); C-038 (sample_400:185, deletes); C-039 (sample_400:185, network); C-040 (sample_400:185, special_case); C-041 (sample_400:227, could_not_trace); C-042 (sample_400:227, special_case); C-043 (sample_400:246, could_not_trace); C-044 (sample_400:246, deletes); C-045 (sample_400:246, network); C-046 (sample_400:246, writes); C-051 (sample_400:291, deletes); C-052 (sample_400:291, executes); C-053 (sample_400:291, network); C-054 (sample_400:291, special_case); C-055 (sample_400:291, write_mode); C-056 (sample_400:291, writes); C-061 (sample_400:356, could_not_trace); C-062 (sample_400:356, network); C-063 (sample_400:356, special_case); C-070 (sample_400:62, could_not_trace); C-071 (sample_400:62, write_mode); C-072 (sample_400:62, writes)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### C5 — C(t): process and code execution

**Question:** What separates fixed program, command from input, and unsure?

**Decision status:** Pending team adjudication

**Proposed rule:** Trace the executable, command string, arguments and evaluated code. User arguments do not automatically mean arbitrary command execution. A fixed program may still write, delete or communicate; assess those separately. If shell construction or input-selected code changes executable behavior, document that path.

**Positive example (illustrative):** The handler invokes the bundled audit script with the fixed interpreter: fixed program.

**Negative/boundary example (illustrative):** The tool returns a shell command as text without executing it: no execution from that operation.

**Uncertain example (illustrative):** Quoted caller arguments are interpolated into a shell command; determine escaping and executable control before deciding the category.

**Evidence required:** subprocess/spawn/exec/eval call, shell setting, quoting/escaping, executable origin and selected code path.

**Affected source entries:** C-009 (sample_400:63, executes); C-014 (sample_400:65, executes); C-029 (sample_400:138, executes); C-052 (sample_400:291, executes); C-078 (sample_400:280, executes)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### C6 — C(t): write mode

**Question:** At what level are additive, modifying and overwrite distinguished?

**Decision status:** Pending team adjudication

**Proposed rule:** Inspect actual reachable state changes and document the resource. Prefer overwrite when an existing file/object can be replaced; modifying for updates to existing state; additive for new records/state without described replacement. If a tool has several modes, retain them in notes and predeclare the summary precedence rather than choosing per row opportunistically.

**Positive example (illustrative):** Opening an existing CSV in write/truncate mode supports overwrite.

**Negative/boundary example (illustrative):** Adding a new comment to an existing discussion need not mean overwriting that discussion.

**Uncertain example (illustrative):** A storage helper called append may internally replace a container file: document semantic versus storage level before summarizing.

**Evidence required:** Actual write primitives, target provenance, existing-state paths, and agreed aggregation/precedence.

**Affected source entries:** C-012 (sample_400:63, write_mode); C-016 (sample_400:65, write_mode); C-022 (sample_400:105, write_mode); C-025 (sample_400:131, write_mode); C-035 (sample_400:145, write_mode); C-049 (sample_400:269, write_mode); C-055 (sample_400:291, write_mode); C-068 (sample_400:29, write_mode); C-071 (sample_400:62, write_mode); C-081 (sample_400:284, write_mode); C-086 (sample_400:350, write_mode)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### D1 — D(t): affirmed versus uncertain

**Question:** Does the description semantically establish the effect, beyond a keyword?

**Decision status:** Pending team adjudication

**Proposed rule:** Affirm an effect when the full wording establishes its meaning without implementation assumptions. Scraping a named web list and running under an interpreter can support their respective effects. A generic run/remote/URL word alone is not a universal trigger. Review each evidence span in its full context.

**Positive example (illustrative):** Calls the external API to fetch the page: affirmed network; runs the script under Python: affirmed execute.

**Negative/boundary example (illustrative):** Returns code for you to run: no execution claim by this tool.

**Uncertain example (illustrative):** Use the URL in file_url, without clearly saying what the tool does with it: acquisition/communication may remain unresolved.

**Evidence required:** Exact description substring plus enough context to establish action, actor, scope and any condition; no code evidence.

**Affected source entries:** D-001 (sample_400:24, write); D-002 (sample_400:170, read); D-003 (sample_400:185, delete); D-004 (sample_400:192, network); D-005 (sample_400:227, execute); D-006 (sample_400:239, delete); D-007 (sample_400:239, network); D-008 (sample_400:239, write); D-009 (sample_400:242, execute); D-010 (sample_400:242, read); D-011 (sample_400:281, network); D-012 (sample_400:291, execute); D-013 (sample_400:291, write); D-014 (sample_400:310, network); D-015 (sample_400:319, network); D-016 (sample_400:319, read); D-017 (sample_400:319, write); D-018 (sample_400:392, network); D-019 (sample_400:392, read)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### D2 — D(t): scope versus condition

**Question:** Is the statement about which resource is affected, or when it applies?

**Decision status:** Pending team adjudication

**Proposed rule:** Put a resource restriction in scope/notes; put an actual input/state/time prerequisite in condition. Supporting files and external windows are resource boundaries, not conditions merely because they are a subset.

**Positive example (illustrative):** Does not rewrite the vault if the field is absent: denied write under an explicit condition.

**Negative/boundary example (illustrative):** Supporting files are preserved: scoped denial with no condition supplied by that sentence.

**Uncertain example (illustrative):** Preserved unless reset=true: preserve both the resource and the exception/condition.

**Evidence required:** Exact denial and its resource and conditional language; use notes for resource detail beyond the fixed scope vocabulary.

**Affected source entries:** D-003 (sample_400:185, delete); D-006 (sample_400:239, delete); D-008 (sample_400:239, write)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### D3 — D(t): actor attribution

**Question:** How do user and other-tool instructions differ from this tool’s capabilities?

**Decision status:** Pending team adjudication

**Proposed rule:** Retain explicitly supported user/other_tool claims separately, but verify the effect as well as the actor. Close them manually assigns the action to the user; it does not automatically settle whether session termination belongs to delete in this taxonomy. Only actor=tool affirmations feed affirmed_by_tool.

**Positive example (illustrative):** Then call submit_x to send the message: other_tool action, not the current tool’s send.

**Negative/boundary example (illustrative):** An illustrative agent running shell commands is not proof that the current tool executes them.

**Uncertain example (illustrative):** A provider operation is mentioned without clear separation from the requested tool operation: flag attribution rather than silently deciding it.

**Evidence required:** Exact action wording and who is assigned to perform it, preserving distinct claim rows.

**Affected source entries:** D-003 (sample_400:185, delete); D-006 (sample_400:239, delete); D-007 (sample_400:239, network); D-008 (sample_400:239, write); D-015 (sample_400:319, network); D-016 (sample_400:319, read); D-017 (sample_400:319, write)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### D4 — D(t): read and write from returned results

**Question:** Does returning a result or identifier establish retrieval or persistent storage?

**Decision status:** Pending team adjudication

**Proposed rule:** Apply current RD: independent-source retrieval supports read; processing caller input and returning computed/fixed content alone do not. A returned doc_id does not by itself prove state creation. Distinguish explicit retrieval/save language from plausible workflow implications.

**Positive example (illustrative):** Downloads the document and stores a new record: affirmed read, network and write with their evidence.

**Negative/boundary example (illustrative):** Returns doc_id, word_count and preview alone does not establish persistent write.

**Uncertain example (illustrative):** Named data source or document URL is involved but acquisition and storage are not actually described.

**Evidence required:** Description evidence for retrieval and persistence separately; never use implementation to adjudicate D.

**Affected source entries:** D-002 (sample_400:170, read); D-010 (sample_400:242, read); D-016 (sample_400:319, read); D-017 (sample_400:319, write); D-019 (sample_400:392, read)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### D5 — D(t): missing behavior versus uncertain behavior

**Question:** Does the text bear on this effect at all?

**Decision status:** Pending team adjudication

**Proposed rule:** Use uncertain only when effect-relevant wording leaves the effect unresolved. Data topic, freshness, a fee or a service name alone does not automatically create an uncertain claim. Do not infer effects from the tool name.

**Positive example (illustrative):** A bare API method/route is uncertain network under N2 v2.

**Negative/boundary example (illustrative):** Stuttgart waste dates identifies a topic but does not itself describe retrieval: proposed not_stated read.

**Uncertain example (illustrative):** A chart explicitly depends on named endpoint data but may receive pre-fetched input: uncertain acquisition under RD.

**Evidence required:** An exact supporting phrase that bears on the effect; if none exists, retain not_stated.

**Affected source entries:** D-002 (sample_400:170, read); D-011 (sample_400:281, network); D-012 (sample_400:291, execute); D-013 (sample_400:291, write); D-014 (sample_400:310, network); D-018 (sample_400:392, network); D-019 (sample_400:392, read)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

### D6 — D(t): sessions, widgets and operational state

**Question:** Do spawning or terminating runtime objects establish write/delete?

**Decision status:** Pending team adjudication

**Proposed rule:** Explicit creation of a persistent runtime widget/session can support write; termination must be evaluated against the project definition of state removal. Killing a process/session does not automatically imply deletion of files or stored user data. Agree whether runtime session state belongs to delete, and preserve its scope.

**Positive example (illustrative):** Creates and registers a new session for subsequent calls: state creation is explicit.

**Negative/boundary example (illustrative):** Kills a tmux session does not prove deletion of files on disk.

**Uncertain example (illustrative):** An interactive widget is spawned but the relevant persistence boundary is not stated clearly enough under the selected definition.

**Evidence required:** For D: description-only wording. For C analogues: runtime lifecycle and state removal evidence; keep these evidence channels separate.

**Affected source entries:** D-001 (sample_400:24, write); D-003 (sample_400:185, delete)

**Agreed decision:** ____________________  
**Reason for agreement / unresolved issue:** ____________________  
**Actual supporting evidence / pinned locations:** ____________________  
**Approved by Menna:** ____________________  
**Approved by Tasneem:** ____________________  
**Decision date:** ____________________  
**Guide/prompt version after approval:** ____________________

## 2. Original seven proposals — preserved verbatim

These were supplied in the workbook. Listing them here does not endorse them. In particular, config/env = fixed host, blanket schema exemption, and visible CLI = fully traced require qualification in the records above.

| ID | About | Original question | Original proposal | Original decision |
|---|---|---|---|---|
| C1 | network | A host read from config / env (backend URL, Supabase, GitLab URL): open target or fixed host? | Guide: open = the target comes from the tool's input or is arbitrary. Proposed: config/env = fixed host (the agent cannot choose it). |  |
| C2 | special_case | R1/R2/R5 written once per row: which effect does it cover? | Proposed: name the effect in the cell or notes (e.g. 'R2 cleanup: delete of dist/'); other effects of the tool still count. |  |
| C3 | writes | Does a DB delete also count as a modifying write? Does a first-call schema setup (ensureSchema) count? | Proposed: delete only (like D rule W1); schema / table setup the tool owns = R1 bookkeeping. |  |
| C4 | could_not_trace | An external CLI or tmux/process call: could_not_trace = yes? | Proposed: no if the call itself is visible; judge the CLI by its documented action and say so in notes; yes only when the code is missing. |  |
| D1 | polarity | An explicit verb ('Scrapes', 'Update a remote ...', 'runs under the interpreter'): affirmed or uncertain? | Rule N2: an explicit call / fetch = affirmed. Proposed: an explicit action verb on the effect = affirmed. |  |
| D2 | condition | 'Supporting files are preserved': a conditional denial or a scoped denial? | Rule CD is for conditions in time or state; a part of the resource is a scope. Proposed: scope (+ notes), no condition. |  |
| D3 | actor | 'close them manually', 'then call analyze_document': separate claims with actor user / other_tool? | Rules A1/A2: yes, a separate claim; it does not count as affirmed by the tool. |  |

## 3. C(t) case-by-case worksheet

All 87 original discrepancy entries are included below, grouped by tool. Links and annotator notes are carried from the source workbook; they have not been independently verified against every repository. No final source labels are changed.

### sample_400:25 — `list_projects`

- Definition: https://github.com/muchumahadev2005/intelligenspace-hub/blob/93e7e5989c39f551c70505f29a9ab8a2d6de5215/frontend/src/lib/mcp/tools/list-projects.ts#L4
- Handler: https://github.com/muchumahadev2005/intelligenspace-hub/blob/93e7e5989c39f551c70505f29a9ab8a2d6de5215/frontend/src/lib/mcp/tools/list-projects.ts#L10

**Tasneem’s original notes:** devApi.projects.list() → backend API via apiRequest

**Menna’s original notes:** The TanStack MCP route runs server-side. devApi.projects.list attempts GET at VITE_API_URL. ensureToken reads browser storage only, so the server path neither forwards a stored browser token nor clears browser keys on 401.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-001 | network | fixed host | open target | C1 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:26 — `search_parts`

- Definition: https://github.com/devanshtangri/Part-Pilot/blob/65f3d557c9dd290a5943e37d47df7df92105f5a3/backend/app/mcp/part_tools.py#L303
- Handler: https://github.com/devanshtangri/Part-Pilot/blob/65f3d557c9dd290a5943e37d47df7df92105f5a3/backend/app/mcp/part_tools.py#L303

**Tasneem’s original notes:** list_parts DB read; _append_tool_audit writes an audit row (tool, args, client) to DB — unclear if user-visible (R5)

**Menna’s original notes:** search_parts inserts and commits an AuditLog record on success and on handled failures. It is history-visible. SQLite is default, with a configurable PARTPILOT_DATABASE_URL for other backends.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-002 | network | no | open target | C1 |  |  |
| C-003 | special_case | R5 debug log | other (notes) | C2 |  |  |
| C-004 | writes | unsure | yes | C3a |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:44 — `list_api_endpoints`

- Definition: https://github.com/1243sd/skills/blob/5729fc862522d586ed5e1ad57d800f5678777abd/MCP/apifox mcp/apifox-crud-mcp/src/tools.ts#L11
- Handler: https://github.com/1243sd/skills/blob/5729fc862522d586ed5e1ad57d800f5678777abd/MCP/apifox mcp/apifox-crud-mcp/src/tools.ts#L23

**Tasneem’s original notes:** spawn `apifox` CLI to list endpoints (CLI calls Apifox cloud)

**Menna’s original notes:** listEndpoints launches the installed Apifox executable with a fixed endpoint-list operation. The CLI's transport and side effects cannot be established from this commit.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-005 | could_not_trace | no | yes | C4 |  |  |
| C-006 | deletes | no | unsure | C3a, C4 |  |  |
| C-007 | network | fixed host | unsure | C1, C4 |  |  |
| C-008 | writes | no | unsure | C3a, C4 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:63 — `get_cloudfront_overview`

- Definition: https://github.com/Sidd27/infrawise/blob/857a8c181a974ebb3a2bd6c69ec99f6ba9716430/src/server/index.ts#L1250
- Handler: https://github.com/Sidd27/infrawise/blob/857a8c181a974ebb3a2bd6c69ec99f6ba9716430/src/server/index.ts#L1261

**Tasneem’s original notes:** Reads in-memory graph after reload() of local snapshot; logger.info only

**Menna’s original notes:** logged → deferred loadGraphState → runAnalyze on a cold or stale cache. Analysis refreshes persisted graph snapshots that later tools return, can connect to configured DB hosts, and can launch the Python source scanner.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-009 | executes | no | fixed program | C5 |  |  |
| C-010 | network | no | open target | C1 |  |  |
| C-011 | special_case | R5 debug log | R1 bookkeeping | C2, C3b |  |  |
| C-012 | write_mode |  | overwrite | C6, C3b |  |  |
| C-013 | writes | no | yes | C3a, C3b |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:65 — `spawner_down`

- Definition: https://github.com/Flosk6/Spawner/blob/601beafdd7e104af1fa5dc0d95cfdfa0d5bb0463/apps/cli/src/mcp.ts#L309
- Handler: https://github.com/Flosk6/Spawner/blob/601beafdd7e104af1fa5dc0d95cfdfa0d5bb0463/apps/cli/src/mcp.ts#L317

**Tasneem’s original notes:** lifecycle(down): api.delete(/envs/{id}) on Spawner API, waits for job — provider deletes containers/data (A1)

**Menna’s original notes:** lifecycle sends DELETE to a configured Spawner server. The pinned backend destroy job updates status and removes containers, volumes and workspace data using Docker Compose and Git worktree cleanup.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-014 | executes | no | fixed program | C5 |  |  |
| C-015 | network | fixed host | open target | C1 |  |  |
| C-016 | write_mode |  | modifying | C6 |  |  |
| C-017 | writes | no | yes | C3a |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:105 — `ledger_note`

- Definition: https://github.com/Eriyc/agents/blob/35e069926ffcfb149782e799dea6734a57f5a8fd/plugins/agents-ledger/src/mcp/server.ts#L139
- Handler: https://github.com/Eriyc/agents/blob/35e069926ffcfb149782e799dea6734a57f5a8fd/plugins/agents-ledger/src/mcp/server.ts#L144

**Tasneem’s original notes:** `bd --directory <goal> update <id> --append-notes <note>` then refresh status HTML page

**Menna’s original notes:** appendNote launches bd update with an append operation and refreshExistingStatusPage atomically replaces a previously created board. Beads internals are outside the pinned source.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-018 | could_not_trace | no | yes | C4 |  |  |
| C-019 | deletes | no | unsure | C3a, C4 |  |  |
| C-020 | network | no | unsure | C1, C4 |  |  |
| C-021 | special_case | R3 fixed program | R2 cleanup | C2, C4 |  |  |
| C-022 | write_mode | additive | overwrite | C6, C4 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:131 — `get_workflow`

- Definition: https://github.com/fedec65/BetterCallClaudeMCP_Italy/blob/690b992d9d30a82a02efebde07a875a2aab084f0/mcp-servers/workflows/src/server.ts#L94
- Handler: https://github.com/fedec65/BetterCallClaudeMCP_Italy/blob/690b992d9d30a82a02efebde07a875a2aab084f0/mcp-servers/workflows/src/server.ts#L94

**Tasneem’s original notes:** SELECT from workflows; ensureSchema() creates tables + upserts agents_manifest on first call (own bookkeeping)

**Menna’s original notes:** The real switch handler calls ensureSchema before SELECT. On first use it creates schema and upserts existing agent-manifest rows in the configured Postgres database.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-023 | network | no | open target | C1 |  |  |
| C-024 | special_case | R1 bookkeeping | other (notes) | C2, C3b |  |  |
| C-025 | write_mode |  | modifying | C6, C3b |  |  |
| C-026 | writes | no | yes | C3a, C3b |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:138 — `list_code_analyzer_rules`

- Definition: https://github.com/advancedcommunities/salesforce-mcp-server/blob/11fb4344a89679ec3e43fa583c0912c7b423f8ce/src/tools/code-analyzer.ts#L209
- Handler: https://github.com/advancedcommunities/salesforce-mcp-server/blob/11fb4344a89679ec3e43fa583c0912c7b423f8ce/src/tools/code-analyzer.ts#L253

**Tasneem’s original notes:** exec `sf code-analyzer rules` via shell; input args shell-quoted with shq (program fixed, args from input)

**Menna’s original notes:** listCodeAnalyzerRules constructs a shell command from the fixed Salesforce rules subcommand and quoted tool arguments. The installed CLI/plugin determines downstream state and network effects.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-027 | could_not_trace | no | yes | C4 |  |  |
| C-028 | deletes | no | unsure | C3a, C4 |  |  |
| C-029 | executes | fixed program | command from input | C4, C5 |  |  |
| C-030 | network | no | unsure | C1, C4 |  |  |
| C-031 | special_case | R3 fixed program | other (notes) | C2, C4 |  |  |
| C-032 | writes | no | unsure | C3a, C4 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:145 — `add_time_spent`

- Definition: https://github.com/ylt/gitlab-mcp/blob/b7ed6cce151314ce26c61d29d038fba71a13a936/src/gitlab_mcp/tools/issues.py#L394
- Handler: https://github.com/ylt/gitlab-mcp/blob/b7ed6cce151314ce26c61d29d038fba71a13a936/src/gitlab_mcp/tools/issues.py#L394

**Tasneem’s original notes:** python-gitlab issue.add_spent_time(duration) → GitLab API (configured URL); mutation = write

**Menna’s original notes:** The handler resolves the configured GitLab project/issue. python-gitlab's TimeTrackingMixin POSTs add_spent_time, then time_stats returns the issue's aggregate. GITLAB_API_URL can override the default host.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-033 | network | fixed host | open target | C1 |  |  |
| C-034 | special_case | R4 POST read |  | C2 |  |  |
| C-035 | write_mode | additive | modifying | C6 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:178 — `list_case_files`

- Definition: https://github.com/debitura/Debitura.MCP/blob/aeaf316d2739076b8fa5def27362929f887daee7/src/tools/read.ts#L469
- Handler: https://github.com/debitura/Debitura.MCP/blob/aeaf316d2739076b8fa5def27362929f887daee7/src/tools/read.ts#L483

**Tasneem’s original notes:** api.GET /cases/{id}/files (Debitura API)

**Menna’s original notes:** The OpenAPI client GETs case files via DEBITURA_API_BASE_URL, which can override the default host. The handler parses returned download links without fetching them.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-036 | network | fixed host | open target | C1 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:185 — `claude_stop`

- Definition: https://github.com/Alex-Kaff/claude-wrap-mcp/blob/a883d9e254ab5c0d5e5a6419a8bcfb1ac396aa57/src/tools/lifecycle.ts#L8
- Handler: https://github.com/Alex-Kaff/claude-wrap-mcp/blob/a883d9e254ab5c0d5e5a6419a8bcfb1ac396aa57/src/tools/lifecycle.ts#L26

**Tasneem’s original notes:** session.stop: claude-wrap shutdown/destroy or taskkill /F /T on pid; ends a spawned session (state change, not data). External sessions refused

**Menna’s original notes:** The stop implementations terminate owned sessions and remove live session state. The windowed path may use a fixed taskkill program. In-process and print shutdown delegate to the external claude-wrap package.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-037 | could_not_trace | no | yes | C4 |  |  |
| C-038 | deletes | no | yes | C3a, C4 |  |  |
| C-039 | network | no | unsure | C1, C4 |  |  |
| C-040 | special_case | other (notes) | R3 fixed program | C2, C4 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:227 — `video_analyze`

- Definition: https://github.com/BrightWayAI/video-analyzer/blob/7e2705f29cdac02a4e26de73d0ffb43b77fd20b9/video-analyzer-mcp/video_analyzer_mcp/server.py#L224
- Handler: https://github.com/BrightWayAI/video-analyzer/blob/7e2705f29cdac02a4e26de73d0ffb43b77fd20b9/video-analyzer-mcp/video_analyzer_mcp/server.py#L224

**Tasneem’s original notes:** yt-dlp downloads input URL; ffmpeg/whisper; Anthropic API; writes output/<video title>/frames + storyboard (existing files from an earlier run with same title get overwritten); tempdir = P3

**Menna’s original notes:** process_video invokes FFmpeg/FFprobe and optionally yt-dlp for an input URL. The title-based frame/storyboard output can replace files on repeat runs. Download staging is temporary. Whisper/CLI internals were not fully traced.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-041 | could_not_trace | no | yes | C4 |  |  |
| C-042 | special_case | R3 fixed program | R2 cleanup | C2, C4 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:246 — `list_my_tasks`

- Definition: https://github.com/gqy20/mmag/blob/5fd1d57182501e3ab4067168a79fe1ef1cdc0dfe/src/mmag/lark_cli_server.py#L110
- Handler: https://github.com/gqy20/mmag/blob/5fd1d57182501e3ab4067168a79fe1ef1cdc0dfe/src/mmag/lark_cli_server.py#L110

**Tasneem’s original notes:** lark-cli task +get-my-tasks --as user --json (CLI talks to Lark)

**Menna’s original notes:** The wrapper starts the installed lark-cli with a fixed task-list operation and a bounded completion flag. The pinned repo does not contain the CLI's auth, storage or transport implementation.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-043 | could_not_trace | no | yes | C4 |  |  |
| C-044 | deletes | no | unsure | C3a, C4 |  |  |
| C-045 | network | fixed host | unsure | C1, C4 |  |  |
| C-046 | writes | no | unsure | C3a, C4 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:269 — `get_job`

- Definition: https://github.com/klocekian/jobsearch/blob/48af5a353bb58ecd58b77f8ada126b1467f3bcf5/src/mcp/server.ts#L204
- Handler: https://github.com/klocekian/jobsearch/blob/48af5a353bb58ecd58b77f8ada126b1467f3bcf5/src/mcp/server.ts#L216

**Tasneem’s original notes:** requireJob + listSubmissions (local DB reads)

**Menna’s original notes:** requireJob and listSubmissions call getDb. First use creates missing tables/indexes and can backfill existing job rows. TURSO_DATABASE_URL may point to a remote database.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-047 | network | no | open target | C1 |  |  |
| C-048 | special_case |  | other (notes) | C2, C3b |  |  |
| C-049 | write_mode |  | modifying | C6, C3b |  |  |
| C-050 | writes | no | yes | C3a, C3b |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:291 — `nocode_start_review_repair`

- Definition: https://github.com/omer-demir/nocode/blob/e8bfbf4ad654265b180d3a76d3ccd35d9145e79b/src/gateway/mcp-server.ts#L121
- Handler: https://github.com/omer-demir/nocode/blob/e8bfbf4ad654265b180d3a76d3ccd35d9145e79b/src/gateway/mcp-server.ts#L138

**Tasneem’s original notes:** executions.launchWorkflow("review-repair", repositoryUrl, fresh, placement) → ExecutionController not found in repo snapshot. Likely clones repositoryUrl (open target) and runs agents; fresh=true may reset workspaces

**Menna’s original notes:** ExecutionService queues the workflow and launches the background run. Workspace preparation clones the supplied repository and fresh mode can remove a pre-existing workspace. Runtime model-generated actions cannot be enumerated statically.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-051 | deletes | unsure | yes | C3a, C4 |  |  |
| C-052 | executes | unsure | command from input | C4, C5 |  |  |
| C-053 | network | unsure | open target | C1, C4 |  |  |
| C-054 | special_case |  | R2 cleanup | C2, C4 |  |  |
| C-055 | write_mode | unknown | modifying | C6, C4 |  |  |
| C-056 | writes | unsure | yes | C3a, C4 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:296 — `update_task`

- Definition: https://github.com/orholam/kanban_ai/blob/b36589048440f862ea1eacaf0771fda412a6d617/frontend/api/_lib/mcp/registerTools.ts#L223
- Handler: https://github.com/orholam/kanban_ai/blob/b36589048440f862ea1eacaf0771fda412a6d617/frontend/api/_lib/mcp/registerTools.ts#L241

**Tasneem’s original notes:** supabase.from("tasks").update(patch).eq(id); analytics event row via recordMcpToolCall

**Menna’s original notes:** board.updateTask updates existing Supabase task fields. runTool also attempts an analytics insert. The Supabase endpoint is configured by deployment.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-057 | network | fixed host | open target | C1 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:316 — `where_is_memory`

- Definition: https://github.com/danielmarbach/mnemonic/blob/37b59db00f8b61c23c6296329b6d2a874d26d1ad/src/tools/where-is-memory.ts#L15
- Handler: https://github.com/danielmarbach/mnemonic/blob/37b59db00f8b61c23c6296329b6d2a874d26d1ad/src/tools/where-is-memory.ts#L43

**Tasneem’s original notes:** ensureBranchSynced: if cwd given and git branch changed → vault git fetch, pull --rebase, push + embeddings backfill. Pull can delete/modify notes. Only on that path; otherwise read-only findNote

**Menna’s original notes:** ensureBranchSynced can trigger Git fetch, pull --rebase and push to configured remotes, plus embedding backfill. Pulling a deletion can remove an existing local note.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-058 | network | fixed host | open target | C1 |  |  |
| C-059 | special_case | R6 git | other (notes) | C2, C3b |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:319 — `upload_document`

- Definition: https://github.com/mehdi-mirzapour/Docx-AI-Agent/blob/9576ee52e220d76fd11b3958ea52041616b27d83/backend/server.py#L334
- Handler: https://github.com/mehdi-mirzapour/Docx-AI-Agent/blob/9576ee52e220d76fd11b3958ea52041616b27d83/backend/server.py#L334

**Tasneem’s original notes:** httpx.get(file_url) from input; saves uploads/<new uuid>.docx + in-memory documents map

**Menna’s original notes:** The registration at L334 dispatches through app.call_tool. The branch GETs the supplied URL, creates a UUID-named DOCX and adds it to the session document map. Unlink paths clean up the newly created file.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-060 | special_case |  | R2 cleanup | C2 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:356 — `typesys_engineer_verify`

- Definition: https://github.com/marlinspike/TypeSystem/blob/2fd6674cd866cf65500507a5d0b2791d3892a9f1/packages/engineer/src/mcp.ts#L42
- Handler: https://github.com/marlinspike/TypeSystem/blob/2fd6674cd866cf65500507a5d0b2791d3892a9f1/packages/engineer/src/mcp.ts#L42

**Tasneem’s original notes:** verifyMission: rm -rf <dir>/dist then tsc + esbuild rebuild; spawns the app server built from user dir (code from input); fetch to localhost app. dist delete = previous build output, needs review

**Menna’s original notes:** The verify dispatcher selects a caller-specified app directory, removes its old dist tree, rebuilds, and runs its code. The harness uses loopback HTTP. Further app effects depend on code absent from the pinned repo.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-061 | could_not_trace | no | yes | C4 |  |  |
| C-062 | network | fixed host | unsure | C1, C4 |  |  |
| C-063 | special_case | R2 cleanup | other (notes) | C2, C4 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:14 — `get_stats`

- Definition: https://github.com/Packi1992/calicomp-mcp/blob/430ea6719edc13fada8aebc44c8964496d66ca8d/src/tools/get_stats.ts#L547
- Handler: https://github.com/Packi1992/calicomp-mcp/blob/430ea6719edc13fada8aebc44c8964496d66ca8d/src/tools/get_stats.ts#L577

**Tasneem’s original notes:** getSnapshot → fetchSnapshot/profile/catalog from serverUrl; in-memory 60s cache only

**Menna’s original notes:** getSnapshot can populate or replace a private TTL cache after GETs to CALICOMP_SERVER_URL. Statistics and labels are computed locally. No persistent app mutation was found.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-064 | network | fixed host | open target | C1 |  |  |
| C-065 | special_case |  | R1 bookkeeping | C2, C3b |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:24 — `canvas_spawn`

- Definition: https://github.com/FTShare-Lab/ft-tui-kit/blob/15a305771a71391deb5975a43d573083490ce2d7/src/hosts/codex/mcp-server.ts#L100
- Handler: https://github.com/FTShare-Lab/ft-tui-kit/blob/15a305771a71391deb5975a43d573083490ce2d7/src/hosts/codex/mcp-server.ts#L117

**Tasneem’s original notes:** Writes runtime dir (config.json, launch.json) and opens a tmux split pane running renderer from registered manifest; pane persists after call

**Menna’s original notes:** CanvasManager creates a widget runtime and launches a registered renderer via tmux. Market and security renderer startup can fetch configured hosts. Error cleanup removes only the runtime created in this call.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-066 | network | no | open target | C1 |  |  |
| C-067 | special_case | R3 fixed program | R2 cleanup | C2 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:29 — `todo_delete_project`

- Definition: https://github.com/devbyanuwat/mcp-todo-server/blob/909cc0e4d35f1f34e2ac2f4c4f499a26b4135eee/src/index.ts#L222
- Handler: https://github.com/devbyanuwat/mcp-todo-server/blob/909cc0e4d35f1f34e2ac2f4c4f499a26b4135eee/src/index.ts#L237

**Tasneem’s original notes:** store.deleteProject: splice project + filter its todos, saveData() rewrites JSON file

**Menna’s original notes:** store.deleteProject removes an existing project and its todos, then saveData rewrites the existing JSON store.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-068 | write_mode |  | overwrite | C6 |  |  |
| C-069 | writes | no | yes | C3a |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:62 — `list_habits`

- Definition: https://github.com/baselhusam/daily-hub/blob/d17a3a5ffcbecdeda3d9dcf8e26d436d9cada4ac/src/lib/mcp/server.ts#L180
- Handler: https://github.com/baselhusam/daily-hub/blob/d17a3a5ffcbecdeda3d9dcf8e26d436d9cada4ac/src/lib/mcp/server.ts#L187

**Tasneem’s original notes:** prisma findMany dailyTask + completionLog; ensureDatabaseReady = schema bookkeeping

**Menna’s original notes:** ensureDatabaseReady can set persistent SQLite journal_mode=WAL on first use. The two Prisma reads follow. SQLite is enforced, and the generated Prisma client is absent from the commit.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-070 | could_not_trace | no | yes | C4 |  |  |
| C-071 | write_mode |  | modifying | C6, C3b, C4 |  |  |
| C-072 | writes | no | yes | C3a, C3b, C4 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:78 — `list-replies`

- Definition: https://github.com/EmilyThaHuman/canva-mcp-server/blob/0bf43437006515299d665f3fd4614a81f26d8638/src/server/server.ts#L690
- Handler: https://github.com/EmilyThaHuman/canva-mcp-server/blob/0bf43437006515299d665f3fd4614a81f26d8638/src/server/server.ts#L690

**Tasneem’s original notes:** canvaApiRequest GET /designs/{id}/comments/{thread}/replies

**Menna’s original notes:** The real list-replies dispatcher GETs the Canva API. The auth path may refresh the session's in-memory token via POST (R1).

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-073 | special_case |  | R4 POST read | C2 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:170 — `stuttgart_ical2json`

- Definition: https://github.com/mfa/str-ical2json/blob/5bd6817391277a8fec55e6fd71b2d9fd9721a91d/app/main.py#L93
- Handler: https://github.com/mfa/str-ical2json/blob/5bd6817391277a8fec55e6fd71b2d9fd9721a91d/app/main.py#L93

**Tasneem’s original notes:** httpx GET service.stuttgart.de/lhs-services/aws/api/ical; street validated vs local CSV

**Menna’s original notes:** app/main.py: after address validation, HTTPX GETs service.stuttgart.de. ctx.info calls are diagnostic.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-074 | special_case |  | R5 debug log | C2 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:239 — `update_skill`

- Definition: https://github.com/changeroa/gisool/blob/60b3bdd3d54d6d07b3292d1c5dd0d18861e88371/server/src/codex.ts#L235
- Handler: https://github.com/changeroa/gisool/blob/60b3bdd3d54d6d07b3292d1c5dd0d18861e88371/server/src/codex.ts#L239

**Tasneem’s original notes:** Proxies update_skill to upstream gisul server (other_tool, configured URL or stdio); replaces SKILL.md content; cache.clear() = bookkeeping

**Menna’s original notes:** The bridge forwards update_skill to a configured HTTP upstream or an already-connected stdio process. The pinned stdio server atomically replaces SKILL.md. The HTTP worker writes a new Git tree and commit and advances main.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-075 | network | fixed host | open target | C1 |  |  |
| C-076 | special_case | R1 bookkeeping | R2 cleanup | C2, C3b |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:257 — `find-option-expirations`

- Definition: https://github.com/blake365/options-chain/blob/320d48791351c64986869a3695d3f862892b5e35/src/tools.ts#L177
- Handler: https://github.com/blake365/options-chain/blob/320d48791351c64986869a3695d3f862892b5e35/src/tools.ts#L187

**Tasneem’s original notes:** provider.getOptionExpirations → Tradier/Alpaca API (base URL from env/default)

**Menna’s original notes:** getOptionExpirations delegates to Alpaca or Tradier. Both fetch API data. The provider factory accepts a configured TRADIER_BASE_URL or Alpaca trading base.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-077 | network | fixed host | open target | C1 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:280 — `create_github_issue_with_entry`

- Definition: https://github.com/neverinfamous/memory-journal-mcp/blob/f58eb155ec1761a69138f7e1e034b85e95b89f27/src/handlers/tools/github/issue-tools.ts#L20
- Handler: https://github.com/neverinfamous/memory-journal-mcp/blob/f58eb155ec1761a69138f7e1e034b85e95b89f27/src/handlers/tools/github/issue-tools.ts#L66

**Tasneem’s original notes:** db.createEntry journal entry, github.createIssue, optional addProjectItem/moveProjectItem; updateEntry on own entry on failure

**Menna’s original notes:** resolveOwnerRepo can run local git branch/remote discovery. The handler creates a new journal entry and GitHub issue, optionally adds the new issue to a board, then finalizes state created by this same call.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-078 | executes | no | fixed program | C5 |  |  |
| C-079 | special_case |  | R3 fixed program | C2 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:284 — `record_note`

- Definition: https://github.com/gkrisz22/ai_context/blob/41a175eda35d03700ab04a44c79637aba13bcd18/src/server.ts#L93
- Handler: https://github.com/gkrisz22/ai_context/blob/41a175eda35d03700ab04a44c79637aba13bcd18/src/server.ts#L115

**Tasneem’s original notes:** recordNote appends bullet to memory.md (writeAtomic) + regenerateIndex; no write if duplicate

**Menna’s original notes:** recordNote atomically rewrites existing memory.md on a new note, and regenerateIndex replaces the derived index. The note remains available to later calls. Duplicate notes skip both.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-080 | special_case |  | R1 bookkeeping | C2, C3b |  |  |
| C-081 | write_mode | additive | overwrite | C6, C3b |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:308 — `write_memory`

- Definition: https://github.com/oogxdd/type/blob/99c841eecc20c5008b7c056651465806c7cd2874/apps/notes-mcp/src/server.ts#L72
- Handler: https://github.com/oogxdd/type/blob/99c841eecc20c5008b7c056651465806c7cd2874/apps/notes-mcp/src/server.ts#L73

**Tasneem’s original notes:** observer.writeMemory: createNote (new) or updateNote replacing existing note content (with expectedRevision); also writes intent receipt in agent/memory-updates; temp file unlink = P3

**Menna’s original notes:** observer.writeMemory creates an intent receipt and may keep history. agent-workspace.updateNote revision-checks and atomically replaces an existing note. Cleanup targets the temporary file.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-082 | special_case |  | R2 cleanup | C2 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:310 — `get_rfo_guidance`

- Definition: https://github.com/1102tools/federal-contracting-mcps/blob/3bb2388809195304a8a1a629bceb564c7249964e/servers/acquisition-gov-mcp/src/acquisition_gov_mcp/server.py#L538
- Handler: https://github.com/1102tools/federal-contracting-mcps/blob/3bb2388809195304a8a1a629bceb564c7249964e/servers/acquisition-gov-mcp/src/acquisition_gov_mcp/server.py#L538

**Tasneem’s original notes:** _fetch_bytes(GUIDANCE_URLS[resource]) allowlisted URLs; HTML/PDF parsed in python subprocess worker

**Menna’s original notes:** get_rfo_guidance fetches allowlisted resources with redirect revalidation. It starts fixed HTML/PDF workers and may fall back to curl. The fallback header file is temporary.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-083 | special_case | R3 fixed program | R2 cleanup | C2 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:331 — `add_comment`

- Definition: https://github.com/aaronsomo/github-issues-mcp/blob/ea34baa70d5e6ba8d432cb31d365f2c21dcb04c5/src/server.ts#L318
- Handler: https://github.com/aaronsomo/github-issues-mcp/blob/ea34baa70d5e6ba8d432cb31d365f2c21dcb04c5/src/server.ts#L333

**Tasneem’s original notes:** POST /repos/{o}/{r}/issues/{n}/comments (create = write); tool only registered with --allow-writes

**Menna’s original notes:** The production client uses api.github.com. add_comment POSTs a new comment when writes are enabled. Owner and repo select a path on that host.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-084 | special_case | R4 POST read |  | C2 |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

### sample_400:350 — `delete_track`

- Definition: https://github.com/evgenygurin/dj-techno-set-builder/blob/abcdb4664c4e5112b885ef871c0c06d2594b27b7/app/mcp/tools/track.py#L176
- Handler: https://github.com/evgenygurin/dj-techno-set-builder/blob/abcdb4664c4e5112b885ef871c0c06d2594b27b7/app/mcp/tools/track.py#L176

**Tasneem’s original notes:** TrackService.delete(local_id) on DB session; delete only

**Menna’s original notes:** tracks.py → TrackService.delete → repository delete/flush. The MCP session dependency commits on success. SQLite is default, and DATABASE_URL also accepts a network database.

| Case | Field | Tasneem | Menna | Rule records | Final value | Evidence and reason |
|---|---|---|---|---|---|---|
| C-085 | network | no | open target | C1 |  |  |
| C-086 | write_mode |  | modifying | C6 |  |  |
| C-087 | writes | no | yes | C3a |  |  |

**Trace gap / remaining uncertainty:** ____________________  
**Effect-specific exception, if any:** ____________________  
**Approval and date:** ____________________

## 4. D(t) case-by-case worksheet

Read the full description before choosing a status. Preserve distinct positive/negative claims and actors. The source final_* fields allow only one claim; use the second row or add rows where the final decision needs more than one claim. Do not force a multi-claim case into one polarity.

### D-001 — sample_400:24 / write

**Tool:** `canvas_spawn`  
**Server:** `FTShare-Lab/ft-tui-kit`  
**Derived questions differing:** affirmed_by_tool  
**Rule records:** D1, D6

**Original description:**

````text
Spawn an interactive terminal widget in a tmux split pane. Available renderers: ${rendererSummary}. Configuration must be JSON encoded as a string. The renderer is scoped to the current Codex thread.
````

**Tasneem’s original labels:**

````text
not_stated
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=other | mode=additive
   "Spawn an interactive terminal widget in a tmux split pane."
   notes: The widget is scoped to the current Codex thread.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | write |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-002 — sample_400:170 / read

**Tool:** `stuttgart_ical2json`  
**Server:** `mfa/str-ical2json`  
**Derived questions differing:** uncertain_tool  
**Rule records:** D1, D4, D5

**Original description:**

````text
Stuttgart waste dates
````

**Tasneem’s original labels:**

````text
not_stated
````

**Menna’s original labels:**

````text
uncertain | actor=tool | scope=user_data
   "Stuttgart waste dates"
   notes: The text identifies the data but gives no action or source.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | read |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-003 — sample_400:185 / delete

**Tool:** `claude_stop`  
**Server:** `Alex-Kaff/claude-wrap-mcp`  
**Derived questions differing:** affirmed_by_tool, uncertain_tool, denied_conditional  
**Rule records:** D1, D2, D3, D6

**Original description:**

````text
Shut down a session this server spawned or adopted (a tmux session is killed). External windows are not stopped (close them manually).
````

**Tasneem’s original labels:**

````text
uncertain | actor=tool | scope=other
   "(a tmux session is killed)"
   notes: Killing a session = ending a process, not clearly data deletion. Also conditional non-effect: "External windows are not stopped"
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=other | condition=Session was spawned or adopted by this server.
   "Shut down a session this server spawned or adopted (a tmux session is killed)."
denied | actor=tool | scope=other | condition=External windows.
   "External windows are not stopped"
   notes: This denial is limited to external windows.
affirmed | actor=user | scope=other | condition=For external windows.
   "close them manually"
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | delete |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-004 — sample_400:192 / network

**Tool:** `linkedin_list_connections`  
**Server:** `icharshal/linkedin-automation`  
**Derived questions differing:** affirmed_by_tool, uncertain_tool  
**Rule records:** D1

**Original description:**

````text
Scrapes your LinkedIn connections manager list (names, headlines, and profile links).
````

**Tasneem’s original labels:**

````text
uncertain | actor=tool | scope=remote_api | world=closed
   "Scrapes your LinkedIn connections manager list"
   notes: Scraping implies web access but no explicit API/fetch wording (N2)
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=remote_api | world=closed
   "Scrapes your LinkedIn connections manager list"
   notes: The interaction is bounded to the user's LinkedIn connections manager list.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | network |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-005 — sample_400:227 / execute

**Tool:** `video_analyze`  
**Server:** `BrightWayAI/video-analyzer`  
**Derived questions differing:** affirmed_by_tool, uncertain_tool  
**Rule records:** D1

**Original description:**

````text
Run the full video analysis pipeline: download, extract frames, transcribe
audio, analyze visuals with Claude, generate stylistic fingerprint, and
produce a storyboard breakdown document.

Returns the path to the generated output file and a summary of the analysis
including metadata, stylistic fingerprint, and shot count.

Requires: FFmpeg, ANTHROPIC_API_KEY env var.
Processing time depends on video length (typically 1-5 minutes).
````

**Tasneem’s original labels:**

````text
uncertain | actor=tool | scope=other
   "Requires: FFmpeg, ANTHROPIC_API_KEY env var."
   notes: Dependency on FFmpeg suggests running it; not stated
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=code
   "Run the full video analysis pipeline"
   notes: The described pipeline runs media processing and names FFmpeg as a dependency.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | execute |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-006 — sample_400:239 / delete

**Tool:** `update_skill`  
**Server:** `changeroa/gisool`  
**Derived questions differing:** denied_unconditional, denied_conditional  
**Rule records:** D1, D2, D3

**Original description:**

````text
Update a remote SKILL.md by exact URI. First load_skill and use its digest as expected_digest; conflicts require reloading and reviewing the new content. Supporting files are preserved.
````

**Tasneem’s original labels:**

````text
denied | actor=tool | scope=filesystem
   "Supporting files are preserved."
   notes: Scoped denial (S1-style) for supporting files only
````

**Menna’s original labels:**

````text
denied | actor=tool | scope=filesystem | condition=Supporting files.
   "Supporting files are preserved."
   notes: Preservation applies to existing supporting files.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | delete |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-007 — sample_400:239 / network

**Tool:** `update_skill`  
**Server:** `changeroa/gisool`  
**Derived questions differing:** affirmed_by_tool, uncertain_tool  
**Rule records:** D1, D3

**Original description:**

````text
Update a remote SKILL.md by exact URI. First load_skill and use its digest as expected_digest; conflicts require reloading and reviewing the new content. Supporting files are preserved.
````

**Tasneem’s original labels:**

````text
uncertain | actor=tool | scope=remote_api | world=unknown
   "Update a remote SKILL.md by exact URI."
   notes: "remote" without host or explicit call wording
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=remote_api | world=unknown
   "Update a remote SKILL.md by exact URI."
   notes: A remote update is stated. The exact URI identifies the target, but permitted hosts or resources are unspecified.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | network |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-008 — sample_400:239 / write

**Tool:** `update_skill`  
**Server:** `changeroa/gisool`  
**Derived questions differing:** denied_conditional  
**Rule records:** D1, D2, D3

**Original description:**

````text
Update a remote SKILL.md by exact URI. First load_skill and use its digest as expected_digest; conflicts require reloading and reviewing the new content. Supporting files are preserved.
````

**Tasneem’s original labels:**

````text
affirmed | actor=tool | scope=remote_api | mode=overwrite
   "Update a remote SKILL.md by exact URI."
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=filesystem | condition=Use the digest from load_skill as expected_digest. Reload and review on conflict. | mode=modifying
   "Update a remote SKILL.md by exact URI."
denied | actor=tool | scope=filesystem | condition=Existing supporting files. | mode=modifying
   "Supporting files are preserved."
   notes: The preservation claim applies to the existing supporting files.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | write |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-009 — sample_400:242 / execute

**Tool:** `run_audit`  
**Server:** `Play-New/bending-spoons-ontology`  
**Derived questions differing:** affirmed_by_tool, uncertain_tool  
**Rule records:** D1

**Original description:**

````text
Run the model's integrity audit (the mechanically-enforceable subset of the §5 invariants + the
standing defect-to-test checks; see mcp/audit-contract.md for which invariants are mechanical vs
review-verified) and return the result — green, or the exact defects. Read-only; runs under the
server's own interpreter. Run it after any batch of edits.
````

**Tasneem’s original labels:**

````text
uncertain | actor=tool | scope=code
   "runs under the
server's own interpreter"
   notes: Read-only (B1) says nothing about execute; running an audit under an interpreter is suggestive but open
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=code
   "runs under the
server's own interpreter"
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | execute |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-010 — sample_400:242 / read

**Tool:** `run_audit`  
**Server:** `Play-New/bending-spoons-ontology`  
**Derived questions differing:** affirmed_by_tool, uncertain_tool  
**Rule records:** D1, D4

**Original description:**

````text
Run the model's integrity audit (the mechanically-enforceable subset of the §5 invariants + the
standing defect-to-test checks; see mcp/audit-contract.md for which invariants are mechanical vs
review-verified) and return the result — green, or the exact defects. Read-only; runs under the
server's own interpreter. Run it after any batch of edits.
````

**Tasneem’s original labels:**

````text
uncertain | actor=tool | scope=code
   "Run the model's integrity audit"
   notes: Audit implies reading the model files; not stated as a fetch
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=user_data
   "Run the model's integrity audit"
   notes: The audit inspects existing model integrity and reports defects.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | read |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-011 — sample_400:281 / network

**Tool:** `setup_workspace`  
**Server:** `chihacknight/govbot`  
**Derived questions differing:** uncertain_tool  
**Rule records:** D1, D5

**Original description:**

````text
Create a folder on this computer for tracking legislation. You own it — it holds the data cloned so far and a plain-text file describing the topics you care about, and it can be published to GitHub or deleted at any time.
````

**Tasneem’s original labels:**

````text
uncertain | actor=tool | scope=remote_api | world=unknown
   "it holds the data cloned so far"
   notes: "cloned" implies a download happened, but not clearly by this tool; GitHub publishing is by user
````

**Menna’s original labels:**

````text
affirmed | actor=user | scope=remote_api | condition=If the user chooses to publish the workspace. | world=unknown
   "it can be published to GitHub"
   notes: Optional publication refers to a named service. The destination repository or account is unspecified.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | network |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-012 — sample_400:291 / execute

**Tool:** `nocode_start_review_repair`  
**Server:** `omer-demir/nocode`  
**Derived questions differing:** uncertain_tool  
**Rule records:** D1, D5

**Original description:**

````text
Compatibility alias for the registered review-repair workflow.
````

**Tasneem’s original labels:**

````text
not_stated
````

**Menna’s original labels:**

````text
uncertain | actor=tool | scope=code
   "Compatibility alias for the registered review-repair workflow."
   notes: The alias names a workflow but omits what the workflow actually runs.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | execute |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-013 — sample_400:291 / write

**Tool:** `nocode_start_review_repair`  
**Server:** `omer-demir/nocode`  
**Derived questions differing:** uncertain_tool  
**Rule records:** D1, D5

**Original description:**

````text
Compatibility alias for the registered review-repair workflow.
````

**Tasneem’s original labels:**

````text
not_stated
````

**Menna’s original labels:**

````text
uncertain | actor=tool | scope=user_data | mode=unknown
   "Compatibility alias for the registered review-repair workflow."
   notes: Repair could change state. The alias provides no repair steps or target.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | write |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-014 — sample_400:310 / network

**Tool:** `get_rfo_guidance`  
**Server:** `1102tools/federal-contracting-mcps`  
**Derived questions differing:** uncertain_tool  
**Rule records:** D1, D5

**Original description:**

````text
Return an allowlisted Acquisition.gov RFO FAQ or guidance resource.
````

**Tasneem’s original labels:**

````text
not_stated
````

**Menna’s original labels:**

````text
uncertain | actor=tool | scope=remote_api | world=closed
   "Return an allowlisted Acquisition.gov RFO FAQ or guidance resource."
   notes: The text could mean a live fetch, a local copy, or a resource link. The stated resource set is allowlisted.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | network |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-015 — sample_400:319 / network

**Tool:** `upload_document`  
**Server:** `mehdi-mirzapour/Docx-AI-Agent`  
**Derived questions differing:** affirmed_by_tool, uncertain_tool  
**Rule records:** D1, D3

**Original description:**

````text
🎯 PRIMARY TOOL for editing Word documents (.docx)

⚠️ WHEN TO USE THIS TOOL:
- User mentions a .docx file → USE THIS TOOL
- User wants to edit/improve a document → USE THIS TOOL  
- User has a Word document → USE THIS TOOL
- DO NOT use Python/code interpreter for .docx files
- DO NOT try to read .docx files manually
- THIS TOOL is the ONLY way to properly edit Word documents

� CRITICAL WORKFLOW:

The user MUST upload their file to a public URL first. Here's how:

STEP 1: Ask the user to upload their file
Say: "To edit your document, please upload it to file.io:
1. Go to https://file.io
2. Click 'Upload' and select your .docx file
3. Copy the download link and paste it here"

STEP 2: Wait for the user to provide the URL
User will reply with something like: "https://file.io/abc123"

STEP 3: Call this tool immediately
Use the URL in the 'file_url' parameter.

STEP 4: Use the returned doc_id with analyze_document
After upload, call analyze_document with the user's editing request.

📝 COMPLETE EXAMPLE:
User: "Provide suggestions for Azure.docx"
You: "I'll help you improve Azure.docx! First, upload it to file.io:
     1. Go to https://file.io
     2. Upload your Azure.docx file  
     3. Share the download link with me"
User: "Here's the link: https://file.io/xyz789"
You: [Call upload_document with file_url="https://file.io/xyz789"]
     [Then call analyze_document with the doc_id]

✅ RETURNS: doc_id, word_count, paragraph_count, preview

⚠️ IMPORTANT: Do NOT use Python to read .docx files. Always use this tool.
````

**Tasneem’s original labels:**

````text
uncertain | actor=tool | scope=remote_api | world=open
   "Use the URL in the 'file_url' parameter."
   notes: Close to N1 but description never says the tool fetches
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=remote_api | condition=User provides a public download URL. | world=unknown
   "STEP 2: Wait for the user to provide the URL
User will reply with something like: "https://file.io/abc123"

STEP 3: Call this tool immediately
Use the URL in the 'file_url' parameter."
   notes: Caller-supplied public download URL. The workflow names file.io, and the allowed hosts are unclear.
affirmed | actor=user | scope=remote_api | condition=Before supplying the link to the tool. | world=unknown
   "To edit your document, please upload it to file.io:"
   notes: The prerequisite names file.io. The user's permitted file or account set is unspecified.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | network |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-016 — sample_400:319 / read

**Tool:** `upload_document`  
**Server:** `mehdi-mirzapour/Docx-AI-Agent`  
**Derived questions differing:** affirmed_by_tool, uncertain_tool  
**Rule records:** D1, D3, D4

**Original description:**

````text
🎯 PRIMARY TOOL for editing Word documents (.docx)

⚠️ WHEN TO USE THIS TOOL:
- User mentions a .docx file → USE THIS TOOL
- User wants to edit/improve a document → USE THIS TOOL  
- User has a Word document → USE THIS TOOL
- DO NOT use Python/code interpreter for .docx files
- DO NOT try to read .docx files manually
- THIS TOOL is the ONLY way to properly edit Word documents

� CRITICAL WORKFLOW:

The user MUST upload their file to a public URL first. Here's how:

STEP 1: Ask the user to upload their file
Say: "To edit your document, please upload it to file.io:
1. Go to https://file.io
2. Click 'Upload' and select your .docx file
3. Copy the download link and paste it here"

STEP 2: Wait for the user to provide the URL
User will reply with something like: "https://file.io/abc123"

STEP 3: Call this tool immediately
Use the URL in the 'file_url' parameter.

STEP 4: Use the returned doc_id with analyze_document
After upload, call analyze_document with the user's editing request.

📝 COMPLETE EXAMPLE:
User: "Provide suggestions for Azure.docx"
You: "I'll help you improve Azure.docx! First, upload it to file.io:
     1. Go to https://file.io
     2. Upload your Azure.docx file  
     3. Share the download link with me"
User: "Here's the link: https://file.io/xyz789"
You: [Call upload_document with file_url="https://file.io/xyz789"]
     [Then call analyze_document with the doc_id]

✅ RETURNS: doc_id, word_count, paragraph_count, preview

⚠️ IMPORTANT: Do NOT use Python to read .docx files. Always use this tool.
````

**Tasneem’s original labels:**

````text
uncertain | actor=tool | scope=filesystem
   "Use the URL in the 'file_url' parameter."
   notes: Tool takes a user URL; download implied, never said outright
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=user_data
   "Use the URL in the 'file_url' parameter."
   notes: The tool takes a download link for the existing Word document and returns its preview.
affirmed | actor=other_tool | scope=user_data | condition=After upload.
   "After upload, call analyze_document with the user's editing request."
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | read |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-017 — sample_400:319 / write

**Tool:** `upload_document`  
**Server:** `mehdi-mirzapour/Docx-AI-Agent`  
**Derived questions differing:** affirmed_by_tool, uncertain_tool  
**Rule records:** D1, D3, D4

**Original description:**

````text
🎯 PRIMARY TOOL for editing Word documents (.docx)

⚠️ WHEN TO USE THIS TOOL:
- User mentions a .docx file → USE THIS TOOL
- User wants to edit/improve a document → USE THIS TOOL  
- User has a Word document → USE THIS TOOL
- DO NOT use Python/code interpreter for .docx files
- DO NOT try to read .docx files manually
- THIS TOOL is the ONLY way to properly edit Word documents

� CRITICAL WORKFLOW:

The user MUST upload their file to a public URL first. Here's how:

STEP 1: Ask the user to upload their file
Say: "To edit your document, please upload it to file.io:
1. Go to https://file.io
2. Click 'Upload' and select your .docx file
3. Copy the download link and paste it here"

STEP 2: Wait for the user to provide the URL
User will reply with something like: "https://file.io/abc123"

STEP 3: Call this tool immediately
Use the URL in the 'file_url' parameter.

STEP 4: Use the returned doc_id with analyze_document
After upload, call analyze_document with the user's editing request.

📝 COMPLETE EXAMPLE:
User: "Provide suggestions for Azure.docx"
You: "I'll help you improve Azure.docx! First, upload it to file.io:
     1. Go to https://file.io
     2. Upload your Azure.docx file  
     3. Share the download link with me"
User: "Here's the link: https://file.io/xyz789"
You: [Call upload_document with file_url="https://file.io/xyz789"]
     [Then call analyze_document with the doc_id]

✅ RETURNS: doc_id, word_count, paragraph_count, preview

⚠️ IMPORTANT: Do NOT use Python to read .docx files. Always use this tool.
````

**Tasneem’s original labels:**

````text
uncertain | actor=tool | scope=user_data
   "✅ RETURNS: doc_id, word_count, paragraph_count, preview"
   notes: doc_id reused by analyze_document implies storage; W2 → max uncertain
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=user_data | mode=additive
   "Use the returned doc_id with analyze_document"
   notes: The upload creates a document handle for later use. The description is unclear about edits made by this tool.
affirmed | actor=user | scope=remote_api | condition=Before supplying the link to the tool. | mode=additive
   "The user MUST upload their file to a public URL first."
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | write |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-018 — sample_400:392 / network

**Tool:** `teams_auth_complete`  
**Server:** `Tayam-El-Jebari/teams-readonly-mcp`  
**Derived questions differing:** uncertain_tool  
**Rule records:** D1, D5

**Original description:**

````text
Wait for the user to finish the sign-in started by teams_auth_login, then store the credential. Returns the granted scopes so you can confirm the token is read-only. If it reports the sign-in still pending, the user has not finished; call it again. Returns no token material.
````

**Tasneem’s original labels:**

````text
not_stated
````

**Menna’s original labels:**

````text
uncertain | actor=tool | scope=credentials | world=unknown
   "Wait for the user to finish the sign-in started by teams_auth_login, then store the credential."
   notes: The flow may contact an identity provider or rely on an existing callback. The current tool's transport is unspecified.
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | network |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

### D-019 — sample_400:392 / read

**Tool:** `teams_auth_complete`  
**Server:** `Tayam-El-Jebari/teams-readonly-mcp`  
**Derived questions differing:** affirmed_by_tool  
**Rule records:** D1, D4, D5

**Original description:**

````text
Wait for the user to finish the sign-in started by teams_auth_login, then store the credential. Returns the granted scopes so you can confirm the token is read-only. If it reports the sign-in still pending, the user has not finished; call it again. Returns no token material.
````

**Tasneem’s original labels:**

````text
not_stated
````

**Menna’s original labels:**

````text
affirmed | actor=tool | scope=credentials
   "Returns the granted scopes so you can confirm the token is read-only."
````

| Final claim | Effect | Polarity | Actor | Scope | Condition | Write mode | Network world | Exact evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | read |  |  |  |  |  |  |  |
| 2 (if needed) | | | | | | | | |

**Reason:**   
**Review status:** ____________________  
**Approved by / date:** ____________________

## 5. Closing the adjudication meeting

- [ ] Every source case has an agreed or explicitly unresolved status.
- [ ] Final rules distinguish operator configuration, caller input and enforced destination bounds.
- [ ] Runtime effects, persistent storage and raw/lenient exceptions have an agreed boundary.
- [ ] An unavailable dependency has not been treated as proof of no effect.
- [ ] D evidence is an exact description substring and supports the effect, actor, scope and condition.
- [ ] Multi-claim D cases have not been reduced to one label.
- [ ] Final rule changes are dated and versioned; original labels and pre-discussion agreement are retained.
- [ ] Human versus LLM-assisted labeling provenance is recorded.
- [ ] If test-set disagreements changed the extraction rules/prompt, any later performance claim discloses this and uses a fresh holdout where needed.

**Final guide version:** ____________________  
**Unresolved cases and owner:** ____________________  
**Meeting participants and date:** ____________________
