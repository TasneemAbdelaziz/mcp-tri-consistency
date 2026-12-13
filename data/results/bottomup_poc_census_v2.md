# Unresolved-call census v2 (13 December 2026, exploratory, Python, 29 repositories)

Census v1 mixed class constructors into the re-export bucket and counted calls such as `asyncio.Semaphore(f())` as callbacks. v2 follows re-exports through the repository import tables, separates constructors (CapWords or a repository class), counts a callback only when a known higher-order wrapper receives a callable (`asyncio.to_thread`, `functools.partial`, `run_in_executor`, `submit`, `threading.Thread(target=)` ...), and records exact expression locations (line, column, end line, end column).

Reachable functions: 3697.

| reason | calls |
|---|---|
| container or string method | 5900 |
| builtin | 5417 |
| library call (resolved, not a sink) | 2073 |
| receiver: closure or global variable | 1666 |
| receiver: unknown local object | 1306 |
| constructor of a class | 921 |
| receiver: untyped parameter | 234 |
| receiver: from a subscript or .get() | 208 |
| callable parameter or variable | 98 |
| callback through a known wrapper | 81 |
| receiver: unknown expression | 36 |
| re-export, followable to a repository function | 24 |
| repository name, not followable | 14 |
| registry dispatch (subscript or getattr) | 11 |
| unresolved name | 7 |

Known limitation: a name bound by `with ... as x` or `async with ... as x` is not in the assignment table, so calls on it count as "receiver: closure or global variable" (for example `conn.execute` in beatos). Buckets are syntactic: a gap is a call the detector cannot follow, not a missed effect.

Effect of the correction: genuine followable re-exports 24 (v1 bucket: 593), callbacks through known wrappers 81 (v1: 110), registry dispatch 11.
