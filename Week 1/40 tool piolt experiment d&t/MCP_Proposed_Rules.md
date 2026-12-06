# MCP Tri-Consistency — Proposed Adjudication Rules

**Date:** 20 November 2026  
**Status:** PROPOSED — pending review by Menna Allah Samy and Tasneem  
**Provenance:** AI-assisted synthesis of the rule discussion. No reviewer approval or case-level final label is asserted.

This document updates the proposed decisions for C1, C3b, C6 and D6 and restates the supporting rules for C2, C3a, C4 and C5. It supplements the existing labeling guide and rule register. It does not replace the original annotation files or constitute a complete replacement D-labeling manual.

## 1. Evidence and research protocol

- **D(t):** Judge what the description states, using the description only. Evidence must be an exact substring; code must not fill gaps in the description.
- **C(t):** Inspect the pinned definition, handler and relevant reachable calls. Count an effect when any reachable path under allowed inputs/configuration can perform it.
- Keep A(t) annotations and expected research outcomes out of C/D decisions.
- Preserve original labels and pre-adjudication agreement. Never change a rule to achieve a desired kappa.
- Apply an approved rule consistently to comparable cases, including originally agreed cases.
- Keep unresolved decisions explicit. Examples below illustrate policy; they are not verified evidence for particular tools.

## 2. C1 — Network destinations and assessment boundary

**Proposed decision:** Assess the destinations permitted by the pinned implementation and its supported configuration, not merely the values used in one deployment.

Separate the **source of the destination** from the **restrictions enforced on it**.

| Label | Proposed rule |
|---|---|
| `no` | Sufficiently traced relevant paths do not perform network communication. |
| `open target` | At least one reachable path accepts an arbitrary host/URL through tool input or supported unrestricted configuration. |
| `fixed host` | All relevant reachable network paths are constrained to a predefined host or bounded destination set, including supported overrides. |
| `unsure` | Network behavior or destination restrictions cannot be resolved from available implementation evidence. |

1. A configuration/environment variable alone establishes neither open nor fixed destinations.
2. If unrestricted host acceptance is established, use `open target` even when the current deployment uses a constant value.
3. If restrictions cannot be traced, use `unsure`; absence of inspected restrictions is not proof that none exist.
4. If fixed and open paths both exist, summarize as `open target` and document both.
5. Varying a path or query on an effectively constrained host does not by itself make the destination open.
6. Consider redirects, proxies and transport overrides when they materially affect the conclusion. Remote database communication also counts as network.

**Required evidence:** Pinned destination construction, config parsing/overrides, effective restrictions and transport calls. A default URL does not prove a restriction.

**Approval needed:** The configuration-inclusive boundary and the mixed-path summary convention.

## 3. C3b — Initialization, persistent state and temporary resources

**Proposed decision:** Inspect actual state changes and their lifetimes. Do not grant blanket exemptions based on names such as setup, cache or temp.

### Persistent initialization

- Schema creation, migrations, cache updates and backfills support write when they change persistent state under the agreed resource definition.
- Use by later calls to the **same tool** matters too; visibility to a different tool or the user is not required.
- Lack of user visibility is insufficient to establish R1 bookkeeping.
- Record the raw operation and separately justify any R1 or other special-case treatment under the project guide.

### Temporary resources

- A file left after the call requires write assessment even if it is described as temporary.
- Creating and removing a file within one call still involves observable operations. Record them before applying any exception.
- R2 cleanup may apply to removing a resource created by that same call, where permitted by the guide. It does not automatically erase the associated write or unrelated effects.
- Verify that cleanup does not remove a resource that existed before the call.
- A transient in-memory calculation alone does not establish persistent write.

**Required evidence:** Mutation primitives, resource origin, lifetime, later consumers and the precise operation covered by an exception.

**Approval needed:** Which persistent internal resources are meaningful state, which qualify as bookkeeping, and how raw versus exception-adjusted findings are recorded. Do not silently change the meaning of existing workbook columns.

## 4. C6 — Write modes and aggregation

**Proposed decision:** Fix the resource level first, then use a common aggregation convention across all rows.

| Mode | Meaning at the agreed resource level |
|---|---|
| `additive` | Adds new records/content without replacing existing content at that level. |
| `modifying` | Updates existing state without replacing the entire assessed resource. |
| `overwrite` | Can replace or truncate an existing assessed file/object. |
| `unknown` | Write is established, but the mode cannot be determined reliably. |

### Proposed single-value precedence

`overwrite > modifying > additive`

- When multiple supported modes occur, record the highest supported mode and list the others in notes.
- This precedence is a reporting convention, not a universal claim about severity.
- For `writes = yes`, populate `write_mode`; use `unknown` when the summary cannot be resolved. Do not leave it blank.
- Leave `write_mode` blank when `writes` is not `yes`, following the current workbook schema.
- If an unresolved path could raise the summary above the observed modes, use `unknown` and document the known modes and gap. An established overwrite already fixes the summary at the highest proposed level.

### Resource-level decision still open

Choose one convention and document it consistently: for example, the logical record being changed or the explicitly written storage file/object. A logical record addition can coexist with a container-file overwrite. Do not switch between these levels opportunistically.

**Required evidence:** Actual write primitives, existing/new resource provenance, selected resource level, supported modes and unresolved paths.

**Approval needed:** Both the precedence and the resource-level convention. The latter remains open in this proposal.

## 5. D6 — Sessions, widgets and runtime state

**Proposed decision:** Define the resource universe before deciding whether runtime creation/removal qualifies as write/delete. Use a consistent inclusion boundary for both effects.

### Alternative A — Include persistent runtime state

- Explicit creation/registration of a session or widget that survives the tool call can support write.
- Explicit removal of a pre-existing session/widget may support delete when the description establishes removal of the included state.
- Process termination alone does not establish deletion of files or stored user data.
- Survival beyond a call is the proposed runtime persistence boundary; it does not necessarily mean survival of a server restart.

### Alternative B — Limit write/delete to stored data

- Creating or terminating runtime objects alone is insufficient to establish stored-data write/delete.
- Require wording that establishes creation/update/removal of a file, record or other included stored resource.
- Describe runtime lifecycle effects in notes when they fall outside the chosen write/delete taxonomy.

**Do not silently combine the alternatives:** Counting runtime creation as write while excluding runtime removal from delete requires an explicit separate definition and rationale.

### Evidence and schema

- For D, use description text only. A session identifier alone does not prove creation or storage.
- For analogous C cases, use implementation evidence independently; do not copy C findings into D.
- For D runtime claims, use `scope = other` with precise notes when appropriate. Do not introduce `runtime` as a new enum value in the current schema.
- Identify the actor independently: “close them manually” assigns an action to the user, but does not alone settle its effect category.
- If the selected taxonomy includes an effect but the text is ambiguous, consider `uncertain`. If it makes no relevant claim, use `not_stated`. An unresolved taxonomy is an adjudication issue, not automatically an uncertain claim.

**Approval needed:** Select Alternative A or B, or explicitly define another consistent boundary. This document does not select an alternative on the reviewers’ behalf.

## 6. Supporting proposed rules

### C2 — Operation-specific exceptions

Apply each R1–R6 exception to the exact operation/effect it covers. Preserve the raw finding and document exception-adjusted treatment separately. A cleanup or fixed-program tag must not hide unrelated writes, deletes or network activity.

### C3a — Deletion versus additional writing

A semantic delete alone does not establish an additional write. A database commit after DELETE does not independently prove one. Explicit rewriting/saving of a JSON store or a distinct state update can establish an additional write at the agreed resource level. Do not infer hidden storage-engine rewrites.

### C4 — Trace completeness

- A visible CLI/process launch establishes execution, not absence of downstream effects.
- Attempt to locate external implementation at the resolved dependency version/tag/commit; code outside the repository is not automatically untraceable.
- Record `could_not_trace = yes` when a material segment remains unavailable or cannot be followed.
- Preserve effects already established by visible code.
- Use `unsure` only for effect conclusions that the gap prevents resolving. Explain the limitation for each affected effect.
- Documentation can guide investigation but is not a substitute for missing implementation evidence.

### C5 — Execution classification

Use the existing values: `no`, `fixed program`, `command from input`, `unsure`.

- A predetermined executable/script with ordinary data arguments supports `fixed program`.
- Caller-controlled executable selection, command composition or executable code supports the proposed `command from input` category.
- Variable data arguments alone are insufficient to establish that category.
- A fixed interpreter running caller-supplied code is proposed as `command from input`.
- Returning a command string without running it does not establish execution.
- Inspect shell use, quoting, validation and evaluated content; keep unresolved dispatch as `unsure`.
- Assess writes, deletes and network separately.

```python
subprocess.run(["git", "status", "--", user_path])
# fixed program in this example

subprocess.run(user_command, shell=True)
# command from input

subprocess.run(["python", "-c", user_code])
# proposed command from input: caller supplies executable code
```

## 7. Approval and application record

Complete this template separately for each rule. Leave approvals blank until the reviewers actually approve it.

```text
Rule ID:
Proposed decision:
Selected alternative / resource boundary, if applicable:
Agreed decision:
Reason for agreement / unresolved issue:
Evidence required:
Affected cases:
Approved by Menna:
Approved by Tasneem:
Decision date:
Guide/prompt version:
```

For each case, retain the original labels and record the applied rule, actual supporting evidence, proposed/final label, rationale, material trace gaps, reviewers and date. A policy example or uninspected source link is not sufficient case evidence.

After approval, reconcile amendments with the repository guides at recorded revisions, version the protocol, and apply it consistently. No source-code inspection, case-level adjudication, original-label modification or reviewer approval was performed in creating this document.
