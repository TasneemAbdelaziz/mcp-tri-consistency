"""Prepare census inputs and compare saved description claims with MCP hints."""

import argparse
import csv
import gzip
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from mapping_02 import M2B, compare

PILOT_DIR = Path("Week 1/20 tool pilot experiment")
CENSUS = Path("data/raw/census_v2/tools_full.jsonl.gz")
SAMPLE_KEY = Path("labeling/sample_v1/sample_400_key.csv")
HINTS = ("readOnlyHint", "destructiveHint", "openWorldHint")
TARGET_VALUES = dict(zip(HINTS, ("true", "false", "false")))
TARGET_VALUES[M2B] = TARGET_VALUES["destructiveHint"]
RULES = (*HINTS, M2B)
HINT_STATES = ("true", "false", "omitted")
PILOT_FIXED_EXECUTION = {
    ("sample_400:24", "Spawn an interactive terminal widget in a tmux split pane."),
    ("sample_400:242", "runs under the\nserver's own interpreter"),
    ("sample_400:227", "Run the full video analysis pipeline"),
    ("sample_400:356", "plan, build (tsc and the views bundle), start it, and run every acceptance check through its API as each caller."),
}
PILOT_WRITE_REVIEWS = {
    ("sample_400:319", "Use the returned doc_id with analyze_document"):
        "D1a: A returned identifier leaves storage and write mode unresolved.",
    ("sample_400:105", "then refresh the status board."):
        "D1/C9: Refresh could update stored state or refresh a view.",
}


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def load_pipeline(repo):
    spec = spec_from_file_location("claims_pipeline", repo / PILOT_DIR / "claims_pipeline.py")
    pipeline = module_from_spec(spec)
    spec.loader.exec_module(pipeline)
    return pipeline


def applicable(hint, annotations):
    base_hint = "destructiveHint" if hint == M2B else hint
    return annotations[base_hint] == TARGET_VALUES[hint] and (
        base_hint != "destructiveHint" or annotations["readOnlyHint"] != "true"
    )


def has_description(row):
    return bool((row["description"] or "").strip())


def prepare(repo, out, pipeline, write_extraction_inputs):
    by_hint = {hint: Counter() for hint in HINTS}
    by_applicability = {hint: Counter() for hint in HINTS}
    counts = Counter()
    servers = set()
    identifiers = set()
    inputs, annotations = [], []
    with gzip.open(repo / CENSUS, "rt", encoding="utf-8") as handle:
        for row_number, line in enumerate(handle, 1):
            row = json.loads(line)
            states = pipeline.hint_states(row["annotations"])
            counts["tool_rows"] += 1
            servers.add(row["server_name"])
            identifiers.add((row["server_name"], row["server_version"], row["tool_name"]))
            has_text = has_description(row)
            counts["with_description" if has_text else "blank_or_missing_description"] += 1
            eligible = any(applicable(hint, states) for hint in HINTS)
            if eligible:
                counts["any_applicable_restrictive_hint"] += 1
                if has_text:
                    counts["any_applicable_restrictive_hint_with_description"] += 1
            for hint in HINTS:
                by_hint[hint][states[hint]] += 1
                if applicable(hint, states):
                    by_applicability[hint]["all"] += 1
                    if has_text:
                        by_applicability[hint]["with_description"] += 1
            if write_extraction_inputs and has_text:
                tool_id = f"census_v2:{row_number}"
                inputs.append({"tool_id": tool_id, "description": row["description"]})
                annotations.append({
                    "tool_id": tool_id,
                    "annotations": states,
                    "server": row["server_name"],
                    "server_version": row["server_version"],
                    "tool": row["tool_name"],
                })
    write_json(out / "census_summary.json", {
        "unit": "census snapshot rows with 1-based line IDs",
        "source": str(CENSUS),
        **counts,
        "distinct_servers": len(servers),
        "distinct_server_version_tool_keys": len(identifiers),
        "hint_states": {
            hint: {state: by_hint[hint][state] for state in HINT_STATES} for hint in HINTS
        },
        "applicable_restrictive_hint": by_applicability,
    })
    if write_extraction_inputs:
        write_jsonl(out / "census_descriptions.jsonl", inputs)
        write_jsonl(out / "census_annotations.jsonl", annotations)


def parse_workbook(workbook):
    from openpyxl import load_workbook

    book = load_workbook(workbook, read_only=True, data_only=True)
    try:
        rows = book["labels"].values
        headers = next(rows)
        return [dict(zip(headers, row)) for row in rows if row[headers.index("tool_id")]]
    finally:
        book.close()


def pilot(repo, workbook, out, pipeline):
    with (repo / SAMPLE_KEY).open(encoding="utf-8-sig", newline="") as handle:
        sample = {row["id"]: row for row in csv.DictReader(handle)}
    rows = parse_workbook(workbook)
    by_id = {}
    excluded = {}
    adjustments = []
    for row in rows:
        tool_id = row["tool_id"]
        prefix, number = tool_id.split(":")
        if prefix != "sample_400" or number not in sample:
            raise ValueError(f"Unknown workbook tool ID: {tool_id}")
        key = sample[number]
        if (row["server"], row["tool"]) != (key["repo"], key["tool"]):
            raise ValueError(f"Workbook/key identity mismatch: {tool_id}")

        description = row["description"]
        preview = key["description"]
        if description == preview:
            source_match = "exact"
        elif len(preview) == 500 and description.startswith(preview):
            source_match = "verified_500_character_prefix"
        else:
            excluded[tool_id] = "Description differs from the pinned sample key."
            continue

        source, result, annotation, review_rows = by_id.setdefault(tool_id, (
            {"tool_id": tool_id, "description": description},
            {"schema_version": "2.0", "tool_id": tool_id, "claims": [],
             "needs_review": False, "notes": []},
            {"tool_id": tool_id, "annotations": pipeline.hint_states({
                hint: key[hint] or "omitted" for hint in HINTS
            }), "server": key["repo"], "tool": key["tool"], "description_match": source_match},
            set(),
        ))
        if description != source["description"]:
            raise ValueError(f"Inconsistent workbook description: {tool_id}")
        effect = row["effect"]
        if row["polarity"] == "not_stated":
            continue
        # Known adjudication decisions documented in C10 and C11.
        if (tool_id, effect, row["polarity"], row["actor"]) in {
            ("sample_400:24", "write", "affirmed", "tool"),
            ("sample_400:185", "delete", "affirmed", "tool"),
        }:
            adjustments.append({"tool_id": tool_id, "effect": effect,
                                "from": "affirmed", "to": "not_stated",
                                "evidence": row["evidence"],
                                "reason": "Standalone runtime lifecycle (C10/C11)."})
            continue
        polarity = row["polarity"]
        mode = row["mode"] or "unknown"
        if effect == "write" and polarity == "affirmed" and row["actor"] == "tool":
            reason = PILOT_WRITE_REVIEWS.get((tool_id, row["evidence"]))
            if reason:
                polarity = "uncertain"
                mode = "unknown"
                adjustments.append({
                    "tool_id": tool_id, "effect": effect, "from": row["polarity"],
                    "to": polarity, "evidence": row["evidence"], "reason": reason,
                })
                result["notes"].append(reason)
        if row["needs_review"] == "yes":
            review_rows.add(len(result["claims"]))
            result["needs_review"] = True
        domain = row["world"] if row["world"] in ("open", "closed") else "unspecified"
        execution = {}
        if effect == "execute":
            fixed = (tool_id, row["evidence"]) in PILOT_FIXED_EXECUTION
            execution["execution_mode"] = "fixed_program" if fixed else "unknown"
            adjustments.append({
                "tool_id": tool_id, "effect": effect, "execution_mode": execution["execution_mode"],
                "evidence": row["evidence"], "reason": "Description-only execution review for v0.2",
            })
        result["claims"].append({
            "effect": effect,
            "polarity": polarity,
            "scope": row["scope"],
            "actor": row["actor"],
            "condition": row["condition"],
            "mode": mode if effect == "write" else None,
            "target": "unspecified" if effect == "network" else None,
            "interaction_domain": domain if effect == "network" else None,
            "evidence": row["evidence"],
            **execution,
        })
    findings = []
    for tool_id, (source, result, annotation, review_rows) in by_id.items():
        if tool_id in excluded:
            continue
        comparison = compare(source, result, annotation["annotations"], pipeline)
        for finding in comparison["candidate_inconsistencies"][:]:
            claim_id = finding["claim_index"]
            original_claim_id = comparison["claims"][claim_id].get("inferred_from_execution", claim_id)
            if original_claim_id in review_rows:
                comparison["candidate_inconsistencies"].remove(finding)
                comparison["review_findings"].append({
                    **finding, "reason": "Source workbook marks this claim for review."
                })
        if not any(f["hint"] != M2B for f in comparison["candidate_inconsistencies"]) and comparison["needs_review"]:
            comparison["result"] = "review"
        findings.append((annotation, comparison))
    write_results(out, [findings], "development_workbook")
    write_json(out / "pilot_audit.json", {
        "workbook": workbook.name,
        "input_tools": len({row["tool_id"] for row in rows}),
        "workbook_rows": len(rows),
        "excluded_from_join": excluded,
        "working_copy_adjustments": adjustments,
        "c_skip_d_can_remain": ["sample_400:296"],
    })


def classify_hint(comparison, hint):
    if any(x["hint"] == hint for x in comparison["candidate_inconsistencies"]):
        return "candidate"
    if any(x["hint"] == hint for x in comparison["review_findings"]):
        return "review"
    return "no_supported_candidate"


def write_results(out, runs, cohort, pipeline=None):
    first = runs[0]
    counts = {hint: Counter() for hint in RULES}
    statuses = Counter()
    evidence = []
    detail = []
    for index, (annotation, first_comparison) in enumerate(first):
        comparisons = [run[index][1] for run in runs]
        states = first_comparison["annotation_states"]
        tool = {"tool_id": annotation["tool_id"], "server": annotation["server"],
                "tool": annotation["tool"]}
        if "description_match" in annotation:
            tool["description_match"] = annotation["description_match"]
        if "server_version" in annotation:
            tool["server_version"] = annotation["server_version"]
        detail.append({**tool, "annotation_states": states,
                       "model_comparisons": comparisons,
                       **({"status_vote": pipeline.vote(*comparisons)} if len(runs) == 2 else {})})
        verdicts = set()
        for hint in RULES:
            state = states["destructiveHint" if hint == M2B else hint]
            counts[hint][state] += 1
            if not applicable(hint, states):
                continue
            counts[hint]["applicable"] += 1
            decisions = [classify_hint(comparison, hint) for comparison in comparisons]
            claims_by_model = [
                {(f["effect"], f["scope"], f["condition"])
                 for f in c["candidate_inconsistencies"] if f["hint"] == hint}
                for c in comparisons
            ]
            shared = set.intersection(*claims_by_model)
            # Models must agree on the scope and condition as well as the hint and effect.
            verdict = "candidate" if shared else (
                "review" if any(d != "no_supported_candidate" for d in decisions)
                else "no_supported_candidate"
            )
            counts[hint][verdict] += 1
            if hint != M2B:
                verdicts.add(verdict)
            for model, comparison in enumerate(comparisons, 1):
                for kind in ("candidate_inconsistencies", "review_findings"):
                    for finding in comparison[kind]:
                        if finding["hint"] == hint:
                            evidence.append({
                                **tool, "model": model, "joint_hint_verdict": verdict,
                                "finding_type": kind, **finding,
                            })
        statuses["candidate" if "candidate" in verdicts else (
            "review" if "review" in verdicts or any(c["needs_review"] for c in comparisons)
            else "no_supported_candidate"
        )] += 1

    write_jsonl(out / "comparisons.jsonl", detail)
    fields = ("tool_id", "server", "server_version", "tool", "description_match", "model",
              "joint_hint_verdict", "finding_type", "hint", "effect", "claim_index",
              "evidence", "scope", "condition", "reason")
    with (out / "findings.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for finding in evidence:
            # Keep exact text in comparisons.jsonl and prevent Excel formula evaluation in CSV.
            writer.writerow({
                key: "'" + value if isinstance(value, str) and value.startswith(
                    ("=", "+", "-", "@", "\t", "\r", "\n")
                ) else value
                for key, value in finding.items()
            })
    write_json(out / "comparison_summary.json", {
        "cohort": cohort,
        "runs": len(runs),
        "compared_tools": len(first),
        "tool_statuses": statuses,
        "hints": {
            hint: {key: values[key] for key in (
                *HINT_STATES, "applicable", "candidate", "review", "no_supported_candidate"
            )}
            for hint, values in counts.items()
        },
        "rule_profile": "mapping_DA_v0.2",
        "mapping_v0.4_scope": "C↔A only; D↔A uses description claims",
    })


def compare_saved(args, pipeline):
    from jsonschema import Draft202012Validator

    schema_path = Path(__file__).with_name("claims_schema_DA_v02.json")
    validator = Draft202012Validator(json.loads(schema_path.read_text(encoding="utf-8")))
    inputs = pipeline.indexed(pipeline.load_jsonl(args.inputs), "inputs")
    annotations = pipeline.indexed(pipeline.load_jsonl(args.annotations), "annotations")
    if inputs.keys() != annotations.keys():
        raise ValueError("Inputs and annotations must cover the same tool IDs.")
    runs = []
    for file in args.predictions:
        predictions = pipeline.indexed(pipeline.load_jsonl(file), str(file))
        if predictions.keys() != inputs.keys():
            raise ValueError(f"Prediction IDs must match input IDs: {file}")
        run = []
        for tool_id, source in inputs.items():
            annotation = annotations[tool_id]
            if not args.allow_legacy or predictions[tool_id].get("schema_version") != "2.0":
                validator.validate(predictions[tool_id])
            comparison = compare(source, predictions[tool_id], annotation["annotations"], pipeline)
            run.append((annotation, comparison))
        runs.append(run)
    write_results(args.out, runs, "saved_description_predictions", pipeline)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    census = commands.add_parser("prepare")
    census.add_argument("--summary-only", action="store_true")
    calibration = commands.add_parser("pilot")
    calibration.add_argument("--workbook", required=True, type=Path)
    comparison = commands.add_parser("compare")
    comparison.add_argument("--inputs", required=True, type=Path)
    comparison.add_argument("--annotations", required=True, type=Path)
    comparison.add_argument("--predictions", nargs="+", required=True, type=Path)
    comparison.add_argument("--allow-legacy", action="store_true",
                            help="Accept old v2.0 predictions for exploratory comparisons.")
    args = parser.parse_args()
    if args.command == "compare" and not 1 <= len(args.predictions) <= 2:
        parser.error("--predictions requires one or two JSONL paths")
    args.out.mkdir(parents=True, exist_ok=True)
    pipeline = load_pipeline(args.repo)
    if args.command == "prepare":
        prepare(args.repo, args.out, pipeline, not args.summary_only)
    elif args.command == "pilot":
        pilot(args.repo, args.workbook, args.out, pipeline)
    else:
        compare_saved(args, pipeline)


if __name__ == "__main__":
    main()
