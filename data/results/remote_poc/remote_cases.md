# The 17 remote-service cases: cited operations (analyst output, model-generated)

Cases: 17; violating remote operations cited: 23.
Signals: {'http_method': 17, 'sdk_method': 6}; targets: {'remote_http': 17, 'remote_sdk': 6}.
Effects: {('write', 'modifying'): 19, ('write', 'additive'): 1, ('write', 'overwrite'): 1, ('delete', None): 2}.
HTTP verb literal or HTTP-style method on the cited line: 13 of 23.

| op | case | lang | hint | signal | analyst effect | code at the cited line |
|---|---|---|---|---|---|---|
| c51_0 | nirholas/crypto-signals-mcp `subscribe_signal` | ts | destructiveHint | http_method | write modifying | `const data = await apiRequest('/api/signals/subscribe', { method: 'POST', body });` |
| c18_0 | takleb3rry/zitadel-mcp `zitadel_set_self_registration` | ts | destructiveHint | http_method | write modifying | `await ctx.client.request(LOGIN_POLICY_PATH, { method, body: JSON.stringify(body) });` |
| c21_0 | jorgehn98/jorgex-custom-tools `meta_bulk_update_ads` | ts | destructiveHint | http_method | write modifying | `return metaPost<{ success: boolean }>(id, data);` |
| c49_0 | dappros/ethora-mcp-server `ethora-bot-enable` | ts | destructiveHint | http_method | write modifying | `return httpClientDappros.put(`/v2/apps/${String(appId // "").trim()}/bot`, payload)` |
| c49_1 | dappros/ethora-mcp-server `ethora-bot-enable` | ts | destructiveHint | http_method | write modifying | `return httpClientDappros.put(`/v2/bot`, payload)` |
| c71_0 | signaltech-org/bolthub-sdk `publish_listing` | ts | destructiveHint | http_method | write modifying | `await apiRequest(baseUrl, `/tenants/${tenant.id}/endpoints/bulk`, {` |
| c71_1 | signaltech-org/bolthub-sdk `publish_listing` | ts | destructiveHint | http_method | write modifying | `await apiRequest(baseUrl, `/tenants/${tenant.id}/activate`, {` |
| c71_2 | signaltech-org/bolthub-sdk `publish_listing` | ts | destructiveHint | http_method | write modifying | `await apiRequest(baseUrl, `/tenants/${tenant.id}`, {` |
| c14_0 | nirholas/herald-mcp `check_rail` | ts | readOnlyHint | http_method | write additive | `await apiRequest('/api/herald/announce', {` |
| c42_0 | hottim900/sparkle `sparkle_update_category` | ts | destructiveHint | http_method | write modifying | `return sparkleApi<Category>(`/categories/${id}`, "PATCH", input);` |
| c16_0 | oculairmedia/huly-mcp-server `huly_update_issue` | ts | destructiveHint | sdk_method | write modifying | `await client.updateDoc(tracker.class.Issue, issue.space, issue._id, updateData);` |
| c70_0 | jorgehn98/jorgex-custom-tools `meta_update_ad` | ts | destructiveHint | http_method | write modifying | `const response = await axios(config);` |
| c09_0 | dappros/ethora-mcp-server `ethora-agent-knowledge-rebuild` | ts | destructiveHint | http_method | write modifying | `return httpClientDappros.post(`/v2/agents/${String(idOrAddress // "").trim()}/knowledge/rebuild`, payload // {` |
| c48_0 | scrive/mcp `_set_file_upload` | ts | destructiveHint | http_method | write overwrite | `method: "POST",` |
| c07_0 | devsergioherrera/Outlook-Exchange-MCP-Server `ews_add_attendee` | ts | destructiveHint | sdk_method | write modifying | `const result = await client.run("UpdateItem", updateArgs);` |
| c47_0 | tomaszs124/meal-planner `copy_meal_plan_day` | ts | destructiveHint | sdk_method | delete  | `.delete()` |
| c12_0 | dappros/ethora-mcp-server `ethora-agent-visibility-set` | ts | destructiveHint | http_method | write modifying | `return httpClientDappros.post(`/v2/agents/${String(idOrAddress // "").trim()}/visibility`, { visibility })` |
| c26_0 | takleb3rry/zitadel-mcp `zitadel_unlock_user` | ts | destructiveHint | http_method | write modifying | `await ctx.client.request(`/v2/users/${userId}/unlock`, { method: 'POST' });` |
| c69_0 | memonun/tavuk-sepeti `update_order` | ts | destructiveHint | sdk_method | write modifying | `const { error } = await (supabase as any).rpc("update_order_with_items", {` |
| c69_1 | memonun/tavuk-sepeti `update_order` | ts | destructiveHint | sdk_method | write modifying | `const { error } = await (supabase as any).from("customer_product_prices").upsert(` |
| c69_2 | memonun/tavuk-sepeti `update_order` | ts | destructiveHint | sdk_method | delete  | `.delete()` |
| c01_0 | remembra-ai/remembra `crew_task` | python | destructiveHint | http_method | write modifying | `_, res, _ = http.call("POST", f"/tasks/{row['id']}/start", token=seat.token, json={})` |
| c01_1 | remembra-ai/remembra `crew_task` | python | destructiveHint | http_method | write modifying | `http.call("PATCH", f"/tasks/{row['id']}", token=seat.token, json=patch, if_match=_version(row))` |
