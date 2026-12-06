# D → A inconsistency mapping

**Version 0.1 · Draft for review · 22 November 2026**

This document records the description-to-annotation rules used in the Week 2 pilot. For each tool, compare the claims supported by its description, D(t), with its MCP annotations, A(t). A candidate identifies a mismatch between two declarations about the tool.

## Inputs and evidence

- Join the description claims and annotations by tool ID. Extract D(t) from the description alone and keep annotations, source code, and detector output out of the extraction step.
- Record each claim's effect, polarity, actor, scope, condition, and exact evidence substring. Record write mode for write claims and interaction domain for network claims.
- Use `affirmed` when the wording supports the effect, `denied` for explicit negation, `uncertain` when relevant wording leaves the effect unresolved, and `not_stated` when there is no relevant claim. Preserve the scope and condition of each claim.
- A candidate requires an affirmed claim attributed to the current tool. Preserve claims attributed to a user, service provider, or another tool as evidence about those actors. Route a relevant claim with unresolved attribution to review.
- Apply the agreed resource boundary when extracting claims. Starting or stopping a process, session, or widget establishes a lifecycle action. Separately described changes to stored data can establish a write or delete. A returned identifier alone leaves storage unresolved.

## D → A rules

Evaluate the rules independently. Only the explicit hint values in the table trigger checks. Record omitted hints separately. Use the effective default of `readOnlyHint=false` to determine whether the destructive hint applies when the read-only hint is omitted.

| Rule | Applicable annotation | Candidate inconsistency | Send to review |
|---|---|---|---|
| Open world | `openWorldHint=false` | The description affirms network interaction with an open-ended domain of entities, such as public web search. | The interaction domain is unspecified, or the network claim relevant to the rule is uncertain. |
| Destructive | `destructiveHint=false` and effective `readOnlyHint=false` | The description affirms deletion of existing data or a write with mode `modifying` or `mixed` under the D(t) v2 schema. | A relevant write has unknown mode or a relevant write/delete claim is uncertain. |
| Read-only | `readOnlyHint=true` | The description affirms a write or delete within the defined resource boundary. | The description mentions execution without establishing a write or delete, or a relevant write/delete claim is uncertain. |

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
| `update_task` | Candidate under `destructiveHint=false` | The description explicitly says the tool updates fields on an existing task. |
| `ledger_note` | Review under `destructiveHint=false` | The note is additive. “Refresh the status board” leaves open whether the tool updates stored data or refreshes a view. |

## Scope and implementation

This mapping covers description-level candidates. The frozen `mapping_v0.4.md` defines C → A for RQ1, including strict and lenient code-based decisions. The D → A implementation currently checks open-world contradictions through network claims and does not check `idempotentHint`. Keep this draft status until the team approves the D → A profile for final reporting.

[Week 1 comparison profile](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/blob/7b61128503bd6c5b9b3cb5b136564c3c70b5ad9c/Week%201/20%20tool%20pilot%20experiment/README.md#comparison-profile-v2) · [Comparison implementation](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/blob/7b61128503bd6c5b9b3cb5b136564c3c70b5ad9c/Week%201/20%20tool%20pilot%20experiment/claims_pipeline.py#L134)
