# Bottom-up PoC, phase 2 — protocol (exploratory, development cases)

Written on 12 December 2026, before any phase-2 run. Detector v3, rules v1.0, samples and paper unchanged.
The failed cases are development cases, not evidence of generalization. A new detector version needs a new holdout.

**Correction recorded first.** Following the three Python "call-depth" chains to the end showed that the first
diagnosis (nested functions, hyphenated package folder) was wrong (`data/results/bottomup_poc_notes.md`).
The real break points are a callback through `asyncio.to_thread` on an untyped parameter, an object taken from
the framework's lifespan dictionary, and a registry dispatch by tool name. Nested-function and package-import
resolution are therefore not implemented in this phase; they are only measured in the census below.

## Components (each evaluated on its own)

1. **Worklist propagation** (`effects_v4dev.py`): explicit call graph from the same call resolution as v3;
   local effects per function; summaries propagated with a worklist until no summary changes (fixed point,
   no round limit). A budget of 2,000,000 summary updates per repository; if it is exhausted, the run is
   reported as incomplete, never silently cut.
2. **Unresolved-call census** (same file, `--census`): every call in a function reachable from a handler that is
   neither a sink nor a resolved repository function, by syntactic reason: callback argument, receiver is an
   untyped parameter, receiver from a subscript or `.get()`, dispatch through a subscript or `getattr`,
   library call (resolved outside the repository, not a sink), unresolved name, other.
   For the three cases, the unresolved calls on the chain are listed with file and line.

## Measures

- Final mutation holdout, Python hosts (as phase 1): kills, false alarms; v3 k = 3, k = 7, recursive PoC, worklist.
- The 29 Python repositories: flagged tools, changed lenient findings against v3, grouped by unique sink site and
  by the shared helper that holds the sink; convergence (updates, incomplete runs); run time; peak memory
  (tracemalloc, a separate run).
- Census counts over reachable functions, overall and for the three cases.
- Changed findings: the two shared helpers of phase 1 are assessed against R1, R5 and C9 by reading the code;
  no repository-specific exclusion, no rule change.
- Regression tests: nested functions, recursion and mutual recursion, shared helpers, deep chains,
  parameter-dependent writes, negative controls.
