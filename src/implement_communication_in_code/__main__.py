"""Run the deterministic demonstration: python -m implement_communication_in_code."""
import json
from .contract import AgentMessage
from .core import CommunicationService, DeterministicTransport
from .evidence import measurement
from .state import CommunicationState

def main():
    message = AgentMessage(
        message_id="MSG-001", correlation_id="CORR-001", sender="planner",
        recipient="executor", scope="task:execute", created_at=995,
        expires_at=1050, payload={"task": "classify synthetic sample"},
        budget_units=1, provenance_id="FIXTURE-001"
    )
    state = CommunicationState()
    service = CommunicationService(state=state, now=1000)
    normal = service.receive(message)
    timeout_state = CommunicationState()
    timeout_service = CommunicationService(state=timeout_state, now=1000)
    timeout_result = timeout_service.send_with_timeout_recovery(
        message, DeterministicTransport(drop_first_ack=True)
    )
    print(json.dumps({
        "normal_path": {"status": normal.status.value, "correlation_id": normal.correlation_id},
        "timeout_retry_path": {"status": timeout_result.status.value,
                               "correlation_id": timeout_result.correlation_id,
                               "replayed": timeout_result.replayed},
        "measurements": measurement(timeout_state),
        "state_snapshot": timeout_state.snapshot()
    }, indent=2))

if __name__ == "__main__":
    main()
