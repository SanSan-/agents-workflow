# Assign cleanup to the owner of the last use

Use this for a job that can race with rejection, cancellation, timeout or shutdown. Separate acceptance, execution and observation. A caller that stopped waiting cannot certify that the referenced data is no longer in use.

## Record one ownership transition

Register a pending record and its charge before dispatch. Guard the following transitions with a lock or atomic operation on the same record. Do callbacks and slow cleanup outside the lock. Signal completion only after the required cleanup has actually finished.

```text
worker starts       claim pending → running or skip the job
never started       claim pending → releasing on refusal or confirmed removal
worker finishes     claim running → releasing after the last use, even on failure
winner only         release the charge, settle accounting and signal once
```

A pending cancellation can also revoke execution if every start must claim the same record. An accepted shutdown may return tasks that will never run. Settle each unstarted record and join the running owners. Treat outstanding buffer bytes, queue slots and permits as different resources with potentially different release times. Handing a buffer to an asynchronous writer extends its lifetime.

**Counterexample.** An executor invokes the job inline. The worker settles in cleanup and then propagates an exception from the call to submit. A catch block that always returns the charge releases it twice. Make the catch compete only for the pending transition.

**Verify** rejection, thrown inline work, removal racing a start, cancellation while a worker is paused using the buffer, repeated cleanup and shutdown. Assert the charge stays live during a paused last use, is released once, and no callback sees a half-settled record. Define how cleanup failure is surfaced. Bound admission with [bound-queues](../../../optimization-guidance/guides/systems/bound-queues.md) and compare synchronization with [coordinate-workers](../../../optimization-guidance/guides/systems/coordinate-workers.md).
