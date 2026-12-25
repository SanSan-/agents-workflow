# Find where elapsed time and resources go

Use this when an operation slows down, throughput flattens, or a profile fails to explain elapsed time.

## Follow one completion

Choose a representative operation, record its size and concurrency, and capture its start, admission, work, dependency waits and completion on the same time axis. Use existing counters, traces or an authorized local replay. Keep inputs and private payloads out of telemetry.

A 200 ms request may spend 90 ms waiting for admission, 25 ms executing, 70 ms blocked on a read and 15 ms sending a response. Eliminating half the execution saves 12.5 ms if everything else stays fixed. A CPU sample alone cannot show the 90 ms wait. For parallel calls, draw the [critical path](../design/prioritize-work.md) before adding intervals.

## Check the limiting resource

For each plausible resource, check **utilization**, **saturation** and **errors** over the same interval. Utilization describes use of available capacity. Saturation describes work that cannot run yet. Errors can trigger retries or waste work.

| Resource | Usage | Waiting or pressure | Failure signals |
| --- | --- | --- | --- |
| CPU | Busy time per core and quota | Runnable tasks, throttled time | Failed task starts, deadline misses |
| Heap and memory | Live bytes and allocation rate | Reclamation, pauses, page faults requiring I/O | Allocation failures |
| Worker or database pool | Active leases and hold times | Waiting count, acquisition time | Rejections, timeouts |
| Disk or network | Operations, bytes, active time | Queue depth, stalled reads or writes | Errors, resets and retransmissions |

**Account for failed attempts even in a short diagnosis.** In each observation window, count incoming logical requests, successful completions, errors, rejections, timeouts and retries alongside queue age and utilization. Link attempts to the original request and identify which failures triggered a retry. A missing counter leaves the cause open. Compare windows with similar arrival rates and request mixes.

For example, 100 requests each need one read. If ten first attempts time out and their retries succeed, the same 100 completions now cost 110 attempts instead of 100. That is 1.1 attempts per completion even though users see no final errors. If nothing completes, report the counts and elapsed time directly. Check whether the failures preceded the queue growth or followed it.

A single saturated worker can hide in a low machine average. An idle worker waiting for work may dominate blocked-time samples while contributing no request delay. Correlate samples with the request and inspect the owner of a contested lock.

## Pick a discriminating test

- For CPU work, compare sampled stacks, invocation counts, and input sizes. Separate a function's own cost from time spent in callees. A flat profile can hide a copy or conversion repeated at hundreds of sites.
- For memory, use an allocation profile for churn and a retained-object view for lifetime. A large cumulative allocation total can coexist with a small live set.
- For waiting, trace a blocked operation to the resource that would release it. Compare queue age, service time and successful completions before adjusting concurrency.

**Verify** one change at the same offered load. Include profiling overhead and check whether work moved elsewhere. With only source available, give the operation count and the measurement that would distinguish competing causes. Leave attribution open.

See Brendan Gregg's [USE Method](https://www.brendangregg.com/usemethod.html) and [off-CPU analysis](https://www.brendangregg.com/offcpuanalysis.html) for complementary views.
