---
name: optimization-guidance
description: Apply before answering programming problems, proposing or reviewing designs, writing or fixing code or SQL, and analyzing performance. Includes short chat-only answers with no file edits or speed request. Skip prose and mechanical edits that leave execution unchanged.
---

# Optimization Guidance

When using this skill directly, check `~/.agents-workflow/preferences.md` if present. Apply only the rules for the current task and project.

Start when you can still change how the work is done. Apply this to the whole request and each subproblem, even if the user never mentions performance. For a browser UI, HTML, CSS, or client-side JavaScript, follow [interactive results](guides/systems/render-interactive-results.md#start-with-the-platform-guidance) for the optional **modern-web-guidance** skill and the fallback when it is unavailable.

## Required before choosing an approach

1. Open the applicable project instructions on disk. Read the complete relevant sections through the next heading or end of file. Automatic excerpts may end mid-rule. Read long files in separate ranges. If the tool omits a span, fetch the missing part before moving on. Check any required domain templates and utilities before designing the solution.
   Before writing or reviewing code, apply the [implementation rules](guides/runtime/optimize-hot-loops.md#apply-the-implementation-rules-before-writing-code), including in utilities, templates and article examples. For Java, read that guide in full. Use prefix loop updates, share repeated logic through a method, and check swaps and bit operations against the actual types. For real-valued binary search, read [the tolerance rule](guides/algorithms/search-boundaries.md#search-a-real-boundary).
2. List the distinct operations from input to result. For each, **search the catalog and read the matching specialist guides in full** using step 3. Include operations nested in another operation, such as aggregating before sorting, revalidating a cached result and retrying a request. Reuse a reading when the same technique applies. A title or a generic cost comparison cannot substitute for an applicable guide.
3. For each operation, identify the actual method or data, the invariant that permits the cheaper alternative and a counterexample that would require a fallback. Recheck after a diagnosis or a change of design. Compare the planned implementation with the mandated names, signatures, mutation rules, indices and return values. Keep separate operations distinct even when one helper could perform both. Reconcile any conflict with the caller's explicit interface before coding.

## Required in the delivered analysis

**Include the following in the solution itself, even for short chat answers, fixes and SQL.** Use the table below or equivalent compact sentences. Each distinct cost needs an operation, its exact guide ID from the catalog, a decision and condition, a time bound with the work counted, and a peak-space bound with the live data counted. Relate each ID to what you actually used or rejected. Group operations with the same rationale within a stage. Keep preparation, processing and delivery visible. End with a separate whole-workload total for both bounds and a check with an expected result.

| Operation and guide | Decision and condition | Time and why | Peak memory and why |
|---|---|---|---|
| Prepare · `prefix-queries` | Read n fixed values and build prefix sums | `O(n)` for one pass | `O(n)` for n + 1 sums |
| Process · `prefix-queries` | Read q ranges and subtract two entries per range | `O(q)` for q pairs of reads | `O(n)` for the index and one range |
| Deliver · `stream-io` | Emit one fixed-width answer per range | `O(q)` for q writes | `O(n)` for the live index and a bounded buffer |
| Total for one fixed input | Rebuild if the input changes | `O(n + q)` for one build, q queries and q writes | `O(n)` for one shared index and bounded buffers |

For `[2, 3, 5]`, the half-open range `[1, 3)` must return `10 − 2 = 8`.

If a stage still takes quadratic time or worse, **include a sentence in the answer** explaining which further reduction you checked and what blocks it. Give a concrete counterexample, dependency, space cost or output bound. If the reduction works within the contract, use it. Counting the pairs visited by one algorithm only bounds that algorithm. State when a faster solution remains an open question.

For reuse, cover the first build, hit validation, update, invalidation and full rebuild or repeat search. Specify how often each occurs. Include old and new versions if they coexist. Express unknown costs with named parameters. Show the crossover when preprocessing or a representation only pays off with reuse.

**Short answers about existing systems.** Use four compact rows in the user's language. Each row needs both time and peak space with a reason. Combine identical estimates within a row.

1. **Prepare.** Start at the event named by the user. Identify the first call that obtains, validates or builds the working data. A helper that accepts a ready collection can hide a fresh build in its caller. Exclude the build only if the request supplies the collection as input. Include asynchronous producers.
2. **Process.** Count work per update, hit, miss and rebuild. Check which objects can actually survive until the next event.
3. **Deliver.** Include the reader and any projection, copying and output. State how many records can be live at once.
4. **Total.** Combine these costs over the workload. Include first use, invalidations and overlap. If an opaque producer runs m times with per-call time T and peak space S, keep mT in the time and S plus retained data in the sequential peak. Check for concurrent calls.

Before sending, match the first row to the starting event in the request. If they differ, add the missing producer even for a brief read-only answer.

For example, suppose u changes cost A each to validate and update, r of them require an additional rebuild costing R, and returning k records costs O(k). With K records returned in all, total time is O(uA + rR + K). Count any initial build separately. If an index of size S stays live while its replacement of size S and workspace W are built, rebuilds peak at 2S + W. If reads occur later and return at most k records at once, the combined peak is max(2S + W, S + k). Add overlapping readers when they can coexist with a rebuild. Derive the counts from the actual control flow.

**Keep the decision criteria in brief answers.** When observations are missing, state what to measure and which conclusion remains open.

- For [latency diagnosis](guides/runtime/locate-bottlenecks.md#check-the-limiting-resource), relate utilization and queues to errors, rejections, timeouts and the retries they trigger in the same interval. Compare at like offered load.
- For [database pool sizing](guides/sql/pool-connections.md#choose-a-working-pool-size), distinguish the rollout ceiling, mean occupancy and working size. Explain how acquisition waits, hold times, lock waits, timeouts and useful throughput determine the choice.

For a tight word limit shorten the prose and group identical bounds. For example, one processing row can say “Copying k cells (`optimize-hot-loops`) takes O(k) time and O(1) auxiliary space for the cursors. The existing n-cell array sets the O(n) live peak. Overlap requires the correct copy direction.” Follow explicit output restrictions such as code only. Perform the analysis internally when the requested format excludes it. Do not repeat material already delivered in a requested file.

## Primary workflow

### 1. Identify the work before choosing a design

Read the local conventions, contract, tests, callers, and relevant implementations first. Reuse established types, templates, utilities, names, and index conventions where they fit. Identify what must stay exact, what can change, and who owns the data.

Count inputs, calls, updates, keys, output, and concurrent operations separately. Follow a result from input to delivery. Include preparation, waiting, copying, and cleanup. Check which state survives between calls. The same function can run once in a fresh process or thousands of times against a shared index.

**Look for a cheaper algorithm at every complexity.** Prioritize quadratic or worse work, including hidden repeats across calls. Try to remove a dimension, update only the affected region, or aggregate without enumerating. Challenge a sort, a linear scan, and even a logarithmic lookup. At constant time, reduce call count, retained state, allocations, copies, and waits. [Compare alternatives](guides/design/compare-costs.md) before accepting the first improvement.

### 2. Decide where an improvement can matter

Choose a useful completion and the limits it must meet. [Estimate how much work can disappear](guides/design/prioritize-work.md). For new code, compare counts, bytes and the longest dependency chain at realistic and maximum sizes. For an existing slowdown, [separate computation from waiting](guides/runtime/locate-bottlenecks.md) with representative evidence. When a run is unavailable, state the unmeasured assumption. Do not require a slow first implementation to justify an algorithmic reduction.

Prioritize threats to correctness or resource limits, then growth and repeated work, avoidable transfers and waits, storage layout and local instruction cost. Reorder these checks when the workload points to a different limiting resource. Do not stop looking for a lower growth rate after improving a constant factor.

### 3. Search by operation

Use a short English verb phrase for one operation. Translate a domain request into its underlying operation. For example, “refresh the chart on each sample” may require both `update pair scores` and `render interactive results`. Search separately. Reuse one lookup for occurrences with the same contract and cost model. Omit class names, products, and paths.

Use the offline helper with Python 3.9+ from the directory containing this file. Run `search` for each distinct operation, inspect the descriptions, then `retrieve` the selected IDs. Read any truncated sections from the linked Markdown files.

```sh
python -X utf8 scripts/guidance.py search "update pair scores"
python -X utf8 scripts/guidance.py retrieve "update-incrementally,compare-costs"
```

On Windows PowerShell, a working Python launcher can run the same commands with `py -3 -B -X utf8`. Check whether the results cover the actual operation. If they do not, rephrase once using the data structure or invariant and inspect the relevant category with `list --categories` and `list -c algorithms` or its equivalent. If the helper is unavailable, search [the catalog](catalog.md) directly and open the linked files. If no specialist guide applies, identify that gap in the answer, use [compare-costs](guides/design/compare-costs.md) and derive both bounds from the contract. Never attribute a decision to an unread guide.

Look inside repeated operations before settling on a guide.

| Symptom | What to inspect |
| --- | --- |
| Two pointers move forward or a comparator looks cheap | [Find cursors that restart](guides/algorithms/avoid-prefix-rescans.md) and [count key evaluations](guides/algorithms/order-events.md#compute-an-expensive-key-once-per-ordering) |
| A whole interval changes one total | [Derive the change in the aggregate](guides/algorithms/update-range-moments.md) before choosing a tree |
| Similar states compete for one slot | [Test a shared continuation and certify the objective](guides/algorithms/verify-state-merges.md) |
| Every threshold searches the same sorted lists | [Prove the order of derived keys](guides/algorithms/search-penalties.md#look-for-ordered-differences-within-a-pass) when applicable, then [reuse rank bounds and compare a high-bit index](guides/structures/index-sorted-boundaries.md) |
| Many paths reach the same dead end or a search hits its budget | [Filter by suffix reachability and retry the unfinished start](guides/algorithms/filter-path-suffixes.md), [check grid shifts](guides/algorithms/pack-reachability.md#move-a-grid-frontier-across-word-boundaries) and [validate failure evidence](guides/algorithms/prune-search.md#keep-the-causes-of-a-failed-branch) |
| A new event triggers a rebuild | [Classify revisions](guides/design/revise-series.md) and [separate shared reads from independent decisions](guides/systems/share-event-history.md) |
| A batch still triggers repeated queries | [Count calls through the last consumer](guides/systems/budget-external-calls.md) |
| A slow reader or cancelled job holds memory | [Bound subscriber lag](guides/systems/bound-subscriber-lag.md) and [check the last use of each reservation](guides/systems/bound-queues.md#release-resources-at-the-last-use) |

### 4. Retrieve, compare, and implement

For each selected technique, test its prerequisites against the real data, ordering and update rules. Identify an input that breaks the shortcut when a prerequisite fails. Use the fallback when needed. Combine guides when costs compound. A batched database query can still feed a quadratic join in memory.

**Concurrent work.** Before adding workers, [trace wait dependencies](guides/systems/coordinate-workers.md). For different production and consumption rates, [bound the queue](guides/systems/bound-queues.md) by count, bytes and waiting time. Check overload, cancellation and shutdown. For [remote calls](guides/systems/limit-remote-work.md), state the maximum attempts including the initial call, even if it is one. Bound fan-out, queued and running copies, waiting and retries under one deadline. Account for late results and duplicate side effects.

**SQL and data access.** For mixed workloads, [rank statements by total cost](guides/sql/rank-query-costs.md). Inspect [the query plan](guides/sql/inspect-query-plans.md), [indexes and pagination](guides/sql/design-indexes.md), and the actual statements issued by the caller. For repeated or concurrent requests, check [set-based reads](guides/sql/batch-reads.md), [bounded writes](guides/sql/batch-writes.md), [pool limits](guides/sql/pool-connections.md), and [lock contention](guides/sql/reduce-lock-contention.md) before choosing how to access the data.

- **New work.** Compare the simplest correct model with the strongest viable alternatives. Implement the selected design from the first version. A cost formula or small test oracle can establish a baseline.
- **Fix.** Reproduce the failure and establish the expected result independently. Once the cause is known, revisit the cost of the affected path before editing. Preserve the interface and keep unrelated changes out of the fix.
- **Existing implementation.** Capture a reproducible baseline when possible. Change the dominant source of work, then trace the path again. For advice or review, stay within the requested scope.
- **Java.** Check [heap and allocation costs](guides/runtime/reduce-java-allocations.md) at representation selection. Include [collection counts and pauses](guides/runtime/measure-java-gc.md) in comparisons.

For each viable approach, define independent sizes and check the following two bounds.

- **Time.** Count calls × work per call, including setup, retries, updates, queries and output. Sum across stages. Explain amortization, expected costs and worst-case fallbacks where they differ. For parallel work distinguish total work from the longest dependency chain.
- **Peak memory.** Count the simultaneously live inputs, output, indexes, temporary arrays, recursion and concurrent copies. Identify auxiliary space separately. Take the maximum across disjoint lifetimes, add overlapping peaks and count shared storage once. Distinguish cumulative allocation from live data. For Java, identify the allocations that could trigger collections. Only measured counters establish GC frequency or pauses.

For example, answering `q` range sums by scanning up to `n` elements per query takes `O(nq)` time and one accumulator. On immutable data, one addition per item builds `n + 1` prefix values. Two reads and a subtraction per query give `O(n + q)` time and `O(n)` extra space. Streaming answers avoids retaining another `q` values. Point updates can invalidate an entire suffix, so revisit the choice when writes occur.

Prefer a correct design that improves a target metric without violating another constraint. For trade-offs, calculate where the choice changes. Preserve a simpler version when a proposed specialization has no substantiated benefit.

### 5. Verify and summarize

Check the result against an independent reference, a boundary case, and a case that breaks the shortcut. Where possible, preserve a focused regression test for the expensive behavior. Count calls, state visits, copies or allocations on a deterministic example when they capture the intended improvement. Use [representative arrival patterns](guides/runtime/model-load.md) for load claims. Follow [Compare performance](guides/runtime/compare-performance.md) for timing, memory, and workload checks. If quadratic or greater cost remains, name the operation, the reductions considered, and the lower bound or limiting trade-off. Distinguish an open question from a proved limit.

Inspect the final code for postfix loop updates, repeated blocks, fixed iteration counts in real searches, swaps that can alias and shifts that change rounding or width. Check both increment and decrement directions. Keep index changes outside swaps. Verify the same rules in examples.

Before sending, compare the actual answer or requested file to [the required analysis](#required-in-the-delivered-analysis). Check each operation against the local template and the cited guide. Look for the initial event and the last operation in the total. Fill any missing reason, peak, total or verification. For each remaining quadratic or higher cost, check that the answer explains why the next reduction fails or exceeds the budget. For Java, account for retained storage and allocation pressure. Label GC counts and pauses as unmeasured unless observed. Distinguish a worked example from an executed test.

Report evidence and any remaining uncertainty. Keep estimates separate from observations. A passing test establishes behavior on its inputs. A performance claim needs comparable measurements. [Compare the selected variant with the existing correct baseline](guides/runtime/compare-performance.md#compare-a-tuned-candidate-with-the-incumbent) over the whole operation, including setup and retries. Distinguish a record time, a reduction in work and a repeatable speedup.

The [executable examples](tests/test_algorithms.py) pair correctness checks with operation counts. Run the full offline suite from this skill's directory with `python -B -X utf8 -m unittest discover -s tests` when changing these guides. Use the relevant example as a model for a test of the actual implementation.

## Reviewing a whole codebase

Use this path when asked for a broad performance review. Start at a representative entry point. Rank repeated work by frequency times cost, peak retained bytes, and waiting time. Confirm the relevant call sites before classifying an apparent issue. A nested loop with a shared advancing cursor can be linear. An existing cache can already share work across callers.

Report confirmed findings with a reproducer or cost argument, the mechanism, and a way to verify the proposed change. Implement only the requested changes. Recheck the end-to-end path and record any remaining unmeasured work.
