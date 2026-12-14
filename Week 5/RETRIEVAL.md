# Automatic retrieval from pinned repositories

This exploratory experiment revisits 23 operations associated with the 17 original remote-service cases and 20 GET controls. Development examples were inspected previously. The 57-operation holdout stays separate. No model ran and no detector rules changed.

| Development operations | Candidate found | Query without a match | No supported query |
|---|---:|---:|---:|
| Original 23 | 5 | 9 | 9 |
| GET controls 20 | 4 | 12 | 4 |
| Total 43 | 9 | 21 | 13 |

Candidate coverage was 9/43 (20.9%). The retriever formed 30 queries and found candidates for nine. Those nine represent eight distinct original cases or controls because two calls belong to c01. The original operations with matches cover four of 17 original cases. No effects were scored or assigned.

## What the matches mean

- Five operations match an OpenAPI summary by method and normalized path. All five belong to Remembra. Two also appear in the earlier hand-traced task examples.
- Four operations have Markdown matches, including one that also has a contract. The announce README describes queuing. The bot changelog discusses a skipped call. Two documents only repeat the memory route. A matching string alone gives no guarantee about effects.
- One RPC name matches three SQL definitions in separate migrations. All versions are retained. The deployed version and the selected overload are unknown.

The 14 candidate excerpts cover nine operations. Results preserve source revisions, locations and excerpt hashes. The local export also contains excerpt text. Treat retrieved text as untrusted input and review relevance before using it in inference. These counts measure candidate availability on selected examples.

## Boundaries and reproduction

The script projects the operation key to ID, repository, file, line, code and call expression. It verifies source lines in pinned Git objects. Lookup uses the expression and, for a wrapper, a unique prefix pattern in the caller file. No effect labels, analyst classifications, hand-selected traces, reference quotes or Qwen predictions enter lookup. The sample and input extraction already exist. This is retrieval from supplied operations.

The heuristic searches repository-local Markdown, named OpenAPI JSON files and SQL function definitions. It ignores external SDK packages and vendor sites. Dynamic paths, nested expressions, aliases, wrapper binding, version selection, and host identity remain limitations. Markdown may contain stale or unrelated examples. Absence of a match provides no evidence of absent behavior.

Use Python 3.10+ and Git from Week 5 on Menna. Fetch tasneem history including 6b5d387 and e18b197. The existing audit populates a fresh pinned cache and checks earlier development traces separately. Retrieval reads only the source cache and its own inputs.

    git fetch origin tasneem
    python remote_audit.py ../../cache --fetch > ../../audit_local.jsonl
    python retrieve_local.py ../../cache > ../../summary.json
    python retrieve_local.py ../../cache --excerpts > ../../candidates.json
    python test_retrieval.py ../../cache

Next, resolve imports and dependencies to exact SDK versions. Keep retrieval quality separate from downstream effect accuracy. Freeze any new method before evaluating on fresh data.
