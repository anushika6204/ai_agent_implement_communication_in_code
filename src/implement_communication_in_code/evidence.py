"""Redacted, synthetic evidence helpers."""
from dataclasses import asdict
from .contract import Acknowledgment


def acknowledgment_record(ack: Acknowledgment) -> dict:
    return {
        "message_id": ack.message_id,
        "correlation_id": ack.correlation_id,
        "status": ack.status.value,
        "receiver": ack.receiver,
        "evidence_id": ack.evidence_id,
        "reason": ack.reason,
        "replayed": ack.replayed,
    }


def measurement(state) -> dict:
    records = list(state.records.values())
    return {
        "messages_seen": len(state.seen_message_ids),
        "delivery_records": len(records),
        "task_executions": sum(state.task_execution_count.values()),
        "terminal_status_counts": {
            status.value: sum(r.status == status for r in records)
            for status in __import__("implement_communication_in_code.contract", fromlist=["MessageStatus"]).MessageStatus
            if any(r.status == status for r in records)
        },
        "synthetic_cost_units": sum(r.task_executions for r in records),
    }
