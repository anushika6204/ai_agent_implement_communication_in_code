# Bounded execution controls

| Dimension in assessment | Implemented control | Scope |
|---|---|---|
| Steps | Deterministic flow has one receive step and at most one retry step | Enforced by fixed flow |
| Retries / attempts | One retry after the first dropped acknowledgment; policy declares `max_attempts=2` | Enforced by flow shape |
| Tool calls | No external tools are called | Zero external calls |
| Output | No generated model output; fixture task string is schema-validated | Output generation is not in scope |
| Time | Message creation, expiry and maximum age are checked | Enforced by receiver |
| Cost | `budget_units` checked against `max_budget_units`; synthetic execution count reported | Synthetic units only, not currency |
| Plan revisions | No autonomous planner or plan-revision loop exists | Not applicable to deterministic message receiver |

The assessment asks to cap plan revisions, tool calls, output, time and cost. This project has no planner loop, live tool provider, generated output, or monetary provider cost; these dimensions are therefore absent rather than simulated as if they were real. The finite flow, freshness check and synthetic budget are enforced.
