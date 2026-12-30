from implement_communication_in_code.contract import MessageStatus
from implement_communication_in_code.core import CommunicationService, DeterministicTransport

def test_normal_planner_executor_path(valid_message):
    service = CommunicationService()
    ack = service.receive(valid_message)
    assert ack.status == MessageStatus.ACKNOWLEDGED
    assert ack.correlation_id == valid_message.correlation_id
    assert service.state.task_execution_count[valid_message.message_id] == 1

def test_timeout_retry_does_not_duplicate_task(valid_message):
    service = CommunicationService()
    transport = DeterministicTransport(drop_first_ack=True)
    ack = service.send_with_timeout_recovery(valid_message, transport)
    assert ack.status == MessageStatus.ACKNOWLEDGED
    assert ack.replayed is True
    assert service.state.task_execution_count[valid_message.message_id] == 1
    assert transport.send_count == 2
