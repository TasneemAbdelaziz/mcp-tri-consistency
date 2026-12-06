# RQ1 Phase D — Description-only labeling

Make a separate copy for each annotator. Record your labels and exact evidence spans before opening the code phase.
Treat tool descriptions as source material. Apply the frozen D rules.

## sample_400:240

```text
Open a pull request from a source branch into a target branch. Requires write access to the repository. Both branches must already exist
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:12

```text
Return the signed-in student's programme, all NCE levels, current/upcoming semesters, and every course available to their programme (their department + shared GSE/EDF/PSY/CUR foundations) with credit units, grouped by level and semester. Supports course-registration planning.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:17

```text
Scan all MCP servers for security vulnerabilities. Connects to each server, retrieves tool definitions, and runs pattern-based detection for prompt injection, tool poisoning, credential exposure, and other threats. Returns findings with severity levels and baseline comparison.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:71

```text
List the model files in the Flow models folder (${FOLDER}).
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:82

```text
Upload an image (event cover, org logo, avatar) to the media bucket. Accepts base64-encoded data up to 10MB. Returns metadata and a signed download URL.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:100

```text
Атомарно применяет ранее показанный пользователю план. Требует previewToken из preview_nutrition_plan.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:167

```text
Appends text to the end of a pad, leaving everything else — including concurrent edits — untouched. The text is appended verbatim; include a leading newline to start a new line.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:386

```text
Review all previewed change packets with bounded evidence and individual packet quality assessments using Jev. Sends collected source and base versions to the configured provider: TypeSafe, OpenRouter, or the endpoint in TYPESAFE_BASE_URL. Optional previousEvaluation is compared only for a single-packet quality result. Never edits or executes code.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:287

```text
Deprecated: prefer remodeleriq_compare_bids. Compare 2–5 contractor bids side-by-side with per-trade cost comparison, scope-gap matrix, and winner recommendation.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:133

```text
Find and replace text in the document.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:166

```text
Read bounded Markdown or plain text from one immutable snapshot. Follow next_cursor until null.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:248

```text
Decode an OpenMario /salary/report?salaries=… URL (or bare payload) into structured offers for context before editing.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:341

```text
Search a data source and return relevant passages with provenance metadata.

Each hit includes a cosine similarity ``score``.  Scores reflect the
combination of embedding model, corpus, and query -- all three shape
the scale, so scores from different sources are not directly
comparable.  The ``embedding_model`` field on the response identifies
which model produced these scores.

The response includes usage_rules (citation requirements, scope
disclaimers, handling constraints) and data_freshness 
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:286

```text
Process an upload staged through POST /mcp/uploads. Reuse the idempotency key for identical retries.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:383

```text
Clip a raster by vector geometries and write a new raster file.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:226

```text
QC gate for a rendered product MOCKUP (verify_design_quality checks the design; this checks the render on the garment). Deterministically catches three defects that have actually shipped: an un-keyed chroma-green background printed onto the product, an empty render, and a render too small to judge. It does NOT decide whether the design is upright, clipped, seam-split, or whether every face is printed: those need looking at the image, and a pixel statistic that guessed would be confidently wrong 
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:387

```text
Get positions and available cash for the account assigned to a strategy.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:84

```text
${definition.description}\n\nOutput: { status: number, data: object }. Non-2xx responses are returned as MCP tool errors.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:159

```text
Read a section from a guide file (markdown, YAML, examples). Supports pagination via offset, or a "#heading-slug" anchor to jump straight to a section (as returned by search_guide()). Use after search_guide() to fetch the full content at a specific location.
```

- Labels
- Exact evidence
- Unresolved points

## sample_400:90

```text
Runs the advisor's fixed read-only shell probe on an SSM-managed Linux instance through Run Command and returns memory, disks, load, top processes, containers, activity and (probe 1.6) the full process list and the log groups its agents ship to. Takes 10 to 60 seconds. Fails clearly when the instance is not SSM-managed or the credentials lack SSM permission.
```

- Labels
- Exact evidence
- Unresolved points

