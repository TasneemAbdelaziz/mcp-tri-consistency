# Paper draft: Introduction, Background, Related work, Discussion

Status 1 Dec 2026. Companion to `draft_sections.md` (Dataset, Approach, Labeling, Results, Threats).
Markers:
- **[TBD]**: a number that changes after the v2 rescan, the execution oracle or the reviewed adjudication.
- References in brackets ([MCP-Schema], [Hasan2026], ...) are listed at the end. Each was checked
  against its publisher page or the source file on 25 Nov 2026. Claims we could not check were removed.
- RQ4 is the tri-consistency analysis; agent behavior is future work.
- Style: American English, abbreviations defined at first use, no sentence over 20 words
  (`python paper/check_sentences.py`).

---

## 1. Introduction

Large language model (LLM) agents interact with their environment through *tools*. The Model Context Protocol (MCP) [MCP-Tools] has emerged as a common interface for exposing such tools. An MCP server advertises a set of tools. An MCP client, such as an agent or an integrated development environment (IDE), invokes them on behalf of the model.

MCP servers are general-purpose programs. They read files, execute commands, modify databases and contact remote services, often with the user's credentials. Hasan et al. [Hasan2026] reported maintainability issues in public MCP servers. They also reported security issues that general-purpose scanners fail to detect.

For every tool t, a server conveys three artifacts to the client:
1. **Code C(t):** the implementation that determines the tool's behavior.
2. **Description D(t):** a natural-language account of the tool, intended for the model.
3. **Annotations A(t):** machine-readable hints that characterize the tool's side effects:
    - `readOnlyHint`: the tool does not modify its environment;
    - `destructiveHint`: the tool may perform destructive updates;
    - `idempotentHint`: repeated calls with the same arguments have no additional effect;
    - `openWorldHint`: the tool may interact with an open world of external entities.

Annotations were introduced to indicate "whether it is read-only or destructive" [MCP-Changelog]. The specification also recommends a human in the loop who can deny tool invocations. It further recommends confirmation prompts for sensitive operations [MCP-Tools]. Annotations provide the machine-readable signal that identifies such operations. However, the specification defines them as *hints* that are "not guaranteed to provide a faithful description of tool behavior" [MCP-Schema]. Clients must therefore treat them as untrusted unless the server itself is trusted [MCP-Tools].

Annotations are written manually and maintained alongside code that evolves. No existing mechanism verifies that the two remain consistent.

This paper studies *tri-consistency*, that is, the agreement among C(t), D(t) and A(t). We examine the code–annotation dimension (C↔A) at scale. On a labeled development set, we compare all three artifacts together. The effect of inconsistent annotations on agent behavior is left to future work.

### 1.1 MCP tools

An MCP server exposes its tools through the `tools/list` request. Each tool comprises:
- a name;
- a description;
- an input schema expressed in JavaScript Object Notation (JSON) Schema;
- optional annotations.

The client invokes a tool through the `tools/call` request, and the server executes the corresponding handler. Most servers are implemented with the official software development kits (SDKs):
- Python: the `mcp` package, including FastMCP;
- TypeScript: `@modelcontextprotocol/sdk`.

These SDKs support several registration styles: decorators, `add_tool`, `registerTool`, and low-level handlers with a dispatcher. A static analysis must recognize all of them (Section 4).

### 1.2 Tool annotations

Annotations were introduced in the 2025-03-26 revision of the specification [MCP-Changelog]. They were retained in the 2025-06-18 revision. We adopt the 2025-06-18 definitions [MCP-Schema], summarized below.

| Hint | Default | Meaning when true | Meaning when false |
|---|---|---|---|
| `readOnlyHint` | false | does not modify its environment | may modify it |
| `destructiveHint` | true | may perform destructive updates | performs only additive updates |
| `idempotentHint` | false | repeated calls with the same arguments have no additional effect | — |
| `openWorldHint` | true | may interact with an open world of external entities (e.g. web search) | its domain of interaction is closed (e.g. a memory tool) |

Three properties of these definitions shape our analysis:
- `destructiveHint` and `idempotentHint` are meaningful only when `readOnlyHint` is false.
- An *omitted* hint assumes its default value. The defaults are the conservative values: may write, may destroy, open world. Consequently, an omitted hint cannot overstate safety. We therefore analyze only *explicit* hints. An explicit `readOnlyHint=true`, `destructiveHint=false` or `openWorldHint=false` constitutes a claim that the code may violate.
- We do not analyze `idempotentHint` statically. Idempotence concerns the effect of repeating a call, not the effects of a single call. Our detector models single-call effects only. Section 6 reports a feasibility check with the execution oracle.

### 1.3 Consequences of inconsistent annotations

An annotation that overstates safety is the hazardous case. A client that trusts `readOnlyHint=true` may skip the confirmation for a tool that writes or deletes data. An agent that trusts `openWorldHint=false` may pass private data to a tool that transmits it externally. Whether agents actually rely on hints in this manner is left to future work. Conversely, an annotation that understates safety merely causes an unnecessary prompt. An example is an explicit `readOnlyHint=false` on a read-only tool. We report both directions but focus on the former.

### 1.4 Research questions and contributions

**Research questions.** We address four research questions (RQs):
- **RQ1 (detection).** Can code–annotation inconsistencies be detected statically, and with what accuracy? We implement a static detector for Python and TypeScript/JavaScript MCP servers. We evaluate it against human labels under frozen rules, against an execution oracle and through mutation testing.
- **RQ2 (prevalence).** How often do the code and the annotations of MCP tools disagree, and which hints are affected? We apply the detector to a random sample of 5,000 repositories with 33,021 annotated tools. We correct the observed rate for the detector's precision and recall.
- **RQ3 (origin).** Are inconsistent annotations incorrect from the outset, or does the code diverge later? We trace each inconsistency through the version history. We also test whether annotation tuples are copied across a repository's tools.
- **RQ4 (tri-consistency).** When code, description and annotations are compared together, which artifact diverges? We combine code and description labels on 39 development tools.

**Findings.** Our main results are as follows:
- RQ1: On an independent evaluation set, `readOnlyHint` violations are found with precision 1.00 and recall 0.60. The other hints had too few inconsistent cases for a reliable estimate. On the maintainers' reference servers, the detector missed no inconsistency. All 12 of its flags were false positives, from three recurring patterns. Mutation testing revealed three resolution gaps. After their fix, every injected effect within the call depth was found. The fixes added 39 lenient flags in RQ2 and changed no earlier verdict. No mutant that respects its hint was flagged.
- RQ2: 9.8% of annotated tools exhibit at least one inconsistency (95% confidence interval (CI): 9.5–10.1%). These inconsistencies affect 23.3% of repositories. The rate remains between 9.0% and 12.6% across all rule variants.
- RQ4: Where the three artifacts disagree, the code diverges in 10 of 11 cases. Descriptions never contradict their annotations, but they omit 57% of the effects the code has.
- RQ3: Most inconsistencies (87.3%) exist from the moment the annotation is written. Only 12.7% arise from subsequent code changes. For 1,384 of the 2,621 born inconsistencies, the annotation and the conflicting code share one commit. Copying one annotation tuple across tools does not explain the inconsistencies. Uniform tuples occur in 10.5% of inconsistent repositories, against 25.3% overall.

**Contributions.** This paper makes the following contributions:
1. The first large-scale measurement of code–annotation consistency in MCP servers, based on 5,000 randomly sampled repositories.
2. A static detector of MCP tool side effects with a public sink catalog. It is evaluated on independent labels, an execution oracle and mutation testing.
3. Labeling rules that operationalize the MCP hint definitions for source code. The rules were frozen before evaluation, and sensitivity analyses examine their open choices.
4. An execution oracle that derives ground truth from sandboxed runs instead of human judgment.
5. A version-history analysis of the origin of inconsistencies.
6. A three-way comparison of code, descriptions and annotations on labeled tools.
7. A replication package with the dataset, pinned commits, detector, rules, labels and scripts.

---

## 2. Related work

**Security and quality of MCP servers.** Hasan et al. [Hasan2026] analyzed 1,899 open-source MCP servers, of which 583 remained after filtering by popularity. Their analysis combined health metrics, SonarQube static analysis and an MCP-specific dynamic scanner (mcp-scan) on a sample. They found general vulnerabilities in 7.2% of servers and tool poisoning in 5.5%. Only the dynamic scanner detected tool poisoning. Our data collection follows their GitHub code search strategy but targets annotation names. Their study does not compare a tool's implementation with its declared behavior.

Other studies address threats and attacks against MCP. Tool poisoning hides instructions in tool descriptions, which the model then follows [Invariant2025]. Hou et al. [Hou2025] survey the MCP landscape and propose a taxonomy of 16 threat scenarios across the server lifecycle. Radosevich and Halloran [Radosevich2025] coerce models into harmful tool use and present an auditing agent, MCPSafetyScanner. These studies show that descriptions can manipulate a model. We address a complementary question: whether machine-readable claims faithfully reflect the code.

**Description–behavior consistency in mobile applications.** Prior work checked app descriptions against requested permissions and observed behavior. WHYPER [Pandita2013] and AutoCog [Qu2014] assess whether a description justifies the permissions that an app requests. CHABADA [Gorla2014] clusters apps by description topic. It flags apps whose application programming interface (API) usage is unusual within their cluster. PoliCheck [Andow2020] compares an app's privacy policy with its actual data flows, per receiving entity. MCP annotations differ from these artifacts in two respects. First, they are per-tool declarations written by the developer alongside the code. Second, the protocol defines them with a small, fixed vocabulary. Both properties make a precise static check feasible.

**Code–comment inconsistency.** iComment [Tan2007] extracts rules from comments and checks the code against them. Wen et al. [Wen2019] studied the co-evolution of code and comments in 1,500 Java projects. Panthaplackel et al. [Panthaplackel2021] detect, at commit time, comments rendered inconsistent by a code change. Our RQ3 poses the analogous question for annotations: are they inconsistent at creation, or do they drift?

**Static effect analysis.** Our detector performs a sink-based interprocedural analysis, related to static taint analysis such as FlowDroid [Arzt2014]. Unlike taint analysis, it does not propagate data from sources. Instead, it determines whether a sink of a given category is reachable from a tool's handler. The search is bounded by a call depth of three. The detector also classifies the mode of each sink: additive or modifying writes, and open or configured network targets.

---

## 8. Discussion (skeleton; fill when the numbers are final)

**8.1 Nature of the inconsistencies.** The hints differ in how often they are violated and by which effect (detector v2, lenient):

| Hint | Violated | Most frequent effect behind the violation |
|---|---|---|
| `destructiveHint=false` | 11.9% of 7,277 tools | overwrite (41%), modifying write (35%), delete (24%) |
| `openWorldHint=false` | 7.4% of 14,400 tools | a request to an open target (100%) |
| `readOnlyHint=true` | 7.0% of 19,142 tools | additive write (54%), execution (17%), overwrite (13%), delete (9%) |

`destructiveHint=false` is the most fragile hint. A plausible explanation is that developers read it as "does not delete". The specification, however, allows only additive updates. Overwrites and in-place edits therefore break it most often. Behind `readOnlyHint=true`, the dominant effect is an additive write, such as a cache, an index or a log. Such writes look harmless to developers but contradict "does not modify its environment".

A typical case is the `record_note` tool of one development-set server. It declares `destructiveHint=false`, yet each call rewrites an index file in place. Execution in the sandbox confirmed the overwrite.

**8.2 Inconsistent at creation (RQ3).** Most inconsistencies exist from the moment the annotation is written (87.3%). Frequently, the annotation and the conflicting code appear in the same commit (1,384 of 2,621 born pairs). The developer thus wrote both artifacts without noticing the conflict. Copy-and-paste does not account for this pattern. Uniform annotation tuples are rarer among repositories with inconsistencies (48 of 458; 10.5%). Among all repositories with at least three annotated tools, the proportion is 25.3% (409 of 1,618). Reformatting does not explain the drift cases either: ignoring whitespace and moved lines turns only 12% of them into born.

**8.3 Implications.**
- *Server developers* should derive annotations from the handler's effects rather than copy them. A check such as ours can run in continuous integration on every change to a handler.
- *Clients and registries* should treat an explicit safe hint as a claim that requires verification. A registry can apply a static check at publication time. It can then warn when the claim and the code disagree.
- *The specification* leaves several cases undefined, which our rules had to resolve:
    - whether writing a cache or a log constitutes a modification (C8, R1);
    - whether a configured host belongs to an open world (C1a/C1b);
    - whether starting a process constitutes a write (C11).

    Our rules (Section 5) provide one explicit resolution. The sensitivity analyses quantify how prevalence depends on these choices (9.0–12.6%).
- *Tri-consistency (RQ4):* Descriptions and annotations agree with each other, so checking one against the other finds little. Only a check against the code reveals the inconsistencies.

**8.4 Limits of static checking.** Some cases require run-time information or human judgment:
- run-time values, such as hosts from configuration or commands from input;
- guards distributed across functions;
- whether a record existed before the call.

The detector routes such cases to review instead of deciding them. On the evaluation set, two findings went to review, and neither was a true inconsistency.

---

## 9. Conclusion (draft)

MCP tool annotations are manually written claims about a tool's side effects. In a random sample of 5,000 repositories, 9.8% of annotated tools carry a claim that their code violates. Most of these claims are incorrect from the moment they are written. On an independent evaluation set, a static check finds `readOnlyHint` violations with precision 1.00 and recall 0.60. We release the detector, its sink catalog, the frozen rules and the labels. These artifacts allow the check to run where annotations originate: in continuous integration and at registries.

---

## References (checked 25 Nov 2026)

- **[MCP-Schema]** Model Context Protocol, specification 2025-06-18, `schema.ts`, `ToolAnnotations`.
  https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/schema/2025-06-18/schema.ts
- **[MCP-Tools]** Model Context Protocol, specification 2025-06-18, Server: Tools.
  https://modelcontextprotocol.io/specification/2025-06-18/server/tools
- **[MCP-Changelog]** Model Context Protocol, specification 2025-03-26, Key changes.
  https://modelcontextprotocol.io/specification/2025-03-26/changelog
- **[Hasan2026]** M. M. Hasan, H. Li, E. Fallahzadeh, G. K. Rajbahadur, B. Adams, A. E. Hassan.
  Model Context Protocol (MCP) at First Glance: Studying the Security and Maintainability of MCP
  Servers. ACM TOSEM, 2026 (just accepted). doi:10.1145/3814959. arXiv:2506.13538.
- **[Invariant2025]** Invariant Labs. MCP Security Notification: Tool Poisoning Attacks. Blog post,
  1 Apr 2025. https://invariantlabs.ai/blog/mcp-security-notification
- **[Hou2025]** X. Hou, Y. Zhao, S. Wang, H. Wang. Model Context Protocol (MCP): Landscape, Security
  Threats, and Future Research Directions. arXiv:2503.23278, 2025 (FSE 2026 journal-first).
- **[Radosevich2025]** B. Radosevich, J. T. Halloran. MCP Safety Audit: LLMs with the Model Context
  Protocol Allow Major Security Exploits. arXiv:2504.03767, 2025.
- **[Pandita2013]** R. Pandita, X. Xiao, W. Yang, W. Enck, T. Xie. WHYPER: Towards Automating Risk
  Assessment of Mobile Applications. USENIX Security 2013, pp. 527–542.
- **[Qu2014]** Z. Qu, V. Rastogi, X. Zhang, Y. Chen, T. Zhu, Z. Chen. AutoCog: Measuring the
  Description-to-permission Fidelity in Android Applications. ACM CCS 2014, pp. 1354–1365.
- **[Gorla2014]** A. Gorla, I. Tavecchia, F. Gross, A. Zeller. Checking App Behavior Against App
  Descriptions. ICSE 2014, pp. 1025–1035. doi:10.1145/2568225.2568276.
- **[Andow2020]** B. Andow et al. Actions Speak Louder than Words: Entity-Sensitive Privacy Policy and
  Data Flow Analysis with PoliCheck. USENIX Security 2020, pp. 985–1002.
- **[Tan2007]** L. Tan, D. Yuan, G. Krishna, Y. Zhou. /* iComment: Bugs or Bad Comments? */.
  SOSP 2007.
- **[Wen2019]** F. Wen, C. Nagy, G. Bavota, M. Lanza. A Large-Scale Empirical Study on Code-Comment
  Inconsistencies. ICPC 2019, pp. 53–64.
- **[Panthaplackel2021]** S. Panthaplackel, J. J. Li, M. Gligoric, R. J. Mooney. Deep Just-In-Time
  Inconsistency Detection Between Comments and Source Code. AAAI 2021, 35(1), pp. 427–435.
  doi:10.1609/aaai.v35i1.16119.
- **[Arzt2014]** S. Arzt et al. FlowDroid: Precise Context, Flow, Field, Object-sensitive and
  Lifecycle-aware Taint Analysis for Android Apps. PLDI 2014, pp. 259–269.
  doi:10.1145/2594291.2594299.
