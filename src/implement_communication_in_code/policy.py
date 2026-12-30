"""Application-enforced sender, recipient, scope and resource policy."""
from dataclasses import dataclass


@dataclass(frozen=True)
class CommunicationPolicy:
    receiver: str = "executor"
    allowed_senders: frozenset[str] = frozenset({"planner"})
    allowed_scopes: frozenset[str] = frozenset({"task:execute"})
    max_age_seconds: int = 60
    max_budget_units: int = 3
    max_attempts: int = 2
    max_steps: int = 2
    max_output_chars: int = 2000

    def authorize(self, sender: str, recipient: str, scope: str) -> bool:
        return (
            sender in self.allowed_senders
            and recipient == self.receiver
            and scope in self.allowed_scopes
        )
