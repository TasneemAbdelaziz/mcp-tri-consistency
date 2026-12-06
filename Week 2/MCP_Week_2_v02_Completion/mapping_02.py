"""Description-only comparison under mapping_DA.md draft v0.2."""

M2B = "destructiveHint_M2b"
WRITE_MODES = ("additive", "modifying", "overwrite", "unknown")
EXECUTION_MODES = ("fixed_program", "restricted_input", "unrestricted_input", "unknown")
DESTRUCTIVE_RULES = {"destructiveHint": {"modifying", "overwrite"}, M2B: {"overwrite"}}


def compare(source, result, annotations, pipeline):
    """Reuse Week 1 evidence validation and claim-conflict aggregation."""
    claims = []
    inferred = {}
    validation_only = []
    for claim in result["claims"]:
        item = dict(claim)
        execution_mode = item.pop("execution_mode", None)
        if execution_mode is not None and (
            item["effect"] != "execute" or execution_mode not in EXECUTION_MODES
        ):
            raise ValueError("Invalid execution_mode")
        # Legacy mixed evidence needs re-annotation before it can establish a mode.
        if item["effect"] == "write" and item["mode"] == "mixed":
            item["mode"] = "unknown"
        if item["effect"] == "write" and item["mode"] not in WRITE_MODES:
            raise ValueError("Invalid v0.2 write mode")
        validation_only.append(item)
        claims.append({**item, **({"execution_mode": execution_mode or "unknown"}
                                   if item["effect"] == "execute" else {})})

    for index, claim in enumerate(claims[:]):
        if (claim["effect"], claim["actor"], claim["polarity"], claim.get("execution_mode")) != (
            "execute", "tool", "affirmed", "unrestricted_input"
        ):
            continue
        for effect in ("write", "delete"):
            item = {**validation_only[index], "effect": effect, "scope": "global",
                    "mode": "unknown" if effect == "write" else None}
            if item not in validation_only:
                inferred[len(claims)] = index
                validation_only.append(item)
                claims.append({**item, "inferred_from_execution": index})

    # Week 1's validator accepts mixed but has no overwrite value. Use its slot
    # for validation only. All decisions and outputs use the v0.2 claims.
    projected = [{**c, "mode": "mixed"} if c["mode"] == "overwrite" else c
                 for c in validation_only]
    aggregation = pipeline.aggregate(source, {**result, "schema_version": "2.0", "claims": projected})
    states = pipeline.hint_states(annotations)
    candidates, reviews = [], []
    destructive = states["destructiveHint"] == "false" and states["readOnlyHint"] != "true"

    for index, claim in enumerate(claims):
        actor, polarity, effect = (claim[key] for key in ("actor", "polarity", "effect"))
        if actor not in ("tool", "unknown") or polarity == "denied":
            continue
        effect_summary = aggregation["effects"][effect]
        blocked = (
            actor == "unknown" or polarity == "uncertain"
            or effect_summary["internal_conflicts"] or effect_summary["possible_internal_conflicts"]
        )

        def record(hint, reason, eligible):
            if index in inferred:
                reason += " Inferred from unrestricted caller-supplied execution."
            finding = {
                "hint": hint, "effect": effect, "claim_index": index,
                **{key: claim[key] for key in ("evidence", "scope", "condition")},
                "reason": reason,
            }
            (candidates if eligible and not blocked else reviews).append(finding)

        unknown_execution = effect == "execute" and (
            claim["execution_mode"] == "unknown" or actor == "unknown" or polarity == "uncertain"
        )
        if states["readOnlyHint"] == "true":
            if effect in ("write", "delete"):
                record("readOnlyHint", "Described or inferred mutation capability", True)
            elif unknown_execution:
                record("readOnlyHint", "Execution scope or restrictions unresolved", False)
        if destructive:
            for hint, destructive_modes in DESTRUCTIVE_RULES.items():
                if effect == "delete":
                    record(hint, "Described or inferred delete capability", True)
                elif effect == "write" and index not in inferred:
                    mode = claim["mode"]
                    if mode in destructive_modes or mode == "unknown":
                        record(hint, "Described destructive write or unresolved mode",
                               mode in destructive_modes)
                elif unknown_execution:
                    record(hint, "Execution scope or restrictions unresolved", False)
        if states["openWorldHint"] == "false" and effect == "network":
            domain = claim["interaction_domain"]
            if domain != "closed":
                record("openWorldHint", "Open or unresolved interaction domain", domain == "open")
    needs_review = aggregation["needs_review"] or any(f["hint"] != M2B for f in reviews)
    main_candidate = any(f["hint"] != M2B for f in candidates)
    return {
        "schema_version": result["schema_version"], "rule_profile": "mapping_DA_v0.2",
        **aggregation, "claims": claims, "annotation_states": states,
        "candidate_inconsistencies": candidates, "review_findings": reviews,
        "needs_review": needs_review,
        "result": "candidate_inconsistency" if main_candidate else "review" if needs_review
                  else "no_supported_inconsistency",
    }
