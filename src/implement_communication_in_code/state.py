"""In-memory deterministic state; replace with durable storage for production."""
from dataclasses import dataclass, field
from .contract import Acknowledgment, DeliveryRecord, MessageStatus


@dataclass
class CommunicationState:
    seen_message_ids: set[str] = field(default_factory=set)
    records: dict[str, DeliveryRecord] = field(default_factory=dict)
    acknowledgments: dict[str, Acknowledgment] = field(default_factory=dict)
    task_execution_count: dict[str, int] = field(default_factory=dict)

    def record_terminal(self, record: DeliveryRecord) -> None:
        self.records[record.message_id] = record

    def snapshot(self) -> dict:
        return {
            "seen_message_ids": sorted(self.seen_message_ids),
            "records": {
                key: {
                    "correlation_id": value.correlation_id,
                    "status": value.status.value,
                    "evidence_id": value.evidence_id,
                    "reason": value.reason,
                    "attempts": value.attempts,
                    "task_executions": value.task_executions,
                } for key, value in sorted(self.records.items())
            },
            "task_execution_count": dict(sorted(self.task_execution_count.items())),
        }
