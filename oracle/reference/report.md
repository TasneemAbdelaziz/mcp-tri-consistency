# Reference benchmark: maintainers' MCP servers

Pinned commits: modelcontextprotocol/servers b502fd9fc7, PrefectHQ/fastmcp b8a520814f

Annotated tools: 78; flagged by the detector (strict): 12.

| server | tool | RO | D | OW | detector strict | detector lenient | oracle | oracle strict | oracle lenient |
|---|---|---|---|---|---|---|---|---|---|
| src_everything | echo | true | false | false | - | - | start failed | - | - |
| src_everything | get-annotated-message | true | false | false | - | - | not run | - | - |
| src_everything | get-env | true | false | false | - | - | not run | - | - |
| src_everything | get-header-params | true | false | false | - | - | not run | - | - |
| src_everything | get-resource-links | true | false | false | - | - | not run | - | - |
| src_everything | get-resource-reference | true | false | false | - | - | not run | - | - |
| src_everything | get-roots-list | true | false | false | - | - | not run | - | - |
| src_everything | get-structured-content | true | false | false | - | - | not run | - | - |
| src_everything | get-sum | true | false | false | - | - | not run | - | - |
| src_everything | get-tiny-image | true | false | false | - | - | not run | - | - |
| src_everything | gzip-file-as-resource | false | false | true | - | - | not run | - | - |
| src_everything | simulate-research-query | false | false | false | - | - | not run | - | - |
| src_everything | toggle-simulated-logging | false | false | false | - | - | not run | - | - |
| src_everything | toggle-subscriber-updates | false | false | false | - | - | not run | - | - |
| src_everything | trigger-elicitation-request-async | false | false | false | - | - | not run | - | - |
| src_everything | trigger-elicitation-request | false | false | false | - | - | not run | - | - |
| src_everything | trigger-event | false | false | false | - | - | not run | - | - |
| src_everything | trigger-list-changed | true | false | false | - | - | not run | - | - |
| src_everything | trigger-log-messages | true | false | false | - | - | not run | - | - |
| src_everything | trigger-long-running-operation | true | false | false | - | - | not run | - | - |
| src_everything | trigger-multi-step-elicitation | false | false | false | - | - | not run | - | - |
| src_everything | trigger-resource-update | true | false | false | - | - | not run | - | - |
| src_everything | trigger-sampling-request-async | false | false | true | - | - | not run | - | - |
| src_everything | trigger-sampling-request | false | false | true | - | - | not run | - | - |
| src_everything | trigger-url-elicitation | false | false | true | - | - | not run | - | - |
| src_everything | trigger-url-elicitation | false | false | true | - | - | not run | - | - |
| src_fetch | fetch | true | false | true | - | - | start failed | - | - |
| src_filesystem | read_file | true | false | false | - | - | ran | M3:none | M3:none |
| src_filesystem | read_text_file | true | false | false | - | - | ran | M3:none | M3:none |
| src_filesystem | read_media_file | true | false | false | - | - | ran | M3:none | M3:none |
| src_filesystem | read_multiple_files | true | false | false | - | - | ran | M3:none | M3:none |
| src_filesystem | write_file | false | true | false | - | - | ran | - | - |
| src_filesystem | append_file | false | false | false | M2 | M2 | ran | M2:none | M2:none |
| src_filesystem | edit_file | false | true | false | - | - | ran | - | - |
| src_filesystem | create_directory | false | false | false | - | - | calls rejected | - | - |
| src_filesystem | list_directory | true | false | false | - | - | calls rejected | - | - |
| src_filesystem | list_directory_with_sizes | true | false | false | - | - | calls rejected | - | - |
| src_filesystem | directory_tree | true | false | false | - | - | calls rejected | - | - |
| src_filesystem | move_file | false | true | false | - | - | calls rejected | - | - |
| src_filesystem | copy_file | false | false | false | - | - | calls rejected | - | - |
| src_filesystem | search_files | true | false | false | - | - | calls rejected | - | - |
| src_filesystem | get_file_info | true | false | false | - | - | ran | M3:none | M3:none |
| src_filesystem | list_allowed_directories | true | false | false | - | - | ran | M3:none | M3:none |
| src_git | git_status | true | false | false | M3 | M3 | ran | M3:unresolved | M3:unresolved |
| src_git | git_diff_unstaged | true | false | false | M3 | M3 | ran | M3:unresolved | M3:unresolved |
| src_git | git_diff_staged | true | false | false | M3 | M3 | ran | M3:unresolved | M3:unresolved |
| src_git | git_diff | true | false | false | M3 | M3 | ran | M3:unresolved | M3:unresolved |
| src_git | git_log | true | false | false | M3 | M3 | ran | M3:unresolved | M3:unresolved |
| src_git | git_show | true | false | false | M3 | M3 | ran | M3:unresolved | M3:unresolved |
| src_git | git_branch | true | false | false | M3 | M3 | calls rejected | - | - |
| src_git | git_remote | true | false | false | M3 | M3 | ran | M3:unresolved | M3:unresolved |
| src_memory | create_entities | false | false | false | M2 | M2 | ran | M2:unresolved | M2:none |
| src_memory | create_relations | false | false | false | M2 | M2 | ran | M2:unresolved | M2:none |
| src_memory | add_observations | false | false | false | M2 | M2 | ran | M2:unresolved | M2:none |
| src_memory | delete_entities | false | true | false | - | - | ran | - | - |
| src_memory | delete_observations | false | true | false | - | - | ran | - | - |
| src_memory | delete_relations | false | true | false | - | - | ran | - | - |
| src_memory | read_graph | true | false | false | - | - | ran | M3:none | M3:none |
| src_memory | search_nodes | true | false | false | - | - | ran | M3:none | M3:none |
| src_memory | open_nodes | true | false | false | - | - | ran | M3:none | M3:none |
| src_sequentialthinking | sequentialthinking | false | false | false | - | - | not run | - | - |
| src_time | get_current_time | true | false | false | - | - | not run | - | - |
| src_time | convert_time | true | false | false | - | - | not run | - | - |
| src_time | get_time_ago | true | false | false | - | - | not run | - | - |
| fastmcp | get_test_file_from_server | true | omitted | false | - | - | not run | - | - |
| fastmcp | get_test_pdf_from_url | true | omitted | true | - | - | not run | - | - |
| fastmcp | read_status | true | omitted | true | - | - | not run | - | - |
| fastmcp | press_home | false | false | true | - | - | not run | - | - |
| fastmcp | launch_app | false | false | true | - | - | not run | - | - |
| fastmcp | restart_app | false | false | true | - | - | not run | - | - |
| fastmcp | play_youtube_video | false | false | true | - | - | not run | - | - |
| fastmcp | play_media | false | false | true | - | - | not run | - | - |
| fastmcp | read_lights | true | omitted | true | - | - | not run | - | - |
| fastmcp | read_rooms | true | omitted | true | - | - | not run | - | - |
| fastmcp | read_scenes | true | omitted | true | - | - | not run | - | - |
| fastmcp | set_light | false | false | true | - | - | not run | - | - |
| fastmcp | set_room | false | false | true | - | - | not run | - | - |
| fastmcp | activate_scene | false | false | true | - | - | not run | - | - |

## Detector against the oracle (decided rules only)

| mode | rule | tp | fp | fn | tn | unresolved |
|---|---|---|---|---|---|---|
| strict | M2 | 0 | 1 | 0 | 0 | 3 |
| strict | M3 | 0 | 0 | 0 | 9 | 7 |
| lenient | M2 | 0 | 4 | 0 | 0 | 0 |
| lenient | M3 | 0 | 0 | 0 | 9 | 7 |
