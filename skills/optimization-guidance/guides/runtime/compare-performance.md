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

### Tie each measurement to its operation

Put the [guide ID beside each stage](../../SKILL.md#required-in-the-delivered-analysis). For a fresh sequential job reading `b` bytes and emitting `r` bytes, suppose input and output use a buffer of size `B`. The job builds a table of size `I` in place and keeps it through delivery. It releases the input buffer before processing. Let `S` be additional processing scratch released before delivery. All sizes count bytes. Measure times at the same boundaries for both versions.

| Operation and guide | Decision and condition | Time and why | Peak memory and why |
| --- | --- | --- | --- |
| Prepare · `compare-performance` | Include cold start and table construction | `t₁` for startup, reading `b` bytes and building once | Up to `B + I` for the buffer and table |
| Process · `compare-costs` | Count all passes, including retries | `t₂` for all processing on this job | Up to `I + S` after releasing the input buffer |
| Deliver · `stream-io` | Write the complete result | `t₃` for `r` bytes and final flush | Up to `I + B` with bounded output |
| Total · `compare-performance` | Compare completed jobs | `t₁ + t₂ + t₃` for sequential stages | Up to `I + max(B, S)` for the listed data |

This example bounds application buffers only. Measure process peak separately. If the input buffer stays allocated during processing, include it in that stage too. If stages overlap, measure elapsed time directly and add simultaneously live storage.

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

## Compare a tuned candidate with the incumbent

Keep the fastest correct baseline that satisfies the current contract and resource limits. Track the candidate version, parameters, workload, runtime and measurement boundary for every observation. The fastest variant in a new family can still lose to the incumbent. Report the comparison against both. Separate three questions.

1. **Does it preserve the result?** Check an independent reference, equality cases, and adversarial inputs that force the fallback. A successful run establishes correctness only on its checked inputs.
2. **Did it remove the intended work?** Vary one change at a time. For an index count builds, endpoint hits, exact comparisons and bytes retained. For a search count starts, early exits, exhausted budgets, layers built, retries and exact expansions. Keep input, output and unrelated settings fixed. Collect detailed counters separately if instrumentation affects timing.
3. **Did complete work improve?** Compare equivalent runs on the target workload. Report the observed delta as `candidate − baseline` and, for positive baseline time, divide by that baseline for the relative change. Record peak memory and any other binding limit. A minimum describes one observed record. To claim a repeatable change, confirm the selected variant on fresh comparable runs after tuning.

For example, compare paired baseline times `[102, 103, 101, 102, 102]` and candidate times `[99, 108, 107, 110, 108]` in the same units.

- Record time (`compare-performance`) drops from 101 to 99.
- Median time (`compare-performance`) rises from 102 to 108.
- Paired outcomes (`compare-performance`) show the candidate losing four of the five comparisons.

When only historical minima are available, report the gap and leave the typical effect and cause open. Never infer a collection pause, cache miss or language overhead from that gap.

Charge the fallback to the jobs that actually trigger it. Suppose 100 jobs cost 10 units each with direct search. A trial costs 2 per job, a shared index costs 20 once if needed, and each retry costs another 80 including repeated work. The direct route (`compare-performance`) costs `100 × 10 = 1,000`.

- Nine retries (`compare-performance`) cost `200 + 20 + 720 = 940`.
- Ten retries (`compare-performance`) cost `200 + 20 + 800 = 1,020`.
- Zero retries (`compare-performance`) cost `200` because a lazy index stays unbuilt.

[Check the crossover and the paired observations](../../tests/test_delivery.py). Calibrate thresholds on representative inputs, then include clustered keys, empty layers and all-survivor cases in verification.

If the goal is speed, keep the incumbent when a specialization has no demonstrated full-path benefit and no other requirement favors it. If the user requested the variant itself, preserve that choice, retain a reproducible baseline and state the measured trade-off. Keep a correctness fix even when a faster invalid implementation exists.

## Check whether the winner changes with the input

Include the distribution that defeats the proposed shortcut. For a rolling computation compare constant, alternating and irregular values, including revisions. For a compact graph layout compare a chain, a hub and repeated short cycles. For shared inputs check a cold miss, a verified hit, a partial miss and a changed version. Assert the expected work actually ran. A cache hit cannot measure fresh computation.

### Compare each mean and each limit separately

Suppose the incumbent takes 10 seconds per job. A candidate takes 5 on flat input and 15 on irregular input. Its observed peak is 72 MiB. Each job must finish within 12 seconds and 64 MiB. Let `f` be the fraction of flat jobs. Give [each estimate its own label](../../SKILL.md#write-one-row-per-case), including percentages and differences outside the main stage table.

| Comparison and guide | Calculation | Why |
| --- | --- | --- |
| Incumbent mean · `compare-performance` | `10f + 10(1 − f) = 10` seconds | Both classes have the same weight per job and the same duration |
| Candidate mean · `compare-performance` | `5f + 15(1 − f) = 15 − 10f` seconds | Use the same mix and unit of completed work |
| Time difference · `compare-performance` | `5 − 10f` seconds, or `−2.5` seconds (`−25%`) at `f = 3/4` | Subtract the incumbent and divide the difference by its positive time for the percentage. The candidate wins on mean time only for `f > 1/2` |
| Irregular job · `compare-performance` | `15 − 12 = +3` seconds (`+25%`) | Divide by the deadline, not by the incumbent time |
| Memory limit · `compare-performance` | `72 − 64 = +8` MiB (`+12.5%`) | Divide by the memory cap. A positive excess violates the limit |

Reject the candidate under this contract. A favorable mix cannot excuse a failed per-job constraint. For zero denominators report the absolute difference and leave the relative change undefined. Pool totals over the appropriate unit of work. Do not average speedup ratios or infer a percentile from the mean.

If a stage takes 40 of 100 elapsed units and its time halves, the new sequential total (`compare-performance`) is 80 only if the other stages are unchanged. Treat this as an estimate. Recheck the whole operation, including any copies introduced between stages. Label a reduction in bytes per operation separately from a change in latency. [Check the arithmetic and the crossover](../../tests/test_delivery.py).
