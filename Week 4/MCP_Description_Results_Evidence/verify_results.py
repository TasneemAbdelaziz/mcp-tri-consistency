import csv
import json
import sqlite3
from pathlib import Path

from jsonschema import Draft202012Validator

root = Path(__file__).resolve().parent
pilot = root / "pilot81"
corpus = root / "corpus_checkpoint"

def rows(path):
    with path.open(encoding="utf-8-sig") as handle:
        return [json.loads(line) for line in handle if line.strip()]

def by_id(records):
    index = {record["tool_id"]: record for record in records}
    assert len(index) == len(records)
    return index

inputs = by_id(rows(pilot / "inputs_81.jsonl"))
claude = by_id(rows(pilot / "claude_run1.jsonl"))
codex = by_id(rows(pilot / "codex_run2.jsonl"))
adjudicated = by_id(rows(pilot / "assistant_adjudicated.jsonl"))
assert len(inputs) == 81
validator = Draft202012Validator(json.loads((pilot / "claims_schema_DA_v02.json").read_text()))
for run in (claude, codex, adjudicated):
    assert run.keys() == inputs.keys()
    for tool_id, record in run.items():
        validator.validate(record)
        assert all(claim["evidence"] in inputs[tool_id]["description"] for claim in record["claims"])

basic = ("effect", "polarity")
structured = basic + ("actor", "mode", "target", "interaction_domain", "execution_mode")
def signature(record, keys):
    return {tuple(claim[key] for key in keys) for claim in record["claims"]}

matches = []
with (pilot / "comparison.csv").open(encoding="utf-8-sig", newline="") as handle:
    saved = {row["tool_id"]: row for row in csv.DictReader(handle)}
assert saved.keys() == inputs.keys()
for tool_id in inputs:
    left, right = claude[tool_id], codex[tool_id]
    result = tuple(signature(left, keys) == signature(right, keys) for keys in (basic, structured))
    assert result == tuple(saved[tool_id][key] == "True" for key in ("same_effect_polarity", "same_structured_signatures"))
    matches.append(result)

assert sum(len(record["claims"]) for record in claude.values()) == 112
review_counts = tuple(sum(record["needs_review"] for record in run.values()) for run in (claude, adjudicated))
agreement = tuple(sum(column) for column in zip(*matches))
assert review_counts == (24, 18) and agreement == (67, 60)
print("Pilot: 81 tools; 112 first-run evidence spans; agreement 67/81 and 60/81; review flags 24 first-run and 18 after assistant adjudication.")

with sqlite3.connect((corpus / "labels.sqlite").as_uri() + "?mode=ro", uri=True) as db:
    assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    labels = {tool_id: json.loads(record) for tool_id, record in db.execute("SELECT id, record FROM labels")}
with (corpus / "id_map.csv").open(encoding="utf-8-sig", newline="") as handle:
    id_map = list(csv.DictReader(handle))
expected = [dict(labels[row["representative_id"]], tool_id=row["tool_id"]) for row in id_map if row["representative_id"] in labels]
assert len(id_map) == len({row["tool_id"] for row in id_map}) == 77047
assert len(labels) == 3492 and len(expected) == 3617
assert expected == rows(corpus / "D_current.jsonl")
checkpoint = json.loads((corpus / "continuation_checkpoint.json").read_text())
assert (checkpoint["unique_after"], checkpoint["original_ids_covered"], checkpoint["total_original_ids"]) == (len(labels), len(expected), len(id_map))
assert checkpoint["next_representative_id"] == "census_v2:3521"
print("Corpus: 3,492 labeled representatives; 3,617/77,047 original IDs covered; next census_v2:3521.")
