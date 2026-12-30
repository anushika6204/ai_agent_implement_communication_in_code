"""Explicit timeout recovery without re-executing a previously accepted task."""
from .contract import Acknowledgment, DeliveryRecord, MessageStatus
from .state import CommunicationState


def recover_timeout(state: CommunicationState, message_id: str, correlation_id: str, receiver: str) -> Acknowledgment:
    record = state.records.get(message_id)
    if record is None:
        return Acknowledgment(message_id, correlation_id, MessageStatus.UNRESOLVED, receiver,
                              f"EV-{correlation_id}-RECOVERY", "no_prior_delivery_record")
    if record.correlation_id != correlation_id:
        return Acknowledgment(message_id, correlation_id, MessageStatus.DENIED, receiver,
                              f"EV-{correlation_id}-RECOVERY", "correlation_mismatch")
    # Return the original outcome; never execute the payload during recovery.
    if record.ack is not None:
        return Acknowledgment(record.ack.message_id, record.ack.correlation_id,
                              record.ack.status, record.ack.receiver,
                              record.ack.evidence_id, record.ack.reason, replayed=True)
    return Acknowledgment(message_id, correlation_id, MessageStatus.UNRESOLVED, receiver,
                          f"EV-{correlation_id}-RECOVERY", "outcome_not_confirmed")
