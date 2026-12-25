# Preserve effects across independent commits

Use this when a local change must cause a durable notification or another service's update. Mark individual commit points. Test a crash immediately before and after each. Sending before a database commit risks a message for a rolled-back change. Sending after commit without recording intent risks a missing message.

## Write intent with the change

For a transactional outbox, persist the business change and an event with a stable identity and version in one local transaction. A relay claims committed entries, publishes and records progress only after the appropriate acknowledgement. Expired claims need safe recovery. The relay may publish twice if it crashes after acceptance but before recording success.

```text
receiver transaction
    insert (subscriber, messageId) under a unique constraint
    if first delivery, apply the local effect
    commit both or roll back both
acknowledge only after commit
```

Keep a separate business key if one logical operation could create several event IDs. Preserve ordering per entity when required. Detect gaps and handle poison records without silently dropping a required predecessor. Bound the pending backlog and retain deduplication records across replay.

A receiver that calls an external system cannot cover that system with its local unique constraint. Use [effect reconciliation](retry-effects.md). When several services commit independently and a later step fails, a Saga records progress and retryable compensating commands. Reserving stock can be reversed by releasing that reservation. A sent letter cannot be unsent. State which failures need manual handling.

**Verify** rollback before publication, a producer crash after commit, relay restart after publish, consumer crash after local commit, duplicates and delayed versions. Assert final business state and durable progress at both owners. Use [batch-writes](../../../optimization-guidance/guides/sql/batch-writes.md) and [bound-queues](../../../optimization-guidance/guides/systems/bound-queues.md) to evaluate throughput and storage without weakening atomicity.
