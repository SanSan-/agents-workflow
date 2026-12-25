# Make legal transitions explicit

Use this when admissibility depends on previous events. Write the identity of the entity, generation, current state, incoming command ID and allowed effect. Two records with equal status can accept different commands when their generations differ.

| Current state | Command and guard | Atomic outcome |
|---|---|---|
| Available | Reserve with a new identity | Held by that identity |
| Held | Confirm the same live identity | Sold once |
| Held | Cancel the same identity | Available with the old identity invalidated |
| Sold or superseded | Late cancel or other confirmation | No second sale. Resolve any external effect separately |

## Decide who wins

Use a conditional update, serialized owner or version comparison at the authoritative write. Check the state and identity together. Record the result of the winning command durably with the transition if replay needs that result. A read followed by an unconditional save admits two winners. Independent local locks cannot order writers in different processes.

**Counterexample.** A holds, cancels, B holds. An old confirmation for A arriving in state Held must fail the identity check. A duplicate successful command for A can receive its recorded result without overwriting B. If a payment already cleared, reconcile or compensate it under a separate command identity. Rejecting a stale state change does not undo an external effect.

A small transition table often suffices. State objects help when each state owns substantial behavior and allowed next steps. Keep a single transition authority. Do not let an object publish irreversible effects before it has won the transition.

**Verify** invalid inputs, duplicates, out-of-order delivery, both schedules of a competing pair, cancel and reacquire, restart after commit and a late effect. Check final state, receipts and effects. If a response is lost see [uncertain outcomes](../systems/retry-effects.md).
