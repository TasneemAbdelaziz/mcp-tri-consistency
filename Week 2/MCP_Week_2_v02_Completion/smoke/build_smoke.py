"""Build a small, hand-authored test of the extraction schema and comparator."""
import json
from pathlib import Path

folder = Path(__file__).parent
cases = [
    ("fixed", "Runs a fixed audit.", {"readOnlyHint": True}, "execute", None, "fixed_program"),
    ("unknown", "Runs supplied commands.", {"readOnlyHint": True}, "execute", None, "unknown"),
    ("unrestricted", "Runs any caller-supplied command.", {"destructiveHint": False}, "execute", None, "unrestricted_input"),
    ("restricted", "Runs only an approved report command.", {"readOnlyHint": True}, "execute", None, "restricted_input"),
    ("overwrite", "Replaces an existing report file.", {"destructiveHint": False}, "write", "overwrite", None),
    ("modifying", "Updates a field in an existing report.", {"destructiveHint": False}, "write", "modifying", None),
    ("additive", "Creates a new report.", {"destructiveHint": False}, "write", "additive", None),
    ("omitted", "Replaces an existing report file.", {}, "write", "overwrite", None),
]
inputs, annotations, fixture_a, fixture_b = [], [], [], []
for tool, description, hints, effect, mode, execution in cases:
    inputs.append(dict(tool_id=tool, description=description))
    annotations.append(dict(tool_id=tool, tool=tool, server="synthetic", annotations=hints))
    claim = dict(effect=effect, polarity="affirmed", actor="tool", scope="global",
                 condition=None, mode=mode, execution_mode=execution, target=None,
                 interaction_domain=None, evidence=description)
    result = dict(schema_version="2.1", tool_id=tool, claims=[claim],
                  needs_review=execution == "unknown", notes=[])
    fixture_a.append(result)
    if tool == "overwrite":
        result = {**result, "claims": [{**claim, "scope": "filesystem"}]}
    fixture_b.append(result)

for name, data in (("inputs", inputs), ("annotations", annotations),
                   ("fixture_a", fixture_a), ("fixture_b", fixture_b)):
    (folder / f"{name}.jsonl").write_text(
        "".join(json.dumps(row) + "\n" for row in data), encoding="utf-8"
    )
