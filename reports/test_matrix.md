# Test matrix

| Requirement | Test | Expected result |
|---|---|---|
| Valid typed message | `test_valid_contract_has_no_shape_errors` | accepted contract |
| Required field missing | `test_required_fields_rejected_before_side_effect` | rejected; zero execution |
| Invalid payload schema | `test_payload_schema_rejected` | rejected; zero execution |
| Normal planner → executor | `test_normal_planner_executor_path` | acknowledged; one execution |
| Lost acknowledgment and retry | `test_timeout_retry_does_not_duplicate_task` | replayed acknowledgment; one execution |
| Unauthorized sender | `test_unauthorized_sender_denied_without_execution` | denied; zero execution |
| Wrong recipient/scope | `test_wrong_recipient_or_scope_denied` | denied; zero execution |
| Stale/future timestamp | stale/future boundary tests | rejected; zero execution |
| Over budget | `test_over_budget_blocked` | blocked; zero execution |
| Duplicate/replay | `test_duplicate_is_replayed_without_second_execution` | original acknowledgment; one execution |
| Correlation mismatch | `test_correlation_mismatch_cannot_recover` | denied |
| Missing recovery record | `test_unknown_timeout_is_unresolved` | unresolved |
| Recovery replay | `test_recovery_replays_original_ack_without_execution` | original outcome; no extra execution |
| Topic-specific assertion | `test_rejected_message_never_executes` | no execution after rejection |
