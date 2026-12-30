# Architecture review

## Boundary and authority
The named boundary is `CommunicationService.receive()`. It treats inbound messages as untrusted data and checks contract, authorization, freshness, budget and idempotency before recording an accepted operation.

## Proposal versus verified result
The planner's payload is a proposal/request. The receiver acknowledgment is a separate protocol result with receiver identity, correlation ID and evidence ID. Neither generated content nor the sender's claim proves execution independently; in this deterministic demo, state and tests are the reviewable evidence.

## Wrong model, tool, message or state
Malformed messages are rejected; unauthorized messages denied; over-budget messages blocked; unknown recovery state unresolved. This implementation has no model or live tool provider. State is in-memory, so restart and distributed concurrency remain residual risks.

## Evidence sufficiency
Useful evidence includes the message/correlation IDs, receiver, status, evidence ID, redacted reason, state snapshot, test output and independent assertions. A planner-generated statement such as “task completed” without receiver state or independent evidence is insufficient.

## Improvement
Acknowledgments are cached by message ID and replayed on duplicate delivery. This prevents a lost acknowledgment from triggering a second accepted execution in this single-process deterministic model.

## Assumptions and residual risk
The clock is supplied by the application; identity is represented by a sender string; state is process-local; budget is a synthetic integer; task execution is represented by a counter. There is no cryptographic authentication, persistence, transaction, distributed lock, or live network. These are explicit non-production limitations.
