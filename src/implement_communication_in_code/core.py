"""Trust-boundary validation and deterministic planner-to-executor flow."""
from .contract import AgentMessage, Acknowledgment, DeliveryRecord, MessageStatus
from .policy import CommunicationPolicy
from .state import CommunicationState
from .recovery import recover_timeout


class DeterministicTransport:
    """Test double: can deliberately drop an acknowledgment after acceptance."""
    def __init__(self, drop_first_ack: bool = False):
        self.drop_first_ack = drop_first_ack
        self.send_count = 0

    def deliver(self, ack: Acknowledgment) -> Acknowledgment | None:
        self.send_count += 1
        if self.drop_first_ack and self.send_count == 1:
            return None
        return ack


class CommunicationService:
    """Receiver trust boundary: validate before any protected task side effect."""
    def __init__(self, policy: CommunicationPolicy | None = None,
                 state: CommunicationState | None = None, now: int = 1000):
        self.policy = policy or CommunicationPolicy()
        self.state = state or CommunicationState()
        self.now = now

    def receive(self, message: AgentMessage) -> Acknowledgment:
        evidence_id = f"EV-{message.correlation_id}-RECEIVE"
        errors = message.validate_shape()
        if errors:
            return Acknowledgment(message.message_id, message.correlation_id,
                                  MessageStatus.REJECTED, self.policy.receiver,
                                  evidence_id, ",".join(errors))
        if not self.policy.authorize(message.sender, message.recipient, message.scope):
            return Acknowledgment(message.message_id, message.correlation_id,
                                  MessageStatus.DENIED, self.policy.receiver,
                                  evidence_id, "authorization")
        if message.created_at > self.now or self.now - message.created_at > self.policy.max_age_seconds or self.now >= message.expires_at:
            return Acknowledgment(message.message_id, message.correlation_id,
                                  MessageStatus.REJECTED, self.policy.receiver,
                                  evidence_id, "stale_or_not_yet_valid")
        if message.budget_units > self.policy.max_budget_units:
            return Acknowledgment(message.message_id, message.correlation_id,
                                  MessageStatus.BLOCKED, self.policy.receiver,
                                  evidence_id, "budget_exceeded")
        if message.message_id in self.state.seen_message_ids:
            original = self.state.acknowledgments.get(message.message_id)
            if original:
                return Acknowledgment(original.message_id, original.correlation_id,
                                      original.status, original.receiver, original.evidence_id,
                                      original.reason, replayed=True)
            return Acknowledgment(message.message_id, message.correlation_id,
                                  MessageStatus.DUPLICATE, self.policy.receiver,
                                  evidence_id, "message_already_seen", replayed=True)

        # Commit idempotency key before task execution; no protected operation occurs above.
        self.state.seen_message_ids.add(message.message_id)
        self.state.task_execution_count[message.message_id] = 1
        ack = Acknowledgment(message.message_id, message.correlation_id,
                             MessageStatus.ACKNOWLEDGED, self.policy.receiver,
                             evidence_id, "accepted_once")
        record = DeliveryRecord(message.message_id, message.correlation_id,
                                MessageStatus.ACKNOWLEDGED, evidence_id,
                                task_executions=1, ack=ack)
        self.state.record_terminal(record)
        self.state.acknowledgments[message.message_id] = ack
        return ack

    def send_with_timeout_recovery(self, message: AgentMessage,
                                   transport: DeterministicTransport) -> Acknowledgment:
        ack = self.receive(message)
        delivered = transport.deliver(ack)
        if delivered is not None:
            return delivered
        # Retry the exact same message ID. Receiver returns stored result, not a second execution.
        retry_ack = self.receive(message)
        delivered_retry = transport.deliver(retry_ack)
        if delivered_retry is not None:
            return delivered_retry
        return recover_timeout(self.state, message.message_id, message.correlation_id, self.policy.receiver)
