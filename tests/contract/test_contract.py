from dataclasses import replace
from implement_communication_in_code.contract import MessageStatus
from implement_communication_in_code.core import CommunicationService

def test_valid_contract_has_no_shape_errors(valid_message):
    assert valid_message.validate_shape() == []

def test_required_fields_rejected_before_side_effect(valid_message):
    bad = replace(valid_message, correlation_id="")
    service = CommunicationService()
    ack = service.receive(bad)
    assert ack.status == MessageStatus.REJECTED
    assert service.state.task_execution_count == {}

def test_payload_schema_rejected(valid_message):
    bad = replace(valid_message, payload={"task": 9, "extra": "not allowed"})
    service = CommunicationService()
    assert service.receive(bad).status == MessageStatus.REJECTED
    assert service.state.task_execution_count == {}
