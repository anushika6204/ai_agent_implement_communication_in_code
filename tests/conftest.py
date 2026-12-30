import pytest
from implement_communication_in_code.contract import AgentMessage

@pytest.fixture
def valid_message():
    return AgentMessage(
        message_id="MSG-001", correlation_id="CORR-001", sender="planner",
        recipient="executor", scope="task:execute", created_at=995,
        expires_at=1050, payload={"task": "classify synthetic sample"},
        budget_units=1, provenance_id="FIXTURE-001"
    )
