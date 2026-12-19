# Description results evidence

The pilot files document the first 81 census descriptions. The first output came from Claude and the second from Codex. Earlier pilot examples and aggregate statistics were visible before the second run, so report the comparison as a development pilot with partial prior exposure.

- Both model runs pass the saved schema and exact-substring evidence checks. The initial Claude run produced 112 claims and marked 24 tools for review.
- At the tool level, the model outputs agree on sets of effect and polarity pairs for 67/81 tools. They agree for 60/81 when actor, mode, target, interaction domain and execution mode are added. The comparison excludes claim multiplicity, scope, condition and evidence boundary differences.
- Assistant adjudication of the disagreement queue leaves 18/81 tools flagged for review. Human sign-off is unrecorded. The initial and adjudicated review counts describe different outputs. The pilot evaluates description extraction and model agreement.

The corpus files come from the saved D_labeling_resume_03521.zip checkpoint. The SQLite database has 3,492 labeled representative IDs. Joining it to the preserved id_map.csv gives 3,617 original IDs covered out of 77,047 (4.69%). The next representative ID is census_v2:3521.

Extract the ZIP and run `python verify_results.py` from any directory. The verifier uses Python's standard library and the jsonschema package. It checks the two runs and the adjudicated records against the saved schema and descriptions, recomputes the agreement and review counts, and verifies the corpus counts and export against SQLite.
