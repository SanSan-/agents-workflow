# Compare performance on equivalent work

Use this to verify an improvement, investigate a regression, or decide between designs that exchange time for memory.

## Match the contract and inputs

Record the implementation versions, dataset, hardware or runtime limits, configuration, concurrency, and unit of completed work. Preserve outputs, accuracy, ordering, failure policy, and side effects. Reproduce a reported slowdown before explaining it when the environment is available.

Compare against a small independent reference. For a bug fix, an old wrong answer cannot serve as the correctness oracle. Test boundaries, random inputs with recorded seeds, adversarial order, duplicates, invalidation, and a counterexample to the proposed shortcut.

## Choose the measurement boundary

| Scenario | Include |
| --- | --- |
| Fresh process per input | Startup, reading, preprocessing, core work, output, and final flush |
| Reused instance | First call, warm calls, maintenance, state reset, growth, and eviction |
| Concurrent service | Admission, queueing, workers, dependencies, retries, serialization, completion, and failures |
| Interactive action | Input to visible, accessible result, including delayed work |

Use the same boundary for every version. Keep internal stage timings to explain the difference. Measure peak memory as well as time. Include allocations, [Java GC activity](measure-java-gc.md) where applicable, bytes moved, I/O counts, queue age, and throughput.

Check [where the time went](locate-bottlenecks.md). For concurrent requests, [choose the arrival model](model-load.md) and reconcile scheduled work with completed work. For a JVM microbenchmark, [check whether the runtime can eliminate the measured operation](benchmark-java.md).

## Vary size and distribution

```text
for each chosen workload:
    check outputs against the reference
    alternate baseline and candidate run order
    record elapsed time, completed work, failures and peak resources
    compare distributions and inspect outliers
```

Separate cold and warmed runs. Use enough observations to support any percentile. Avoid quoting a stable tail from a handful of samples. A lower latency measured after rejecting more requests can conceal lost throughput. A doubling ratio can suggest a complexity problem but cannot prove it.

## Decide whether to retain the change

**DO** explain time from operation counts and space from simultaneously live structures. Pair a user-visible outcome with a resource measure, such as correct completions per CPU second and peak memory. A faster isolated function is only a supporting indicator. See [Abseil on measuring success](https://abseil.io/fast/70). Report the actual tested range and any crossover. Prefer the simpler implementation when differences are within run-to-run noise.

**DON'T** infer a deployment speedup from an isolated loop. If access to the target environment is unavailable, label performance there as unknown. Preserve reported observations with their workload and environment. When results conflict, examine sample selection, input shape, GC, cache state, and measurement boundaries before generalizing.

## Check whether the winner changes with the input

Include the distribution that defeats the proposed shortcut. For a rolling computation compare constant, alternating and irregular values, including revisions. For a compact graph layout compare a chain, a hub and repeated short cycles. For shared inputs check a cold miss, a verified hit, a partial miss and a changed version. Assert the expected work actually ran. A cache hit cannot measure fresh computation.

Suppose a baseline takes 10 units per job. A candidate takes 5 on flat input and 15 on irregular input. With flat fraction `f` and equal job weights the candidate mean is `15 − 10f`. It wins for `f > 1/2` and can still violate a deadline on irregular jobs. Pool totals over the appropriate unit of work. Do not average speedup ratios or infer a percentile from the mean.

If a stage takes 40 of 100 elapsed units and its time halves, the new sequential total is 80 only if the other stages are unchanged. Treat this as an estimate. Recheck the whole operation, including any copies introduced between stages. Label a reduction in bytes per operation separately from a change in latency. [Check the arithmetic and the crossover](../../tests/test_delivery.py).
