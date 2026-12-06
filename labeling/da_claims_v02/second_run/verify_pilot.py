"""Recompute the D(t) pilot figures (81 descriptions) from the saved model outputs.

Adapted from Menna's verify_results.py (pilot part only). Run 1 (Claude), the inputs, the prompt
and the schema are the files in the parent folder; run 2 (Codex) and the model adjudication are here.

Usage: python labeling/da_claims_v02/second_run/verify_pilot.py
"""
import csv
import json
from pathlib import Path

from jsonschema import Draft202012Validator

here = Path(__file__).resolve().parent
parent = here.parent


def by_id(path):
    records = [json.loads(line) for line in path.open(encoding="utf-8-sig") if line.strip()]
    index = {r["tool_id"]: r for r in records}
    assert len(index) == len(records)
    return index


inputs = by_id(parent / "inputs_81.jsonl")
claude = by_id(parent / "pilot_81_extraction.jsonl")
codex = by_id(here / "codex_run2.jsonl")
adjudicated = by_id(here / "assistant_adjudicated.jsonl")
assert len(inputs) == 81
validator = Draft202012Validator(json.loads((parent / "claims_schema_DA_v02.json").read_text(encoding="utf-8")))
for run in (claude, codex, adjudicated):
    assert run.keys() == inputs.keys()
    for tool_id, record in run.items():
        validator.validate(record)
        assert all(c["evidence"] in inputs[tool_id]["description"] for c in record["claims"])

basic = ("effect", "polarity")
structured = basic + ("actor", "mode", "target", "interaction_domain", "execution_mode")


def signature(record, keys):
    return {tuple(c[k] for k in keys) for c in record["claims"]}


saved = {r["tool_id"]: r for r in csv.DictReader((here / "comparison.csv").open(encoding="utf-8-sig", newline=""))}
assert saved.keys() == inputs.keys()
matches = []
for tool_id in inputs:
    res = tuple(signature(claude[tool_id], k) == signature(codex[tool_id], k) for k in (basic, structured))
    assert res == tuple(saved[tool_id][k] == "True" for k in ("same_effect_polarity", "same_structured_signatures"))
    matches.append(res)

claims = sum(len(r["claims"]) for r in claude.values())
review = tuple(sum(r["needs_review"] for r in run.values()) for run in (claude, adjudicated))
agree = tuple(sum(col) for col in zip(*matches))
assert (claims, review, agree) == (112, (24, 18), (67, 60))
print(f"Pilot: 81 tools; {claims} first-run claims; agreement {agree[0]}/81 (effect, polarity) and "
      f"{agree[1]}/81 (structured); needs_review {review[0]}/81 first run, {review[1]}/81 after model adjudication.")
