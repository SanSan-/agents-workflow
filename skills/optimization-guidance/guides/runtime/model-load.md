# Test the arrival pattern and account for missing work

Use this when throughput or latency depends on concurrent requests, queue growth, burst size or the behavior of a load generator.

## Match how the work arrives

A fixed population of clients that each wait for a response produces a closed workload. With 20 clients, no think time and mean completion time of 100 ms, steady throughput is about 200 completions per second. At 500 ms it falls to about 40. This is a valid model for those clients. It cannot tell you how the system handles 200 independent arrivals per second throughout a slowdown.

An open workload schedules arrivals independently of previous completions. For traffic originating outside the system, measure from the intended arrival time when the contract includes queueing. Track delays in the generator separately. A generator that stops issuing work during a stall can hide the very delays you want to measure. This is one form of coordinated omission.

```text
scheduled = started + never_started
started = completed_ok + failed + timed_out + cancelled + still_running
```

Use disjoint terminal outcomes and follow one cohort to a cutoff. Record admission rejection as its own outcome or one explicit failure subtype. Keep retries separate from logical requests. Reconcile in-flight work at both boundaries when using time windows instead of cohorts.

For 1,000 scheduled requests, 80 never started, 900 succeeded and 20 timed out. Reporting the median of the 900 successes alone hides a 90% completion fraction relative to the schedule. Investigate generator capacity before attributing the missing 80 to the service.

## Price waiting for all children

If each of 100 independent required calls finishes by a deadline with probability 0.99, all finish by it with probability `0.99^100 ≈ 0.366`. A request can miss its deadline about 63.4% of the time in this example. Shared dependencies can correlate delays. Measure whole requests and inspect the slowest required branch. Do not add component percentiles.

## Verify overload and recovery

Use a controlled, authorized environment. Bound the rate, maximum concurrency, duration and resource use. Observe a normal period, a burst and a return to the original demand. Check queue age, successful throughput, rejected work, errors, recovery time, retries and peak memory. Compare tail percentiles only with enough observations and the same definition of latency.

**Fallback.** With no load environment, calculate a capacity bound, test admission and cancellation deterministically, and mark sustained throughput and tails unmeasured. For a one-shot computation, [compare time and memory](compare-performance.md) at representative and worst input sizes instead.

See [open and closed models](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/open-vs-closed/), [dropped iterations](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/dropped-iterations/), and [The Tail at Scale](https://research.google/pubs/the-tail-at-scale/).
