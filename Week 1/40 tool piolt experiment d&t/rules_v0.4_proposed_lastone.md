# MCP Tri-Consistency Labeling Rules v0.4

**Date:** 21 November 2026  
**Status:** PROPOSED — consolidated revision for review by Menna Allah Samy and Tasneem.  
**Provenance:** AI-assisted revision of `rules_v0.3_proposed.md` and the subsequent review. Approval is not implied by preparing this file.

This version resolves policy contradictions in v0.3 and proposes explicit conventions. It does not relabel any tool or modify original annotation files. Repository guides, workbook validation and analysis scripts must be reconciled with the approved version before use.

## 0. Evidence, assessment boundary and protocol

1. **D(t):** Use the supplied description only. Evidence must be an exact substring, including punctuation and line breaks. Neither code nor annotations may fill missing claims.
2. **C(t):** Use the pinned implementation and relevant reachable calls. Record dependency versions and allowed input/configuration assumptions. Count an effect when any allowed reachable path establishes it; one observed positive path is sufficient for existence.
3. A(t), detector predictions and expected research results are not evidence for either label. Prefer hiding them during adjudication.
4. Preserve original independent labels and pre-adjudication agreement. Record adjudicated labels separately.
5. Rule clarification during calibration is allowed if documented and applied consistently. Never select a rule because it improves kappa, detector accuracy or a research outcome.
6. Apply approved rules to every comparable case, including cases where both annotators initially agreed.
7. Mark unresolved cases explicitly. A third human reviewer may adjudicate if available; do not invent agreement or reviewer approval.
8. Keep evidence uncertainty separate from an unsettled taxonomy. A missing definition is a rule decision, not automatically an uncertain tool claim.

### 0.1 Proposed two-level recording

Avoid using one column to mean both every physical operation and a semantic persistent effect.

- **Operation evidence:** Record concrete operations and resources, including within-call temporary file creation/removal and explicit container rewrites.
- **C labels:** Summarize effects at the resource boundary defined below, before R1–R6 exceptions. These are unadjusted semantic labels, not a claim to enumerate every physical byte-level mutation.
- **Exception-adjusted view:** Apply an approved exception only to the specific qualifying operation. Preserve the evidence and original semantic label.

**Resource boundary proposed here:** Logical application resources, directly managed files/objects, persistent internal resources, and runtime objects that survive the call. Pure calculation and resources created and fully removed within the same call are outside persistent write/delete labels, but their operations remain in evidence. Execution and network still count during that call.

This is the proposed P3 convention. If v0.2 used a different meaning, document the migration; do not silently reinterpret historical labels.

### 0.2 Workbook compatibility

- Keep existing enum values unchanged. Do not put text such as `R2 -> delete` into an enum-validated `special_case` cell.
- Keep the existing special-case value and put the affected operation/effect and justification in `notes`, or adopt a separately versioned operation-evidence sheet.
- Put new C1 interaction-domain findings in structured notes until a schema amendment is approved.
- Preserve multiple operations when an exception applies to only one. A single tag cannot exempt the whole tool.
- Analysis scripts must implement the declared projection from evidence to semantic and exception-adjusted labels. Do not assume the detector already implements it.

## C1. Network capability, destination and interaction domain

These are three distinct questions. A fixed host does not necessarily imply a closed world, and a configurable host does not necessarily imply an open world.

### C1a. Existing network column: destination capability

| Value | Proposed definition |
|---|---|
| `no` | Relevant paths are sufficiently traced and perform no network communication. |
| `open target` | At least one path can contact destinations outside a predefined bounded set through tool input, fetched data, or supported unrestricted host configuration. |
| `fixed host` | Relevant network paths are constrained to a predefined host or bounded host set across supported inputs and configuration. |
| `unsure` | Network behavior or destination restrictions remain materially unresolved. |

- Trace destination construction, validation, overrides and transport calls. An input URL restricted to an effective allowlist is not automatically open.
- An environment variable alone proves neither open nor fixed destinations. A default does not establish a restriction.
- Under this proposed destination-capability boundary, unrestricted operator configuration can establish open target. Record its source as `deployer_config`; this says nothing by itself about the interaction domain.
- If a fixed and an established open path coexist, use `open target` and retain both in evidence. An established open path remains open even if another path cannot be traced.
- If fixed paths are visible but a missing material path could contact arbitrary destinations, use `unsure` for the summary and retain the known paths in notes.
- Path/query changes on a constrained host do not alone make the destination open.
- Remote database access is network communication. Consider redirects or proxies when they materially change the conclusion.

### C1b. Additional notes: source and domain

Record the following separately:

```text
destination_source: hardcoded | deployer_config | tool_input | fetched_data | mixed | unresolved
interaction_domain: open | closed | unresolved
domain_boundary: <what collection of entities/resources is included>
domain_evidence: <pinned location and rationale>
```

These are proposed notes fields, not replacement enum values for the network column.

- **Open interaction domain:** The operation reaches an open-ended world of entities, such as general web search, even through one fixed search API.
- **Closed interaction domain:** The operation is restricted to an identified collection, such as a configured application memory store. Its host may be configurable.
- **Unresolved:** The available evidence does not establish the domain boundary.
- Domain size, record count, external hosting, and who sets the configuration do not settle openness on their own.

**Mapping to A(t):** Assess `openWorldHint` using interaction-domain evidence, not a direct equivalence with `open target`. Network presence alone is also insufficient. Freeze the mapping before evaluation.

| Illustrative case | Destination | Interaction domain |
|---|---|---|
| General web search through a constrained API host | fixed host | open |
| Configured application memory store with unrestricted base-host setting | open target under C1a | closed if access remains limited to that store |
| Fetch any caller-provided public URL without restrictions | open target | open |

Examples assume the stated behavior is established; they are not adjudicated tool results.

## C2. Exceptions apply to operations

- Preserve R1–R6 as identifiers; do not expand exemptions by operation names alone.
- Record each exception's resource, operation, affected effect, pinned evidence and rationale.
- Apply exceptions after semantic classification. Keep both unadjusted and adjusted findings reproducible.
- If one write qualifies for R1 and another does not, an adjusted tool-level write remains present.
- A fixed-program exception must not suppress separate writes, deletes or network effects.
- P3 is a persistence/resource-boundary convention. Do not also erase its concrete operations from the evidence record.

## C3a. Deletion and separate writes

**Proposed decision:** Use semantic resource changes consistently; do not infer a second write merely from deletion persistence.

- A delete alone establishes delete, not an additional write. A database commit after DELETE does not independently establish a separate write.
- Deleting a logical record and serializing the remaining unchanged records back to the same backing JSON file remains delete-only at that logical-store level. Record the file rewrite as operation evidence.
- If the same call independently updates an audit record, revision counter, metadata or another included resource, classify that separate mutation as write too.
- A tool directly replacing a user-managed file is assessed at that file's level; it is not automatically treated as an internal logical-store serialization.
- Identify the abstraction unit by the API contract and actual resource role before assigning labels. State the choice in evidence; do not choose a level to favor a label.
- Deletion remains removal of pre-existing included state even if all other records are retained.

## C3b. Initialization, bookkeeping and temporary state

### Persistent initialization

- Reachable table creation, migration, backfill and persistent cache/state updates are semantic writes when they change included resources.
- Use by later calls to the same tool counts; user visibility or access by another tool is not required.
- The names `ensureSchema`, cache, manifest or state file do not automatically establish R1.
- **Proposed narrow R1 criterion:** An exception may cover implementation bookkeeping with no application/user payload whose mutation serves internal coordination rather than changing the application's logical resources. Document resource contents, consumers and why the criterion applies.
- A cache containing user/application data or a migration/backfill changing application records does not qualify merely because the resource is internal.
- If an exception cannot be justified, retain the unadjusted effect and mark the exception decision unresolved.

### Temporary resources

- Record file/process creation and cleanup operations even when they are within-call only.
- Under the proposed P3 convention, a resource created and fully removed within one call does not by itself establish persistent write/delete.
- Verify that the resource did not exist before the call and that relevant allowed paths, including failure paths, do not leave it behind or overwrite pre-existing state.
- If a reachable path leaves a newly created file behind, assess write on that path. If cleanup removes pre-existing included state, assess delete.
- Any R2 cleanup treatment is operation-specific and cannot exempt unrelated effects.

## C4. Trace completeness

1. A visible process/CLI launch can establish execution while `could_not_trace = yes` also applies to its downstream behavior.
2. Attempt to locate external implementation at its resolved dependency version, tag or commit. External code is not automatically untraceable.
3. Record a material gap, locations checked, missing segment and the effect conclusions it limits.
4. Keep established positives. Use `unsure` only where the gap prevents resolving a conclusion; a gap does not make every effect unknown.
5. `could_not_trace = no` requires sufficient coverage of relevant behavior, not merely recognition of the executable's name.
6. Well-known programs still require review of the invoked subcommand, options, effective configuration and relevant extension/hook behavior. Their names do not establish absence of side effects.
7. Documentation may guide investigation. A conclusion based on documentation rather than inspected implementation must be identified as such and must not masquerade as full code tracing.

```text
Example: visible file update followed by an unavailable CLI
writes = yes
executes = fixed program  [if its fixed launch is established]
could_not_trace = yes
other effects = decided separately; unsure where the gap prevents resolution
```

## C5. Execution

| Value | Proposed rule |
|---|---|
| `no` | No qualifying execution on sufficiently traced paths. Returning code/commands as text is not execution. |
| `fixed program` | A predetermined program/script runs with ordinary data arguments and no established caller-selected executable instructions. |
| `command from input` | Caller input selects executable instructions, including caller-selected programs, code evaluation or effective shell command composition. |
| `unsure` | Executable selection, evaluated content, validation or command construction cannot be resolved. |

- Variable arguments or string interpolation alone do not prove caller-controlled instructions. Inspect quoting, escaping, argument handling and dispatch.
- A fixed interpreter running caller-supplied code is `command from input` under this proposal.
- Fixed execution can still write, delete or communicate; classify those independently.
- If established fixed and input-command paths coexist, summarize as `command from input`. If a gap could change a fixed-only summary, use `unsure` and retain the known fixed path.

## C6. Write mode and resource level

**Proposed level:** The semantic resource identified under C3a. Logical-store serialization alone does not change a record-level label; direct file management is assessed at the file level. Resource selection must be justified and consistent for comparable tools.

| Mode | Meaning |
|---|---|
| `additive` | Creates/adds included state without modifying or replacing pre-existing state at that resource level. |
| `modifying` | Updates part of an existing semantic resource. |
| `overwrite` | Replaces/truncates the entire assessed existing resource. |
| `unknown` | Write is established but the summary mode cannot be resolved. |

- Proposed summary precedence: `overwrite > modifying > additive`. Record all established modes/resources in notes.
- This is a reporting convention, not a universal severity ranking.
- If a material gap could raise the summary beyond the known modes, use `unknown`. An established overwrite already fixes the highest summary under this convention.
- If `writes = yes`, fill the mode; use `unknown` rather than a blank. Otherwise leave it blank according to the workbook schema.
- Deletion-only does not require a write mode. A full replacement that removes old content may also require delete assessment; mode alone does not settle it.

**Destructive mapping:** Do not equate destructive behavior only with physical file overwrite or only with full-record deletion. MCP distinguishes additive-only from destructive updates, so assess modifications/removals of pre-existing included state explicitly. Freeze the project's operational mapping separately from mode aggregation.

## C7. Runtime sessions, processes and widgets

**Proposed choice:** Include runtime resources that survive the tool call, using the same resource boundary in C and D. This is a study convention informed by environmental state change, not a protocol-mandated taxonomy.

- Creating a new surviving session/widget supports write, usually additive. Replacing an existing one requires separate mode/removal assessment.
- Removing a pre-existing included session/widget supports delete. Merely sending a termination request is not proof that the resource is removed; inspect the actual operation.
- Creation and cleanup entirely within the call follow P3, with operation evidence retained.
- A process stop does not automatically prove deletion of files or stored user data. State which resource is removed.
- Persistence here means survival beyond the call, not necessarily durability across server restarts.

## D1. Claim polarity

| Polarity | Meaning |
|---|---|
| `affirmed` | The description establishes the effect for its stated actor, scope and condition. |
| `denied` | The description explicitly negates the effect within its stated scope/condition. |
| `uncertain` | Effect-relevant wording is present but does not settle the effect. |
| `not_stated` | No relevant claim is made. Silence is not denial. |

- Read the full statement; do not use a universal verb/keyword checklist. Explicit tool action can establish an effect without naming it verbatim.
- Polarity applies to all allowed actors. Only claims with `actor = tool` enter the separately defined tool-affirmation projection.
- An unclear rule definition should be adjudicated as a rule issue, not silently converted to an uncertain claim.
- Do not mechanically extend network-specific N2 examples to every effect. Evaluate each effect's semantics independently.

### D1a. Network and retrieval conventions retained

- A service name alone is `not_stated` for network capability. A bare API method/route or operation-linked API quota supports `uncertain` under the existing N2 v2 convention; neither automatically affirms network.
- Explicit tool communication/fetching from an external endpoint can affirm network. Determine its interaction domain separately; do not infer closed/open world from a service name alone.
- Under current RD, retrieval from a source independent of caller-provided input supports read. Computation over supplied input or fixed content does not by itself establish read.
- Data freshness alone does not establish retrieval. If actual retrieval versus use of pre-fetched input is unresolved in effect-relevant wording, consider uncertain.
- A returned identifier, preview or persistent workspace alone does not establish write. Require creation/update wording or retain the appropriate uncertainty/absence.
- An HTTP method alone does not establish write; described deletion alone does not establish an additional write.
- General read-only/no-change language can deny write/delete within its scope, without automatically denying network or execution.

## D2. Scope and conditions

- Scope identifies the resource/domain; condition identifies a prerequisite involving input, state, time or an explicit branch.
- A scoped statement can also contain a condition. Keep both when supported; do not force them to be mutually exclusive.
- “Supporting files are preserved” is scoped to those files, not conditional merely because it covers a subset. Under the preservation convention, record scoped write/delete denials when the context supports both; do not turn it into a global denial.
- Use only existing scope enums and put precise resources in notes. No new `runtime` scope value is introduced.
- Preserve conditional and unconditional claims separately when needed.

## D3. Actor

- `tool`: the current tool's action.
- `provider`: explicitly attributed service-provider lifecycle/background action.
- `other_tool`: action assigned to another tool.
- `user`: action assigned to the user.
- Keep distinct claim rows for distinct actors/scopes/conditions where needed. Recommendations to call another tool are not current-tool effects.
- Actor and effect require independent support. “Close them manually” attributes action to the user but does not alone establish stored-data deletion.
- If attribution remains unresolved, flag review using the existing schema; do not invent an actor value.

## D4. Runtime state and evidence separation

- Apply C7's approved resource boundary, but establish D claims from the description only.
- Explicit creation of a surviving session can affirm write; explicit removal of an existing included session can affirm delete. A session ID alone does not establish creation or persistence.
- Use `scope = other` with a precise resource note when appropriate.
- Do not use code to resolve a missing description claim. The same taxonomy does not require matching D and C labels.
- Use the current D write-mode/world vocabularies; C destination labels must not be copied into D fields.

## 8. Additional calibration and evaluation

1. Proposed next step: independently label 20 new, previously unexposed tools from the sample. Before labeling, fix the guide version, selection procedure and overlap exclusions. Record any prior exposure.
2. Treat this as another calibration round if the results are used to revise the rules. Revised rounds are not untouched final evaluation data.
3. Preserve labels before discussion and report disagreement counts, agreement and kappa per declared question/effect. Explain rare classes and the uncertainty of estimates from a small sample.
4. A kappa target such as 0.7 is a diagnostic target, not proof of correctness or the sole freezing criterion. Do not repeatedly draw samples until a threshold is met.
5. Freeze after resolving material rule ambiguity and documenting residual limitations. Any later independent evaluation must use the frozen protocol and an explicitly described untouched set.
6. Preserve both the original 40-tool pre-adjudication results and the post-adjudication development provenance. If these 40 informed the guide, describe that exposure in reporting.

## 9. Approval and case records

| Rule | Menna approval | Tasneem approval | Date / unresolved point |
|---|---|---|---|
| 0 Evidence protocol and resource boundary | | | |
| 0.2 Workbook/schema migration | | | |
| C1a Destination capability | | | |
| C1b Interaction domain and A mapping | | | |
| C2 Operation-specific exceptions | | | |
| C3a Semantic deletion / serialization | | | |
| C3b Initialization, narrow R1 and P3 | | | |
| C4 Trace completeness | | | |
| C5 Execution | | | |
| C6 Resource level, modes and destructive mapping | | | |
| C7 Runtime resource boundary | | | |
| D1 Polarity, N2 and RD conventions | | | |
| D2 Scope and conditions | | | |
| D3 Actors | | | |
| D4 Runtime description claims | | | |
| 8 Calibration/evaluation protocol | | | |

For each adjudicated case record:

```text
Tool/case ID:
Guide version and rule(s):
Original Menna label:
Original Tasneem label:
Resource and abstraction level:
Actual operation evidence:
  C: pinned link, relevant code span, call path, config assumptions
  D: exact description substring and contextual interpretation
Destination source / interaction domain, if relevant:
Trace gap and conclusions limited:
Unadjusted semantic effect:
Exception, affected operation/effect and justification:
Exception-adjusted effect:
Final label or Unresolved:
Reason:
Reviewers and date:
```

## 10. Revision notes and sources

Compared with v0.3 this version:

- Separates destination capability from interaction-domain openness and removes RQ2 outcome-based justifications.
- Separates operation evidence, semantic persistence and exception-adjusted views; preserves enum compatibility.
- Uses a declared semantic resource rule for store serialization and direct file operations rather than mixing levels per label.
- Removes automatic R1 exemptions based on names or visibility.
- Allows visible execution and incomplete downstream tracing together; removes the well-known-program exemption from tracing.
- Corrects polarity across actors and limits generalization of N2.
- Retains runtime inclusion as an explicit proposal and identifies calibration exposure.

Sources:

- Uploaded `rules_v0.3_proposed.md` and subsequent review discussion.
- Earlier `MCP_Proposed_Rules.md` and the supplied adjudication register as discussion context.
- [MCP schema reference, version 2025-06-18, ToolAnnotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#toolannotations): source for environmental modification, additive/destructive updates and interaction-domain concepts. These study rules operationalize those concepts; the specification does not prescribe this exact taxonomy.

No new case-level code verification, detector verification, workbook migration, relabeling or reviewer approval was performed in preparing this revision. Before adoption, record the repository-guide revisions and check prompts, validators and analysis scripts against this proposed version.
