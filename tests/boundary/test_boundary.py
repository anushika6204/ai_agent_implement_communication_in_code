from dataclasses import replace
from implement_communication_in_code.contract import MessageStatus
from implement_communication_in_code.core import CommunicationService

def test_unauthorized_sender_denied_without_execution(valid_message):
    service = CommunicationService()
    ack = service.receive(replace(valid_message, sender="intruder"))
    assert ack.status == MessageStatus.DENIED
    assert service.state.task_execution_count == {}

def test_wrong_recipient_or_scope_denied(valid_message):
    service = CommunicationService()
    assert service.receive(replace(valid_message, recipient="auditor")).status == MessageStatus.DENIED
    assert service.receive(replace(valid_message, scope="admin:delete")).status == MessageStatus.DENIED
    assert service.state.task_execution_count == {}

def test_stale_message_rejected(valid_message):
    service = CommunicationService(now=1100)
    ack = service.receive(valid_message)
    assert ack.status == MessageStatus.REJECTED
    assert service.state.task_execution_count == {}

def test_future_message_rejected(valid_message):
    service = CommunicationService(now=900)
    assert service.receive(valid_message).status == MessageStatus.REJECTED

def test_over_budget_blocked(valid_message):
    service = CommunicationService()
    ack = service.receive(replace(valid_message, budget_units=99))
    assert ack.status == MessageStatus.BLOCKED
    assert service.state.task_execution_count == {}

def test_duplicate_is_replayed_without_second_execution(valid_message):
    service = CommunicationService()
    first = service.receive(valid_message)
    second = service.receive(valid_message)
    assert first.status == second.status == MessageStatus.ACKNOWLEDGED
    assert second.replayed is True
    assert service.state.task_execution_count[valid_message.message_id] == 1

def test_correlation_mismatch_cannot_recover(valid_message):
    service = CommunicationService()
    service.receive(valid_message)
    from implement_communication_in_code.recovery import recover_timeout
    ack = recover_timeout(service.state, valid_message.message_id, "OTHER", "executor")
    assert ack.status == MessageStatus.DENIED
