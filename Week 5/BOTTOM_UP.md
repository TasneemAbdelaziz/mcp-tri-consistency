# Bottom-up effect propagation for Python

Run these commands from the repository root with the detector dependencies installed.

    python "Week 5/test_bottom_up.py"
    python "Week 5/bottom_up.py" path/to/server

The CLI emits one JSON record per registered tool. The experimental analyzer reuses the checked-out Python detector for sink classification, call resolution, tool discovery and annotation rules. Each function starts with direct effects. A queue propagates new evidence to callers until no summary changes. Each caller retains a shortest witness for each distinct effect. Recursive calls terminate because duplicate evidence does not re-enter the queue.

## Controlled comparison

The same four test methods passed with the Menna detector at 2197582 and the Python detector at 30becd8. Each depth fixture puts a file write behind a read-only entry point. Depth zero places the write in the handler.

| Helper calls | Baseline k=3 | Bottom-up |
|---|---:|---:|
| 0–3 | 4/4 | 4/4 |
| 4–8 | 0/5 | 5/5 |

Additional tests cover a recursive cycle with two paths to a write, an unreachable write beside a cycle, and a cross-module helper. These synthetic checks isolate propagation. They do not estimate field accuracy. Unresolved calls, missing sinks and remote service semantics still limit coverage. TypeScript evaluation and a paired real-sample comparison remain open.
