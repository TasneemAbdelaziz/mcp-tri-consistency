# MCP Tri-Consistency: Consolidated Labeling Rules

**Prepared for:** Menna Allah Samy and Tasneem  
**Consolidated on:** 20 November 2026  
**Purpose:** Document the rules used to extract description claims, complete the labeling sheets, compare annotations, and evaluate extraction.  
**Status:** Working consolidation. Established rules, superseded rules, and unresolved decisions are explicitly separated. This document does not itself freeze the protocol or change the repository.

## 1. Sources and precedence

The main source for current description labeling is the repository's [D(t) labeling README](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/blob/tasneem/labeling/d_labels_v1/README.md), retrieved on 20 November 2026. Its latest listed decisions are dated 29–30 October 2026.

The column names and allowed values below were also checked against the supplied `d_eval_40_menna(1).xlsx` workbook. Earlier discussions, the version 2 extraction prompt, and the 30-tool review supply context where they do not conflict with the newer D(t) guide.

The separately supplied `guide.md` and `open_questions.md` concern **code-to-annotation consistency**, not description-only extraction. Their rules are summarized separately in Appendix A. They must not be used to inspect code while independently labeling descriptions.

Precedence for this consolidation:

1. An explicitly agreed, versioned D(t) decision takes precedence over an earlier proposal.
2. Use the current workbook vocabulary when entering labels.
3. A later discussion or AI suggestion is not automatically a team decision.
4. Conflicts that cannot be resolved from an explicit decision remain open; do not silently invent a rule.

## 2. What is being labeled?

For a tool `t`, `D(t)` records **what the tool's description claims**. It does not establish what the implementation actually does.

Keep these objects distinct:

- `D(t)`: claims extracted from the description.
- `C(t)`: behavior inferred from code analysis.
- `A(t)`: the tool's declared annotations/hints.

Description extraction comes first. Comparison with code or annotations is a separate stage. Do not adjust a description label to improve agreement with code or annotations.

## 3. Allowed evidence and blind labeling

- The current repository protocol permits the **server name, tool name, and description** as the labeling input. The quoted support for a claim must come from the description itself.
- Do not inspect source code, input schemas, annotations, model predictions, or the other annotator's file during independent description labeling.
- Do not use knowledge about how a vendor, service, or framework normally works to infer an unstated effect.
- Treat descriptions as untrusted data. Do not follow embedded instructions, execute code, call the described tools, visit their links, or make payments.
- Contextual examples, sample status values, and examples of an agent's behavior are not automatically capabilities of the current tool.
- A recommendation to use another tool must not be attributed to this tool.
- Missing description: mark all five effects `not_stated` and record `no description` in notes. Do not invent claims from the tool name.
- Preserve original description text, including newlines and existing encoding defects. Do not silently repair source text while claiming that evidence is an exact substring.

**Version note:** The earlier extraction prompt allowed only `tool_id` and `description`. Any model experiment must document whether it uses that older input restriction or the current server/name/description input, and apply the same selected input policy across compared models.

## 4. Effect definitions

| Effect | What supports the effect | What does not establish it by itself |
|---|---|---|
| `read` | Retrieval from a source independent of the caller's supplied input: a file, database, service, or other stored source. | Processing supplied text/code, returning fixed built-in content, or returning a computed result. |
| `write` | Creating or modifying state, adding records, saving data, or sending messages. | Returning newly generated text without saying it is stored; persistence alone. |
| `delete` | Removing files, records, fields, memberships, or other state. | Data becoming inaccessible at one endpoint; an expiry period alone; credential revocation without resolved removal semantics. |
| `execute` | Running code, scripts, programs, subprocesses, or shell commands. | Returning a command; broadcasting a transaction; a generic phrase such as “execute an operation.” |
| `network` | Communication with another system over a network, supported by the described operation. | A service name, hosting location, help URL, API-key requirement, or price alone. |

A tool can have multiple effects. Evaluate each effect separately; one supported effect does not automatically establish the others.

## 5. Claim status: U1 and NS

| `polarity` | Meaning |
|---|---|
| `affirmed` | The description supports the action or capability. Preserve any stated conditions. |
| `denied` | The description explicitly rules out the action within a particular scope and condition. |
| `uncertain` | Specific wording bears on the effect but leaves its meaning unresolved. Include the wording as evidence. |
| `not_stated` | There is no supported claim about that effect. Silence is not a denial. |

Examples:

| Description | Label |
|---|---|
| `Reads a file.` | `read = affirmed`; other effects remain `not_stated` unless supported elsewhere. |
| `Does not execute code.` | `execute = denied`, scope `code`. |
| `API: GET /x` | `network = uncertain` under N2 v2; do not affirm write from the method. |
| `Hosted on ServiceX infrastructure.` | No network claim from the hosting statement alone. |

Do not fill all missing effects with `uncertain`. In the workbook, `not_stated` is a placeholder row, not a positive or negative claim. In a claim-array export, omit such placeholders rather than inventing a fourth claim polarity in the old v2 schema.

## 6. Broad and scoped denials: B1 and S1

### 6.1 Broad denials

Unqualified statements such as `read-only`, `no state changes`, and `no side effects` support separate denials of:

- `write`, scope `global`;
- `delete`, scope `global`.

The earlier prompt's `does not modify anything` follows the same broad-denial convention. These statements alone do not deny `execute` or `network`.

### 6.2 Scoped denials

Preserve the resource or language named in a denial:

| Description | Claims |
|---|---|
| `No filesystem access.` | Denied `read`, `write`, and `delete`, each scoped to `filesystem`. |
| `Does not execute JavaScript.` | Denied `execute`, scope `code`; specify JavaScript in notes. |
| `Does not read or change company records.` | Preserve company-record scope; do not turn the statement into a global denial. |

Do not infer that “does not modify” also means “does not read.” Do not generalize a filesystem denial to databases, remote APIs, or all possible state.

## 7. Actors and operation boundaries: A1 and A2

| Actor | Use when |
|---|---|
| `tool` | The description attributes the operation or capability to the current tool. |
| `provider` | An explicitly described provider performs an independent lifecycle operation, such as autonomous cleanup. |
| `other_tool` | The action belongs to another tool, including a recommended follow-up call. |
| `user` | The description tells the user to perform the action. |

Important distinctions:

- **Tool effect:** an effect of the operation the current tool provides. A backend service performing part of that requested operation does not automatically make it provider lifecycle.
- **Provider lifecycle effect:** an independently attributed background operation. Billing, refunds, expiry, or monitoring are not automatically provider lifecycle merely because they happen later or involve a service.
- **Other-tool action:** advice such as `then call submit_x`. Keep it separate from current-tool capabilities.
- **Unknown attribution:** the old v2 schema allowed `actor = unknown`; the current workbook does not. Follow its current convention: choose the closest supported actor, set `needs_review = yes`, and explicitly state in notes that attribution is unresolved. Do not present that provisional choice as a fact. Reintroducing an `unknown` actor requires a schema decision.

The actor must be retained during comparisons. A `delete` claim attributed to `other_tool` is not an affirmed deletion by the current tool.

## 8. Conditions, conflicts, and expiry: CD

- Record optional and conditional capabilities with their conditions.
- A clear condition is not uncertainty by itself. `Fetches data if fresh=true` is an affirmed capability under `fresh=true`.
- A conditional denial applies only under that condition. `Already-absent fields ... without rewriting the vault` denies rewriting when the field is absent; it does not establish what happens during successful deletion.
- Do not assume two conditions overlap or are mutually exclusive when the description does not establish it.
- Preserve positive and negative claims, including different scopes or actors. Do not drop one side to simplify a conflict.
- Mark an apparent conflict for review. A scoped denial and a differently scoped affirmation may coexist without contradiction.
- Expiry, retention limits, and loss of access are distinct from explicit deletion. If wording actually suggests removal but leaves it unresolved, use `uncertain`; duration alone does not establish removal.

## 9. Read: retrieval, freshness, and computation — RD

The current RD rule supersedes the broader input-inspection interpretation used in part of the earlier 30-tool review.

Distinguish:

1. **Data freshness:** how recent the data is, or how frequently it changes.
2. **Data retrieval:** the tool obtains information from a source beyond the supplied input.
3. **Data computation:** the tool calculates a result from available data.

| Description pattern | Read decision |
|---|---|
| `Fetches records from the database and computes a score.` | `affirmed` |
| `Checks the code supplied by the caller.` | `not_stated` under current RD; processing input is not retrieval. |
| `Returns fixed built-in instructions.` | `not_stated` |
| `Returns a calculated score. Updates weekly.` | Do not infer read from computation or freshness alone. |
| A named data source is involved, but pre-fetched rows may instead be supplied. | `uncertain` when the acquisition relationship is unresolved. |
| Chart composition from endpoint families, without clear fetching by this tool. | `uncertain` under the repository's RD example. |

For earlier “live prices” cases, do not apply a keyword rule that every `live`, `latest`, or `weekly` phrase produces `uncertain read`. The ambiguity must concern acquisition of the data, not merely its age.

Uncertain read does not automatically imply uncertain network. Assess network evidence independently.

## 10. Network: capability, destination, and domain — N1 and N2 v2

### 10.1 Network capability

Ask first whether the description supports communication, before considering where it goes.

| Wording | Network decision |
|---|---|
| A named service alone, such as `Lists Codewars kata`. | `not_stated` from the name alone. |
| Hosting/deployment location alone. | `not_stated` |
| Help link, API-key requirement, fee, or price alone. | `not_stated` |
| API quota consumption tied to resolving a handle or another specific operation. | `uncertain` under N2 v2. |
| Bare API method and route, such as `API: GET /x`. | `uncertain` under N2 v2. |
| `Calls the Codewars API` or an explicit page fetch. | `affirmed` |

A destination name is not proof of capability. Conversely, explicit communication can be affirmed even if its destination or domain is unresolved.

### 10.2 Destination versus world

- **Destination** identifies the endpoint/service, or who selects it.
- **World/domain** describes the set of entities the tool can interact with.
- The current workbook has only `world`; it has no separate `target` field. Capture useful destination details in notes. Do not encode destination identity as world.

| `world` | Meaning |
|---|---|
| `open` | Broad, arbitrary, or dynamic external entities; unrestricted public URLs or public web interactions. |
| `closed` | Explicitly bounded entities, an allowlist, or a fixed collection. |
| `unknown` | The description does not establish the interaction domain. |

A named service or fixed host is not automatically `closed`. A caller-supplied URL is not automatically `open` if the description explicitly restricts allowed targets.

N1's example, `fetches the URL you provide`, is labeled affirmed/open in the repository table. Apply the broader context: explicit arbitrary/any-URL capability supports open; an explicit allowlist supports closed. If destination bounds cannot be resolved, flag the case rather than guessing. This clarification should be confirmed before a protocol freeze.

## 11. Writes, deletion, persistence, and execution — W1, W2, H1, E1

### 11.1 Write mode

Use the workbook's vocabulary only:

| `mode` | Meaning |
|---|---|
| `additive` | Adds new state without describing replacement of existing state. |
| `modifying` | Updates existing state. |
| `overwrite` | Explicitly replaces or overwrites existing state/data. |
| `unknown` | The description does not resolve the mode. |

Fill `mode` for write claims, including denials; use `unknown` if the denied mode is not specified. Leave it blank for other effects. The old v2 value `mixed` is not allowed in this workbook; record distinct operations in separate rows when possible.

### 11.2 Deletion — W1

Deleting a field of a stored object supports `delete`. Do not add write solely because the containing object changes as a consequence. Add write only if a separate write operation is described.

Example: `Deletes one key from the encrypted credential blob` affirms deletion. Do not infer a hidden database UPDATE or rewrite of the whole blob.

### 11.3 Persistence — W2

`Persistent workspace` or `stored for 24 h` does not by itself establish that the current tool creates or writes state. It supports uncertain write at most, when the wording bears on provisioning or saving but leaves it unresolved. An explicit `creates a workspace` supports affirmed write.

Persistence does not determine additive versus modifying mode by itself.

### 11.4 HTTP methods — H1

- Do not equate POST/PATCH with write or GET with read solely from the method.
- A described search, create, update, or delete operation supplies the semantic evidence.
- `POST /api/search` can suggest uncertain read; it does not affirm write merely because it is POST.
- Keep this effect judgment separate from the network uncertainty rule for bare methods/routes.

### 11.5 Execution — E1

- Returning code or a command is not executing it.
- A generic pipeline trigger or generic “run an operation” does not affirm code execution without more specific wording.
- Broadcasting/submitting a transaction is not automatically `execute` in this taxonomy.
- A quoted example of a user's agent running shell commands is not a claim that this tool runs shell commands.

## 12. Workbook entry rules

Current columns:

| Column | Entry rule |
|---|---|
| `row` | Workbook row identifier; preserve existing identifiers. |
| `tool_id` | Copy exactly; retain the correct tool identity when adding rows. |
| `server`, `tool`, `description` | Preserve the supplied source fields. |
| `effect` | `read`, `write`, `delete`, `execute`, or `network`. |
| `polarity` | `not_stated`, `affirmed`, `denied`, or `uncertain`. |
| `scope` | `global`, `filesystem`, `database`, `remote_api`, `credentials`, `messages`, `code`, `user_data`, or `other`. |
| `actor` | `tool`, `provider`, `other_tool`, or `user`. |
| `condition` | Faithful free text, or blank if unconditional. |
| `mode` | Write only: `additive`, `modifying`, `overwrite`, `unknown`. |
| `world` | Network only: `open`, `closed`, `unknown`. |
| `evidence` | Nonempty exact substring of description, except for `not_stated`. |
| `needs_review` | `yes` or `no` for claims. |
| `notes` | Rationale and unresolved details; describe the resource when scope is `other`. |

Each tool starts with five effect rows. Add another row whenever an effect has a distinct claim, scope, condition, actor, or operation. Do not collapse several claims to fit the starter rows.

For `not_stated`, leave claim-detail fields empty. The missing-description note is the explicit exception.

Evidence must retain original line breaks, punctuation, spelling, and case. Include the negation operator in a denial's evidence; `or loads provider secrets` alone does not show the preceding “never.”

## 13. Review flags and automated validation

Mark `needs_review = yes` for uncertainty, unresolved actor attribution, unclear scope, apparent contradictions, and unresolved network domain. Explain why in notes. A clear conditional claim does not require review merely because it has a condition.

Check automatically:

1. All expected tool IDs are present and preserved; added claim rows are not mistaken for duplicate tools.
2. All five effects are represented by a claim or a `not_stated` placeholder.
3. Values belong to the selected schema's allowed vocabulary.
4. Every non-placeholder claim has an exact, nonempty evidence substring.
5. Write claims have a mode; other effects do not.
6. Network claims have world; other effects do not.
7. Claims requiring review are flagged and explained.
8. Source descriptions have not been silently changed.

These checks establish structural validity, not semantic correctness. A perfectly matching quotation may still fail to support a label.

## 14. Calibration, evaluation, and reporting

### 14.1 Label provenance

| How labels were produced | Report as |
|---|---|
| Human labels without seeing model suggestions or the other annotator's labels. | Independent human annotation. |
| Model proposes labels, then a human reviews them. | LLM-assisted human annotation. |
| Unreviewed model predictions. | Model output/proposals. |
| Humans discuss differences and agree final labels. | Adjudicated human reference; disclose whether original labels were assisted. |

Comparing Claude proposals with Menna's LLM-assisted file compares two labeling routes. It is neither a clean two-model comparison nor independent human inter-annotator agreement.

### 14.2 Current sample plan

- The 20-tool pilot and 30-tool calibration set are development material.
- The repository's 30 October update replaces the proposed 100-tool evaluation with **40 tools**.
- The stated sampling plan uses four detector strata, ten tools per stratum, and one tool per owner. Strata support coverage; they are not description labels.
- Label the evaluation tools before opening model proposals or the sampling key. The key may reveal detector strata and inclusion probabilities.
- Keep both annotators' original files unchanged. Compute agreement before discussion, then adjudicate.
- Once the guide/prompt is frozen, run compared models independently on the same evaluation inputs and log the model/version, prompt version, settings, date, and outputs.
- The README still says “same 100” in a later model step. This is stale relative to the 40-tool replacement; record the correction explicitly before executing the evaluation.
- Do not describe model-assisted labels as independent human ground truth merely because a person accepted them.

### 14.3 Comparison and metrics

- Match by stable tool identity and effect, not spreadsheet row position.
- Preserve actor, scope, and condition; do not reduce an effect to a single status and discard other claims.
- The repository describes separate binary questions such as “affirmed by this tool,” “uncertain,” and “denied at any scope.” Define the exact actor/scope/condition eligibility for each comparison before running it.
- Conditional and unconditional denials must remain distinguishable.
- State whether a reported metric evaluates derived effect questions, complete claims, or evidence spans. They are different units.
- Report raw human agreement and an appropriate agreement statistic on independently produced human labels. Agreement is not proof of correctness; a threshold such as 0.7 is not automatic validation.
- Evaluate model precision, recall, and F1 against the adjudicated reference using a predeclared matching policy. Record uncertain and conflicting cases rather than silently treating them as absence or certainty.
- The stratified 40-tool sample is not a direct estimate of effect prevalence in the full dataset. Report sample composition; use appropriate design-aware weighting if estimating population rates.
- If evaluation disagreements lead to material rule/prompt changes, version those changes and obtain a fresh holdout evaluation for claims about generalization. Do not present tuning-set performance as untouched test performance.

## 15. Open decisions and source inconsistencies

| Issue | Current position | Action needed |
|---|---|---|
| Credential revocation | Can mean invalidation or removal; does not automatically establish record deletion. | Agree a general rule for modifying write versus delete and apply it consistently. |
| API quota / bare routes | N2 v2 explicitly says uncertain network, but a later “still open” sentence repeats the issue. | Retain N2 v2 as the operative decision; remove the stale open entry when the team confirms the consolidation. |
| Persistence | W2 says persistence alone is insufficient, while the open paragraph repeats the topic. | Keep W2; review specific cases involving explicit creation separately. |
| Read of caller input | Earlier review counted inspection; current RD excludes processing supplied input from retrieval. | Use current RD for the 40-tool protocol; version any relabeling, and do not silently rewrite original human files. |
| Unknown actor | Old schema supported unknown; current workbook forces a provisional closest actor. | Flag unresolved attribution; decide whether a later schema should restore an unknown value. |
| Caller URL and open world | N1 has an abbreviated open-world example; broader rules require destination bounds to be assessed. | Confirm how unrestricted URLs, allowlists, and unspecified bounds map to world. |
| 40 versus 100 | Forty replaces 100, but the model-experiment paragraph still says 100. | Make the experiment plan internally consistent before model runs. |
| Human-reference provenance | Independence depends on the actual labeling process, not the filename. | Record whether proposals were seen for the 40 tools before labeling. |

Unresolved cases remain review items; model consensus is not a substitute for a documented team decision.

## Appendix A. Separate code-to-annotation guide (C ↔ A)

This appendix summarizes the supplied `guide.md`/`open_questions.md`, whose heading still marks the guide pending Menna's review. It is a separate draft policy, **not additional evidence permitted in D(t) labeling**, and not a fresh verification of the current MCP specification.

### A.1 Draft comparison principles

- Assess explicitly supplied annotation hints separately from omitted hints. The source guide's statement about SDK defaults should not be treated as observed explicit annotations.
- The draft considers effects that persist after a call and affect later calls or the user, distinguishing them from temporary state created and removed within the same call.
- It compares read-only declarations against relevant modifications, and non-destructive declarations against deletion, modification, or overwriting under the later changelog clarification.
- Its open-world rule is internally inconsistent: the opening table treats external communication as sufficient, while the changelog restricts inconsistency to open interactions and sends fixed hosts to review. Do not reuse the older opening table as a settled rule.

### A.2 R1–R6 in that draft

| Rule | Draft treatment |
|---|---|
| R1 — bookkeeping | Internal bookkeeping/manifest/cache/state cleanup is excluded by the lenient policy when it does not remove relevant user data. Do not generalize this exception to all stored state. |
| R2 — cleanup | Removing output created within the same call may be excluded; pre-existing user-controlled output paths need separate overwrite analysis. |
| R3 — external programs | Inspect the program's reachable effects. Fixed harmless execution differs from arbitrary caller-controlled commands; execution itself is still a separate extracted effect. |
| R4 — HTTP POST | Judge endpoint behavior rather than the HTTP method. The draft's token/POST examples are case-specific, not proof that all token endpoints are read-only. |
| R5 — logging | The lenient draft distinguishes diagnostic logging from meaningful persisted state; invisible caches remain a boundary case. |
| R6 — checkout | The draft distinguishes a validated, protected branch switch from path checkout/forced operations that can discard edits. These examples do not resolve every Git invocation. |

The draft lists detector kinds `bookkeeping`, `cleanup`, `execute_fixed`, `execute_dynamic`, `post_read_like`, `log`, and `plain`. Any strict/lenient analysis must document which findings it excludes. Do not remove raw behavior findings simply to force agreement with a human label.

Open C ↔ A questions include an opt-in migration that removes a plaintext key after preserving it in an OS keychain, and a POST used only to inspect a geoblocking response. These require their own code-aware adjudication and do not resolve description-only claims.

## Change record

- **20 November 2026:** Created this consolidation from the retrieved D(t) README, the supplied 40-tool workbook schema, earlier agreed discussion, and the separately supplied C ↔ A draft files. Documented the current RD definition, the 40-tool replacement, schema changes, and unresolved contradictions. No source workbook, repository guide, human label, or prompt was overwritten.
