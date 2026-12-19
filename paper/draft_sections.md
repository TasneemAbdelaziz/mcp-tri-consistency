# Paper draft: Dataset, Approach, Labeling protocol, Results, Threats (C↔A part)

Status 1 Dec 2026. Numbers marked [TBD] change after the detector v2 rescan, the execution oracle and
the reviewed adjudication. Every number comes from a file in the repository (replication package):
dataset `scripts/build_dataset.py`, `data/processed/dataset_repos.csv`; scan `scripts/scan_repos.py`,
`data/results/scan_manifest.csv`; RQ2 `data/results/rq2_v1_sensitivity.md`; RQ3
`data/results/rq3_summary.txt`; rules `labeling/adjudication_v1/rules_v1.0_FROZEN.md`; oracle
`oracle/`, `oracle/batch/report.md`. Style: no sentence over 20 words (`python paper/check_sentences.py`).

---

## 3. Dataset

**Sources.** We collected MCP server repositories from three sources:

1. **MCP Registry packages.** The official MCP Registry lists 14,861 servers published as npm or PyPI packages. Each package is built from a repository, which therefore contains the server code.
2. **GitHub code search.** We searched Python and TypeScript/JavaScript files for the annotation names (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`). Each query was partitioned by file size to remain below the 1,000-result limit. This search yielded 41,108 repositories. It follows the collection strategy of Hasan et al. [Hasan2026], but targets annotations rather than SDK imports.
3. **Census of remote servers.** We issued anonymous `tools/list` requests to every registry server with a remote endpoint. In total, 3,718 servers responded, exposing 77,084 tools. We retained servers with a known repository and at least one annotated tool. The census also provides the descriptions D(t) of remote tools.

After merging the sources by repository, removing forks and eliminating duplicates, the dataset contains **51,473 repositories**.

**Scan sample.** We shuffled the dataset with a fixed seed and scanned the first **5,000** repositories. For each repository, the scanner:
- records the HEAD commit, so that every result is pinned to a commit;
- downloads the archive of that commit;
- retains source code files only;
- analyzes the package roots that contain an annotation name.

The scan outcomes are as follows:

| Outcome | Repositories |
|---|---|
| analyzed | 3,832 |
| no annotation names | 870 |
| unreachable (deleted or private) | 225 |
| error | 16 |
| partial (time budget exceeded) | 10 |

**Unit of analysis.** The unit of analysis is a tool with at least one explicit hint (`true` or `false`) and statically readable annotations. The sample contains **33,021 such tools in 2,204 repositories**. Omitted hints take the SDK defaults (`readOnlyHint=false`, `destructiveHint=true`, `openWorldHint=true`). Such defaults cannot contradict the code and are therefore not analyzed. As explained in Section 1.2, `idempotentHint` is also excluded.

---

## 4. Approach: a static C↔A detector

The detector analyzes source code without executing it. Executing thousands of unknown servers is unsafe and impractical. Each server requires its own dependencies, credentials and services. We provide two implementations that share one design:
- Python, based on the standard `ast` module;
- TypeScript/JavaScript, based on the TypeScript compiler API.

**4.1 Tools and annotations.** Each file is parsed into an abstract syntax tree (AST). The detector recognizes tool registrations in their common forms. These include FastMCP decorators, `add_tool`, and low-level `Tool(...)` declarations with a `call_tool` dispatcher. They also include `registerTool`, `tool` and `addTool` calls, decorators, and wrappers. A file is analyzed only if it imports an MCP SDK. Each hint takes one of four values:
- `true` or `false`;
- `omitted`, when the hint is absent;
- `unresolved`, when its value is determined only at run time.

The handler of each tool serves as the entry point of the effect analysis.

**4.2 Effects.** Starting from the handler, the detector follows calls within the repository up to depth k = 3. It thereby builds an interprocedural call graph.
- Call targets are resolved by a flow-insensitive analysis. The analysis covers absolute and relative imports, module functions, methods, constructors, `with ... as` bindings and type annotations.
- In TypeScript, an untyped method call may match up to three same-named definitions in the repository. The detector then follows all of them, in the manner of class hierarchy analysis.
- Repositories with more than 300 files are loaded lazily.

Each call is matched against a manually curated sink catalog. The catalog covers file, process, network, Structured Query Language (SQL), object–relational mapping (ORM), GitPython and remote-service SDK operations. It additionally specifies:
- write modes;
- the effects of Hypertext Transfer Protocol (HTTP) methods;
- a list of open-domain services.

Rules that cannot be expressed as lists are implemented in code. SQL statements are classified by their first keyword, and file opens by their mode. Distinctive method names on untyped receivers are also matched, with low confidence.

Each effect records its category (read, write, delete, execute or network) and the call path from the handler. It also records:
- for writes, a mode (additive, modifying or overwrite) and the evidence for it;
- for network calls, the target (`open`, `config`, `relative`, or a fixed host);
- a *kind* that marks the labeling exceptions R1–R5. These are bookkeeping, cleanup, a fixed program, a read-like POST request and a diagnostic log.

**4.3 Comparison.** Only explicit hints are compared, according to the MCP 2025-06-18 definitions:

| Hint | Inconsistent with |
|---|---|
| `readOnlyHint=true` | a write, delete or execute effect |
| `destructiveHint=false` (if `readOnlyHint` is not true) | a delete, or a modifying or overwriting write ("only additive updates") |
| `openWorldHint=false` | a request to an open target; fixed, configured and relative targets are routed to review |

- *Strict* results count every effect.
- *Lenient* results exclude effects of the exception kinds.
- Findings that originate in a dispatcher shared by several tools are routed to review.

The detector is covered by 60 unit tests (34 for Python, 26 for TypeScript).

**4.4 Versions.** Detector v1 produced the initial scan. The development-set analysis (Section 5) motivated four corrections, which constitute v2:
1. Execute: process-result methods, interpreters and `which` lookups.
2. Write mode: write-if-missing operations and append or exclusive flags.
3. Network target: deployer configuration, relative paths and open-domain services.
4. Remote-service SDKs.

Detector v2 is applied to the **same pinned commits** as v1. Both versions are therefore compared on identical code. Mutation testing (Section 6) later revealed three resolution gaps. Their fix constitutes v3, which we use as a robustness check.

---

## 5. Labeling and evaluation protocol

**Rules.** The labeling rules operationalize the MCP definitions. They comprise:
- principles P1–P3;
- exceptions R1–R6;
- code rules C1–C11;
- description rules D1–D4;
- the C→A mapping M1–M3, with the M2b sensitivity variant.

The rules were frozen as version 1.0 before any evaluation data was labeled.

**Development set (40 tools).** The set was drawn from a stratified sample of 400 tools. It contains 10 tools per stratum of the v1 detector's effects (execute, delete, network, none). This stratification ensures that rare effects are represented. Each owner contributes at most one tool. The first two authors labeled the descriptions (D) and, after an interval, the code (C). Both annotators worked independently, without access to the annotations or the detector output.

Inter-annotator agreement before adjudication, measured by Cohen's kappa (κ):

| Sheet | Measure | κ |
|---|---|---|
| D | affirmed effects | 0.84 |
| C | per column | 0.30 (network) – 0.77 (execute) |

The disagreements led to the clarified rules C8–C11 and to the mapping. An LLM proposed adjudicated labels under these rules. Both annotators then discussed each proposed decision and reached consensus. The 40 tools constitute a development set. Because the v2 corrections were derived from them, results on this set are reported as development results only.

**Evaluation set (Round 2, 20 tools).** The set was drawn after the rules were frozen:
- five tools per stratum;
- excluding the 40 development tools and all their owners;
- at most one tool per owner;
- random seed 2026.

The first author labeled the code of each tool under the frozen rules, blind to the detector output. Two of the 20 repositories had been deleted after sampling, which leaves 18 tools. One annotator labeled this set, so it has no agreement measure.

**Execution oracle.** Human labeling is expensive, and the two annotators disagreed on several effects. We therefore derive a second ground truth from execution. The oracle requires no human judgment:
- **Sample.** We draw 120 repositories from the v1 scan, stratified by the v1 strict verdict. Half contain a flagged tool, and half contain none.
- **Tools.** We select up to three tools per repository to which M2 or M3 applies. This yields 321 tools, 92 of them flagged.
- **Build.** Each repository is retrieved at its pinned commit. Install and start commands are inferred from its manifests.
- **Dependencies.** Python dependencies are resolved as of the commit date. TypeScript entry points are bundled with esbuild.
- **Sandbox.** Each tool runs in a fresh Docker container without network access, traced by `strace`.
- **Inputs.** Inputs are generated from the tool's JSON Schema, using types, formats, patterns, enumerations and documented examples.
- **State.** Authentication-like and creation-like tools run first, so that the target tool finds data to operate on.
- **Chaining.** Identifiers and revisions returned by earlier calls are supplied to later calls.

For each call, the oracle records a file-system difference over the monitored directories. JSON and SQLite files are compared at record level (rule C6). The oracle also records spawned processes and attempted connections. Rule C9, covering version-control and bytecode files, is applied as a boundary rule. The exceptions R1 (bookkeeping) and R2 (temporary files) count in strict mode only. A call is accepted only if it returns a result rather than an error message.

The absence of an observed effect does not establish that the effect cannot occur. The generated inputs may not reach the relevant path. The oracle therefore records line coverage for each call. It uses V8 coverage for Node.js and coverage.py for Python. A missing effect counts as absent only when every detector sink of that category was executed. Otherwise, the decision is unresolved. Writes and deletions are also unresolved when the server invokes a program absent from the sandbox. Without network access, the domain of a connection cannot be determined, so M1 remains unresolved.

On the development set, the oracle executed four of the five tools. Its decisions agreed with one annotator on three of three decided rules. They agreed with the other annotator on one of three. The oracle thus resolves annotator disagreements with execution evidence.

**Reference benchmark.** We also evaluate the detector on servers written by the maintainers of MCP. The benchmark contains the seven official reference servers and the FastMCP examples, at pinned commits. Their annotations come from the authors of the hint definitions themselves. Their effects are real: files, a JSON Lines store and Git repositories. Most of them run without credentials, so the oracle can execute them. The set is small, so we also verify every disagreement by reading the code.

**Mutation testing.** Labels are costly, and few real servers run. Mutation testing measures recall without either. A mutant injects one known effect into the handler of a real annotated tool. The hosts come from the 133 repositories retrieved for the oracle, at their pinned commits. A host must set the hint and have no finding for it before mutation. We draw up to 15 hosts per hint and language, at most one per repository. Positive mutants contradict the hint. They append to, overwrite or delete a file, or query an open web-search API. Negative mutants respect the hint. They read a file, append under `destructiveHint=false`, or call one fixed host. For one positive operator per hint, we also vary the placement. The effect sits inline, behind one to five helper functions, in a new module, or inside a condition. It is also reached through an aliased import, or through a method of a class in the same module. A mutant is killed when the lenient rules flag the expected inconsistency. Mutants whose handler body could not be located are discarded.

**Description labels (D↔A).** Both authors also labeled the descriptions of the 40 development tools, before the code. For each effect, a label records its polarity, scope, actor, write mode, interaction world and evidence. Agreement on affirmed effects reached a κ of 0.84. A D→A mapping mirrors M1–M3 on these labels. Only claims whose actor is the tool count. A description contradicts `readOnlyHint=true` when it affirms a write or a delete. It contradicts `destructiveHint=false` when it affirms a delete or a modifying or overwriting write. It contradicts `openWorldHint=false` when it affirms network access to an open world. Uncertain claims make the decision unresolved. The mapping completes our earlier draft with the three changes the frozen rules list.

**Description extraction pilot.** We piloted claim extraction on the first 81 census descriptions. Two models coded them separately: Claude first, then Codex. Both outputs passed schema validation and exact-evidence checks. The first run produced 112 claims and flagged 24 tools for review. The runs agreed on effect and polarity for 67 of 81 tools (82.7%). Adding actor, write mode, network target, domain and execution mode lowered agreement to 60 of 81 (74.1%). These figures measure agreement between models, not accuracy. The second run saw pilot examples beforehand, so it was not fully blind. All pilot labels are model-generated and unreviewed by the annotators.

**Measures.** Each pair of a tool and an applicable hint is classified as *inconsistent*, *consistent* or *unresolved*. Unresolved decisions are reported separately and excluded from precision and recall. Findings routed to review are reported as a review rate, together with the share confirmed as inconsistencies.

---

## 6. Results (to fill)

**RQ1.** Evaluation set (18 tools), detector v2, identical to v1 on this set:

| Rule | Mode | tp | fp | fn | tn | unresolved | Precision | Recall |
|---|---|---|---|---|---|---|---|---|
| M3 (`readOnlyHint=true`) | lenient | 3 | 0 | 2 | 3 | 2 | 1.00 | 0.60 |
| M3 (`readOnlyHint=true`) | strict | 4 | 1 | 1 | 2 | 2 | 0.80 | 0.80 |
| M2 (`destructiveHint=false`) | lenient | 0 | 1 | 2 | 2 | 1 | 0.00 | 0.00 |
| M2 (`destructiveHint=false`) | strict | 1 | 1 | 1 | 2 | 1 | 0.50 | 0.50 |
| M1 (`openWorldHint=false`) | both | 0 | 2 | 0 | 7 | 2 | 0.00 | – |

Pooled across the three hints, lenient precision is 0.50 (3 of 6 flags) and recall 0.43 (3 of 7). These figures rest on few inconsistent cases, so they are indicative rather than precise. The misses involve database writes behind service layers and persistent caches. The false alarms on `openWorldHint=false` concern hosts set by the deployer, which the annotator judged closed.

Development set, detector v1 → v2:

| | Precision | Recall |
|---|---|---|
| lenient | 0.56 → 0.83 | 0.71 → 0.71 |
| strict | 0.57 → 0.65 | 0.81 → 0.81 |

These figures are optimistic, because the v2 corrections were derived from the same tools.

Execution oracle (321 tools in 120 repositories):

| Stage | Tools |
|---|---|
| installed | 242 (75%) |
| server started | 119 (37%) |
| at least one accepted call | 30 (9%) |

Most failures need credentials, external services, a browser or undeclared dependencies. Automatic execution thus reaches a small minority of real servers. This supports static analysis as the primary instrument.

On the decided rules, detector v2 agreed with the oracle in every case. The lenient decisions were 19 true negatives for M3 and 4 for M2. No decided case was inconsistent, so precision and recall are undefined on this sample. Three M3 and four M2 decisions stayed unresolved.

Time limits rarely ended a run. Of 240 container runs, 6 stopped at the 600-second container limit. Five stopped at the 120-second start-up limit. No call in a saved record reached the 60-second limit. Doubling the start-up limit changed none of the three servers concerned. All six container-limit stops came from one server that speaks MCP over HTTP, not standard input. It never answered and never exited. With an 1,800-second limit, its tools stopped the same way. No tool call was therefore cut short by a time limit.

Reference benchmark (78 annotated tools in eight servers; 25 executed with accepted calls), detector v2 against the oracle, lenient:

| Rule | tp | fp | fn | tn | unresolved |
|---|---|---|---|---|---|
| M3 (`readOnlyHint=true`) | 0 | 0 | 0 | 9 | 7 |
| M2 (`destructiveHint=false`) | 0 | 4 | 0 | 0 | 0 |

The oracle confirmed the maintainers' hints in every decided case. The detector flagged 12 of the 78 tools. Under the lenient rules, all 12 flags are false positives. Execution confirmed four of them, and reading the code confirmed the other eight. The seven unresolved Git tools write only behind a guard that read-only calls never satisfy.

Mutation testing (79 hosts in 51 repositories; 1,029 valid mutants, 77 discarded), mutants flagged:

| Mutant | Python | TS/JS |
|---|---|---|
| inline, all positive operators | 85 of 85 | 75 of 75 |
| behind one to three helpers | 129 of 129 | 108 of 108 |
| behind four or five helpers | 0 of 86 | 0 of 72 |
| helper in a new module | 43 of 43 | 36 of 36 |
| inside a condition | 43 of 43 | 36 of 36 |
| through an aliased import | 43 of 43 | 36 of 36 |
| method of a same-module class | 0 of 86 (v3: 86 of 86) | 72 of 72 |
| negative mutants (false alarms) | 0 of 43 | 0 of 36 |

Within the call depth, detector v2 killed 706 of 792 positive mutants (89%). All 86 survivors are Python methods of classes defined in the handler's own module. The Python analysis resolved constructor types only for imported classes. Detector v3 fixes this resolution and kills all 792 mutants within the call depth. The final v3 also resolves conditionally defined Python functions and TypeScript registration wrappers. A rescan of 785 repositories at their pinned commits resolved 462 more handlers and flagged 39 more tools. No verdict on a previously resolved tool changed. RQ2 and RQ3 therefore report the v2 figures. In the oracle repositories, 8 of 958 annotated Python handlers (0.8%) instantiate such a class. We read all eight classes. They are data models, exceptions or in-memory records, and none has an effect. The gap thus hid no real effect in this sample. Effects behind four or more helpers are missed by design, since the analysis stops at depth 3. No negative mutant was flagged. Injected effects use plain, catalogued calls, so these rates are an upper bound for real code.

**Error analysis.** The detector errors on the development set and the reference benchmark have few causes:

| Cause | Example | Direction |
|---|---|---|
| Guard passed between functions | Git tools write only when a caller passes `writes=True` | false positive |
| Descriptor opened in append mode | `append_file` opens with `O_APPEND`, then writes | false positive |
| Whole-file rewrite that only adds records | the memory server rewrites its store to add entities | false positive |
| Atomic replace through a temporary file | a note is written to a temporary file, then renamed over the original | false negative |
| Sink missing from the catalog | an SQLite `PRAGMA` that changes persistent settings | false negative |
| Method of a same-module class (Python, mutation testing; fixed in v3) | `store = Store(); store.save()` | false negative |

The first three require knowledge of call arguments, file flags or record semantics. A flow-insensitive analysis cannot see them. The fourth and fifth are catalog gaps that a later version can close. The last is a resolution gap, fixed in v3.

**RQ2.** Detector v1 and v2 on the same pinned commits:

| Measure | v1 | v2 |
|---|---|---|
| Annotated tools analyzed | 31,766 | 32,350 |
| Tools with an inconsistency (lenient) | 11.0% (95% CI 10.7–11.4) | 9.8% (95% CI 9.5–10.1) |
| Tools with an inconsistency (strict) | 13.6% | 12.6% |
| Repositories with an inconsistency (lenient) | 24.6% | 23.3% |

Across the rule variants, the v2 rate ranges from 9.0% to 12.6%. The v2 corrections turned 349 flagged tools clean and flagged no clean tool. Most changes concern `openWorldHint=false` (316 tools). Per hint, v2 flags 7.0% of `readOnlyHint=true`, 11.9% of `destructiveHint=false` and 7.4% of `openWorldHint=false`.

Hints written in snake case (`read_only_hint`) were invisible to v1. A rescan of the 870 sample repositories without camelCase names found 189 such tools in 16 repositories. They are included in the v2 figures.

We corrected the rates for precision and recall, pooling the evaluation set with the adjudicated development labels. The corrected rates are `readOnlyHint` 9.7% (6.7–15.5%), `destructiveHint` 15.3% (5.5–42.4%) and `openWorldHint` 2.5% (0.4–21.2%). The evaluation set alone supports only `readOnlyHint`: 11.7% (5.0–30.5%). The wide intervals reflect the small labeled sets.

**RQ3.** Version history at the pinned commits, for the inconsistencies of v1 (538 repositories, 3,675 tools) and v2:

| Class | v1 | v2 |
|---|---|---|
| inconsistent since the annotation was written | 88.5% | 87.3% |
| code changed after the annotation (drift) | 11.5% | 12.7% |
| drift older than one month | 106 tools in 26 repositories | 84 tools in 24 repositories |

The v2 shares cover 3,001 of 3,285 tool–hint pairs (91%). For the rest, no annotation line could be located.

Copy-and-paste signal: 25.3% of repositories with at least three annotated tools assign one annotation tuple to all of them. Only 10.5% (48 of 458) of repositories with a v2 inconsistency do so (v1: 10.8%). Copying therefore does not explain the inconsistencies.

Reformatting check: we blamed all 452 drift cases again, ignoring whitespace changes and moved or copied lines. Only 56 of them (12%) became born. Drift is therefore slightly overstated, and the born share is a lower bound.

**Idempotence (feasibility).** We called each accepted input twice for the 15 runnable tools with an explicit `idempotentHint`. None of the seven tools declaring `idempotentHint=true` changed any state on the repeated call. The non-idempotent `append_file` appended again, so the check detects repeated effects. Absence of a change covers only the inputs tried, so it is not a proof.

**RQ4 (tri-consistency).** On the 39 development tools with code and description labels, we compare the three artifacts together. First, descriptions and code differ sharply in how often they contradict the annotations (adjudicated labels, lenient):

| Hint | Code contradicts the hint (C↔A) | Description contradicts the hint (D↔A) |
|---|---|---|
| `readOnlyHint=true` | 6 of 22 tools | 0 of 22 tools |
| `destructiveHint=false` | 7 of 11 tools | 1 of 12 tools |
| `openWorldHint=false` | 1 of 18 tools | 1 of 19 tools |

Second, each pair of a tool and an applicable hint falls into one three-way pattern:

| Hint | Applies | Consistent | Code diverges | Description diverges | Annotation diverges | Unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 22 | 12 | 5 | 0 | 0 | 5 |
| `destructiveHint=false` | 11 | 4 | 5 | 0 | 0 | 2 |
| `openWorldHint=false` | 18 | 17 | 0 | 0 | 1 | 0 |
| all hints | 51 | 33 | 10 | 0 | 1 | 7 |

Where the artifacts disagree, the code diverges in 10 of 11 cases. In the remaining case, code and description agree with each other against the annotation. No description contradicts its annotation while the code agrees with it.

Third, descriptions disclose only part of what the code does:

| Effect in the code | Tools | Described | Uncertain | Not mentioned | Denied |
|---|---|---|---|---|---|
| write | 20 | 10 | 3 | 7 | 0 |
| delete | 7 | 3 | 0 | 4 | 0 |
| execute | 2 | 1 | 0 | 1 | 0 |
| network | 22 | 4 | 1 | 17 | 0 |
| all effects | 51 | 18 | 4 | 29 | 0 |

Descriptions state 35% of the code's effects and never mention 57%. Network access is the least disclosed (17 of 22). Two descriptions claim an execution that the code does not perform.

Developers thus appear to write descriptions and annotations from the same intention, while the code diverges from both. The development set is stratified toward rare effects, so these are not prevalence rates. The final labels reflect a consensus of both annotators after discussion of LLM-proposed decisions. Agreement between the annotators on the D↔A decisions ranged from κ 0.30 to 0.64.

---

## 7. Threats to validity

**Construct validity.**
- The labels follow rules derived from the MCP specification, refined on a development set and then frozen.
- Agreement is reported before adjudication.
- Decisions with defensible alternatives are examined through sensitivity analyses. These cover the exceptions (strict mode), modifying-as-destructive (M2b), configured hosts as open, and execution-only effects. They also cover writes guarded by existence checks, which are prone to time-of-check to time-of-use (TOCTOU) races. The RQ2 conclusion holds across all variants (9.0–12.6%).

**Internal validity.**
- The detector was revised on the development set only.
- Detectors v1 and v2 were run on identical commits.
- The evaluation set is independent and was labeled under frozen rules. One annotator labeled it, and two of its 20 repositories had been deleted.
- Development-set adjudication was proposed by an LLM. Both annotators discussed each decision and reached consensus. The independent evaluation set does not rely on it.

**Limitations of the detector.**
- Static analysis cannot observe run-time values.
- The detector does not follow calls beyond depth three, into packages absent from the catalog, or through dynamic dispatch.
- It cannot track guards across functions or the creation time of records.
- The interaction domain is approximated from uniform resource locators (URLs) and a host list.
- The sink catalog is manually curated. Its recall is therefore measured against human labels, and the catalog is released.

**Limitations of the execution oracle.**
- Only servers that install and start without credentials can be executed. The oracle sample is therefore biased toward self-contained servers.
- Generated inputs may not reach every path, so many decisions remain unresolved. Coverage keeps such decisions out of precision and recall.
- Without network access, the oracle observes connection attempts but not the domains of their destinations.
- The oracle derives effects from the operating system, independently of the sink catalog. The catalog enters only through the coverage of sink lines.

**External validity.**
- The study covers Python and TypeScript/JavaScript only.
- It covers open-source repositories hosted on GitHub. About 4.5% of the sampled repositories had been deleted or made private.
- Remote-only servers enter the dataset through their descriptions, not their code.

**Validity of RQ3.** The `git blame` command reports the last change to each line, so reformatting inflates drift. Ignoring whitespace and moved lines reclassifies 12% of the drift cases as born.
