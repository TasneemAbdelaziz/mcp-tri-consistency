# D → A inconsistency mapping

**Version 0.2 · Draft for review · 22 November 2026**

This draft aligns the description-to-annotation mapping with the frozen C → A rules. For each tool, compare the claims supported by its description, D(t), with its MCP annotations, A(t). A candidate identifies a mismatch between declarations about the tool.

## Changes for review in v0.2

1. **Overwrite counts under the destructive rule.** The main rule now explicitly includes both `modifying` and `overwrite`.
2. **Write modes match the labeling sheets.** Use `additive`, `modifying`, `overwrite`, and `unknown`. Use C6 precedence when summarizing multiple established modes.
3. **Execution follows M3.** Fixed-program execution alone yields no candidate. An affirmed ability to execute unrestricted caller-supplied commands or code counts as write and delete capability. Review relevant claims when the description leaves the restrictions unclear.

## Inputs and evidence

- Join the description claims and annotations by tool ID. Extract D(t) from the description alone and keep annotations, source code, and detector output out of the extraction step.
- Record each claim's effect, polarity, actor, scope, condition, and exact evidence substring. Record write mode for write claims and interaction domain for network claims.
- Use `affirmed` when the wording supports the effect, `denied` for explicit negation, `uncertain` when relevant wording leaves the effect unresolved, and `not_stated` when there is no relevant claim. Preserve the scope and condition of each claim.
- A candidate requires an affirmed claim attributed to the current tool. Preserve claims attributed to a user, service provider, or another tool as evidence about those actors. Route a relevant claim with unresolved attribution to review.
- Apply the agreed resource boundary when extracting claims. Starting or stopping a process, session, or widget establishes a lifecycle action. Separately described changes to stored data can establish a write or delete. A returned identifier alone leaves storage unresolved.

## Write modes and execution

| Write mode | Description evidence |
|---|---|
| `additive` | Adds a resource or data without altering existing data at the assessed resource level. |
| `modifying` | Changes part of an existing resource. |
| `overwrite` | Replaces or truncates the entire assessed existing resource. |
| `unknown` | Establishes a write while leaving its mode unresolved. |

Keep separate claims and their evidence. For a summary across established modes, use `overwrite > modifying > additive`. Preserve any unresolved mode that could affect the rule decision. For older D(t) v2 data, re-read the evidence behind a legacy `mixed` label and assign the supported mode or modes. Use `unknown` when the wording cannot resolve the mode. In particular, require evidence of replacement or truncation before assigning `overwrite`.

Classify an affirmed execution claim from its wording. A fixed program with ordinary data arguments establishes execution alone. For execution limited to specified commands, assess the effects that the description establishes for those commands. If the description affirms unrestricted execution of caller-supplied commands or code, infer write and delete capability for the applicable rules, as in the frozen C → A mapping. Keep the execution quote and mark both effects as inferred capabilities. When relevant wording leaves the command source or restrictions unclear, route the affected comparison to review.

## D → A rules

Evaluate the rules independently. Only the explicit hint values in the table trigger checks. Record omitted hints separately. Use the effective default of `readOnlyHint=false` to determine whether the destructive hint applies when the read-only hint is omitted.

| Rule | Applicable annotation | Candidate inconsistency | Send to review |
|---|---|---|---|
| Open world | `openWorldHint=false` | The description affirms network interaction with an open-ended domain of entities, such as public web search. | The interaction domain is unspecified, or the network claim relevant to the rule is uncertain. |
| Destructive (M2 counterpart) | `destructiveHint=false` and effective `readOnlyHint=false` | The description supports deletion of existing data or a write with mode `modifying` or `overwrite`. Inferred delete capability from unrestricted execution also qualifies. | A relevant write has unknown mode, a relevant write/delete claim is uncertain, or command restrictions leave write/delete capability unresolved. |
| Read-only (M3 counterpart) | `readOnlyHint=true` | The description supports a write or delete within the resource boundary, including capability inferred from unrestricted execution. | A relevant write/delete claim is uncertain, or the description suggests caller-controlled execution and leaves its restrictions unclear. Fixed-program execution alone yields no candidate. |

**Sensitivity analysis (M2b counterpart).** Use the same applicability and denominator as the main destructive rule. Count only supported delete capability or a write with mode `overwrite`. Mark cases as `review` when the evidence leaves delete or overwrite unresolved. Report M2b beside the main rule and use the same criteria for both study arms.

For any applicable rule, a definite or possible conflict between affirmed and denied claims with overlapping scope and conditions can block an automatic candidate for the effect. Keep the evidence for review. An additive-only write can coexist with `destructiveHint=false`. A network claim about a closed domain can coexist with `openWorldHint=false`. Determine the domain from the entities the description says the tool can interact with. A named service or fixed destination alone leaves that question open.

## Decisions and reporting

| Decision per tool × applicable hint | Meaning |
|---|---|
| `candidate` | At least one eligible claim supports an inconsistency. |
| `review` | The available evidence warrants review and no eligible candidate was produced for this hint. |
| `no_supported_candidate` | No claim supports a candidate or rule-level review under this mapping. |

Record the tool ID, explicit hint and value, effect, evidence quote, scope, condition, and decision reason. Count each tool once per applicable hint and report candidates, reviews, missing descriptions, and the relevant denominators. The Week 2 census reports omitted hint values and description availability separately. A tool may also receive a general review flag for an extraction or evidence issue independent of its hint-level decisions.

For two-model runs, apply the rules to each model's claims separately. The Week 2 joint result requires a shared candidate with the same hint, effect, scope, and condition. If there is no shared candidate but either model produces a candidate or rule-level review, the joint decision is `review`. Preserve both models' evidence. The per-effect status vote is diagnostic.

## Pilot examples

| Tool | Decision | Rationale |
|---|---|---|
| `update_task` | Candidate under the main destructive rule | The description explicitly says the tool updates fields on an existing task. The description remains available for D → A. The pinned source code is unavailable for C → A, so exclude the tool from paired analyses that require C. |
| `ledger_note` | Review under `destructiveHint=false` | The note is additive. “Refresh the status board” leaves open whether the tool updates stored data or refreshes a view. |

## Scope and implementation

This mapping covers description-level candidates. The frozen `mapping_v0.4.md` defines C → A for RQ1, including strict and lenient code-based decisions. D → A checks open-world contradictions through network claims and leaves `idempotentHint` outside scope.

The linked implementation and existing Week 2 pilot use the earlier profile. Before reporting v0.2 results, update the extraction schema and comparison code for the shared write modes, execution categories, and M2b, then rerun the comparison. Team approval is pending.

[Week 1 comparison profile](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/blob/7b61128503bd6c5b9b3cb5b136564c3c70b5ad9c/Week%201/20%20tool%20pilot%20experiment/README.md#comparison-profile-v2) · [Comparison implementation](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/blob/7b61128503bd6c5b9b3cb5b136564c3c70b5ad9c/Week%201/20%20tool%20pilot%20experiment/claims_pipeline.py#L134)
