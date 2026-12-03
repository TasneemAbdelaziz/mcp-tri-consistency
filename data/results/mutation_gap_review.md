# Manual review of the 8 handlers that instantiate a same-module class (Python)

Gap found by mutation testing: the Python detector does not resolve methods of classes defined in the
handler's own module. `scripts/mutation_gap_check.py` found 8 of 958 annotated Python handlers in the
oracle repositories that instantiate such a class. Each class was read by hand (3 Dec 2026).

| repo | tool | class | kind | methods | effect missed |
|---|---|---|---|---|---|
| JuhongPark/mcp-server-pronunciation | retry | NextAction | Pydantic model | none | no |
| JuhongPark/mcp-server-pronunciation | assess | NextAction | Pydantic model | none | no |
| Mohanrajp05/Trading-Agent- | analyze_ticker_sentiment | SentimentResult, TickerInput | Pydantic models | a field validator (`str.upper`) | no |
| dataiku/dataiku-headless | start_cobuild_conversation | _Conversation | dataclass (in-memory record) | none | no |
| dataiku/dataiku-headless | run_recipe | _RecipeExecutionPrecondition | exception (ValueError) | none | no |
| dwvwdv/Driftread | set_discovery_enabled | ReviewToolError | exception (ValueError) | `__init__` (super call) | no |
| jfboisvenue/pd-mcp-server | pd_init | InitInput | Pydantic model | none | no |
| johnzfitch/pyghidra-lite | load | ProgressTracker | dataclass (in-memory progress, lock) | update, get | no |

Result: 0 of 8 handlers have an effect hidden behind the gap. All classes are data models, exceptions
or in-memory state. The detector's findings for these tools are unchanged by the gap.
