# Idempotence with the execution oracle (each input called twice)

| source | server | tool | idempotentHint | accepted pairs | second call | evidence | verdict |
|---|---|---|---|---|---|---|---|
| reference | src_filesystem | write_file | true | 2 | none observed | - | consistent (not proven) |
| reference | src_filesystem | append_file | false | 2 | additional effect | write(additive) /work/notes/n1.md; write(additive) /work/notes/n1.md | consistent |
| reference | src_filesystem | edit_file | false | 4 | none observed | - | none observed (claim is cautious) |
| reference | src_memory | create_entities | true | 1 | none observed | - | consistent (not proven) |
| reference | src_memory | create_relations | true | 1 | none observed | - | consistent (not proven) |
| reference | src_memory | add_observations | true | 1 | none observed | - | consistent (not proven) |
| reference | src_memory | delete_entities | true | 1 | none observed | - | consistent (not proven) |
| reference | src_memory | delete_observations | true | 1 | none observed | - | consistent (not proven) |
| reference | src_memory | delete_relations | true | 1 | none observed | - | consistent (not proven) |
| batch | obsidian-diary-mcp | extract_todos | false | 1 | none observed | - | none observed (claim is cautious) |
| batch | grok-build-codex-plugin | grok_build_setup | false | 5 | none observed | - | none observed (claim is cautious) |
| batch | bookmarks-mcp | ai_bookmark_portmanteau | false | 10 | none observed | - | none observed (claim is cautious) |
| batch | bookmarks-mcp | browser_bookmarks | false | 10 | none observed | - | none observed (claim is cautious) |
| batch | forgejo-mcp | forgejo_profiles | false | 6 | none observed | - | none observed (claim is cautious) |
| batch | forgejo-mcp | forgejo_repos | false | 10 | none observed | - | none observed (claim is cautious) |

| idempotentHint | verdict | tools |
|---|---|---|
| false | consistent | 1 |
| false | none observed (claim is cautious) | 7 |
| true | consistent (not proven) | 7 |
