# Measure Java heap and garbage collection together

Use this when comparing Java implementations, investigating pauses, or checking whether fewer allocations actually improve throughput.

## Compare equal work

Hold the runtime build, collector, heap settings, concurrency, warmup, and input mix constant. Record successful completions and elapsed time in the same window. Separate startup from steady state when both matter.

| Metric | Read it as |
| --- | --- |
| Peak used heap and occupancy after comparable collections | Peak pressure and an indication of retention. Committed and maximum heap describe different limits. |
| Allocated bytes per operation and bytes per second | Churn per useful result and total pressure. A faster version can allocate more per second while allocating less per result. |
| Collection count per type and per completed workload | Collector activity, normalized by useful work. Report the window and raw counts too. |
| Pause count, total, maximum, and latency distribution | Application interruption. Collector elapsed time can include concurrent work. |
| Throughput, median and tail latency, failures, process memory | Whether the user-visible outcome improved within budget |

## Use actual counters

```text
for each supported collector in the same JVM:
    collections = count_after - count_before
    per_million = collections * 1000000 / completed_operations
    frequency = collections / elapsed_seconds
```

Check positive denominators, counter resets, and unsupported values. For example, 18 collections in 900,000 completed operations and 12 in 400,000 mean 20 and 30 per million. Retain collector identity. Different collectors may count different events.

[GarbageCollectorMXBean](https://docs.oracle.com/en/java/javase/25/docs/api/java.management/java/lang/management/GarbageCollectorMXBean.html) exposes cumulative activity and can report unavailable values. [MemoryUsage](https://docs.oracle.com/en/java/javase/25/docs/api/java.management/java/lang/management/MemoryUsage.html) distinguishes used, committed, and maximum memory. Sampling can miss brief peaks.

## Inspect allocation sites and pauses

Use existing telemetry or [Java Flight Recorder](https://docs.oracle.com/en/java/javase/25/troubleshoot/troubleshoot-performance-issues-using-jfr.html) on a permitted run. Distinguish sampled allocation events from exact counts. Where supported, [JVM unified logging](https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html) such as `-Xlog:gc*` can show events and pause durations. Keep observation overhead comparable. Avoid forcing collections in timed runs.

**Fallback.** When only source is available, calculate payload, allocation sites, and lifetime bounds. Mark peak use, collection counts, and pauses as unmeasured. A short run with zero observed collections does not establish zero allocations.
