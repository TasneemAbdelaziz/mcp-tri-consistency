# Rules v0.4, addendum C8: in-memory caches

**Date:** 21 November 2026
**Status:** APPROVED by Tasneem and Menna (23 Nov 2026). It applies to all 40 tools (v0.4 rule 6).
**Why:** while adjudicating the 40, five tools could not be settled because v0.4 does not say whether a
cache in process memory that outlives the call is an included resource (0.1, C3b, C7).

## C8. In-memory caches

Internal, reconstructible, in-memory caches are excluded from resource write/delete effects unless their
mutation has an externally observable state-changing consequence or destroys authoritative data.

| Case | Label |
|---|---|
| Temporary internal cache in memory that can be rebuilt (memo, read-through cache, snapshot cache, cached token or session object re-obtainable from its source) | not a write / delete (C8) |
| Persistent database or file, including an on-disk cache | write / delete as usual (C3b, R1 as narrowed) |
| In-memory store that is the **authoritative** copy (no other copy exists, e.g. an in-memory database that is the data source) | write / delete as usual |
| Mutating the cache changes state that the user or an external service can observe | write / delete as usual |

- "Reconstructible" means the content can be obtained again from its source (database, API, file) with no loss.
- Not everything in RAM is a cache: an in-memory store that holds the only copy is a resource.
- Record the cache operation in the operation evidence and cite C8, so the raw operation stays visible (0.1).
- C8 is a resource-boundary rule, not an exception: the label columns do not count the cache operation.
