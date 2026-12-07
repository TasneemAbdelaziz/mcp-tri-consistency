# Source-code-first coverage on the RQ2 corpus (5,000 repositories, pinned commits)

All three artifacts come from one commit per repository. D = description literal at the registration
(or the FastMCP docstring), as recorded by the frozen detector; no detector change.

## scan_v2

| step | tools |
|---|---|
| registrations found | 62,372 |
| A: explicit annotation hint | 32,350 |
| A+D: literal description | 31,397 |
| A+D+C: handler resolved | 28,191 |
| A+D+C with an applicable restrictive hint | 24,892 |
|   of which C–A flagged (lenient) | 3,127 |

Descriptions not literal (built at run time): {'ts': 762, 'python': 191}.
Repositories with a fully covered applicable tool: 1,822; tools per repository median 7.0, max 327; the 10 largest repositories hold 8.1%.
Description length median 160.0 characters; under 20 characters: 126.

## scan_v3

| step | tools |
|---|---|
| registrations found | 62,375 |
| A: explicit annotation hint | 32,353 |
| A+D: literal description | 31,400 |
| A+D+C: handler resolved | 28,646 |
| A+D+C with an applicable restrictive hint | 25,236 |
|   of which C–A flagged (lenient) | 3,168 |

Descriptions not literal (built at run time): {'ts': 762, 'python': 191}.
Repositories with a fully covered applicable tool: 1,833; tools per repository median 7, max 327; the 10 largest repositories hold 8.0%.
Description length median 160.0 characters; under 20 characters: 127.

## Registry-first, for comparison

3,617 registry records with model claims -> 27 eligible tools (0.7%), 4 repositories (see `rq_tri_corpus.md`).
