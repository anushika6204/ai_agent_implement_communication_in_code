from implement_communication_in_code.contract import MessageStatus
from implement_communication_in_code.core import CommunicationService
from implement_communication_in_code.recovery import recover_timeout

def test_unknown_timeout_is_unresolved():
    service = CommunicationService()
    ack = recover_timeout(service.state, "missing", "CORR-X", "executor")
    assert ack.status == MessageStatus.UNRESOLVED
    assert ack.reason == "no_prior_delivery_record"

def test_recovery_replays_original_ack_without_execution(valid_message):
    service = CommunicationService()
    original = service.receive(valid_message)
    recovered = recover_timeout(service.state, valid_message.message_id,
                                valid_message.correlation_id, "executor")
    assert recovered.status == original.status
    assert recovered.replayed is True
    assert service.state.task_execution_count[valid_message.message_id] == 1
