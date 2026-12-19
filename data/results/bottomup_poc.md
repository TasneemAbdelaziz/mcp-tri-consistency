# Bottom-up proof of concept (exploratory, post hoc)

Protocol: `scripts/bottomup_poc/PROTOCOL.md`. Variant: `scripts/bottomup_poc/effects_bu.py` (Python only).

## Final mutation holdout, Python hosts

| detector | clean hosts | positive mutants killed | missed | false alarms |
|---|---|---|---|---|
| v3, k = 3 | 45 of 45 | 450 of 675 | 225 | 0 of 45 |
| v3, k = 7 | 45 of 45 | 630 of 675 | 45 | 0 of 45 |
| bottom-up | 45 of 45 | 675 of 675 | 0 | 0 of 45 |

Bottom-up misses by variant: none.

## Real repositories (Python repositories of the disagreement analysis)

Repositories: 29 analysed, 0 failed.
Tools: 1159; flagged by v3 (k = 3): 276; flagged by bottom-up: 313.
Tools whose lenient rules change: 38 (unverified).
Run time: v3 373 s, bottom-up 376 s.

### The three Python call-depth cases

- c40 `detach_assets` (averatec0773__beatos):
  - v3 effects (category, file, line, path length): []
  - bottom-up: []
- c30 `update_tax_setting` (norman-finance__norman-mcp-server):
  - v3 effects (category, file, line, path length): []
  - bottom-up: []
- c55 `config_set` (verkyyi__claude-fleet):
  - v3 effects (category, file, line, path length): []
  - bottom-up: []

### Changed tools

- BillyBunn__local-apple-data `apple_data_health`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `apple_data_doctor`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_search`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_search_body`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_search_attachments`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_search_advanced`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_build_fts_index`: v3 ['nondestructive_but_delete', 'nondestructive_but_modifying'] → bottom-up ['nondestructive_but_delete', 'nondestructive_but_modifying', 'nondestructive_but_overwrite']
- BillyBunn__local-apple-data `mail_fts_status`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_search_fts`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_get_metadata`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_search_mailboxes`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_get_mailbox`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_list_mailbox_messages`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_search_senders`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_get_sender`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_search_signatures`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_get_signature`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_create_template`: v3 [] → bottom-up ['nondestructive_but_overwrite']
- BillyBunn__local-apple-data `mail_search_templates`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_get_template`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_get_content`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_get_unsubscribe_metadata`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_list_attachments`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_plan_change`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_plan_search_triage`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_plan_mailbox_change`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `mail_plan_cleanup`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `messages_apply_change`: v3 [] → bottom-up ['nondestructive_but_overwrite']
- BillyBunn__local-apple-data `contacts_search`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `contacts_get`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `contacts_search_groups`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `contacts_get_group`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `contacts_list_group_members`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `contacts_search_containers`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `contacts_get_container`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `contacts_list_container_members`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `contacts_count`: v3 [] → bottom-up ['readOnly_but_write']
- BillyBunn__local-apple-data `contacts_plan_change`: v3 [] → bottom-up ['readOnly_but_write']
