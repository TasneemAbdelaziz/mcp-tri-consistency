# Remote evidence availability pilot

Base revision 30becd8, branch tasneem. Run from the Week 5 folder with Python 3.10+ and Git.

    python remote_availability.py --cache ../../remote-cache --fetch
    python remote_availability.py --cache ../../remote-cache

Use a cache outside the project for a clean working tree. The second command uses downloaded objects only. The script reads Git blobs without checking out or executing sampled code.

The published disagreement audit covers 71 selected tools from Sample A, including controls. Analysts marked remote HTTP or SDK evidence for 42 tools across 36 repositories. All 81 distinct (repository, revision, file, line) locations matched cited text. The 58 HTTP and 23 SDK locations include wrappers and possibly local endpoints. Several lines can implement one request. These counts do not estimate population prevalence.

The repository screen finds API route examples in 23 projects, documentation links in 18, named API documentation in three, SDK-like paths in three and one OpenAPI candidate. Categories overlap. Eight projects produced no candidate under these rules. External links and separately distributed dependencies remain unexamined. Candidate files can describe unrelated products.

Four Remembra sites match HTTP method and templated path in docs/crew/openapi.json. The wrapper adds /api/v1 at crew.py line 151. One WJX site lies inside SDK source. Route and path matches identify evidence to review. All remote effects remain unresolved. Additional wrappers, contracts, links and dependency versions require operation-level alignment before assigning G1–G4 or measuring accuracy. No Round 3 labels or Sample C outputs enter this pilot.

The compact analyst_remote.jsonl retains just case identifiers and remote evidence from the eight published analyst files at revision 30becd8. The script writes fresh results under reproduced/.
