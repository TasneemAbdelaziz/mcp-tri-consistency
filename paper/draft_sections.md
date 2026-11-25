# Paper draft: Dataset, Approach, Labeling protocol, Threats (C↔A part)

Status 24 Nov 2026. Numbers marked [TBD] change after the detector v2 rescan, Round 2 and the
reviewed adjudication. Every number below comes from a file in the repository (path given).

---

## 4. Dataset

**Sources.** We collected MCP server repositories from three sources (`scripts/build_dataset.py`):

1. **MCP Registry packages.** 14,861 servers published to the official MCP Registry as npm or
   PyPI packages. A package is built from its repository, so the repository holds the server code
   (`scripts/registry_packages.py`).
2. **GitHub code search** for files that use the annotation names (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`) in Python and TypeScript/JavaScript. Each query was split by file size to stay under the 1,000-result cap. This gave 41,108 repositories
   (`scripts/github_code_search.py`). It follows the collection idea of Hasan et al., but searches
   for the annotations themselves rather than SDK imports.
3. **A census of remote servers.** We called `tools/list` anonymously on every registry server with
   a remote endpoint. 3,718 servers answered, exposing 77,084 tools
   (`data/raw/census_v2/summary.md`). We kept servers whose repository was known and that had at
   least one annotated tool. The census also supplies the descriptions D(t) of remote tools.

Merging the sources by repository, dropping forks and de-duplicating gives **51,473 repositories**
(`data/processed/dataset_repos.csv`).

**Scan sample.** We shuffled the list with a fixed seed and scanned the first **5,000** repositories
(`scripts/scan_repos.py`, seed 7). For each repository the scan:
- records the HEAD commit, so every result is pinned to a commit;
- downloads that commit's archive;
- keeps code files only;
- analyses the package roots that contain an annotation name.

Outcomes (`data/results/scan_manifest.csv`):

| Outcome | Repositories |
|---|---|
| analysed | 3,832 |
| no annotation names | 870 |
| unreachable (deleted or private) | 225 |
| error | 16 |
| partial (time budget) | 10 |

**Unit of analysis.** The unit is a tool with at least one explicit hint (`true` / `false`) and statically readable annotations. The sample has **33,021 such tools in 2,204 repositories** (`data/results/rq2_v1_sensitivity.md`).
Omitted hints follow the SDK defaults (`readOnlyHint=false`, `destructiveHint=true`,
`openWorldHint=true`) and can never contradict the code, so they are not checked.
`idempotentHint` is not checked.

---

## 5. Approach: a static C↔A detector

The detector reads code without running it. Running thousands of unknown servers is unsafe and
impractical, since each needs its own dependencies, credentials and services. There are two
implementations with the same design:
- Python, on the standard `ast` module (`detector/python/`);
- TypeScript/JavaScript, on the TypeScript compiler API (`detector/ts/`).

**5.1 Tools and annotations.** Each file is parsed into an AST. Tool registrations are recognised in their common forms. These include FastMCP decorators, `add_tool`, and low-level `Tool(...)` with a `call_tool` dispatcher. They also include `registerTool` / `tool` / `addTool`, decorators, and wrappers. A file counts only if it
imports an MCP SDK. Each hint is evaluated as one of four values:
- `true` / `false`;
- `omitted` (not written);
- `unresolved` (written, but its value is only known at run time).

The tool's handler is the entry point for the next step.

**5.2 Effects.** From the handler, the detector follows calls inside the repository up to depth
k = 3, building an interprocedural call graph.
- Calls are resolved with a flow-insensitive analysis. It covers imports (absolute and relative), module functions, methods, constructors, `with ... as` bindings and type annotations.
- In TypeScript, an untyped method call may have up to three same-named definitions in the repository. The detector then follows all of them, a class-hierarchy-style fallback.
- Repositories with more than 300 files are loaded lazily.

Each call is classified against a manually curated sink catalog (`detector/sinks/*.yaml`). The
catalog covers file, process, network, SQL, ORM, GitPython and remote-service SDK operations, plus:
- write modes;
- HTTP method effects;
- a list of open-domain services.

Rules that are not lists sit in the code. They classify SQL statements by their first keyword and file opens by their mode. They also match distinctive method names on untyped receivers, marked low confidence.

Each effect records its category (read, write, delete, execute, network), the call path from the
handler, and:
- for writes, a mode (additive, modifying, overwrite) and its basis;
- for network calls, the target (`open`, `config`, `relative`, or a fixed host);
- a *kind* that marks the labelling exceptions R1–R5: bookkeeping, cleanup, a fixed program, a
  read-like POST, or a diagnostic log.

**5.3 Comparison.** Only explicit hints are compared, following the MCP 2025-06-18 definitions:

| Hint | Inconsistent with |
|---|---|
| `readOnlyHint=true` | a write, delete or execute |
| `destructiveHint=false` (if `readOnlyHint` is not true) | a delete, or a modifying / overwriting write ("only additive updates") |
| `openWorldHint=false` | a request to an open target. Fixed, configured and relative targets go to review |

- **Strict** results count every effect.
- **Lenient** results drop the exception kinds.
- Findings from a dispatcher shared by several tools go to review.

The detector has 60 unit tests (34 Python, 26 TypeScript).

**5.4 Versions.** Detector v1 produced the first scan. After the development-set analysis
(Section 6), four fixes gave v2:
1. Execute: process-result methods, interpreter and `which` programs.
2. Write mode: write-if-missing and append / exclusive flags.
3. Network target: deployer configuration, relative paths, open-domain services.
4. Remote-service SDKs.

v2 is run on the **same pinned commits** as v1 (`scripts/rescan_pinned.py`), so the two are compared
on identical code.

---

## 6. Labeling and evaluation protocol

**Rules.** The labelling rules operationalise the MCP definitions:
- principles P1–P3;
- exceptions R1–R6;
- code rules C1–C11;
- description rules D1–D4;
- the C→A mapping M1–M3 (and the M2b sensitivity).

They were frozen as v1.0 before any evaluation data was labelled
(`labeling/adjudication_v1/rules_v1.0_FROZEN.md`).

**Development set (40 tools).** Drawn from a 400-tool stratified sample. It has 10 tools per stratum of the v1 detector's effects (execute, delete, network, none). This keeps rare effects represented.
It has one tool per owner. The two authors labelled the description (D) and, after a gap, the code (C). Both worked independently and blind to the annotations and detector output.

Agreement before adjudication:

| Sheet | Measure | κ |
|---|---|---|
| D | affirmed effects | 0.84 |
| C | per column | 0.30 (network) – 0.77 (execute) |

The disagreements led to the clarified rules C8–C11 and the mapping. A model proposed adjudicated
labels under these rules, and both authors reviewed them [TBD: number changed on review]. The 40 tools are a development set. The v2 detector fixes were derived from them, so we report results on them as development results only.

**Evaluation set (Round 2, 20 tools).** Drawn after the rules were frozen:
- 5 per stratum;
- excluding the 40 tools and every owner among them;
- one per owner;
- seed 2026.

Labelled independently under the frozen rules (`labeling/round2_v1/`). We report κ on the M1–M3
decisions [TBD], and precision and recall of v1 and v2 [TBD].

**Measures.** Each tool × applicable hint is *inconsistent*, *none* or *unresolved*. Unresolved
decisions are reported separately and excluded from precision and recall. Detector review findings
are reported as a review rate, with how many of them are true inconsistencies.

---

## 7. Results (to fill)

**RQ1.** [TBD after Round 2 and the reviewed adjudication.]

Development set, detector v1 → v2:

| | Precision | Recall |
|---|---|---|
| lenient | 0.56 → 0.83 | 0.71 → 0.71 |
| strict | 0.57 → 0.65 | 0.81 → 0.81 |

Optimistic: the fixes were derived from these tools.

**RQ2.** Detector v1, 33,021 tools:

| Measure | Value |
|---|---|
| Tools with an inconsistency (lenient) | 11.2% (95% CI 10.9–11.5) |
| Tools with an inconsistency (strict) | 13.9% |
| Repositories with an inconsistency (lenient) | 24.6% |

Sensitivity range 10.5–13.9% across the rule variants (`data/results/rq2_v1_sensitivity.md`).
[TBD: v2, and a prevalence corrected by precision and recall.]

**RQ3.** On detector v1 findings, with git history at the pinned commits (538 repositories, 3,675
tools; `data/results/rq3_summary.txt`):

| Class | Share |
|---|---|
| inconsistent since the annotation was written (born) | 88.5% |
| the code changed afterwards (drift) | 11.5% |
| drift older than a month | 106 tools in 26 repositories |

Copy-paste signal: 25.3% of repositories with three or more annotated tools give all of them the same annotation tuple. Only 10.8% (53 of 491) of the repositories with an inconsistency do. Copying therefore does not explain the inconsistencies. [TBD: rerun on v2, and the manual check of 30 tools.]

**RQ4.** [Menna.]

---

## 8. Threats to validity

**Construct validity.**
- The labels follow rules derived from the MCP specification and refined on a development set,
  then frozen.
- Agreement is reported before adjudication.
- Decisions with reasonable alternatives are reported as sensitivity analyses. These cover exceptions (strict), modifying-as-destructive (M2b), configured hosts as open, existence-check writes (TOCTOU) and execution-only. The RQ2 conclusion holds across them (10.5–13.9%).

**Internal validity.**
- The detector was revised on the development set only.
- v1 and v2 run on identical commits.
- The evaluation set is independent and labelled under frozen rules.
- Adjudication was model-proposed and author-reviewed.

**Detector limits.**
- A static analysis does not see run-time values.
- It does not follow calls beyond depth 3, into external packages missing from the catalog, or
  through dynamic dispatch.
- It cannot follow guards across functions or the creation time of records.
- Its interaction domain is approximated from URLs and a host list.
- The catalog is hand-made: recall is measured against human labels, and the catalog is released.

**External validity.**
- Python and TypeScript/JavaScript only.
- Open-source repositories reachable on GitHub. About 4.5% of the sampled repositories were deleted
  or private.
- Remote-only servers enter through descriptions, not code.

**RQ3.** `git blame` gives a line's last change, so reformatting inflates drift. A manual check of 30
tools estimates this [TBD].
