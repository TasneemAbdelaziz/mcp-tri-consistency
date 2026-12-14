# Remote inference holdout, amendment 2

Checked against [tasneem at 6b5d387](https://github.com/TasneemAbdelaziz/mcp-tri-consistency/tree/6b5d387/data/results/remote_poc/holdout). No predictions or new scores. The original 34-candidate estimate in HOLDOUT_REVIEW.md is superseded.

## Inclusion and reproducibility

The logs cover 80 distinct owners. None matches the committed owner exclusions or development operations. This check does not reconstruct ignored local folders or establish separation by service.

The first 43 sites lost 14 automatically. All 14 replacement IDs are unique, belong to the continuation and match the original stratum. The continuation supplied 29 sites in total. The v2 input and key each retain 58 rows. The final audit excludes h21, a local subprocess RPC. Joining on included=true gives 57 operations from 29 repositories. Relative to the targets, DELETE falls short by two and SDK by one.

Run from Week 5 with the original tasneem checkout at 6b5d387.

    python check_holdout_v2.py ../../tas ../../bundle

E3A_inputs.jsonl preserves randomized order and only includes op_id, lang and context_a. Pass lang and context_a to the code-only prompt. Keep op_id for joins. The seven schema cues in v2_summary.json warrant review. Input filtering removes explicit reference fields but cannot guarantee semantic blinding. The script does not alter the registered context. The original development runner targets different files.

## Reference review before scoring

The 24 POST/SDK rows match the CSV sheet by ID, draft label, source and quote. Twenty-two contain citations. The sheet records no author decisions. Citation presence does not verify correctness. Draft categories cover 10 writes, 4 reads, 5 executions, 2 network cases and 1 deletion. Keep h05 and h45 unresolved. The checked snapshots show client calls, without a verified implementation of the destination in this review.

The following checks use pinned code. They supplement the existing review sheet and do not replace author decisions.

| ID | Source evidence | Review consequence |
|---|---|---|
| h14 | [Conversation store](https://github.com/AyoJared/Ecuery/blob/5fb72238c3d9f185c4e371f46436a1ecad4ee63b/backend/ask/memory.py#L68-L74) appends, trims to six turns and resets expiry. The in-memory path also keeps only the last six. | An append can evict an older turn. Review the additive subtype even if the coarse category remains write. |
| h15 | [RPC callers](https://github.com/AyoJared/Ecuery/blob/5fb72238c3d9f185c4e371f46436a1ecad4ee63b/backend/verify/solana_client.py#L139-L178) use four query methods and sendTransaction at the same site. | State whether labels describe possible effects or individual requests. A submission does not establish a completed transaction. |
| h27 | [Upsert](https://github.com/JiangLing-js/UCAS-Campus-Assistant/blob/c0386629d68b3ae24aa4740c06aff4635c9e5a99/src/store.js#L34) updates existing items on conflict. | Supports a possible modifying write. |
| h28 | [Shutdown handler](https://github.com/JiangLing-js/UCAS-Campus-Assistant/blob/c0386629d68b3ae24aa4740c06aff4635c9e5a99/src/server.js#L92) schedules SIGTERM. | Check the scope of execute for process termination. |
| h29 | [Message storage](https://github.com/JiangLing-js/UCAS-Campus-Assistant/blob/c0386629d68b3ae24aa4740c06aff4635c9e5a99/src/store.js#L73) inserts a message and conditionally updates the default title. | A successful path modifies an existing conversation. Review the additive subtype. |

Report code-only inference separately from quote-assisted extraction. If the latter receives the reference quote, results do not measure independent evidence retrieval. Distinguish write subtype errors from coarse category errors, especially for destructiveHint. Do not interpret local HTTP as proof of open-world access.
