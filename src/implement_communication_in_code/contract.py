"""Typed communication contracts and explicit terminal statuses."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping


class MessageStatus(str, Enum):
    ACKNOWLEDGED = "acknowledged"
    COMPLETED = "completed"
    DENIED = "denied"
    REJECTED = "rejected"
    DUPLICATE = "duplicate"
    BLOCKED = "blocked"
    FAILED = "failed"
    PARTIAL = "partial"
    UNRESOLVED = "unresolved"
    TIMED_OUT = "timed_out"


@dataclass(frozen=True)
class AgentMessage:
    message_id: str
    correlation_id: str
    sender: str
    recipient: str
    scope: str
    created_at: int
    expires_at: int
    payload: Mapping[str, Any]
    budget_units: int = 1
    provenance_id: str = "synthetic-fixture"

    def validate_shape(self) -> list[str]:
        errors: list[str] = []
        for name in ("message_id", "correlation_id", "sender", "recipient", "scope", "provenance_id"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name).strip():
                errors.append(f"{name}_required")
        if not isinstance(self.payload, Mapping) or not self.payload:
            errors.append("payload_required")
        elif set(self.payload) != {"task"} or not isinstance(self.payload.get("task"), str) or not self.payload["task"].strip():
            errors.append("payload_schema_invalid")
        if not isinstance(self.created_at, int) or not isinstance(self.expires_at, int):
            errors.append("timestamps_must_be_integers")
        elif self.expires_at <= self.created_at:
            errors.append("expiry_must_follow_creation")
        if not isinstance(self.budget_units, int) or self.budget_units < 1:
            errors.append("budget_units_invalid")
        return errors


@dataclass(frozen=True)
class Acknowledgment:
    message_id: str
    correlation_id: str
    status: MessageStatus
    receiver: str
    evidence_id: str
    reason: str | None = None
    replayed: bool = False


@dataclass
class DeliveryRecord:
    message_id: str
    correlation_id: str
    status: MessageStatus
    evidence_id: str
    reason: str | None = None
    attempts: int = 1
    task_executions: int = 0
    ack: Acknowledgment | None = None
