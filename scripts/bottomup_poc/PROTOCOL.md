# Bottom-up proof of concept — protocol (exploratory, post hoc)

Written on 12 December 2026, before any run. Not part of the frozen evaluation; detector v3, the samples
and the paper stay unchanged. Any detector built from this is a new version tested on a new holdout.

**Question.** Does a summary-based (bottom-up) interprocedural step, with no depth bound, recover the effects
that v3 misses behind long helper chains, without new false alarms?

**Variant.** `effects_bu.py`: the frozen Python detector with only the interprocedural step replaced
(one deduplicated effect summary per function, no depth bound, fixpoint on recursion). Python only.

**Measures.**
1. Final mutation holdout, Python hosts, same operators and helper chains d1–d8 as the depth-sensitivity run:
   positive mutants killed, false alarms on negative mutants, hosts with a clean baseline; compared with the
   stored v3 runs at k = 3 and k = 7. Ground truth by construction.
2. The 3 Python call-depth cases of the disagreement analysis (c30, c40, c55): whether the variant reaches
   the effect the analyst cited (analyst evidence is model-generated, so this is agreement, not accuracy).
3. All Python repositories of `data/tmp/disagreement_work`: tools whose lenient findings change, and run time.
   Changed findings are unverified; they show the size of the change, not its correctness.

**Expectation stated in advance.** The depth cases explain 6 of 42 description divergences (3 in Python),
so even full success closes only a small part of the real gaps.
