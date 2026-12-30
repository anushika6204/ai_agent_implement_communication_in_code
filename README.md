# Implement Communication in Code

A deterministic Python implementation of reliable, scoped communication between a planner and an executor. It implements the assessment scenario: a typed task message is validated, acknowledged, and safely retried after an acknowledgment timeout without executing the task twice.

## Scope

Included: typed message and acknowledgment contracts; sender/recipient/scope authorization; schema, freshness, budget and idempotency checks; explicit statuses; deterministic timeout simulation; replay-safe recovery; synthetic traces, measurements and tests.

Not included: live LLMs, external APIs, queues, databases, production authentication, real task execution, or real personal data. These are intentionally excluded because the assessment asks for deterministic code first and says live credentials are optional.

## Requirements and setup

- Python 3.11+
- Git
- pytest (pinned in `pyproject.toml`)

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal and activate again.

## Run the project

```powershell
python -m implement_communication_in_code
```

The command prints JSON with the normal acknowledgment path, timeout/retry path, correlation IDs, measurements, and a state snapshot.

## Run tests

```powershell
python -m pytest
```

Expected: all tests pass. Test groups:
- `tests/contract/`: required fields and payload contract
- `tests/primary/`: normal delivery and timeout retry idempotency
- `tests/boundary/`: unauthorized sender, wrong recipient/scope, stale/future, budget, duplicate, correlation mismatch
- `tests/recovery/`: unresolved and replay-safe recovery
- `tests/test_architecture_regression.py`: rejected messages never execute

## Architecture and trust boundary

`CommunicationService.receive()` in `src/implement_communication_in_code/core.py` is the trust boundary. A message is data, not authority. Before the idempotency key is committed or any task side effect is represented, it checks:
1. required fields and exact payload schema (`AgentMessage.validate_shape`)
2. sender, recipient and scope (`CommunicationPolicy.authorize`)
3. freshness and expiry
4. budget ceiling
5. message ID replay/idempotency

Only a message passing all checks is recorded as seen and counted as one accepted task execution. A duplicate returns the stored acknowledgment. The task execution counter is a deterministic stand-in for a protected operation, not a real external side effect.

## Invariants

- **I1 — Authorization:** no task execution for an unauthorized sender, recipient, or scope.
- **I2 — Contract:** malformed, stale, future-dated, or over-budget messages cannot execute.
- **I3 — At-most-once acceptance:** one message ID produces at most one task execution, including acknowledgment retry.
- **I4 — Correlation:** every acknowledgment and recovery outcome retains the request correlation ID.
- **I5 — No self-confirmation:** generated message content is not independent proof; acknowledgment evidence is a separate record ID, and tests independently assert state.

## Failure modes and terminal outcomes

| Failure | Status | Owner / recovery |
|---|---|---|
| Unauthorized sender, recipient, or scope | `denied` | Receiver policy owner; correct identity/scope and resend as a new authorized message |
| Malformed contract | `rejected` | Planner; correct schema |
| Stale, expired, or future message | `rejected` | Planner; issue a fresh message |
| Budget exceeded | `blocked` | Policy owner; review budget, do not silently bypass |
| Replayed message ID | Original acknowledgment replayed | Receiver; no second execution |
| No record during recovery | `unresolved` | Operator/planner; inspect durable delivery evidence |
| Acknowledgment lost after acceptance | Original acknowledgment replayed | Transport/receiver; retry same ID only |

`partial`, `failed`, and `timed_out` are explicit statuses in the contract for extension and reporting. This deterministic demo resolves its first simulated lost acknowledgment by replaying the stored acknowledgment; it does not claim to model every network failure.

## Critical review

**Tempting but unsafe design:** execute the task before validating sender and scope, or treat every retry as a new task. This turns message delivery into implicit authority and allows unauthorized actions or duplicate side effects.

**Trade-off:** an in-memory idempotency ledger makes the example deterministic and easy to reproduce, but it is lost on process restart and is not safe across multiple workers. A production implementation needs an atomic, durable uniqueness constraint keyed by message ID and transactional coupling to the protected operation/outbox.

**Improvement implemented:** the receiver stores the acknowledgment against the message ID and returns that exact outcome on replay. The regression test verifies rejected messages cannot increment the execution counter.

**Residual risks:** no cryptographic sender identity, durable storage, distributed locking, clock synchronization, network transport, or true transactional side-effect boundary. Synthetic time and budget units are illustrative. Do not use this in production without those controls.

## Privacy, provenance and bounded execution

Only synthetic task text is used. The trace contains IDs, statuses, reasons and counters; it does not log secrets or personal data. Provenance IDs and correlation IDs connect the request to its evidence. The policy declares maximum age, budget, attempts, steps and output length; this small deterministic flow uses one task execution and at most one retry. The current implementation does not calculate monetary cost or wall-clock latency because no live provider is called.

## Evidence

- `traces/normal_path.json`
- `traces/timeout_retry.json`
- `traces/rejected_unauthorized.json`
- `traces/state_snapshot.json`
- `reports/test_matrix.md`
- `reports/defect_record.md`
- `reports/architecture_review.md`
- `reports/test_output.txt`

All evidence is synthetic and redacted.

## Concept map

Planner → typed `AgentMessage` → receiver trust boundary → policy/contract/freshness/budget checks → idempotency ledger → acknowledgment → transport → retry/recovery.

The trust boundary is `CommunicationService.receive`. The executor is represented by an execution counter; no external tool or consequential action is invoked.
