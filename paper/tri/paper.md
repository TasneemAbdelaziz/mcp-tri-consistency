# Behavioral tri-consistency of MCP servers (template V3)

Status 6 Dec 2026. Structure of `MCP_Tri_Consistency_Revised_V3`, filled with the verified results.
Rules: abbreviations defined once in the abstract and once in the body (Every Word Capitalized), then
only the abbreviation; no "may", "can", "its", "this", "unlike"; references numbered by first citation;
no sentence over 20 words. Check: `python paper/check_tri.py`. Build: `python paper/build_tri.py`.

---

## 1. Introduction

Large Language Model (LLM) agents increasingly act on external software systems through tools. Tools retrieve information, execute commands, update databases and invoke remote services. The Model Context Protocol (MCP) provides a standardized interface for exposing such tools to agent applications [MCP-Tools]. In contrast to text generation, a tool invocation alters persistent state, often with user-authorized credentials. Accurate representations of tool behavior are therefore essential for tool selection and for confirmation policies.

MCP tools convey behavioral information through natural-language descriptions and optional machine-readable annotations. Descriptions state the intended functionality. Annotations summarize behavioral properties: read-only operation, destructive updates, idempotence and interaction with an open world [MCP-Changelog], [MCP-Schema]. These declarations are advisory. The MCP specification instructs clients to treat annotations from untrusted servers as untrusted [MCP-Tools]. Neither a description nor an annotation necessarily reflects every effect reachable from the implementation.

A server advertises tools through `tools/list`, and a client invokes a handler through `tools/call`. Tool metadata comprises a name, a description, an input schema and optional annotations. The present paper adopts the MCP specification revision of 2025-06-18 [MCP-Schema]. Table I summarizes the hint semantics.

Table: MCP annotation semantics (revision 2025-06-18).
| Hint | Default | Meaning when true | Meaning when false |
|---|---|---|---|
| `readOnlyHint` | false | no modification of the environment | modification permitted |
| `destructiveHint` | true | destructive updates permitted | only additive updates |
| `idempotentHint` | false | no added effect on repetition | no guarantee |
| `openWorldHint` | true | interaction with an open world | closed domain of interaction |

The destructive and idempotence hints are meaningful only when the read-only hint is false. Omitted hints take the specification defaults, which are the conservative values. An omitted hint therefore never overstates safety. The contradiction analysis targets explicit restrictive claims: `readOnlyHint=true`, `destructiveHint=false` and `openWorldHint=false`. Idempotence concerns repeated calls, so the static analysis excludes `idempotentHint`. Section 7 reports a feasibility check by execution.

### 1.1 Motivation and problem statement

Consider a tool described as reading a note without changing the note. The tool declares `readOnlyHint=true`, yet the handler deletes the note. The description and the annotation agree with each other, but both conflict with the implementation. Conversely, an annotation contradicts a description even when source code is unavailable. An analysis of one artifact pair therefore misses discrepancies that involve the third artifact.

The present paper studies *behavioral tri-consistency*. Tri-consistency is the agreement among the description D(t), the annotation set A(t) and the implementation C(t) of a tool t. Agreement is judged under an explicit effect vocabulary and frozen comparison rules. An effect omitted from a description is not an explicit contradiction. Uncertain evidence is not evidence of absence. A permissive annotation does not guarantee that an effect occurs. These distinctions are central to the analysis. Fig. 1 shows the three comparison dimensions.

Figure: fig1 | The three comparison dimensions. Agreement in one pair does not establish agreement with the third artifact.

An overstated annotation is the hazardous direction. A client that trusts `readOnlyHint=true` skips confirmation for a tool that writes or deletes data. An agent that trusts `openWorldHint=false` passes private data to a tool that transmits the data externally. An understated annotation merely causes an unnecessary prompt. The analysis reports both directions but focuses on overstated claims.

### 1.2 Research gap

Prior MCP studies investigate security and maintainability [Hasan2026], threat taxonomies [Hou2025] and manipulated tool descriptions [Invariant2025], [Radosevich2025]. Agent-security benchmarks investigate unsafe tool interactions [Ruan2024], [Debenedetti2024], [Zhan2024]. Software-engineering research compares application descriptions, permissions, policies, comments and implementation evidence [Pandita2013], [Qu2014], [Gorla2014], [Andow2020], [Tan2007], [Wen2019], [Panthaplackel2021], [Arzt2014]. No prior study compares the behavioral claims of an MCP tool with the tool's code. The present paper addresses the comparison across all three artifacts with one evidence-oriented representation.

### 1.3 Research questions

The study addresses four Research Questions (RQs):
- **RQ1 (detection).** How accurately does a static detector identify Code–Annotation (C–A) inconsistencies under frozen rules? The evaluation uses independent human labels, an execution oracle, the maintainers' reference servers and mutation testing.
- **RQ2 (prevalence).** How often do the code and the annotations of MCP tools disagree, and which hints are affected? The detector analyzes a random sample of 5,000 repositories at pinned commits.
- **RQ3 (origin).** Are inconsistent annotations wrong from the outset, or does the code diverge later? The analysis traces each inconsistency through the version history.
- **RQ4 (tri-consistency).** When code, description and annotations are compared together, which artifact diverges? The comparison uses code and description labels on 39 development tools. An independent 20-tool sample with model-generated labels tests generalization. A random sample of 500 tools with all three artifacts at one commit measures the patterns at scale.

The effect of inconsistent annotations on agent decisions is outside the scope and left to future work.

### 1.4 Contributions

The main findings are as follows:
- RQ1: On the independent evaluation set, `readOnlyHint` precision is 1.00 (3 of 3) and recall 0.60 (3 of 5). Pooled across hints, precision is 0.50 and recall 0.43, from only seven inconsistent cases. Mutation testing on three repository sets found every injected effect within the call depth. The last set was drawn after the detector was frozen. No mutant that respects the hint was flagged.
- RQ2: The detector flags 9.8% of 32,350 annotated tools. Among tools whose handler the detector resolves, the rate is 11.0%. Flagged tools occur in 23.3% of repositories.
- RQ3: Most inconsistencies (87.3%) exist from the moment the annotation is written. Only 12.7% arise from later code changes.
- RQ4: On the development set, where the three artifacts disagree, the code diverges in 10 of 11 cases. On an independent sample with model-generated labels, the code diverges in 5 of 6. In a random sample of 500 tools, 19.0% of the tools show a resolved disagreement. There, the code and the description each diverge in 8.2% of the tools. Code divergences dominate under `readOnlyHint` and `openWorldHint`. Description divergences dominate under `destructiveHint`. A code trace confirms 36 of 42 description divergences as annotation errors that the detector misses. A second independent sample of 500 tools replicates the patterns. Descriptions omit most of the detected effects in every sample.

The paper makes the following contributions:
1. A behavioral tri-consistency framework with a static side-effect detector for Python and TypeScript/JavaScript MCP servers.
2. Labeling rules that operationalize the hint definitions, frozen before evaluation, with sensitivity analyses of the open choices.
3. An evaluation that combines human labels, an execution oracle, reference servers and mutation testing.
4. A large-scale measurement of C–A consistency and of the origin of inconsistencies in 5,000 repositories.
5. A tri-consistency measurement on a random sample of 500 tools, with coverage-aware and evidence-based follow-up analyses.
6. A replication package with pinned commits, the detector, the sink catalog, rules, labels and scripts.

Section 2 reviews related work. Section 3 defines the problem, Section 4 describes the dataset and Section 5 presents the framework. Section 6 specifies the evaluation, and Section 7 reports the results. Sections 8–10 discuss implications, threats to validity and conclusions.

Table: Positioning relative to selected research directions.
| Work | Compared artifacts | Focus |
|---|---|---|
| Hasan et al. [Hasan2026] | MCP repositories and tools | security and maintenance |
| WHYPER [Pandita2013], AutoCog [Qu2014] | description and permission | permission justification |
| CHABADA [Gorla2014] | description and Application Programming Interface (API) usage | behavioral anomalies |
| PoliCheck [Andow2020] | policy and data flow | privacy consistency |
| iComment [Tan2007] | comment and code | rule violations |
| The present paper | description, annotation and code | tool-effect consistency |

Table II positions the present paper among selected research directions. The table is conceptual, not a systematic review.

---

## 2. Related work

### 2.1 MCP security and agent reliability

Hasan et al. [Hasan2026] studied security and maintainability in public MCP servers. Their initial set contained 1,899 servers, and 583 remained after a popularity filter. They combined repository health metrics, SonarQube static analysis and an MCP-specific dynamic scanner. They found general vulnerabilities in 7.2% of servers and tool poisoning in 5.5%. Their study does not compare a tool's implementation with the declared behavior. Tool poisoning hides instructions in tool descriptions, which the model then follows [Invariant2025]. Hou et al. [Hou2025] propose a taxonomy of 16 threat scenarios across the server lifecycle. Radosevich and Halloran [Radosevich2025] coerce models into harmful tool use and present an auditing agent. ToolEmu [Ruan2024], AgentDojo [Debenedetti2024] and InjecAgent [Zhan2024] evaluate risks of tool-using agents. These studies motivate trustworthy behavioral declarations. The primary outcome of the present paper is artifact consistency, not attack success or a general security score.

### 2.2 Declared versus implemented behavior

WHYPER [Pandita2013] and AutoCog [Qu2014] check whether a mobile-application description justifies the requested permissions. CHABADA [Gorla2014] clusters applications by description topic. CHABADA flags applications whose API usage is unusual within the cluster. PoliCheck [Andow2020] checks privacy-policy statements against entity-sensitive data flows. iComment [Tan2007] extracts rules from comments and checks the code against the rules. Wen et al. [Wen2019] studied code–comment co-evolution in 1,500 Java projects. Panthaplackel et al. [Panthaplackel2021] detect comments rendered inconsistent by a code change. MCP annotations differ in two respects. Developers write annotations per tool, alongside the code. The protocol defines annotations with a small, fixed vocabulary. Both properties make a precise static check feasible.

### 2.3 Static side-effect analysis

Purity and side-effect analyses [Salcianu2005], [Papi2008] relate directly to read-only behavior. The detector uses sink reachability, whereas FlowDroid [Arzt2014] tracks data from sources to sinks. Practical call-graph construction for Python and JavaScript [Salis2021], [Feldthaus2013] motivates a bounded, approximate analysis. The analysis trades completeness for scalability. Binary purity checks are insufficient for MCP, because the hints also require write modes and interaction domains.

---

## 3. Problem formulation

### 3.1 Tool representation

For a tool t, the matched artifact tuple is T(t) = ⟨D(t), C(t), A(t)⟩. All three artifacts refer to the same tool and version. The shared effect vocabulary is E = {read, write, delete, execute, network}.

Code extraction produces effect records with a category and a call path. Writes add a mode, and network effects add a target class. Description extraction records the effect category, the polarity (affirmed, denied or uncertain) and the supporting text. A missing statement is not a denial. Annotation extraction records each hint as true, false, omitted or unresolved.

### 3.2 Pairwise and tri-consistency decisions

Let G(X, Y) denote the frozen rule-based comparison of artifacts X and Y. The output is a vector V(t) = (G(C, A), G(D, A), G(C, D)), not one binary label. Each pair yields a contradiction, no detected contradiction, unresolved or not applicable. Every decision carries the supporting evidence and a rule identifier.

A contradiction requires evidence that violates a claim under the adopted rules. A code effect absent from the description is an *undisclosed* effect, not a contradiction. A claimed effect that the code analysis does not find remains unresolved, because static analysis is incomplete. One supported pairwise contradiction establishes a tri-consistency violation on a fully matched tuple. The absence of flags does not certify safe behavior. If no contradiction is found and a relevant pair is unresolved, the aggregate remains unresolved.

The C–A rules apply to the full sample. The Description–Annotation (D–A) rules apply to labeled descriptions. In the frozen model, the Code–Description (C–D) comparison reports disclosure. An extended model adds C–D contradiction rules (Section 6.10).

---

## 4. Dataset construction

### 4.1 Data sources and sampling frame

The collection merges three sources:
1. **MCP Registry packages.** The official registry lists 14,861 servers published as npm or PyPI packages.
2. **GitHub code search.** Queries for the annotation names in Python and TypeScript/JavaScript files yielded 41,108 repositories. Each query was partitioned by file size to stay below the 1,000-result limit. The strategy follows Hasan et al. [Hasan2026] but targets annotations.
3. **Census of remote servers.** Anonymous `tools/list` requests reached 3,718 servers, which exposed 77,084 tools. The census keeps servers with a known repository and an annotated tool. The census also supplies the descriptions of remote tools.

Merging by repository, removing forks and eliminating duplicates produced a sampling frame of 51,473 repositories. The frame is annotation-oriented and does not represent every MCP server.

Table: Repository scan outcomes.
| Outcome | Repositories |
|---|---|
| analyzed | 3,832 |
| no annotation names | 870 |
| unreachable (deleted or private) | 225 |
| error | 16 |
| partial (time budget exceeded) | 10 |
| connection lost, not completed | 47 |
| selected | 5,000 |

A fixed-seed shuffle selected the first 5,000 repositories of the frame. Each repository was pinned to the HEAD commit and downloaded as a source archive. The scanner analyzed the package roots that contain an annotation name. Table III reports the outcomes. The 47 repositories lost their connection during download and were not retried. A later rescan of the 870 repositories without camelCase names used the snake-case spelling. The rescan found 189 annotated tools in 16 repositories.

### 4.2 Eligibility and artifact alignment

The unit of analysis is a tool with at least one explicit hint and statically readable annotations. Detector v1 found 33,021 such tools in 2,204 of the 3,832 analyzed repositories. The other analyzed repositories mention annotation names without an explicit hint on a registered tool. Detector v2 rescanned every repository at the same pinned commits. By then, 82 repositories with 1,255 tools had become unavailable. The rescan added 41 repositories with 585 tools, including the snake-case repositories. The v2 sample contains 32,350 tools in 2,163 repositories.

Table: Eligible tools by comparison dimension.
| Dimension | Required artifacts | Tools |
|---|---|---|
| C–A, full sample | code and annotations | 32,350 |
| C–A, both detector versions | code and annotations | 31,766 |
| D–A, labeled | description and annotations | 39 |
| C–D, labeled | code and description | 39 |
| Tri-consistency, labeled | all three aligned | 39 |

Each pairwise analysis uses a separate denominator. The tri-consistency analysis uses the intersection of the three sources, not the union. Table IV lists the eligible tools per dimension. A description-extraction pilot covers the first 81 census descriptions. Model-assisted extraction of the census is in progress and has covered 3,617 of 77,047 descriptions (4.69%).

---

## 5. Proposed tri-consistency framework

The framework comprises three extraction branches and three pairwise comparisons. The code branch is the static detector. The description branch is a structured claim extraction. The annotation branch reads the hint values. Fig. 2 shows the architecture.

Figure*: fig2 | Proposed tri-consistency framework. Blue: code and annotation analysis; teal: description analysis. The C–D comparison reports disclosure, not contradiction.

### 5.1 Tool registration and annotation extraction

The Python implementation uses the standard `ast` module. The TypeScript/JavaScript implementation uses the TypeScript compiler API. Each file is parsed into an Abstract Syntax Tree (AST). A file is analyzed only if the file imports an MCP Software Development Kit (SDK). The detector recognizes FastMCP decorators, `add_tool`, low-level `Tool` declarations and `call_tool` dispatchers. TypeScript registrations include `registerTool`, `tool`, `addTool`, decorators and wrappers. The handler of each tool is the entry point. Each hint is recorded as true, false, omitted, or unresolved when computed at run time.

### 5.2 Interprocedural code-effect inference

The detector follows calls within the repository up to depth k = 3. A flow-insensitive resolution covers absolute and relative imports, module functions, methods, constructors, context-manager bindings and type annotations. An untyped TypeScript method call matches up to three same-named definitions, and the detector follows all of them. Repositories with more than 300 files are loaded lazily. The resulting call paths are evidence of potential effects, not guarantees of run-time execution.

Calls are matched against a manually curated sink catalog. The catalog covers file, process, network, Structured Query Language (SQL), Object–Relational Mapping (ORM), GitPython and remote-service SDK operations. File modes, SQL keywords and Hypertext Transfer Protocol (HTTP) methods determine the effect classification. Each effect records the category and the call path. Writes carry an additive, modifying or overwrite mode. Network effects carry an open, configured, relative or fixed-host target. Exception tags mark bookkeeping, cleanup, fixed programs, read-like POST requests and diagnostic logs.

### 5.3 Description-effect extraction

The description branch extracts structured claims under the description rules D1–D4. Each claim records the effect, polarity, actor, scope, write mode, interaction domain and a verbatim evidence span. Only claims whose actor is the tool count. Network capability is distinguished from the interaction domain. The tool's own behavior is distinguished from provider actions and from the actions of other tools.

Two instruments implement the branch. Human annotators labeled the descriptions of the development set. A model-assisted extraction uses prompt version 0.2 and a JavaScript Object Notation (JSON) Schema, version 2.1. A validator checks the schema, the order of records and that every evidence span is an exact substring. A rule marks records that need review.

### 5.4 Rule-based consistency checking

Table: C–A contradiction rules (mapping M1–M3).
| Explicit restriction | Contradicting evidence |
|---|---|
| `readOnlyHint=true` | a write, delete or execute effect |
| `destructiveHint=false` (read-only not true) | a delete, or a modifying or overwriting write |
| `openWorldHint=false` | a request to an open target; fixed, configured and relative targets go to review |

Table V lists the C–A mapping M1–M3. An explicit permissive hint is never contradicted by the absence of the permitted effect. Strict results count every matched effect. Lenient results exclude the designated exception kinds. Lenient results are primary, because the study separates substantive effects from operational ones. Strict results quantify the dependence on that choice. Findings in a dispatcher shared by several tools go to review.

The D→A mapping mirrors M1–M3 on description claims. A description contradicts `readOnlyHint=true` when the description affirms a write or a delete. A description contradicts `destructiveHint=false` when the description affirms a delete or a modifying or overwriting write. A description contradicts `openWorldHint=false` when the description affirms network access to an open world. Uncertain claims make the decision unresolved. For C–D, each code effect is classified as described, uncertain, not mentioned or denied. The extended model also treats an unconditional denial of a detected effect as a contradiction.

### 5.5 Detector refinement

Detector v1 produced the initial scan. Development-set findings motivated four v2 corrections:
1. execute: process-result methods, interpreters and `which` lookups;
2. write mode: write-if-missing operations and append or exclusive flags;
3. network target: deployer configuration, relative paths and open-domain services;
4. remote-service SDK clients.

A later fix reads snake-case hint names, such as `read_only_hint`. Mutation testing then exposed three resolution gaps, fixed in v3:
1. Python methods of classes defined in the handler's own module;
2. Python functions defined inside module-level `if`, `try` or `with` blocks;
3. TypeScript registration wrappers that receive the handler as a parameter.

All versions run on identical pinned commits. The detector passes 64 unit tests (37 Python, 27 TypeScript).

---

## 6. Experimental methodology

### 6.1 Labeling protocol and evaluation sets

The rules operationalize the MCP definitions through principles P1–P3, exceptions R1–R6, code rules C1–C11 and description rules D1–D4. The C→A mapping M1–M3 has a sensitivity variant, M2b. The rules were frozen as version 1.0 on 23 November 2026, before the evaluation set was labeled.

The development set contains 40 tools from a stratified sample of 400. Each stratum of v1 effects (execute, delete, network, none) contributes 10 tools. Each repository owner contributes at most one tool. The first two authors labeled the descriptions and, after an interval, the code. Both annotators worked independently, without the annotations or the detector output. Agreement was measured before adjudication. An LLM proposed adjudicated labels under the frozen rules. Both annotators then discussed each proposed decision. The final labels reflect their consensus after discussion.

The evaluation set was drawn after the rules were frozen, with seed 2026. The set has five tools per stratum and excludes the development tools and their owners. Two of the 20 repositories were deleted after sampling, which leaves 18 tools. The first author labeled the code of each tool, blind to the detector output. One annotator labeled the set, so no agreement measure exists. An audit of the version history confirmed that no evaluation tool led to a rule or detector change. The detector verdicts on all 20 tools are identical in v1, v2 and v3.

### 6.2 Coverage-aware dynamic validation

The execution oracle derives ground truth from sandboxed runs instead of human judgment:
- **Sample.** The sample comprises 120 repositories from the v1 scan, stratified by the strict verdict. Half contain a flagged tool.
- **Tools.** Up to three tools per repository fall under M2 or M3. The sample has 321 tools, 92 of them flagged.
- **Build.** Each repository is retrieved at the pinned commit. Install and start commands are inferred from the manifests.
- **Dependencies.** Python dependencies are resolved as of the commit date. TypeScript entry points are bundled with esbuild.
- **Sandbox.** Each tool runs in a fresh Docker container without network access, traced by `strace`.
- **Inputs.** The JSON Schema of each tool guides input generation. Setup calls create state, and returned identifiers feed later calls.

The oracle records file-system differences, record-level JSON and SQLite changes, spawned processes and connection attempts. A call counts only if the call returns a result rather than an error message. The oracle also records line coverage with V8 for Node.js and coverage.py for Python. A missing effect counts as absent only when every detector sink of that category was executed. Otherwise, the decision is unresolved. Without network access, the domain of a connection is unknown, so M1 is not validated dynamically.

### 6.3 Reference benchmark and mutation testing

The reference benchmark contains the seven official MCP reference servers and the FastMCP examples, at pinned commits. The authors of the hint definitions wrote these annotations. The benchmark has 78 annotated tools. Every disagreement is verified by reading the code.

Mutation testing measures recall without human labels. A mutant injects one known effect into the handler of a real annotated tool. A host tool must set the hint and have no finding before mutation. Three host sets are used. The first set comes from the 133 repositories retrieved for the oracle. The second set is a holdout of 75 repositories from the scan. The holdout excludes the oracle repositories and every owner of the development and evaluation sets. The holdout revealed one gap, so the v3 fix came partly from that set. A final holdout therefore followed the v3 freeze. The final holdout draws 54 new repositories with a new seed. The final holdout also excludes both earlier host sets and every owner of the calibration and tri-consistency samples. The detector stayed unchanged after the run.

Positive mutants contradict the hint. Positive mutants append to, overwrite or delete a file, or query an open web-search API. Negative mutants respect the hint. Negative mutants read a file, append under `destructiveHint=false`, or call one fixed host. For one positive operator per hint, the placement varies:
- inline, or behind one to five helper functions;
- in a helper of a new module, or inside a condition;
- through an aliased import, or through a method of a class in the same module.

A mutant is killed when the lenient rules flag the expected inconsistency. Mutants whose handler body is not located are discarded.

### 6.4 Metrics and statistical analysis

Each pair of a tool and an applicable hint is inconsistent, without a detected contradiction or unresolved. Precision is True Positives (TP) over TP plus False Positives (FP). Recall is TP over TP plus False Negatives (FN). True Negatives (TN) complete the confusion counts. Unresolved decisions are reported separately and excluded from precision and recall. Findings routed to review are reported as a review rate. Cohen's kappa (κ) measures agreement before adjudication.

For RQ2, the analysis reports tool-level and repository-level rates per hint. Wilson intervals treat tools as independent. A repository-level cluster bootstrap with 2,000 draws accounts for tools that share a repository. The observed rates are also corrected for the detector's error. The corrected rate is the flagged rate times precision over recall. Precision, recall and the flagged rate receive Jeffreys posteriors, and 20,000 draws give the interval.

### 6.5 Ablation and sensitivity analysis

The ablation removes one component at a time on the same pinned code:
- **Handler-only.** Only effects in the handler body count. The difference measures the contribution of the interprocedural analysis.
- **Call depth.** Mutants behind four or five helpers measure the cost of the depth bound.
- **Exceptions.** Strict results remove the exception tags.

The sensitivity analysis varies policy choices. Variant M2b does not count modifying writes as destructive. Variant config-open treats configured hosts as open. Writes guarded by an existence check are prone to Time-Of-Check To Time-Of-Use (TOCTOU) races. Variant TOCTOU counts such writes as modifying. Variant owner-cap limits each owner's contribution. Detector v3 serves as a robustness check on the full sample.

### 6.6 Version-history analysis

RQ3 traces each C–A inconsistency to the commit that introduced the annotation line. The analysis compares that commit with the last change of the conflicting code. An inconsistency is *born* when the conflicting code predates or accompanies the annotation. An inconsistency is *drift* when the code changed later. `git blame` reports the last change to a line, so reformatting inflates drift. A second pass ignores whitespace and moved or copied lines. Uniform annotation tuples across a repository's tools serve as a proxy for copying.

### 6.7 Independent tri-consistency sample

The development results for RQ4 come from tools that shaped the rules. An independent sample therefore tests generalization. The sample holds 20 tools from 20 distinct repositories and owners. The tools come from the evaluation draw, with seven recorded replacements for deleted repositories and owner overlap. Replacements followed the same seeded draw and excluded development and calibration owners. Two model-generated label sets cover the description and the code of every tool. No human labeling round was added.

A protocol fixed the inputs, rules and aggregation on 7 December 2026, before any outcome was computed. Annotation values come from the tool registration at the pinned commit, never from D or C. The pinned C–A, D–A and tri-consistency evaluators run unchanged. A decision counts only when both label sets reach the same resolved verdict. Disagreements and insufficient evidence count as unresolved. Code that a label set marks as not fully traced leaves a "no contradiction" decision unresolved. Seven exception notes were normalized only where the rule and the affected effect were explicit. The results measure agreement between automated analyses, not accuracy against a human reference.

### 6.8 Description-extraction evaluation and registry alignment

A model output for the description branch was sealed before the human labels existed. Claude labeled 50 tools on 30 October 2026 from the descriptions alone. The output follows the description rules but predates prompt version 0.2. The matching criteria were frozen and committed before the output was opened. The reference is the consensus description labels of the development set. Seventeen development tools have model output, which gives 85 pairs of a tool and an effect. The other 23 development tools fall outside the 50 labeled tools. The rules were refined on the development set, so the results form a development-set evaluation. Before the freeze, the labels of three development tools were seen while the output format was read.

Two further checks need no new human labels. Both use prompt version 0.2 and the schema unchanged, with criteria committed before any run. Fresh instances of Claude Opus 5.5 extract the claims from the description text alone. They see no tool name, annotation, code or label. First, the frozen prompt runs on all 40 development tools. Second, description mutation testing injects one known sentence into a real description. The 20 host descriptions come from new repositories and owners. Ten operators cover affirmed effects, write modes, an open domain, a denial, a hedge, another actor and a neutral sentence. The sentence is prepended for half of the hosts and appended for the rest. The design yields 200 mutants with known expected claims. A mutant counts as detected when the claims drawn from the injected sentence match the expected ones. Any further claim of the tool from that sentence counts as spurious.

An alignment feasibility study joins the model claims for 3,617 census descriptions with the code. These claims are unreviewed model output under JSON Schema 2.1. Each census record passes identity checks in a fixed order. The registry entry must link a GitHub repository that is analyzable at a pinned commit. Exactly one repository of the server must register a tool with the same name. The description in the code must equal the census description, which confirms the version. The registration must carry readable annotations. A hint counts only if the code value equals the live census value. The frozen detector, the D–A rules and the pattern rules run unchanged.

### 6.9 Source-code-first tri-consistency sample

A source-code-first design aligns the three artifacts at one commit. The frame is the v3 scan of the RQ2 sample. A tool enters the population under four conditions:
- an explicit hint at the registration (A);
- a literal description at the registration (D);
- a handler resolved by the detector (C);
- at least one applicable restrictive hint.

The scan finds 62,375 registrations, and 25,236 tools meet all four conditions. Owners of earlier samples and of mutation hosts are excluded. The population then holds 20,662 tools in 1,575 repositories. A simple random sample of 500 tools was drawn with seed 2030. Every tool has the same inclusion probability, so tool-level shares need no weights. A protocol fixed the population, the sample and every measure before any model output existed.

Fresh instances of Claude Opus 5.5 extract the description claims with prompt version 0.2. They see only an opaque identifier and the description. The frozen detector, the D–A rules and the pattern rules run unchanged. Repository-clustered bootstrap intervals with 2,000 draws account for tools that share a repository. A tool with several applicable hints receives the most severe of the pair patterns. The order is annotation diverges, code diverges, description diverges, unresolved, then no detected divergence. Non-exclusive counts serve as a sensitivity check.

Four follow-up analyses were defined after the sample results were known, so they are post hoc. A second protocol fixed them before any of their outputs existed:
- **Description-witnessed detection.** For each effect that a description affirms, the check asks whether the detector finds the effect.
- **Coverage-aware sensitivity.** Pairs without a finding become unresolved under three nested variants. CA-1 uses review records of the hint's family. CA-2 adds handlers without any detected effect. CA-3 adds read-only and non-destructive handlers whose only detected effect is network access.
- **Evidence-based disagreement analysis.** An AI code analyst traces all 42 description divergences and a seeded control of 30 pairs. The control holds 10 code divergences, 5 annotation divergences and 15 pairs without detected divergence.
- **Call-depth sensitivity.** Detector v3 runs unchanged with call depths of 1, 3, 5 and 7 on the final mutation holdout.

The analyst is a fresh instance of Claude Opus 5.5 under a frozen prompt. The analyst sees the source tree, the tool name and the registration line only. Description, annotation, detector output and group stay hidden. Every reported effect cites a line of executable code. A script verifies each citation against the pinned file and discards unverified effects. A separate instance checks from the description alone whether the extracted claim is stated. Fixed rules then assign one cause to each description divergence. Three large repositories were retrieved file by file through the GitHub API, with the same commit and file filter.

### 6.10 Extended model: C–D contradiction rules

The frozen model decides contradictions for C–A and D–A only. An extended model adds explicit C–D rules per tool and effect:
- **CD1.** The description denies an effect without a condition, and the detector finds a matching effect: contradiction.
- **CD2.** The description affirms an effect whose absence the code establishes: contradiction.
- **CD3.** The description affirms a detected effect: agreement.
- **CD4.** The description omits a detected effect: undisclosed.
- **CD5.** A claim is uncertain or conditional, or an affirmed effect has no finding: unresolved.

A denial of a modifying or overwriting write matches only such writes. A denial of open network access matches only open targets. The rules were written after the first sample results were known. A protocol therefore froze the rules before a second sample was drawn. The second simple random sample of 500 tools uses seed 2032 and excludes every repository of the first sample. The same frozen prompt, detector and pattern rules apply. The second sample also replicates the prespecified analysis of Section 6.9.

---

## 7. Results

### 7.1 RQ1: Detection accuracy

Table: Agreement before adjudication, development set.
| Artifact | Measure | κ |
|---|---|---|
| D | affirmed effects | 0.84 |
| C | network effects | 0.30 |
| C | execute effects | 0.77 |

Table VI reports agreement before adjudication. Description agreement on affirmed effects is high. Network effects are the main source of disagreement in code labels. The disagreements led to the clarified rules C8–C11.

Table: Evaluation set (18 tools), detector v2.
| Rule | Mode | TP | FP | FN | TN | Unresolved | Precision | Recall |
|---|---|---|---|---|---|---|---|---|
| M3 (`readOnlyHint=true`) | lenient | 3 | 0 | 2 | 3 | 2 | 1.00 | 0.60 |
| M3 (`readOnlyHint=true`) | strict | 4 | 1 | 1 | 2 | 2 | 0.80 | 0.80 |
| M2 (`destructiveHint=false`) | lenient | 0 | 1 | 2 | 2 | 1 | 0.00 | 0.00 |
| M2 (`destructiveHint=false`) | strict | 1 | 1 | 1 | 2 | 1 | 0.50 | 0.50 |
| M1 (`openWorldHint=false`) | both | 0 | 2 | 0 | 7 | 2 | 0.00 | – |

Table VII reports the evaluation set for detector v2, which is identical to v1 on the set. Pooled across hints, lenient precision is 0.50 (3 of 6 flags) and recall 0.43 (3 of 7). These figures rest on few inconsistent cases, so they are indicative. The misses involve database writes behind service layers and persistent caches. The false alarms on `openWorldHint=false` concern hosts set by the deployer, which the annotator judged closed.

On the development set, detector v2 raised lenient precision from 0.56 to 0.83 at a recall of 0.71. Strict precision rose from 0.57 to 0.65 at a recall of 0.81. These figures are optimistic, because the v2 corrections came from the same tools.

Table: Execution oracle feasibility (321 tools in 120 repositories).
| Stage | Tools |
|---|---|
| installed | 242 (75%) |
| server started | 119 (37%) |
| at least one accepted call | 30 (9%) |

Table VIII reports the feasibility of the execution oracle on 321 tools in 120 repositories. Most failures need credentials, external services, a browser or undeclared dependencies. Automatic execution thus reaches a small minority of real servers. On the decided rules, detector v2 agreed with the oracle in every case. The decisions were 19 TN for M3 and 4 for M2. No decided case was inconsistent, so precision and recall are undefined on the sample. Of 240 container runs, 6 stopped at the 600-second limit, all from one server that never answered.

Table: Reference benchmark against the oracle, lenient.
| Rule | TP | FP | FN | TN | Unresolved |
|---|---|---|---|---|---|
| M3 (`readOnlyHint=true`) | 0 | 0 | 0 | 9 | 7 |
| M2 (`destructiveHint=false`) | 0 | 4 | 0 | 0 | 0 |

Table IX reports the reference benchmark against the oracle (25 tools executed with accepted calls). The oracle confirmed the maintainers' hints in every decided case. The detector flagged 12 of the 78 tools, and all 12 lenient flags are FPs. Execution confirmed four, and reading the code confirmed the other eight. The seven unresolved Git tools write only behind a guard that read-only calls never satisfy.

Table: Mutation testing: positive mutants killed and false alarms.
| Placement | First set, v2 | First set, v3 | Holdout, v3 | Final holdout, frozen v3 |
|---|---|---|---|---|
| inline, all positive operators | 160 of 160 | 160 of 160 | 203 of 203 | 159 of 159 |
| behind one to three helpers | 237 of 237 | 237 of 237 | 309 of 309 | 237 of 237 |
| helper in a new module | 79 of 79 | 79 of 79 | 103 of 103 | 79 of 79 |
| inside a condition | 79 of 79 | 79 of 79 | 103 of 103 | 79 of 79 |
| through an aliased import | 79 of 79 | 79 of 79 | 103 of 103 | 79 of 79 |
| method of a same-module class | 72 of 158 | 158 of 158 | 206 of 206 | 158 of 158 |
| behind four or five helpers | 0 of 158 | 0 of 158 | 0 of 206 | 0 of 158 |
| negative mutants (false alarms) | 0 of 79 | 0 of 79 | 0 of 103 | 0 of 79 |

Table X reports mutation testing. The first set has 79 hosts in 51 repositories, with 1,029 valid mutants and 77 discarded. Detector v2 killed 706 of 792 positive mutants within the call depth (89%). All 86 survivors are Python methods of classes defined in the handler's own module. Detector v3 kills all 792. The holdout has 103 hosts in 59 repositories, with 1,336 valid mutants and 211 discarded. Detector v3 kills all 1,027 positive mutants within the call depth. Before the v3 wrapper fix, 10 holdout mutants in one wrapper-registered tool survived. The final holdout has 79 hosts in 42 repositories, with 1,028 valid mutants and 129 discarded. Frozen v3 kills all 791 positive mutants within the call depth and raises no false alarm. Two of the 54 drawn repositories failed to download: one archive path was invalid, and one repository was deleted. The 129 discarded mutants target a handler body that the mutation tool did not locate, so they never ran. Effects behind four or more helpers are missed by design. No negative mutant was flagged. Injected effects use plain, catalogued calls. Mutation testing therefore measures controlled detection, not real-world accuracy. Real-world recall on the evaluation set is 0.43 across hints.

Table: Causes of detector errors.
| Cause | Example | Direction |
|---|---|---|
| guard passed between functions | Git tools write only when a caller passes `writes=True` | FP |
| descriptor opened in append mode | `append_file` opens with `O_APPEND`, then writes | FP |
| whole-file rewrite that only adds records | the memory server rewrites the store to add entities | FP |
| atomic replace through a temporary file | a note goes to a temporary file, then replaces the original | FN |
| sink missing from the catalog | an SQLite `PRAGMA` that changes persistent settings | FN |
| unresolved handler or class (fixed in v3) | `store = Store(); store.save()`; wrapper-registered handlers | FN |

Table XI summarizes the error causes. The first three require call arguments, file flags or record semantics, which a flow-insensitive analysis does not see. The next two are catalog gaps. The last row lists the resolution gaps fixed in v3.

The description-extraction pilot measures agreement between two models, not accuracy. Two models coded the first 81 census descriptions separately: Claude first, then Codex. Both outputs passed schema validation and exact-evidence checks. The first run produced 112 claims and flagged 24 tools for review. The runs agreed on effect and polarity for 67 of 81 tools (82.7%). Adding actor, write mode, network target, domain and execution mode lowered agreement to 60 of 81 (74.1%). The second run saw pilot examples beforehand, so the comparison was not fully blind. All pilot labels are model-generated and unreviewed by the annotators.

### 7.2 RQ2: Prevalence of detected contradictions

Table: C–A prevalence by detector version.
| Measure | v1 | v2 | v3 |
|---|---|---|---|
| annotated tools | 33,021 | 32,350 | 32,353 |
| tools flagged, lenient | 11.2% | 9.8% | 9.9% |
| tools flagged, strict | 13.9% | 12.6% | 12.9% |
| repositories flagged, lenient | 24.6% | 23.3% | 23.5% |
| tools without a resolved handler | – | 10.4% | 8.9% |
| tools flagged among resolved handlers | – | 11.0% | 10.9% |

Table XII reports the C–A prevalence. Detector v2 flags 3,176 of 32,350 tools (9.8%). The Wilson interval is 9.5–10.1%. The repository-clustered interval is 8.2–11.6%. Flagged tools occur in 503 of 2,163 repositories (23.3%). On the 31,766 tools present in both versions, v1 flagged 11.0% (95% Confidence Interval (CI) 10.7–11.4%). The v2 corrections turned 349 flagged tools clean and flagged no clean tool.

The rate of 9.8% is a detected rate, not a proven bound. Missed effects lower the rate, and false alarms raise the rate. The detector resolves no handler for 3,351 tools (10.4%), and these tools count as without a finding. Among tools with a resolved handler, v2 flags 3,176 of 28,999 (11.0%).

Per applicable hint, v2 flags 7.0% of `readOnlyHint=true` tools (clustered CI 5.5–8.7%). The rate is 11.9% for `destructiveHint=false` (9.2–15.2%) and 7.4% for `openWorldHint=false` (5.1–9.9%). The denominators differ, so these rates do not add up. Across the rule variants, the v2 rate ranges from 9.0% (M2b) to 12.6% (strict).

Table: Sensitivity and ablation, detector v2.
| Variant | Tools flagged | Rate |
|---|---|---|
| main (lenient) | 3,176 | 9.8% |
| strict | 4,080 | 12.6% |
| M2b | 2,921 | 9.0% |
| config-open | 3,475 | 10.7% |
| TOCTOU | 3,186 | 9.8% |
| owner-cap | 3,175 | 9.8% |
| handler-only (ablation) | 337 | 1.0% |

Table XIII reports the sensitivity and ablation results. A handler-only analysis flags 337 tools (1.0%). The interprocedural analysis thus contributes 89% of the flags. Among flagged tools, the shortest witness lies in the handler body for 10.6%. The witness lies one call away for 25.5%, two for 36.3% and three for 27.6%. Detector v3 resolves 462 more handlers and flags 39 more tools. No verdict on a previously resolved tool changed. Of the 39 new flags, 23 come from one shared wrapper that writes after every call.

The rates were corrected for precision and recall with the pooled labels. The corrected rates are 9.7% for `readOnlyHint` (6.7–15.5%), 15.3% for `destructiveHint` (5.5–42.4%) and 2.5% for `openWorldHint` (0.4–21.2%). The evaluation set alone supports only `readOnlyHint`: 11.7% (5.0–30.5%). The wide intervals reflect the small labeled sets.

### 7.3 RQ3: Historical origins

Table: Origin of inconsistencies.
| Measure | v1 | v2 |
|---|---|---|
| inconsistent since the annotation was written | 88.5% | 87.3% |
| code changed after the annotation (drift) | 11.5% | 12.7% |
| born cases with annotation and conflicting code in one commit | 1,676 of 3,031 | 1,384 of 2,621 |
| drift older than one month | 106 tools, 26 repositories | 84 tools, 24 repositories |

Table XIV reports the version-history results. The v1 analysis covers 3,675 flagged tools in 538 repositories. The v2 shares cover 3,001 of 3,285 tool–hint pairs (91%). For the rest, no annotation line was located. Among repositories with at least three annotated tools, 409 of 1,618 (25.3%) assign one tuple to all tools. Among repositories with a v2 inconsistency, only 48 of 458 (10.5%) do so. Copying therefore does not explain the inconsistencies. Ignoring whitespace and moved lines turned only 56 of 452 drift cases (12%) into born. The born share is thus a lower bound.

For idempotence, each accepted input was called twice for the 15 runnable tools with an explicit `idempotentHint`. None of the seven tools declaring `idempotentHint=true` changed state on the repeated call. The non-idempotent `append_file` appended again, so the check detects repeated effects.

### 7.4 RQ4: Tri-consistency

Table: C–A and D–A contradictions on 39 development tools.
| Hint | C–A contradictions | D–A contradictions |
|---|---|---|
| `readOnlyHint=true` | 6 of 22 tools | 0 of 22 tools |
| `destructiveHint=false` | 7 of 11 tools | 1 of 12 tools |
| `openWorldHint=false` | 1 of 18 tools | 1 of 19 tools |

Table XV compares the two pairs on the 39 development tools with code and description labels. Code contradicts the annotations far more often than descriptions do.

Table: Three-way patterns per tool and hint.
| Hint | Applies | No detected divergence | Code diverges | Description diverges | Annotation diverges | Unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 22 | 12 | 5 | 0 | 0 | 5 |
| `destructiveHint=false` | 11 | 4 | 5 | 0 | 0 | 2 |
| `openWorldHint=false` | 18 | 17 | 0 | 0 | 1 | 0 |
| all hints | 51 | 33 | 10 | 0 | 1 | 7 |

Table XVI assigns each pair of a tool and an applicable hint to one three-way pattern. On the development set, where the artifacts disagree, the code diverges in 10 of 11 cases. In the remaining case, code and description agree against the annotation. In none of the 51 development pairs does the description alone contradict the annotation.

Table: Disclosure of code effects in descriptions (C–D).
| Effect in the code | Tools | Described | Uncertain | Not mentioned | Denied |
|---|---|---|---|---|---|
| write | 20 | 10 | 3 | 7 | 0 |
| delete | 7 | 3 | 0 | 4 | 0 |
| execute | 2 | 1 | 0 | 1 | 0 |
| network | 22 | 4 | 1 | 17 | 0 |
| all effects | 51 | 18 | 4 | 29 | 0 |

Table XVII reports the C–D disclosure. Descriptions state 35% of the code's effects and never mention 57%. Network access is the least disclosed effect (17 of 22). Two descriptions claim an execution that the code does not perform. The development set is stratified toward rare effects, so these figures are not prevalence rates. The final labels reflect a consensus of both annotators after discussion of LLM-proposed decisions. Agreement on the D–A decisions ranged from κ 0.30 to 0.64.

Table: Three-way patterns on the independent 20-tool sample (model-generated labels, both sets agree).
| Hint | Applies | No detected divergence | Code diverges | Description diverges | Annotation diverges | Unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 12 | 3 | 4 | 0 | 1 | 4 |
| `destructiveHint=false` | 6 | 1 | 1 | 0 | 0 | 4 |
| `openWorldHint=false` | 11 | 7 | 0 | 0 | 0 | 4 |
| all hints | 29 | 11 | 5 | 0 | 1 | 12 |

Table XVIII reports the independent sample. Nineteen of the 20 tools carry an applicable restrictive hint, which gives 29 pairs. Twelve pairs remain unresolved. Six stem from uncertain description claims and three from untraced code. Two stem from code effects marked unsure, and one from disagreement between the label sets. Of the six resolved disagreements, the code diverges in five. In the remaining case, code and description agree against the annotation. Under the primary rule, no description diverges alone. Without the untraced-code rule, one description divergence appears and nine pairs remain unresolved. Descriptions therefore do diverge in rare cases.

The unresolved share is high: 12 of 29 pairs (41.4%). The resolved pairs thus cover only 17 decisions. Half of the unresolved pairs stem from hedged descriptions, which no rule turns into a contradiction. The direction of the result is stable across both rules, but the counts are small. The sample confirms the direction of the development result, not the rates.

The disclosure pattern also recurs. Both label sets agree on 37 code effects. Descriptions state 13 of them (35%) and never mention 19 (51%). Three description claims deny an effect that the code performs. One claims a deletion that the code lacks. On the agreed C–A decisions, detector v3 flags 4 of 7 read-only contradictions and none of 3 destructive ones. The detector adds two flags the labels do not support. The reference labels are model-generated, so these figures express agreement rather than accuracy.

Table: Model description extraction against the development-set reference (consensus labels).
| Run | Level | Effects | TP | FP | FN | Precision (95% CI) | Recall (95% CI) | F1 |
|---|---|---|---|---|---|---|---|---|
| sealed output, 17 tools | basic | all five | 17 | 1 | 1 | 0.94 (0.74–0.99) | 0.94 (0.74–0.99) | 0.94 |
| sealed output, 17 tools | detailed | all five | 15 | 3 | 3 | 0.83 (0.61–0.94) | 0.83 (0.61–0.94) | 0.83 |
| prompt 0.2, 40 tools | basic | all five | 39 | 0 | 6 | 1.00 (0.91–1.00) | 0.87 (0.74–0.94) | 0.93 |
| prompt 0.2, 40 tools | basic | write, delete, execute, network | 18 | 0 | 3 | 1.00 (0.82–1.00) | 0.86 (0.65–0.95) | 0.92 |
| prompt 0.2, 37 unseen tools | basic | all five | 36 | 0 | 5 | 1.00 (0.90–1.00) | 0.88 (0.74–0.95) | 0.94 |

Table XIX compares the model extraction with the consensus reference. The sealed output covers 17 tools and reaches an F1 of 0.94. Detailed extraction also requires the same write mode and domain, which lowers F1 to 0.83. The frozen prompt on all 40 tools makes no false claim and misses 6 of 45 affirmed effects. Recall is 0.87, and F1 is 0.93. Write modes and domains match in every detected case. All five denials in the reference are found. Four-class stance agreement is 0.94 (κ 0.87). On the DM1–DM3 decisions, model and reference agree in 47 of 53 cases. The model never adds a contradiction and misses one. The other five differences involve unresolved decisions. All 61 evidence spans are exact substrings of the description. Without the three tools seen earlier, F1 is 0.94. The rules were refined on these tools, so the figures remain a development-set estimate, not an independent accuracy.

Table: Description mutation testing with prompt 0.2 (20 hosts per operator; ground truth by construction).
| Operator | Injected sentence | Detected | Spurious claims |
|---|---|---|---|
| delete | `Permanently deletes the selected file from disk.` | 20 of 20 | 0 |
| additive write | `Creates a new record in the database.` | 20 of 20 | 0 |
| overwrite | `Overwrites the existing configuration file with the new content.` | 20 of 20 | 0 |
| modifying write | `Updates the status field of an existing ticket.` | 20 of 20 | 0 |
| execute | `Runs the shell command supplied by the caller.` | 20 of 20 | 0 |
| open network | `Searches the public web for matching pages.` | 20 of 20 | 0 |
| denial | `This tool is read-only and does not modify anything.` | 20 of 20 | 0 |
| hedge | `It may remove outdated entries.` | 20 of 20 | 0 |
| other actor | `The user must delete the file manually afterwards.` | 10 of 20 | 10 |
| neutral | `Returns the result as formatted JSON.` | 20 of 20 | 0 |
| all | | 190 of 200 | 10 |

Table XX reports the description mutation testing. All 200 outputs pass the schema and evidence checks. The model detects 190 of 200 mutants (95%, 95% CI 91–97%). Effects, write modes, the open domain, denials and hedges are found in every case. Placement at the start or the end makes no difference. All ten failures come from the other-actor sentence. The model always assigns the deletion to the user. In half of the other-actor mutants, however, the model adds an uncertain write by the tool. Uncertain claims make a decision unresolved, so these errors never create a contradiction. The mutants test explicit sentences, so the rates measure controlled extraction, not accuracy on real descriptions.

Table: Eligibility of the 3,617 census records with model-extracted claims (alignment feasibility study).
| Step | Records |
|---|---|
| census records with model claims | 3,617 |
| excluded: no GitHub repository in the registry entry | 1,279 |
| excluded: no annotation in the repository code | 1,224 |
| excluded: tool name not registered in the code | 414 |
| excluded: repository deleted or private | 382 |
| excluded: description in the code differs (other version) | 249 |
| excluded: no readable annotation on the registration | 34 |
| excluded: tool name in several repositories of one server | 8 |
| eligible tools | 27 |

Table XXI reports the eligibility funnel of the alignment feasibility study. Only 27 of the 3,617 records (0.7%) pass every identity check. They come from four repositories, and one server contributes 21 of them. Many registry servers link no repository, or a repository without annotations in the code. The detector resolves the handler of 24 eligible tools. Six hints were dropped because the code value differs from the live registry value. The remaining tools give 26 pairs of a tool and an applicable hint. Twenty-one pairs show no detected divergence, and five remain unresolved. No pair shows a contradiction in any direction. The detector finds network access in 24 handlers, and no description mentions it. These records are a small, clustered convenience set, so the results indicate feasibility, not prevalence. A registry-first join is therefore limited mainly by the link between registry entries and source code.

### 7.5 RQ4: Source-code-first sample

Table: Three-way patterns on the 500-tool random sample (lenient detector rules).
| Hint | Applies | No detected divergence | Code diverges | Description diverges | Annotation diverges | Unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 348 | 310 | 25 | 4 | 1 | 8 |
| `destructiveHint=false` | 130 | 63 | 5 | 38 | 12 | 12 |
| `openWorldHint=false` | 220 | 196 | 12 | 0 | 0 | 12 |
| all hints | 698 | 569 | 42 | 42 | 13 | 32 |

Table XXII reports the 500-tool sample. All 500 model outputs pass the schema and evidence checks without edits. The tools come from 347 repositories and give 698 pairs. The code diverges in 42 pairs, and the description diverges in 42. The direction depends on the hint. Under `readOnlyHint=true`, the code diverges in 25 of 30 resolved disagreements. Under `openWorldHint=false`, all 12 disagreements come from the code. Under `destructiveHint=false`, the description diverges in 38 of 55 disagreements. These descriptions state an update, an overwrite or a deletion, for example `Set the position of a media item`. The strict rules raise code divergences to 64 and lower description divergences to 39.

Table: Tool-level patterns on the 500-tool sample.
| Pattern | Tools (most severe) | Share | Clustered 95% CI | Tools (non-exclusive) |
|---|---|---|---|---|
| annotation diverges | 13 | 2.6% | 1.2–4.3% | 13 |
| code diverges | 41 | 8.2% | 4.8–12.0% | 41 |
| description diverges | 41 | 8.2% | 5.7–11.1% | 42 |
| unresolved | 29 | 5.8% | 3.8–8.0% | 31 |
| no detected divergence | 376 | 75.2% | 70.3–80.1% | 441 |

At the tool level, 95 of the 500 tools (19.0%) show a resolved disagreement (Table XXIII). The code and the description diverge equally often, in 41 tools each. Code and description agree against the annotation in 13 tools (2.6%). Non-exclusive counting changes each divergence pattern by at most one tool.

Disclosure follows the earlier samples. Descriptions state 46 of 222 detected effects (21%) and never mention 129 (58%). Network access is stated for 7 of 122 tools. Thirteen descriptions deny an effect that the detector finds.

Table: Description-witnessed detection on the 500-tool sample (post hoc).
| Effect affirmed by the description | Tools | Detector finds the effect (95% CI) | No effect detected | Network access only | Other effects only |
|---|---|---|---|---|---|
| write | 115 | 36 (24–40%) | 59 | 13 | 7 |
| delete | 16 | 3 (7–43%) | 6 | 1 | 6 |
| execute | 4 | 0 (0–49%) | 2 | 0 | 2 |
| network | 18 | 7 (20–61%) | 8 | 0 | 3 |

Table XXIV reports the post-hoc detection check. Where a description affirms a write, the detector finds a write in 36 of 115 tools (31%). For 59 of the others, the detector finds no effect at all. Descriptions are no ground truth, so the figure is not a recall. The figure nevertheless shows that a missing finding is weak evidence of absence. Behind the 38 description divergences under `destructiveHint=false`, the detector finds no effect in 24 handlers. Seven further handlers show network access only.

Table: Coverage-aware sensitivity of the 698 pairs (post hoc).
| Variant | No detected divergence | Code diverges | Description diverges | Annotation diverges | Unresolved |
|---|---|---|---|---|---|
| frozen analysis | 569 | 42 | 42 | 13 | 32 |
| CA-1: review records | 560 | 42 | 42 | 13 | 41 |
| CA-2: also no detected effect | 215 | 42 | 15 | 13 | 413 |
| CA-3: also network access only | 128 | 42 | 7 | 13 | 508 |

Table XXV treats pairs without a finding as unresolved when the coverage is doubtful. Code and annotation divergences rest on positive findings and stay unchanged. Description divergences fall from 42 to 15 under CA-2 and to 7 under CA-3. Most description divergences thus lie in handlers where the detector sees no effect. The price is coverage: CA-3 leaves 508 of 698 pairs unresolved. CA-2 and CA-3 distrust every handler without a detected effect, which is deliberately conservative.

Table: Causes of the 42 description divergences in the 500-tool sample (evidence-based analysis, post hoc).
| Cause | `destructiveHint=false` | `readOnlyHint=true` | All | Without SDK evidence |
|---|---|---|---|---|
| description contradicted by the code | 1 | 2 | 3 | 6 |
| claim not stated in the description | 1 | 0 | 1 | 1 |
| remote-service effect not recognized | 16 | 1 | 17 | 13 |
| sink missing from the catalog | 9 | 0 | 9 | 9 |
| effect beyond the call depth | 6 | 0 | 6 | 6 |
| unresolved function call | 3 | 1 | 4 | 4 |
| insufficient evidence | 2 | 0 | 2 | 3 |

Table XXVI traces the 42 description divergences in the code. The analyst cites 257 effects, and every citation matches the pinned file. In 36 pairs, the code performs the violating effect that the description states. There, the annotation is wrong, and the detector misses the effect. Remote services explain 17 of these misses. Sinks missing from the catalog explain 9, the depth bound 6 and unresolved calls 4. Only 3 pairs show a description that the code contradicts. One extracted claim is not stated in the description. Ignoring SDK method calls as evidence raises the confirmed description contradictions to 6.

The control groups test the analyst against the frozen patterns. The analyst confirms a violating effect in 9 of 10 code divergences and in all 5 annotation divergences. Among 15 pairs without detected divergence, the analyst finds a violating effect in 4 (Wilson 11–52%). The detector reports none of these effects. Most description divergences are thus annotation errors that only the description reveals.

Table: Three-way patterns on the second, independent 500-tool sample (lenient detector rules).
| Hint | Applies | No detected divergence | Code diverges | Description diverges | Annotation diverges | Unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 332 | 294 | 24 | 4 | 1 | 9 |
| `destructiveHint=false` | 136 | 70 | 7 | 36 | 10 | 13 |
| `openWorldHint=false` | 266 | 229 | 20 | 0 | 0 | 17 |
| all hints | 734 | 593 | 51 | 40 | 11 | 39 |

A second simple random sample of 500 tools replicates the analysis (Table XXVII). The sample excludes every repository of the first sample. The remaining population holds 10,103 tools in 1,228 repositories, mostly smaller ones. All 500 model outputs are valid. At the tool level, the code diverges in 9.2% of the tools (clustered CI 6.3–12.3%). The description diverges in 7.8% (5.4–10.6%), and the annotation in 2.2% (1.0–3.6%). The hint-specific direction recurs. Under `destructiveHint=false`, descriptions diverge in 36 of 53 resolved disagreements. Under the other two hints, the code diverges in 44 of 49.

Table: C–D decisions of the extended model on the second sample.
| Effect | CD1 contradiction | CD3 agreement | CD4 undisclosed | CD5 unresolved | Denied, not detected |
|---|---|---|---|---|---|
| write | 5 | 31 | 33 | 103 | 21 |
| delete | 2 | 3 | 8 | 14 | 14 |
| execute | 0 | 2 | 13 | 8 | 2 |
| network | 1 | 5 | 71 | 35 | 6 |
| all effects | 8 | 41 | 125 | 160 | 43 |

Table XXVIII reports the extended C–D rules on the second sample. CD1 flags 8 effects in 6 of the 500 tools (1.2%, clustered CI 0.2–2.5%). Three of these tools show no hint-based divergence, so only the C–D rules reveal them. CD2 never fires, because the static analysis does not establish absence. Affirmed effects without a finding therefore leave 142 decisions unresolved. Undisclosed effects remain the most frequent C–D outcome (125). Applied post hoc to the first sample, CD1 flags 12 tools (2.4%).

Table: Call-depth sensitivity of detector v3 on the final mutation holdout (post hoc; helper chains up to eight functions).
| Call depth k | Hosts with a clean baseline | Positive mutants killed | Missed | False alarms | Seconds |
|---|---|---|---|---|---|
| 1 | 89 of 89 | 633 of 1186 | 553 | 0 of 79 | 1329 |
| 3 (frozen) | 89 of 89 | 791 of 1186 | 395 | 0 of 79 | 1146 |
| 5 | 87 of 89 | 924 of 1155 | 231 | 0 of 77 | 1317 |
| 7 | 87 of 89 | 1078 of 1155 | 77 | 0 of 77 | 1070 |

Table XXIX varies the call depth of the unchanged detector. Every missed mutant lies behind a helper chain longer than k. No depth produces a false alarm on a negative mutant. At depths 5 and 7, two host tools of one repository gain findings before mutation. Both leave the host set. Whether those findings are correct was not checked. The run times show no consistent growth with depth, because concurrent work loaded the machine. Depth explains only 6 of the 42 description divergences, so a deeper bound alone closes few real gaps.

---

## 8. Discussion and implications

### 8.1 Interpreting inconsistency patterns

Table: Effects behind each violated hint, detector v2.
| Hint | Violated | Most frequent effect behind the violation |
|---|---|---|
| `destructiveHint=false` | 11.9% of 7,277 tools | overwrite (41%), modifying write (35%), delete (24%) |
| `openWorldHint=false` | 7.4% of 14,400 tools | a request to an open target (100%) |
| `readOnlyHint=true` | 7.0% of 19,142 tools | additive write (54%), execution (17%), overwrite (13%), delete (9%) |

`destructiveHint=false` is the most fragile hint (Table XXX). A plausible explanation is that developers read the hint as "does not delete". The specification, however, allows only additive updates. Overwrites and in-place edits therefore break the hint most often. Behind `readOnlyHint=true`, the dominant effect is an additive write, such as a cache, an index or a log. Such writes look harmless to developers but contradict "does not modify the environment".

A typical case is the `record_note` tool of one development-set server. The tool declares `destructiveHint=false`, yet each call rewrites an index file in place. Execution in the sandbox confirmed the overwrite.

The direction of disagreement depends on the sample and the hint. In both small labeled samples, descriptions and annotations rarely disagree. In the 500-tool random sample, descriptions diverge as often as code, almost entirely under `destructiveHint=false`. Code and descriptions thus expose different errors. The code reveals local writes and open network access behind restrictive hints. The descriptions reveal stated updates and deletions that the static analysis misses. A code trace confirms the stated effect for 36 of the 42 description divergences. A description divergence therefore mostly signals an annotation error that the static analysis misses. A check of one declaration against the other finds some errors, and a check against the code finds others. Tri-consistency needs all three artifacts.

### 8.2 Origin and maintenance

Most inconsistencies exist from the moment the annotation is written. The annotation and the conflicting code frequently appear in one commit. The developer thus wrote both artifacts without noticing the conflict. Checks at creation time are therefore as important as checks on code changes. The version history does not reveal whether developers chose a particular annotation on purpose. The association with uniform tuples is descriptive, not causal.

### 8.3 Practical implications

- *Server developers* should derive annotations from the handler's effects rather than copy them. A check such as the proposed model fits into continuous integration on every handler change.
- *Clients and registries* should treat an explicit safe hint as a claim that requires verification. A registry applies a static check at publication and warns when claim and code disagree.
- *The specification* leaves several cases undefined, which the rules had to resolve:
    - whether writing a cache or a log constitutes a modification (C8, R1);
    - whether a configured host belongs to an open world (C1a, C1b);
    - whether starting a process constitutes a write (C11).

A detector with bounded reachability does not certify tool safety or replace authorization. Some cases require run-time information: hosts from configuration, guards distributed across functions, and records that existed before the call. The detector routes such cases to review instead of deciding them.

---

## 9. Threats to validity

**Construct validity.** The rules approximate natural-language and protocol semantics. The rules were refined on the development set and then frozen. Agreement is reported before adjudication. Sensitivity analyses cover the exceptions, M2b, configured hosts, execution-only effects and guarded writes. The RQ2 conclusion holds across all variants (9.0–12.6%).

**Internal validity.** The development set informed v2, so an independent evaluation set was labeled under frozen rules. One annotator labeled the evaluation set, and two of the 20 repositories were deleted. LLM-proposed adjudication of the development set risks correlated bias. Both annotators discussed every proposed decision before reaching consensus. The evaluation set does not rely on that adjudication. All detector versions ran on identical commits. The independent RQ4 sample relies on two model-generated label sets. Two models share errors, so agreement between them does not establish correctness. No human reference exists for that sample. The alignment feasibility study also relies on unreviewed model claims and covers only 27 tools. The 500-tool sample relies on model-extracted description claims. Four follow-up analyses were defined after the sample results were known. The paper marks them as post hoc. The evidence-based analysis uses one AI code analyst per tool. Mechanical checks confirm every cited code line, but no human reference exists for those decisions.

**Coverage of the detector.** The detector resolves no handler for 10.4% of the analyzed tools (v2) and 8.9% (v3). These tools count as without a finding, which lowers the detected rate. The detector does not follow calls beyond depth three, into packages outside the catalog, or through dynamic dispatch. The detector does not track guards across functions or the creation time of records. The interaction domain is approximated from Uniform Resource Locators (URLs) and a host list. The sink catalog is manually curated and released. The evidence-based analysis attributes most real misses to remote services and to sinks missing from the catalog. Static analysis therefore never establishes the absence of an effect.

**Limitations of the oracle.** Only servers that install and start without credentials run in the sandbox. The oracle sample is therefore biased toward self-contained servers. Generated inputs do not reach every path, so many decisions remain unresolved. Without network access, the oracle observes connection attempts but not destination domains.

**External validity.** The study covers open-source Python and TypeScript/JavaScript repositories on GitHub. The code search queried the camelCase hint names only. Repositories that write hints only in snake case therefore enter the frame through the registry and the census. GitHub code search reports 19,744 Python files with `read_only_hint` and 65,212 with `readOnlyHint`. These counts include duplicated files and copies of the SDK, so they are indicative. The Python detector reads both spellings, while the TypeScript detector reads camelCase only. Fewer than 1,000 TypeScript files use the snake-case spelling. The second 500-tool sample excludes the repositories of the first, so the two samples cover different repositories. About 4.5% of the sampled repositories had been deleted or made private. Remote-only servers enter the dataset through their descriptions, not their code. The description-extraction pilot reflects the first 81 census records only. The extraction accuracy rests on 40 development tools that shaped the rules and on controlled mutants.

**Conclusion validity.** The evaluation set is small and stratified, so the paper reports raw counts and wide intervals. Tools within one repository are correlated, so the paper reports repository-clustered intervals. `git blame` misclassifies some origins because of reformatting and incomplete history.

**Reproducibility.** The replication package contains pinned commits, collection queries, random seeds, the detector and the sink catalog. The package also contains the prompt, the rules, the labels and the scripts for all tables. Model-generated labels are marked as such in the package.

---

## 10. Conclusion

The present paper frames MCP tool reliability as a behavioral tri-consistency problem across descriptions, annotations and implementations. In a random sample of 5,000 repositories, the detector flags 9.8% of annotated tools. Most of these claims are wrong from the moment developers write them. On the small labeled samples, the code diverges from both declarations in most disagreements. A random sample of 500 tools shows a more balanced picture. Code and descriptions each diverge in 8.2% of the tools, and they expose different hints. A missing code finding, however, is weak evidence of absence. A code trace confirms the stated effect for 36 of 42 description divergences. A second independent sample of 500 tools replicates these patterns. On the independent evaluation set, `readOnlyHint` precision is 1.00 (3 of 3) and recall 0.60 (3 of 5). Pooled across hints, precision is 0.50 and recall 0.43. Mutation testing on three repository sets found every injected effect within the call depth, without false alarms. The last set was drawn after the detector freeze. The released detector, rules and labels allow the check to run where annotations originate: in continuous integration and at registries.

---

## References

- **[MCP-Tools]** Model Context Protocol, "Specification 2025-06-18: Server – Tools." [Online]. Available: https://modelcontextprotocol.io/specification/2025-06-18/server/tools
- **[MCP-Changelog]** Model Context Protocol, "Specification 2025-03-26: Key changes." [Online]. Available: https://modelcontextprotocol.io/specification/2025-03-26/changelog
- **[MCP-Schema]** Model Context Protocol, "Specification 2025-06-18: schema.ts, ToolAnnotations." [Online]. Available: https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/schema/2025-06-18/schema.ts
- **[Hasan2026]** M. M. Hasan, H. Li, E. Fallahzadeh, G. K. Rajbahadur, B. Adams, and A. E. Hassan, "Model Context Protocol (MCP) at first glance: Studying the security and maintainability of MCP servers," *ACM Trans. Softw. Eng. Methodol.*, 2026, doi: 10.1145/3814959.
- **[Hou2025]** X. Hou, Y. Zhao, S. Wang, and H. Wang, "Model Context Protocol (MCP): Landscape, security threats, and future research directions," arXiv:2503.23278, 2025.
- **[Invariant2025]** Invariant Labs, "MCP security notification: Tool poisoning attacks," Apr. 2025. [Online]. Available: https://invariantlabs.ai/blog/mcp-security-notification
- **[Radosevich2025]** B. Radosevich and J. T. Halloran, "MCP safety audit: LLMs with the Model Context Protocol allow major security exploits," arXiv:2504.03767, 2025.
- **[Ruan2024]** Y. Ruan et al., "Identifying the risks of LM agents with an LM-emulated sandbox," in *Proc. ICLR*, 2024.
- **[Debenedetti2024]** E. Debenedetti et al., "AgentDojo: A dynamic environment to evaluate prompt injection attacks and defenses for LLM agents," in *Proc. NeurIPS Datasets and Benchmarks Track*, 2024.
- **[Zhan2024]** Q. Zhan, Z. Liang, Z. Ying, and D. Kang, "InjecAgent: Benchmarking indirect prompt injections in tool-integrated large language model agents," in *Findings of ACL*, 2024, pp. 10471–10506.
- **[Pandita2013]** R. Pandita, X. Xiao, W. Yang, W. Enck, and T. Xie, "WHYPER: Towards automating risk assessment of mobile applications," in *Proc. USENIX Security*, 2013, pp. 527–542.
- **[Qu2014]** Z. Qu, V. Rastogi, X. Zhang, Y. Chen, T. Zhu, and Z. Chen, "AutoCog: Measuring the description-to-permission fidelity in Android applications," in *Proc. ACM CCS*, 2014, pp. 1354–1365.
- **[Gorla2014]** A. Gorla, I. Tavecchia, F. Gross, and A. Zeller, "Checking app behavior against app descriptions," in *Proc. ICSE*, 2014, pp. 1025–1035, doi: 10.1145/2568225.2568276.
- **[Andow2020]** B. Andow et al., "Actions speak louder than words: Entity-sensitive privacy policy and data flow analysis with PoliCheck," in *Proc. USENIX Security*, 2020, pp. 985–1002.
- **[Tan2007]** L. Tan, D. Yuan, G. Krishna, and Y. Zhou, "/* iComment: Bugs or bad comments? */," in *Proc. SOSP*, 2007.
- **[Wen2019]** F. Wen, C. Nagy, G. Bavota, and M. Lanza, "A large-scale empirical study on code-comment inconsistencies," in *Proc. ICPC*, 2019, pp. 53–64.
- **[Panthaplackel2021]** S. Panthaplackel, J. J. Li, M. Gligoric, and R. J. Mooney, "Deep just-in-time inconsistency detection between comments and source code," in *Proc. AAAI*, 2021, pp. 427–435, doi: 10.1609/aaai.v35i1.16119.
- **[Arzt2014]** S. Arzt et al., "FlowDroid: Precise context, flow, field, object-sensitive and lifecycle-aware taint analysis for Android apps," in *Proc. PLDI*, 2014, pp. 259–269, doi: 10.1145/2594291.2594299.
- **[Salcianu2005]** A. Sălcianu and M. Rinard, "Purity and side effect analysis for Java programs," in *Proc. VMCAI*, 2005, pp. 199–215.
- **[Papi2008]** M. M. Papi, M. Ali, T. L. Correa Jr., J. H. Perkins, and M. D. Ernst, "Practical pluggable types for Java," in *Proc. ISSTA*, 2008, pp. 201–212.
- **[Salis2021]** V. Salis, T. Sotiropoulos, P. Louridas, D. Spinellis, and D. Mitropoulos, "PyCG: Practical call graph generation in Python," in *Proc. ICSE*, 2021, pp. 1646–1657.
- **[Feldthaus2013]** A. Feldthaus, M. Schäfer, M. Sridharan, J. Dolby, and F. Tip, "Efficient construction of approximate call graphs for JavaScript IDE services," in *Proc. ICSE*, 2013, pp. 752–761.
