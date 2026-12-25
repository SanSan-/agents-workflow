# Resolve uncertain effects before retrying

Separate the identity of a business command from the identity of a delivery attempt. A timeout after send leaves the effect unknown. Even a successful local rollback cannot cancel work already accepted elsewhere.

## Make one component responsible for retries

**In the answer, show who may send, how only one worker wins the attempt and what a competing caller observes.** Also explain why the receiver can safely accept a replay. A provider may suppress duplicate effects even while two workers make unnecessary calls. A single local sender can still repeat a remote effect after losing a reply.

Route client retries, background recovery and redelivery through one decision per command. Use the existing owner if it can serialize these paths. Persist the scope, key, normalized request fingerprint, initial dispatch time, state, generation and remaining budget before sending when recovery depends on them. Reject a reused key with different intent. Retain evidence through the longest possible redelivery and migration window.

## Claim one attempt

1. Resolve the command by scope and key. For a new command, an atomic insert under a unique key can grant the first attempt. Return a saved result immediately. If an attempt is active, join it or report its pending status. For an unresolved outcome, apply the replay rules below.
2. For an eligible retry, use a shared conditional write or an equivalent serialized owner. Check the expected state and generation, matching intent, replay permission, deadline and remaining attempts together. Commit the new generation and charge one attempt before sending. Only the confirmed winner may send. If the commit outcome is uncertain, resolve ownership first.
3. A worker that lost the claim rereads the record. It returns the saved result or follows the current attempt without sending. Guard completion with the current generation. Reconcile late evidence of an external effect without letting an obsolete worker overwrite the current result.

**Restart example.** A recovery worker and a client both see an eligible command at generation 4. Each tries to change the same record from `ready(4)` to `sending(5)`. Only one update can match. If the client wins, the worker observes `sending(5)` and makes zero calls. Reverse their order and the worker alone sends. Two workers can still send if each reads the same unique row and updates it unconditionally. Process-local locks also leave this race across replicas.

## Decide whether replay is safe

A crash or lease expiry can leave an earlier request in flight. A local generation check protects local writes. It cannot recall a request or stop a paused sender at the receiver. Require a receiver guarantee covering every possible delivery or authoritative evidence that the previous attempt cannot take effect. If neither holds, keep the outcome unknown and block all dispatch paths until reconciliation.

| Evidence | Action |
|---|---|
| Definitive rejection before any effect | Retry only when the cause is transient and the budget allows it |
| Confirmed success | Return the original outcome without issuing the effect again |
| Unknown result, provider guarantees idempotency | Use the same key and intent only if the receiver still guarantees deduplication at arrival, including overlapping calls |
| Unknown result, provider lacks that guarantee | Hold the command for authoritative reconciliation. Escalate unresolved cases |

Check the documented scope and retention from the original acceptance. Do not reset the window on restart or retry unless the provider explicitly guarantees that extension. Account for clock uncertainty and delivery delay. If acceptance time is unknown, use a conservative bound or reconcile.

A lookup against an eventually consistent journal can prove success by finding the operation. An early miss cannot prove absence. When replay depends on proving absence, require a definitive refusal or other terminal evidence. A completeness watermark only covers events up to its cutoff. Rule out later acceptance of the original request too. If no such proof exists, explain the trade-off between possible loss and duplicate execution.

**Example.** Three queue deliveries with two driver retries per delivery can produce nine attempts. Set a shared deadline and a bounded total number of attempts. Include automatic transport retries and time spent waiting. Backoff smooths load but cannot establish safety.

**Verify** a receiver that commits then loses its reply, duplicate requests arriving together, restart while pending, a stale lookup and key reuse with changed content. Run both claim orders after restart and check a late completion after ownership changes. Count successful claims, physical sends, responses and committed effects separately. An unsafe retry must produce zero new sends. See [limit-remote-work](../../../optimization-guidance/guides/systems/limit-remote-work.md) and [message delivery](deliver-changes.md).
