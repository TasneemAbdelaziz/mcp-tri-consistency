# Paper draft: Introduction, Background, Related work, Discussion (skeleton)

Status 25 Nov 2026. Companion to `draft_sections.md` (Dataset, Approach, Labeling, Results, Threats).
Markers:
- **[TBD]**: a number that changes after the v2 rescan, Round 2 or the reviewed adjudication.
- **[cite]**: a claim that needs a reference we have not checked yet.
- **[verify]**: a reference recalled from memory. Check authors, venue and year before submission.
- **[Menna]**: her part (D(t), D↔A, RQ4).

---

## 1. Introduction

Large language model agents act through *tools*. The Model Context Protocol (MCP) [cite: MCP
specification] has become a common way to expose them: a server lists its tools, and a client (an
agent or an IDE) lets the model call them. MCP servers are ordinary programs that read files, run
commands, write to databases and call remote services, often with the user's credentials. Hasan et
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

Clients use annotations to decide what to show and what to ask. A read-only tool may run without a
confirmation prompt, while a destructive one is flagged to the user [cite: client behaviour,
e.g. client documentation]. The specification treats annotations as *hints*: they are not
guaranteed to describe the tool faithfully, and clients should not rely on them from untrusted
servers [cite: MCP spec 2025-06-18, ToolAnnotations].

Annotations are written by hand, next to code that changes. Nothing checks that the two agree.

This paper studies **tri-consistency**: whether C(t), D(t) and A(t) agree. This draft covers the
code–annotation side (C↔A) in depth. The description sides (D↔A, and what agents do with
inconsistent tools) are [Menna].

**Research questions.**
- **RQ1 (detection).** Can code–annotation inconsistencies be found statically, and how accurately?
  We build a static detector for Python and TypeScript/JavaScript MCP servers and evaluate it against
  two-annotator labels under frozen rules.
- **RQ2 (prevalence).** How often do the code and the annotations of MCP tools disagree, and which
  hints are affected? We run the detector on a random sample of 5,000 repositories (33,021 annotated
  tools) and correct the rate by RQ1's precision and recall.
- **RQ3 (origin).** Were inconsistent annotations wrong from the start, or did the code change
  after them? We trace each inconsistency through git history, and look for annotation tuples copied
  across a repository's tools.
- **RQ4 (impact).** Does an inconsistency change what an agent does? [Menna]

**Findings.**
- RQ1 [TBD: Round 2 precision and recall of v2].
- RQ2: [TBD: v2] of annotated tools have at least one inconsistency (v1: 11.2%, 95% CI 10.9–11.5,
  in 24.6% of repositories). The rate stays between 10.5% and 13.9% across the rule variants.
- RQ3: most inconsistencies are present when the annotation is written (v1: 88.5%), not introduced
  by later code changes (11.5%). A quarter of repositories with three or more annotated tools give
  all of them the same annotation tuple.

**Contributions.**
1. The first measurement of code–annotation consistency in MCP servers, on a random sample of 5,000
   repositories.
2. A static detector for MCP tool effects, with a released sink catalog, evaluated on an independent
   labelled set.
3. Labelling rules that turn the MCP hint definitions into decisions a person can apply to code,
   frozen before evaluation, with the sensitivity analyses they leave open.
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

These SDKs offer several registration styles (decorators, `add_tool`, `registerTool`, low-level
handlers with a dispatcher), which a static analysis must recognise (Section 4.1).

### 2.2 Tool annotations

Annotations were added to the specification in the 2025-03-26 revision and kept in 2025-06-18
[cite: spec changelog]. We use the 2025-06-18 definitions.

| Hint | Default | Meaning when true | Meaning when false |
|---|---|---|---|
| `readOnlyHint` | false | does not modify its environment | may modify it |
| `destructiveHint` | true | may perform destructive updates | performs only additive updates |
| `idempotentHint` | false | repeated calls with the same arguments have no additional effect | — |
| `openWorldHint` | true | may interact with an open world of external entities | its domain of interaction is closed |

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
trusts `openWorldHint=false` may pass private data to a tool that sends it to an open service
[cite: agent-side use of hints; RQ4 Menna]. A hint that claims *less* safety (an explicit
`readOnlyHint=false` on a read-only tool) only costs a prompt. We report both but focus on the first.

---

## 3. Related work (to complete; each entry to be checked)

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
  - tool poisoning [cite: Invariant Labs 2025, verify];
  - surveys of MCP security [cite: Hou et al. 2025, "MCP: landscape, security threats and future
    research directions", verify];
  - audits of MCP servers [cite: Radosevich and Halloran 2025, "MCP Safety Audit", verify].

  These works show that descriptions can manipulate a model. We ask a complementary question: are the
  machine-readable claims honest about the code?

**Description–behaviour consistency in apps.**
- Mobile-app research checked app descriptions against the permissions and behaviour of the code:
  - WHYPER [verify: Pandita et al., USENIX Security 2013] and AutoCog [verify: Qu et al., CCS 2014]
    compare a description with requested permissions;
  - CHABADA [verify: Gorla et al., ICSE 2014] flags apps whose API use is unusual for their described
    topic;
  - privacy-policy checkers compare declared and actual data flows [verify: PoliCheck, Andow et al.,
    USENIX Security 2020].
- MCP annotations differ in two ways:
  - they are a declaration *per tool*, written by the same developer next to the code;
  - they are defined by the protocol with a small, fixed vocabulary.

  That makes a precise static check possible.

**Code–comment inconsistency.**
- Work on comments that disagree with code:
  - early detection of comment–code inconsistencies [verify: Tan et al., iComment, SOSP 2007];
  - empirical studies of how they arise as code evolves [verify: Wen et al., ICPC 2019];
  - learned detectors [cite].
- Our RQ3 asks the same "born or drifted" question for annotations.

**Static effect analysis.**
- Our detector is a sink-based interprocedural analysis, close to taint and side-effect analyses
  [cite: e.g. FlowDroid; Python taint tools, verify].
- Unlike taint analysis, it does not track data from a source. It asks whether a sink of a given
  category is reachable from a tool's handler within depth 3, and classifies the sink's mode
  (additive or modifying writes, open or configured network targets).

---

## 8. Discussion (skeleton; fill when the numbers are final)

**8.1 What the inconsistencies are.** [TBD from the v2 per-family table.] Expected structure:
- which hint is most often wrong (v1: `destructiveHint=false` 12.2% of the tools where it applies,
  `openWorldHint=false` 9.5%, `readOnlyHint=true` 7.9%);
- the typical effect behind each (writes behind `readOnlyHint=true`; modifying updates behind
  `destructiveHint=false`; open services behind `openWorldHint=false`);
- two short examples from the labelled sets, with pinned links.

**8.2 Born, not drifted (RQ3).** Most inconsistencies exist when the annotation is written
(v1: 88.5%), and a quarter of multi-tool repositories use one annotation tuple for every tool. This
points to annotation by template rather than by reading the code. [TBD: the manual check of 30 tools
for reformatting.]

**8.3 Implications.**
- *For server developers:* annotate from the handler's effects, not by copying. A check like
  ours can run in CI on each change to a handler.
- *For clients and registries:* treat an explicit safe hint as a claim to verify. A registry can run
  a static check at publish time and show a warning when the claim and the code disagree.
- *For the specification:* the definitions leave some cases open that we had to decide:
  - is writing a cache or a log a modification (C8, R1)?
  - is a configured host "open world" (C1a/C1b)?
  - is starting a process a write (C11)?

  Our rules (Section 5) are one explicit answer. The sensitivity analyses show how much the
  prevalence depends on these choices (10.5–13.9%).
- *For agents (RQ4):* [Menna].

**8.4 What a static check cannot settle.** These cases need run-time information or human judgment:
- run-time values (hosts from configuration, commands from input);
- guards spread across functions;
- whether a record existed before the call.

The detector sends them to review rather than deciding. [TBD: review rate and how many reviewed
findings were real, from Round 2.]

---

## 9. Conclusion (draft)

MCP tool annotations are hand-written promises about a tool's side effects. In a random sample of
5,000 repositories, [TBD]% of annotated tools make a promise their code breaks. Most are wrong from
the moment they are written. A static check finds them with [TBD] precision and [TBD] recall on an
independent labelled set. We release the detector, its catalog, the frozen rules and the labels, so
that the check can run where annotations are written: in the server's CI and at the registry.
