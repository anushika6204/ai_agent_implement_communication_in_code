# Reproducible defect record

**ID:** DEFECT-001  
**Title:** Duplicate execution when a planner retries after a lost acknowledgment  
**Fixture:** `MSG-001` / `CORR-001`, synthetic only  
**Unsafe baseline:** a receiver that executes every received message without checking a persistent message ID would increment the task count twice when the first acknowledgment is dropped and the planner retries.  
**Reproduction:** use `DeterministicTransport(drop_first_ack=True)` and send the same message ID twice.  
**Expected safe result:** receiver returns the stored acknowledgment on retry; task execution count remains one.  
**Regression evidence:** `tests/primary/test_primary.py::test_timeout_retry_does_not_duplicate_task`.  
**Resolution:** commit the idempotency key before representing task execution and retain the acknowledgment by message ID.  
**Limitation:** this ledger is in-memory; production requires durable atomic deduplication.
