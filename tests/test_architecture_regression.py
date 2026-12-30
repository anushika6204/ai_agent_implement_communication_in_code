"""Regression: arrival alone must never authorize a protected task operation."""
from dataclasses import replace
from implement_communication_in_code.contract import MessageStatus
from implement_communication_in_code.core import CommunicationService

def test_rejected_message_never_executes(valid_message):
    service = CommunicationService()
    for altered in (
        replace(valid_message, sender="unknown"),
        replace(valid_message, scope="unapproved"),
        replace(valid_message, budget_units=999),
        replace(valid_message, payload={}),
    ):
        assert service.receive(altered).status in {
            MessageStatus.DENIED, MessageStatus.BLOCKED, MessageStatus.REJECTED
        }
    assert service.state.task_execution_count == {}
