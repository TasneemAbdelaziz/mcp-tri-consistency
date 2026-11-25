# Paper draft: Introduction, Background, Related work, Discussion (skeleton)

Status 25 Nov 2026. Companion to `draft_sections.md` (Dataset, Approach, Labeling, Results, Threats).
Markers:
- **[TBD]**: a number that changes after the v2 rescan, Round 2 or the reviewed adjudication.
- References in brackets ([MCP-Schema], [Hasan2026], ...) are listed at the end. Each was checked
  against its publisher page or the source file on 25 Nov 2026. Claims we could not check were removed.
- **[Menna]**: her part (D(t), D↔A, RQ4).

---

## 1. Introduction

Large language model agents act through *tools*. The Model Context Protocol (MCP) [MCP-Tools] has become a common way to expose them. A server lists its tools. A client, such as an agent or an IDE, lets the model call them. MCP servers are ordinary programs. They read files, run commands, write to databases and call remote services, often with the user's credentials. Hasan et
al. [Hasan2026] found familiar maintainability problems in public MCP servers, and security
problems that general-purpose scanners do not see.

For each tool, a server tells the client three things:
1. **Code C(t):** what the tool does.
2. **Description D(t):** what the tool says it does, in natural language, for the model.
3. **Annotations A(t):** what the tool claims about its side effects, as machine-readable hints:
   - `readOnlyHint`: does not modify its environment;
   - `destructiveHint`: may perform destructive updates;
   - `idempotentHint`: repeated calls have no additional effect;
   - `openWorldHint`: interacts with an open world of external entities.

Annotations were added to describe "whether it is read-only or destructive" [MCP-Changelog]. The specification also asks for a human in the loop who can deny tool invocations. It also asks for confirmation prompts on sensitive operations [MCP-Tools]. Annotations are the machine-readable signal of which
operations those are. Yet the specification treats them as *hints* that are "not guaranteed to
provide a faithful description of tool behavior" [MCP-Schema]. Clients must consider them untrusted
unless the server is trusted [MCP-Tools].

Annotations are written by hand, next to code that changes. Nothing checks that the two agree.

This paper studies **tri-consistency**: whether C(t), D(t) and A(t) agree. This draft covers the
code–annotation side (C↔A) in depth. The description sides (D↔A, and what agents do with
inconsistent tools) are [Menna].

**Research questions.**
- **RQ1 (detection).** Can code–annotation inconsistencies be found statically, and how accurately?
  We build a static detector for Python and TypeScript/JavaScript MCP servers and evaluate it against
  two-annotator labels under frozen rules.
- **RQ2 (prevalence).** How often do the code and the annotations of MCP tools disagree, and which
  hints are affected? We run the detector on a random sample of 5,000 repositories (33,021 annotated tools). We correct the rate by RQ1's precision and recall.
- **RQ3 (origin).** Were inconsistent annotations wrong from the start, or did the code change
  after them? We trace each inconsistency through git history, and look for annotation tuples copied
  across a repository's tools.
- **RQ4 (impact).** Does an inconsistency change what an agent does? [Menna]

**Findings.**
- RQ1 [TBD: Round 2 precision and recall of v2].
- RQ2: [TBD: v2] of annotated tools have at least one inconsistency (v1: 11.2%, 95% CI 10.9–11.5,
  in 24.6% of repositories). The rate stays between 10.5% and 13.9% across the rule variants.
- RQ3: most inconsistencies are present when the annotation is written (v1: 88.5%), not introduced
  by later code changes (11.5%). For 1,676 of the 3,675 inconsistent tools, the annotation and the
  conflicting code were written in the same commit. Copying one annotation tuple to every tool does not explain them. Repositories with inconsistencies are less often uniform (10.8%) than repositories overall (25.3%).

**Contributions.**
1. The first measurement of code–annotation consistency in MCP servers, on a random sample of 5,000
   repositories.
2. A static detector for MCP tool effects, with a released sink catalog, evaluated on an independent
   labelled set.
3. Labelling rules that turn the MCP hint definitions into decisions a person can apply to code. The rules were frozen before evaluation, and we report the sensitivity analyses they leave open.
4. A git-history analysis of where inconsistencies come from.
5. A replication package: dataset, pinned commits, detector, rules, labels and scripts.

---

## 2. Background

### 2.1 MCP tools

An MCP server exposes tools through `tools/list`. Each tool has:
- a name;
- a description;
- an input schema;
- optional annotations.

The model calls a tool through `tools/call`, and the server runs its handler. Servers are usually
written with the official SDKs:
- Python: `mcp`, including FastMCP;
- TypeScript: `@modelcontextprotocol/sdk`.

These SDKs offer several registration styles: decorators, `add_tool`, `registerTool`, and low-level handlers with a dispatcher. A static analysis must recognise all of them (Section 5).

### 2.2 Tool annotations

Annotations were added to the specification in the 2025-03-26 revision [MCP-Changelog] and kept in
2025-06-18. We use the 2025-06-18 definitions [MCP-Schema].

| Hint | Default | Meaning when true | Meaning when false |
|---|---|---|---|
| `readOnlyHint` | false | does not modify its environment | may modify it |
| `destructiveHint` | true | may perform destructive updates | performs only additive updates |
| `idempotentHint` | false | repeated calls with the same arguments have no additional effect | — |
| `openWorldHint` | true | may interact with an open world of external entities (e.g. web search) | its domain of interaction is closed (e.g. a memory tool) |

Notes on the definitions:
- `destructiveHint` and `idempotentHint` are meaningful only when `readOnlyHint` is false.
- An **omitted** hint takes its default. The defaults are the cautious values (may write, may
  destroy, open world), so an omitted hint cannot over-claim safety. We therefore compare only
  **explicit** hints: an explicit `readOnlyHint=true`, `destructiveHint=false` or
  `openWorldHint=false` is a promise that the code can break.
- `idempotentHint` is not checked: idempotence depends on state the code reads at run time.

### 2.3 Why a broken promise matters

A hint that claims more safety than the code has is the dangerous direction. A client that trusts
`readOnlyHint=true` may skip the confirmation for a tool that writes or deletes. An agent that
trusts `openWorldHint=false` may pass private data to a tool that sends it to an open service.
Whether agents act on hints in this way is RQ4 [Menna]. A hint that claims *less* safety (an explicit
`readOnlyHint=false` on a read-only tool) only costs a prompt. We report both but focus on the first.

---

## 3. Related work

**MCP security and quality.**
- Hasan et al. [Hasan2026] studied 1,899 open-source MCP servers (583 after a star filter):
  - health metrics;
  - SonarQube static analysis;
  - an MCP-specific dynamic scanner (mcp-scan) on a sample;
  - 7.2% of servers had general vulnerabilities and 5.5% showed tool poisoning, which only the
    dynamic scanner found.

  Our dataset collection follows theirs (GitHub code search) but searches for the annotation names.
  Their study does not compare a tool's code with its own declared behaviour.
- Threat models and attacks on MCP:
  - tool poisoning: instructions hidden in tool descriptions that the model follows [Invariant2025];
  - a survey of the MCP landscape with a taxonomy of 16 threat scenarios across the server lifecycle
    [Hou2025];
  - coercing models into harmful tool use through MCP, with an agentic auditing tool,
    MCPSafetyScanner [Radosevich2025].

  These works show that descriptions can manipulate a model. We ask a complementary question: are the
  machine-readable claims honest about the code?

**Description–behaviour consistency in apps.**
- Mobile-app research checked app descriptions against the permissions and behaviour of the code:
  - WHYPER [Pandita2013] and AutoCog [Qu2014] check whether a description justifies the
    permissions an app requests;
  - CHABADA [Gorla2014] clusters apps by description topic and flags apps whose API use is unusual
    for their cluster;
  - PoliCheck [Andow2020] compares an app's privacy policy with its actual data flows, per receiving
    entity.
- MCP annotations differ in two ways:
  - they are a declaration *per tool*, written by the same developer next to the code;
  - they are defined by the protocol with a small, fixed vocabulary.

  That makes a precise static check possible.

**Code–comment inconsistency.**
- Work on comments that disagree with code:
  - iComment [Tan2007] extracts rules from comments and checks the code against them;
  - Wen et al. [Wen2019] mined how code and comments co-evolve in 1,500 Java projects;
  - just-in-time detection flags a comment made inconsistent by a code change [Panthaplackel2021].
- Our RQ3 asks the same "born or drifted" question for annotations.

**Static effect analysis.**
- Our detector is a sink-based interprocedural analysis, related to static taint analysis such as
  FlowDroid [Arzt2014].
- Unlike taint analysis, it does not track data from a source. It asks whether a sink of a given category is reachable from a tool's handler within depth 3. It also classifies the sink's mode: additive or modifying writes, open or configured network targets.

---

## 9. Discussion (skeleton; fill when the numbers are final)

**9.1 What the inconsistencies are.** [TBD from the v2 per-family table.] Expected structure:
- which hint is most often wrong (v1: `destructiveHint=false` 12.2% of the tools where it applies,
  `openWorldHint=false` 9.5%, `readOnlyHint=true` 7.9%);
- the typical effect behind each (writes behind `readOnlyHint=true`; modifying updates behind
  `destructiveHint=false`; open services behind `openWorldHint=false`);
- two short examples from the labelled sets, with pinned links.

**9.2 Born, not drifted (RQ3).** Most inconsistencies exist when the annotation is written (v1: 88.5%). Often they arrive in the same commit as the conflicting code (1,676 of 3,675 tools). The developer wrote both
and did not see the conflict. Copy-paste is not the explanation. Uniform tuples are rarer among repositories with inconsistencies (53 of 491, 10.8%). Among all repositories with three or more annotated tools, the share is 25.3% (460 of 1,815). [TBD: the manual check of 30 tools
for reformatting.]

**9.3 Implications.**
- *For server developers:* annotate from the handler's effects, not by copying. A check like
  ours can run in CI on each change to a handler.
- *For clients and registries:* treat an explicit safe hint as a claim to verify. A registry can run a static check at publish time. It can warn when the claim and the code disagree.
- *For the specification:* the definitions leave some cases open that we had to decide:
  - is writing a cache or a log a modification (C8, R1)?
  - is a configured host "open world" (C1a/C1b)?
  - is starting a process a write (C11)?

  Our rules (Section 6) are one explicit answer. The sensitivity analyses show how much the
  prevalence depends on these choices (10.5–13.9%).
- *For agents (RQ4):* [Menna].

**9.4 What a static check cannot settle.** These cases need run-time information or human judgment:
- run-time values (hosts from configuration, commands from input);
- guards spread across functions;
- whether a record existed before the call.

The detector sends them to review rather than deciding. [TBD: review rate and how many reviewed
findings were real, from Round 2.]

---

## 10. Conclusion (draft)

MCP tool annotations are hand-written promises about a tool's side effects. In a random sample of
5,000 repositories, [TBD]% of annotated tools make a promise their code breaks. Most are wrong from
the moment they are written. A static check finds them with [TBD] precision and [TBD] recall on an
independent labelled set. We release the detector, its catalog, the frozen rules and the labels. The check can then run where annotations are written: in the server's CI and at the registry.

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
