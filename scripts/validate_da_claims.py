"""Check D->A claim extractions against the schema and the prompt rules that a schema cannot express.

Checks per output record:
  schema       conforms to claims_schema_DA_v02.json (schema_version 2.1)
  order / id   one output per input record, same order, tool_id copied exactly
  evidence     every claim's evidence is an exact substring of the description (rule 10)
  review       needs_review is true when a claim is uncertain, the actor unknown, a network
               domain unspecified, or an execution mode unknown (rule 9)
  empty input  a missing or empty description gives no claims and needs_review=true (rule 10)

Usage: python scripts/validate_da_claims.py INPUTS.jsonl OUTPUT.jsonl [--schema SCHEMA.json]
Exit code 1 if any check fails.
"""
import argparse
import json
import sys
from pathlib import Path

import jsonschema


def problems(inp, out, validator):
    errs = []
    for e in validator.iter_errors(out):
        errs.append(f"schema: {'/'.join(map(str, e.path)) or '(root)'}: {e.message[:120]}")
    if out.get("tool_id") != inp["tool_id"]:
        errs.append(f"tool_id {out.get('tool_id')!r} != input {inp['tool_id']!r}")
    desc = inp.get("description") or ""
    claims = out.get("claims") or []
    for i, c in enumerate(claims):
        if c.get("evidence") not in desc:
            errs.append(f"claim {i}: evidence is not an exact substring: {c.get('evidence')!r}")
    must_review = any(c.get("polarity") == "uncertain" or c.get("actor") == "unknown"
                      or (c.get("effect") == "network" and c.get("interaction_domain") == "unspecified")
                      or (c.get("effect") == "execute" and c.get("execution_mode") == "unknown")
                      for c in claims)
    if must_review and out.get("needs_review") is not True:
        errs.append("needs_review must be true (uncertain claim, unknown actor, unspecified domain or unknown execution)")
    if not desc.strip() and (claims or out.get("needs_review") is not True):
        errs.append("empty description: expected no claims and needs_review=true")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("output")
    ap.add_argument("--schema", default=str(Path(__file__).resolve().parents[1] / "labeling/da_claims_v02/claims_schema_DA_v02.json"))
    a = ap.parse_args()
    schema = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    inputs = [json.loads(x) for x in Path(a.inputs).read_text(encoding="utf-8").splitlines() if x.strip()]
    outputs = [json.loads(x) for x in Path(a.output).read_text(encoding="utf-8").splitlines() if x.strip()]
    bad = 0
    if len(inputs) != len(outputs):
        print(f"count: {len(outputs)} outputs for {len(inputs)} inputs")
        bad += 1
    for inp, out in zip(inputs, outputs):
        errs = problems(inp, out, validator)
        status = "ok" if not errs else "FAIL"
        print(f"{inp['tool_id']:14} {status:4} claims={len(out.get('claims') or [])} needs_review={out.get('needs_review')}")
        for e in errs:
            print("    -", e)
        bad += bool(errs)
    print(f"\n{len(outputs) - bad} of {len(outputs)} records pass")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
