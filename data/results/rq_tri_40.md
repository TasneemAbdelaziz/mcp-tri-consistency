# Tri-consistency on the 40 development tools

Tools with both adjudicated C and D labels: 39. Adjudications are LLM-proposed and unreviewed (provisional).

## Three-way pattern per hint (lenient)

| hint | applies | consistent | code diverges | description diverges | annotation diverges | unresolved |
|---|---|---|---|---|---|---|
| `readOnlyHint=true` | 22 | 12 | 5 | 0 | 0 | 5 |
| `destructiveHint=false` | 11 | 4 | 5 | 0 | 0 | 2 |
| `openWorldHint=false` | 18 | 17 | 0 | 0 | 1 | 0 |
| all hints | 51 | 33 | 10 | 0 | 1 | 7 |

Divergent cases:
- destructiveHint=false / code diverges: 105 ledger_note, 145 add_time_spent, 227 video_analyze, 284 record_note, 392 teams_auth_complete
- openWorldHint=false / annotation diverges: 319 upload_document
- readOnlyHint=true / code diverges: 26 search_parts, 63 get_cloudfront_overview, 131 get_workflow, 316 where_is_memory, 192 linkedin_list_connections

## Disclosure: how descriptions treat the effects the code has (lenient)

| effect in the code | tools | described (affirmed) | uncertain | not mentioned | denied |
|---|---|---|---|---|---|
| write | 20 | 10 | 3 | 7 | 0 |
| delete | 7 | 3 | 0 | 4 | 0 |
| execute | 2 | 1 | 0 | 1 | 0 |
| network | 22 | 4 | 1 | 17 | 0 |
| all effects | 51 | 18 | 4 | 29 | 0 |

Over-claims (the description affirms an effect the code does not have): execute 2.
