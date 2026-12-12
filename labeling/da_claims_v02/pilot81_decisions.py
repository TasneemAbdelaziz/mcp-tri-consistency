"""Model-generated D(t) claim decisions for the 81-tool pilot (census_v2:1..81).

MODEL OUTPUT (Claude), NOT HUMAN REFERENCE LABELS. Prompt prompt_DA_v02.txt and schema 2.1, unchanged.
Each decision uses the description only. Tools 1-8 are the original run-1 outputs
(claims_claude_run1.jsonl), copied unchanged; their explanations are added here for the review sheet only.

Per tool: claims, needs_review, notes (as in the JSON output), and for the review sheet:
  why      the decisions, with the prompt rule each one follows
  not      why other potentially relevant effects were not extracted
  review   the reason for review, if any
"""


def C(effect, polarity, scope, evidence, actor="tool", condition=None, mode=None, target=None, domain=None, exe=None):
    return {"effect": effect, "polarity": polarity, "scope": scope, "actor": actor, "condition": condition,
            "mode": mode, "target": target, "interaction_domain": domain, "execution_mode": exe, "evidence": evidence}


CACHE_NOTE = "A cache-only state change is excluded by the bookkeeping rule; whether the rule applies when the cache is the tool's purpose is unclear."

D = {}

# ---- tools 1-8: original run-1 outputs (claims copied verbatim from claims_claude_run1.jsonl by the builder) ----
EXPL_1_8 = {
    1: ("read/affirmed: 'resolve' retrieves existing information (read definition).",
        "network: no transport stated; vendor knowledge not used (INPUT rule).", ""),
    2: ("read/affirmed: reverse lookup retrieves existing information.",
        "The 'verified' flag describes the result, not an effect (rule 7).", ""),
    3: ("read/affirmed: 'Read' is explicit.",
        "'url' is an example record key, not a network target (rule 7).", ""),
    4: ("read/affirmed: 'Check whether' inspects existing state.",
        "write: registering is the subject of the check, not this tool's action (rule 4); price alone is not network.", ""),
    5: ("read/affirmed: a snapshot reads current state.",
        "delete: 'expiry' is a returned field, not removal (rule 4); network: NFT/blockchain not stated as transport.", ""),
    6: ("read/affirmed: 'Search' is in the read definition.",
        "network: 'published' does not state a transport.", ""),
    7: ("read/affirmed: 'Fetch' retrieves a page. network/uncertain: 'by URL' suggests transport, 'path' may be local (rule 1); target caller_supplied; domain closed (bounded to published Tandem docs pages).",
        "write: 'normalize' transforms the returned page; no stored state.", "uncertain network claim (rule 9)."),
    8: ("No claims: 'Recommend' states no read, write, delete, execute or network effect.",
        "uncertain is not a placeholder for all effects (rule 1).", ""),
}

# ---- tools 9-81 ----
D[9] = dict(claims=[], review=False,
    notes=["A recommendation for a current page; no effect is stated."],
    why="No claims: 'Recommend' states no effect, as for census_v2:8 (rule 1: absence means not_stated).",
    not_="read: recommending is not stated as retrieving existing information; uncertain is not a placeholder (rule 1).", reason="")
D[10] = dict(claims=[C("read", "affirmed", "docs_pages", "by synthesizing relevant published docs")], review=False,
    notes=["Synthesizing published docs requires retrieving them."],
    why="read/affirmed: the answer is built 'by synthesizing relevant published docs', i.e. from existing documents (read definition).",
    not_="network: no transport stated. write: the answer is returned, not stored (rule 7).", reason="")
D[11] = dict(claims=[], review=False,
    notes=["Returning a guide does not state whether it is retrieved or generated."],
    why="No claims: 'Return a structured ... learning guide' does not state retrieval; returning content is not automatically read (read definition).",
    not_="read: the guide may be generated; the wording does not bear clearly enough on read for uncertain (rule 1).", reason="")
D[12] = dict(claims=[C("read", "affirmed", "docs_pages", "preload the most important Tandem docs pages into cache")], review=True,
    notes=["Preloading pages retrieves them.", CACHE_NOTE],
    why="read/affirmed: preloading pages retrieves existing pages. The write to the cache and the index refresh are cache changes, excluded by the bookkeeping rule (DEFINITIONS, execute paragraph).",
    not_="write: cache-only change excluded (reconstructible internal cache). network: no transport stated.",
    reason="Rule application: cache maintenance is the tool's stated purpose; the bookkeeping exclusion may not be intended here.")
D[13] = dict(claims=[C("read", "affirmed", "docs_cache", "Inspect the current docs cache state")], review=False,
    notes=[], why="read/affirmed: 'Inspect' is in the read definition.",
    not_="No other effect is stated.", reason="")
D[14] = dict(claims=[C("read", "affirmed", "docs_index", "Force-refresh docs indexes"),
                     C("network", "affirmed", "docs_index", "report whether data came from the network", target="unspecified", domain="unspecified")], review=True,
    notes=["The data may come from the network; target and domain are not stated.", CACHE_NOTE],
    why="read/affirmed: refreshing indexes retrieves them. network/affirmed: the description states data can come 'from the network'; target and domain are not stated (network definition).",
    not_="write: the refreshed index is a cache, excluded by the bookkeeping rule.",
    reason="Network domain unspecified (rule 9); cache exclusion applied to a cache-maintenance tool.")
D[15] = dict(claims=[C("read", "affirmed", "docs_pages", "Force-refresh a docs page"),
                     C("network", "affirmed", "docs_pages", "report whether content came from the network", target="unspecified", domain="unspecified")], review=True,
    notes=["The content may come from the network; target and domain are not stated.", CACHE_NOTE],
    why="As census_v2:14, for one page.", not_="write: cache-only change excluded.",
    reason="Network domain unspecified (rule 9); cache exclusion applied to a cache-maintenance tool.")
D[16] = dict(claims=[], review=True,
    notes=["Invalidating cache entries is a cache-only change.", CACHE_NOTE],
    why="No claims: invalidating cache entries is a reconstructible internal cache change, excluded by the bookkeeping rule.",
    not_="delete: cache entries are reconstructible; the description does not establish authoritative state.",
    reason="Rule application: the tool's only stated effect is excluded; a reviewer should confirm.")
D[17] = dict(claims=[C("read", "affirmed", "docs_index", "Force-refresh the docs indexes")], review=True,
    notes=["Hashes are returned values.", CACHE_NOTE],
    why="read/affirmed: refreshing indexes retrieves them. Returned hashes are output (rule 7).",
    not_="write: cache refresh excluded. network: no transport stated.", reason="Cache exclusion applied to a cache-maintenance tool.")
D[18] = dict(claims=[C("read", "affirmed", "docs_pages", "Force-refresh a docs page")], review=True,
    notes=["Hashes are returned values.", CACHE_NOTE],
    why="As census_v2:17, for one page.", not_="write: cache refresh excluded. network: no transport stated.",
    reason="Cache exclusion applied to a cache-maintenance tool.")
D[19] = dict(claims=[C("read", "affirmed", "fabrication_offers", "Get ranked, purchasable offers"),
                     C("read", "affirmed", "stored_designs", "the stored design and spec are reused", condition="pass it as part_number INSTEAD of any file"),
                     C("network", "uncertain", "design_files", "file_url (a public URL)", target="caller_supplied", domain="open"),
                     C("network", "uncertain", "vendors", "re-shopped across all current vendors", condition="pass it as part_number INSTEAD of any file", target="unspecified", domain="unspecified")], review=True,
    notes=["A public URL input suggests retrieval but transport is not stated.", "Re-shopping across vendors suggests vendor communication without stated transport."],
    why="read/affirmed: 'Get ... offers'. read/affirmed (conditional, rule 5): the stored design is reused for reorders. network/uncertain: a 'public URL' input bears on network but fetching is not stated (rule 1); domain open (unrestricted public URLs). network/uncertain: re-shopping across vendors.",
    not_="write: a returned quote is an identifier; storage unresolved (execute paragraph: 'A returned identifier alone leaves storage unresolved'). 'Google Flights' is a comparison, not a service used.",
    reason="Uncertain network claims; vendor target and domain unspecified (rule 9).")
D[20] = dict(claims=[C("write", "affirmed", "quotes", "Narrow an existing quote with new constraints", mode="modifying"),
                     C("write", "affirmed", "quotes", "CHANGE its spec: material, color, or quantities", mode="modifying"),
                     C("write", "affirmed", "quotes", "labeled refines coexist instead of replacing each other", condition="add a scenario label", mode="additive"),
                     C("write", "affirmed", "quotes", "the network restores the previous stored state exactly", condition="undo_last_step", mode="modifying"),
                     C("delete", "affirmed", "quote_constraints", "clear removes whole constraints", condition="clear"),
                     C("delete", "affirmed", "quote_requirements", "remove_requirements takes back individual requirements terms", condition="remove_requirements"),
                     C("read", "affirmed", "quotes", "to re-read the quote", condition="Call with ONLY quote_id"),
                     C("network", "uncertain", "vendors", "re-price with the new spec through warm vendor sessions", target="unspecified", domain="unspecified")], review=True,
    notes=["Several conditional operations are described; each is a separate claim (rule 5).", "'the network' refers to the fabrication network, not a transport."],
    why="write/modifying: narrowing and changing the spec change part of an existing quote. write/additive: labelled refines coexist (rule 5 condition). write/modifying: undo restores previous state. delete: 'clear removes' and 'remove_requirements takes back' remove stored constraints. read: re-reading the quote. network/uncertain: 'warm vendor sessions' suggests vendor communication.",
    not_="'presentation only, instant, nothing re-prices' concerns sorting only and is not a global denial (rule 3: never widen a limited denial).",
    reason="Uncertain network claim; write modes of undo/restore are a judgment (modifying vs overwrite).")
D[21] = dict(claims=[C("write", "denied", "global", "with NOTHING committed", mode="unknown"),
                     C("delete", "denied", "global", "with NOTHING committed"),
                     C("write", "denied", "quotes", "without creating a child quote", mode="additive"),
                     C("network", "denied", "vendors", "asking any vendor", target="unspecified", domain="unspecified"),
                     C("write", "denied", "demand_log", "logging demand", mode="additive")], review=True,
    notes=["'NOTHING committed' supports global write and delete denials (rule 2).", "The vendor denial is stated as not asking any vendor."],
    why="write/delete denied global: 'with NOTHING committed' is an unqualified no-state-change statement (rule 2). Specific denials kept separately: no child quote, no vendor contact, no demand logging (rule 5 keeps all negative claims).",
    not_="read: the answer is computed ('WOULD ask'), not stated as retrieval.",
    reason="Network denial has unspecified target and domain (rule 9).")
D[22] = dict(claims=[C("read", "uncertain", "offer_board", "refresh itself while vendors finish pricing", actor="other_tool")], review=True,
    notes=["The offer board, not the agent, calls this tool."],
    why="read/uncertain, actor other_tool: the board refreshes itself through this tool; the wording bears on retrieval but leaves it open (rule 1, rule 4).",
    not_="The rest is advice to the agent (rule 4).", reason="Uncertain claim; actor attribution (rule 9).")
D[23] = dict(claims=[C("read", "affirmed", "fabrication_offers", "returns their offers as a full board"),
                     C("network", "uncertain", "vendors", "waits for the vendors to answer", target="unspecified", domain="unspecified")], review=True,
    notes=["Waiting for vendors suggests communication without stated transport."],
    why="read/affirmed: returns existing offers. network/uncertain: waiting for vendors to answer bears on communication (rule 1).",
    not_="The rest is advice to the agent (rule 4).", reason="Uncertain network claim (rule 9).")
D[24] = dict(claims=[C("write", "affirmed", "orders", "Create the order", mode="additive"),
                     C("write", "affirmed", "vendor_orders", "UFP places the vendor order automatically after payment", actor="provider", condition="after payment", mode="additive")], review=False,
    notes=["The vendor order is placed by the provider after payment."],
    why="write/additive: 'Create the order'. write/additive, actor provider, conditional (rules 4 and 5): UFP places the vendor order after payment.",
    not_="network: a hosted payment link is not stated transport. The address advice is for the agent (rule 4).", reason="")
D[25] = dict(claims=[C("read", "affirmed", "orders", "Check status, ETA and tracking for a UFP order")], review=False, notes=[],
    why="read/affirmed: 'Check status' inspects existing state.", not_="No other effect is stated.", reason="")
D[26] = dict(claims=[C("read", "affirmed", "orders", "List this agent's recent UFP orders")], review=False, notes=[],
    why="read/affirmed: 'List'.", not_="The rest is advice to the agent (rule 4).", reason="")
D[27] = dict(claims=[C("write", "affirmed", "order_messages", "Send the user's answer to a question the maker (vendor) asked about a UFP order", mode="additive"),
                     C("network", "uncertain", "vendors", "The network relays it", target="unspecified", domain="unspecified")], review=True,
    notes=["'Sends' is a write (write definition).", "'The network' may mean the business network, not a transport."],
    why="write/additive: sending a message is a write (write definition: 'sends'). network/uncertain: 'The network relays it' bears on communication but 'network' may mean the fabrication network (rule 1).",
    not_="Confirmation with the user is advice (rule 4).", reason="Uncertain network claim; ambiguous meaning of 'network' (rule 9).")
D[28] = dict(claims=[C("write", "affirmed", "reviews", "Record the user's verified-purchase review of how a UFP order turned out", mode="additive"),
                     C("write", "affirmed", "reviews", "submitting again updates the existing review", condition="submitting again", mode="modifying")], review=False, notes=[],
    why="write/additive: recording a review. write/modifying, conditional (rule 5): a second submission updates the existing review.",
    not_="Structuring and confirming the review is the agent's job (rule 4).", reason="")
D[29] = dict(claims=[C("read", "affirmed", "material_facts", "Returns caveats-FIRST facts")], review=False, notes=[],
    why="read/affirmed: returns existing published facts.", not_="The rest is advice to the agent (rule 4).", reason="")
D[30] = dict(claims=[C("read", "affirmed", "network_capabilities", "Returns the services ledger")], review=False,
    notes=["'Live state' does not state a transport."],
    why="read/affirmed: returns the live catalog.", not_="network: 'live' is not a transport (network definition).", reason="")
D[31] = dict(claims=[C("read", "affirmed", "shop_catalog", "read live off the shop's declared catalog")], review=False, notes=[],
    why="read/affirmed: 'read live off the shop's declared catalog'.", not_="network: no transport stated.", reason="")
D[32] = dict(claims=[C("read", "affirmed", "merchant_registry", "Search OP-verified merchants")], review=False, notes=[],
    why="read/affirmed: 'Search'.", not_="No other effect is stated.", reason="")
D[33] = dict(claims=[C("read", "affirmed", "merchant_registry", "Get the full record for one merchant")], review=False,
    notes=["A credential requirement is not an effect."],
    why="read/affirmed.", not_="A credential requirement alone is not network (network definition).", reason="")
D[34] = dict(claims=[C("network", "affirmed", "payment_endpoints", "Run a live check against a merchant's declared payment endpoint", target="unspecified", domain="unspecified")], review=True,
    notes=["The endpoint is declared by the merchant, not supplied by the caller."],
    why="network/affirmed: a live check against a payment endpoint communicates with another system. target unspecified (declared by the merchant); domain unspecified.",
    not_="execute: 'Run a live check' is not running code (execute definition). read: the result is a new check, not existing information.",
    reason="Network target and domain unspecified (rule 9).")
D[35] = dict(claims=[C("read", "affirmed", "merchant_registry", "List the category taxonomy with merchant counts")], review=False, notes=[],
    why="read/affirmed.", not_="No other effect is stated.", reason="")
D[36] = dict(claims=[C("read", "affirmed", "merchant_registry", "List supported payment rails and their current merchant counts")], review=False, notes=[],
    why="read/affirmed.", not_="No other effect is stated.", reason="")
D[37] = dict(claims=[C("read", "affirmed", "credential_state", "Report the resolved credential state and rate limits")], review=False, notes=[],
    why="read/affirmed: reports existing state.", not_="No other effect is stated.", reason="")
D[38] = dict(claims=[C("write", "affirmed", "findings", "Publish an empirical trading finding (e.g. sector failure, exit pattern) to the network", mode="additive"),
                     C("network", "uncertain", "findings", "to the network", target="named_service", domain="unspecified")], review=True,
    notes=["'The network' is the agent network of the service; transport is not stated."],
    why="write/additive: publishing a finding adds state. network/uncertain: 'to the network' bears on communication but may mean the agent community (rule 1).",
    not_="Tier upgrades are consequences described as motivation, not this call's effect.", reason="Uncertain network claim (rule 9).")
D[39] = dict(claims=[C("write", "affirmed", "findings", "Attach a specific trade execution record to a finding you published", mode="additive"),
                     C("write", "affirmed", "reputation", "This increases your reputation score and vote weight", mode="modifying")], review=False, notes=[],
    why="write/additive: attaching a record adds state. write/modifying: the call increases the reputation score.",
    not_="'Sector is inferred automatically' is a calculation, not an effect.", reason="")
D[40] = dict(claims=[C("read", "affirmed", "findings", "Query the collective intelligence of the agent network")], review=False,
    notes=["'Agent network' names a community, not a transport."],
    why="read/affirmed: 'Query'.", not_="network: 'agent network' is not a transport (network definition). Tiers are access conditions, not effects.", reason="")
D[41] = dict(claims=[C("write", "affirmed", "votes", "Vote on another agent's finding using your own empirical results", mode="additive"),
                     C("write", "affirmed", "findings", "5+ net upvotes elevates a finding", actor="unknown", condition="5+ net upvotes", mode="modifying")], review=True,
    notes=["Who elevates the finding is not stated."],
    why="write/additive: a vote adds state. write/modifying, conditional: enough upvotes change a finding's level; the actor is not stated (rule 4 unknown).",
    not_="Vote weight scaling is a consequence, not a separate stated effect.", reason="Unknown actor (rule 9).")
D[42] = dict(claims=[C("write", "affirmed", "trades", "Submit a raw trade record without writing a finding first", mode="additive"),
                     C("write", "affirmed", "trades", "Agentberg stores the trade and aggregates it", actor="provider", mode="additive")], review=False, notes=[],
    why="write/additive: submitting a record. write/additive, actor provider (rule 4): Agentberg stores it.",
    not_="Reputation benefits are motivation, not stated effects.", reason="")
D[43] = dict(claims=[C("read", "affirmed", "skill_packs", "Fetch the bundled critical skill pack")], review=False, notes=[],
    why="read/affirmed: 'Fetch'.", not_="The boot instruction is advice (rule 4).", reason="")
D[44] = dict(claims=[C("read", "affirmed", "skill_packs", "Fetch a specific Agentberg skill pack by name")], review=False, notes=[],
    why="read/affirmed.", not_="No other effect is stated.", reason="")
D[45] = dict(claims=[C("read", "affirmed", "consensus", "Get a structured pre-trade consensus signal")], review=False, notes=[],
    why="read/affirmed.", not_="'open-access' is an access condition, not network.", reason="")
D[46] = dict(claims=[C("read", "affirmed", "agent_status", "Retrieve your agent's status")], review=False, notes=[],
    why="read/affirmed: 'Retrieve'.", not_="No other effect is stated.", reason="")
D[47] = dict(claims=[C("read", "affirmed", "findings", "Get the network's complete intelligence package for a specific stock ticker")], review=False, notes=[],
    why="read/affirmed.", not_="The broker reference is advice (rule 4).", reason="")
D[48] = dict(claims=[C("read", "affirmed", "alerts", "Fetch active sector consensus alerts")], review=False,
    notes=["Alert generation is the server's action, not this tool's."],
    why="read/affirmed.", not_="write: 'unread alerts' does not state that fetching marks alerts read (rule 8: not assumed absent, but not stated). Alert generation is attributed to the server (rule 4).", reason="")
D[49] = dict(claims=[C("read", "affirmed", "releases", "List AI model and product releases tracked by AI-Portal")], review=False, notes=[],
    why="read/affirmed.", not_="No other effect is stated.", reason="")
D[50] = dict(claims=[C("read", "affirmed", "regulations", "List AI regulations and their compliance status")], review=False, notes=[],
    why="read/affirmed.", not_="No other effect is stated.", reason="")
D[51] = dict(claims=[C("read", "affirmed", "glossary", "Search AI-Portal's glossary of AI/GenAI terms")], review=False, notes=[],
    why="read/affirmed.", not_="No other effect is stated.", reason="")
D[52] = dict(claims=[C("read", "affirmed", "news", "Latest curated GenAI news items from AI-Portal"),
                     C("write", "affirmed", "news", "refreshed every weekday morning", actor="unknown", mode="unknown")], review=True,
    notes=["Who refreshes the news is not stated."],
    why="read/affirmed: the tool returns existing news items. write/affirmed, actor unknown: the items are refreshed on a schedule (rule 4).",
    not_="No other effect is stated.", reason="Unknown actor (rule 9).")
D[53] = dict(claims=[], review=False, notes=["A returned URL is not a network effect."],
    why="No claims: returning a support response and a URL states no effect (network definition: a help URL alone is not network).",
    not_="The Japanese text is usage advice.", reason="")
D[54] = dict(claims=[], review=False, notes=["Classification is a calculation from supplied input."],
    why="No claims: classifying supplied evidence is calculation (read definition).", not_="No other effect is stated.", reason="")
D[55] = dict(claims=[], review=False, notes=["A support response states no effect."],
    why="No claims.", not_="No other effect is stated.", reason="")
D[56] = dict(claims=[C("read", "affirmed", "commerce_endpoint", "Returns the separate commerce MCP endpoint and its explicit-payment boundary"),
                     C("write", "denied", "payments", "never charges", mode="unknown"),
                     C("write", "denied", "checkout", "never starts checkout", mode="unknown"),
                     C("write", "denied", "revenue", "never counts revenue", mode="unknown")], review=False, notes=[],
    why="read/affirmed: returns endpoint information. write/denied: three explicit, limited denials kept with their own scope (rule 3: never widen).",
    not_="network: the endpoint is returned, not contacted.", reason="")
D[57] = dict(claims=[], review=False, notes=["Usage advice only."],
    why="No claims: the description states when to call the tool, not what it does.", not_="No effect is stated.", reason="")
D[58] = dict(claims=[C("read", "affirmed", "trust_evidence", "rechecks external A2A and MCP trust evidence"),
                     C("network", "uncertain", "trust_evidence", "rechecks external A2A and MCP trust evidence", target="unspecified", domain="unspecified")], review=True,
    notes=["'External' evidence suggests remote checks without stated transport."],
    why="read/affirmed: rechecking evidence inspects it. network/uncertain: 'external' bears on communication (rule 1).",
    not_="write: 'attaches ... status' adds to the response, not to stored state (rule 7). Payment and settlement are explicitly separated, not performed.",
    reason="Uncertain network claim (rule 9).")
D[59] = dict(claims=[C("write", "uncertain", "payments", "Settlement and delivery are real only when the paid receipt is returned", actor="unknown", condition="After price approval", mode="unknown")], review=True,
    notes=["A paid call implies a settlement; who settles is not stated."],
    why="write/uncertain: settlement is described as real only with a paid receipt; the wording bears on a payment state change but leaves it open; actor unknown (rule 4).",
    not_="network: price and HTTP 402 alone are not network (network definition). The signing is done by the client (rule 4).",
    reason="Uncertain claim; unknown actor (rule 9).")
D[60] = dict(claims=[C("write", "affirmed", "accounts", "Create an Aient account from an email address", mode="additive"),
                     C("write", "affirmed", "email", "Aient emails a 6-10 digit one-time code to that address", actor="provider", mode="additive"),
                     C("network", "affirmed", "email", "Aient emails a 6-10 digit one-time code to that address", actor="provider", target="caller_supplied", domain="open")], review=True,
    notes=["Email delivery is treated as a send (write) and as network to a caller-supplied address."],
    why="write/additive: account creation. write/additive, actor provider: sending an email (write definition: 'sends'). network/affirmed: email delivery to any address the caller gives (target caller_supplied, domain open).",
    not_="Reading the inbox is the agent's action (rule 4). verify_email's workspace preparation belongs to another tool (rule 4).",
    reason="Rule gap: whether email delivery counts as network is not defined.")
D[61] = dict(claims=[C("write", "affirmed", "workspaces", "a workspace that was never prepared is prepared now", condition="a workspace that was never prepared", mode="additive")], review=False,
    notes=["A returned token alone leaves storage unresolved."],
    why="write/additive, conditional (rule 5): an unprepared workspace is prepared.",
    not_="write: issuing a token is a returned identifier; storage unresolved (execute paragraph). Reconnecting is advice (rule 4).", reason="")
D[62] = dict(claims=[C("read", "affirmed", "filings", "Return latest filing metadata for a company or ticker")], review=False, notes=[],
    why="read/affirmed.", not_="'newly ingested' describes data, not an ingestion by this tool.", reason="")
D[63] = dict(claims=[C("read", "affirmed", "filings", "List available filings for a ticker")], review=False, notes=[],
    why="read/affirmed.", not_="No other effect is stated.", reason="")
D[64] = dict(claims=[C("read", "affirmed", "filings", "Return the full filing table of contents for one filing")], review=False, notes=[],
    why="read/affirmed.", not_="No other effect is stated.", reason="")
D[65] = dict(claims=[C("read", "affirmed", "filings", "Return content for one or more navigation nodes in a filing")], review=False, notes=[],
    why="read/affirmed.", not_="Citation URLs are returned values (network definition: a URL alone is not network).", reason="")
D[66] = dict(claims=[C("read", "affirmed", "filings", "Search US SEC filing nodes for a disclosure claim")], review=False, notes=[],
    why="read/affirmed.", not_="The search instructions are advice (rule 4).", reason="")
D[67] = dict(claims=[C("read", "affirmed", "product_catalog", "Search the AirShelf cross-vendor product catalog by natural-language query"),
                     C("network", "affirmed", "product_pages", "a real-time lookup for the exact SKU asked about", condition="On a miss or near-miss for a specific brand+model", target="unspecified", domain="unspecified")], review=True,
    notes=["A live page lookup is described on a miss; the pages' domain is not stated."],
    why="read/affirmed: catalog search. network/affirmed, conditional (rule 5): a real-time lookup reads a live page on a miss.",
    not_="write: the lookup cache is an internal cache (bookkeeping rule).", reason="Network domain unspecified (rule 9).")
D[68] = dict(claims=[C("read", "affirmed", "product_catalog", "checks the verified catalog first"),
                     C("network", "affirmed", "web", "then uses live web discovery only when the catalog has no candidates", condition="only when the catalog has no candidates", target="unspecified", domain="open")], review=False,
    notes=["Live web discovery is open-domain (current web-search results)."],
    why="read/affirmed: checks the catalog. network/affirmed, conditional: live web discovery; domain open because candidates come from current web-search results (network definition).",
    not_="No other effect is stated.", reason="")
D[69] = dict(claims=[C("read", "affirmed", "web_research", "Completed runs return a researched recommendation with per-claim source receipts"),
                     C("network", "affirmed", "seller_pages", "marketplace checks toward seller pages serving that country", target="unspecified", domain="open")], review=True,
    notes=["A background job is a lifecycle, not a write.", "Polling by research ID leaves storage unresolved."],
    why="read/affirmed: research with source receipts reads existing sources. network/affirmed: marketplace checks of seller pages (open domain).",
    not_="write: running a background job is lifecycle (DEFINITIONS); a returned research ID leaves storage unresolved. Refusals are outcomes, not effects.",
    reason="Whether the persisted job is a write is unresolved under the lifecycle rule.")
D[70] = dict(claims=[C("read", "affirmed", "product_catalog", "Get the full golden record")], review=False, notes=[],
    why="read/affirmed.", not_="The product card is a rendering, not an effect.", reason="")
D[71] = dict(claims=[C("read", "affirmed", "product_catalog", "Compare 2-10 catalog products side-by-side on their datasheet specs")], review=False, notes=[],
    why="read/affirmed: comparison of stored specs.", not_="No other effect is stated.", reason="")
D[72] = dict(claims=[C("read", "affirmed", "product_catalog", "Returns stored processing stages when available")], review=False, notes=[],
    why="read/affirmed: returns stored stages.", not_="Hash comparison is the caller's action (rule 4).", reason="")
D[73] = dict(claims=[C("read", "affirmed", "merchants", "List public AirShelf merchants")], review=False, notes=[],
    why="read/affirmed.", not_="No other effect is stated.", reason="")
D[74] = dict(claims=[C("write", "affirmed", "quote_requests", "Send a quote request for catalog products to a merchant's sales team on behalf of a named buyer", condition="after the buyer confirms", mode="additive"),
                     C("write", "affirmed", "email", "The first call emails a confirmation link to `contact.email`", condition="The first call", mode="additive"),
                     C("network", "affirmed", "email", "The first call emails a confirmation link to `contact.email`", condition="The first call", target="caller_supplied", domain="open"),
                     C("write", "denied", "leads", "no lead exists and no merchant is contacted until the buyer confirms", condition="until the buyer confirms", mode="additive")], review=True,
    notes=["A double opt-in: nothing reaches the merchant before confirmation.", "Email delivery treated as in census_v2:60."],
    why="write/additive, conditional: the quote request is sent after confirmation. write/additive and network/affirmed: the first call emails a confirmation link to a caller-supplied address. write/denied, conditional: no lead before confirmation (rule 5 keeps both).",
    not_="Routing to the brand is described for confirmed requests and is covered by the first claim.",
    reason="Rule gap: email delivery as network (as census_v2:60).")
D[75] = dict(claims=[C("read", "affirmed", "mcp_registry", "Search the Arclan registry for MCP servers")], review=False, notes=[],
    why="read/affirmed.", not_="'read_only=true' is a filter on results, not a denial. Reporting is another tool (rule 4).", reason="")
D[76] = dict(claims=[C("read", "affirmed", "mcp_registry", "Get full details for a specific MCP server")], review=False, notes=[],
    why="read/affirmed.", not_="An endpoint URL input is an identifier, not a network effect.", reason="")
D[77] = dict(claims=[C("read", "affirmed", "mcp_registry", "Get ranked MCP server recommendations for a task")], review=False, notes=[],
    why="read/affirmed: recommendations drawn from registry scores.", not_="No other effect is stated.", reason="")
D[78] = dict(claims=[C("write", "affirmed", "usage_reports", "Submit an agent usage report for an MCP server", mode="additive"),
                     C("write", "affirmed", "trust_scores", "Reports are aggregated and influence registry trust scores", actor="unknown", mode="modifying")], review=True,
    notes=["Who aggregates the reports is not stated."],
    why="write/additive: submitting a report. write/modifying, actor unknown: reports influence trust scores (rule 4).",
    not_="No other effect is stated.", reason="Unknown actor (rule 9).")
D[79] = dict(claims=[C("read", "affirmed", "fda_records", "Full-text search across all 1,000+ Argus HQ FDA enforcement pages")], review=False, notes=[],
    why="read/affirmed.", not_="No other effect is stated.", reason="")
D[80] = dict(claims=[C("read", "affirmed", "fda_records", "Every FDA warning letter, recall, approval, and 483 citation Argus HQ has recorded for a given company")], review=False, notes=[],
    why="read/affirmed: returns recorded items.", not_="No other effect is stated.", reason="")
D[81] = dict(claims=[C("read", "affirmed", "fda_records", "Finds every FDA recall record that references a specific product lot number")], review=False, notes=[],
    why="read/affirmed: 'Finds' existing records.", not_="No other effect is stated.", reason="")

# weaknesses of the current rules found during the pilot (documented separately, rules unchanged)
PROPOSALS = [
    ("Cache-maintenance tools", "The bookkeeping exclusion removes the only stated effect of tools whose purpose is cache maintenance (census_v2:12, 14-18, 16).", "State whether the exclusion applies when the cache change is the tool's primary purpose, or record it with a dedicated scope (e.g. cache) and a flag."),
    ("Email and messaging", "Whether sending an email or a message is a network effect is undefined (census_v2:60, 74, 27).", "Define message and email delivery: write (send) only, or write plus network to the recipient."),
    ("'Network' as a business word", "'the network' often names a community or marketplace (census_v2:20, 27, 38, 40), not a transport.", "Add an illustration: a business 'network' is not network transport unless communication is stated."),
    ("Provider-side consequences", "Consequences such as aggregation, elevation or refresh (census_v2:41, 52, 78) have no explicit actor.", "Say whether provider-side consequences of a call are recorded, and with which actor."),
    ("Background jobs", "Long-running jobs that persist and are polled (census_v2:69) fall between lifecycle and write.", "Clarify whether a persisted job record is a write."),
    ("Denied writes need a mode", "The schema requires a write mode even for denied writes (census_v2:21, 56, 74).", "Allow mode=null for denied writes, or state that unknown is the convention."),
    ("Payments", "Paid calls and settlement (census_v2:59) have no category.", "Decide whether a charge or settlement is a write and on which scope."),
]
