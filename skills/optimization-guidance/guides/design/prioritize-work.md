# Estimate the gain before changing a design

Use this before implementation or when several changes compete for attention. Identify the result to deliver and what limits it.

## Compare work on the same scale

Define a useful completion, such as one correct response or one fully processed input. Pick the outcome that drives the decision and the limits that must hold at the same time. A lower median cannot compensate for lost results, a memory overrun, or a broken deadline.

For new code, predict operations and bytes at the expected and maximum sizes. A scan per append at 100,000 appends makes 5,000,050,000 visits including the new item. An index with 17 comparisons per lookup would need about 1.7 million comparisons, plus construction and updates. Check that a lookup actually answers the question. The counts give a reason to change the design before a slow implementation exists.

For existing code, measure the fraction of total time a change can remove. For sequential work, if a fraction `f` speeds up by `s`, the new time divided by the old time is `(1 − f) + f/s`. Unaffected work stays fixed. A tenfold improvement to 4 ms of a 100 ms operation saves 3.6 ms. Halving a 60 ms step saves 30 ms. Even eliminating the first step saves at most 4 ms under these assumptions.

## Find the critical path

Draw a dependency edge only when a later operation actually needs an earlier result, effect, or resource. In a graph without cycles, compute each earliest finish in dependency order.

```text
finish[v] = duration[v] + max(finish[u] for prerequisites u, default 0)
```

Suppose two independent reads take 40 and 60 ms, then combining them takes 5 ms. Sequential execution takes 105 ms. With enough capacity and identical read costs the earliest finish is 65 ms. Reducing the 40 ms read to 10 ms saves capacity but leaves the 65 ms path unchanged. A pool with one free session can still serialize the reads. Parallel reads can also violate a shared transaction contract.

Computing the bound visits every node and dependency once, taking `O(V + E)` time and `O(V)` additional storage given the graph. It excludes new contention. Include all simultaneous buffers in peak memory.

**DO** remove unnecessary work, batch compatible operations and shorten the limiting chain before increasing fan-out. Check [worker limits](../systems/coordinate-workers.md) and [downstream capacity](../systems/bound-queues.md).

**Fallback.** Recompute the bound after a change. If several costs overlap, trace the actual completion path. If one queue dominates under load, [measure waits](../runtime/locate-bottlenecks.md) at comparable demand. Record which estimates remain unmeasured.

The [Abseil guide to estimating gains](https://abseil.io/fast/90) and [Amdahl's law](https://cvw.cac.cornell.edu/parallel/efficiency/amdahls-law) explain why the removable part matters. [Vercel's performance guidance](https://vercel.com/blog/introducing-react-best-practices) illustrates the cost of unnecessary sequential requests.
