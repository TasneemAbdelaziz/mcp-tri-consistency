# D(t) pilot: second model run and model adjudication

**Model-generated labels, not human reference labels.** Received from Menna on 6 Dec 2026
(`MCP_Description_Results_Evidence.zip`). Nobody has reviewed them.

| File | Content |
|---|---|
| `codex_run2.jsonl` | second coding of the 81 descriptions (Codex, 4 Dec), same prompt and schema as run 1 |
| `comparison.csv` | run 1 vs run 2, tool by tool, with both claim sets |
| `second_run_provenance.md` | how run 2 was made; **not fully blind** (pilot examples and statistics were seen before) |
| `assistant_adjudicated.jsonl`, `adjudication_decisions.csv`, `adjudication_provenance.md` | model adjudication of the disagreement queue; no human sign-off |
| `original_validation_report.md` | the run 1 validation report as Menna received it |
| `verify_pilot.py` | recomputes every figure below (needs `jsonschema`) |

Run 1 (Claude), inputs, prompt and schema are in the parent folder. They are identical to the
copies in the ZIP (checked on 6 Dec).

Figures (`python labeling/da_claims_v02/second_run/verify_pilot.py`):
- run 1: 112 claims; 24 of 81 tools flagged needs_review;
- run 1 vs run 2: same effect/polarity sets for 67 of 81 tools; same structured signatures
  (adding actor, mode, target, interaction domain, execution mode) for 60 of 81;
- after model adjudication: 18 of 81 flagged needs_review.

These measure agreement between two models, not accuracy. The ZIP also held a corpus labeling
checkpoint (3,492 representatives covering 3,617 of 77,047 IDs). It was verified but is not stored here.
