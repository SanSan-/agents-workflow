# Check a Java optimization with a trustworthy microbenchmark

Use this when a Java implementation choice depends on a small runtime difference. First check how much the operation can affect [the full workload](../design/prioritize-work.md).

## Keep the measured work observable

An unused return value can let the just-in-time compiler remove work. A constant input can turn a computation into a constant. A loop inserted solely to amplify tiny timings may let the compiler hoist or combine operations. Return a result or consume it through the harness. Place setup where its cost belongs in the production lifetime.

The following [Java Microbenchmark Harness (JMH)](https://github.com/openjdk/jmh) example compares membership tests on an **already sorted** array. The inputs are deterministic and alternate hits and misses across a set of keys. Use a benchmark module with JMH and its annotation processor. The source file is `Membership.java` in package `bench`.

```java
package bench;

import java.util.Arrays;
import java.util.SplittableRandom;
import java.util.concurrent.TimeUnit;
import org.openjdk.jmh.annotations.*;

@State(Scope.Thread)
@BenchmarkMode(Mode.AverageTime)
@OutputTimeUnit(TimeUnit.NANOSECONDS)
@Fork(2)
@Warmup(iterations = 3, time = 1)
@Measurement(iterations = 5, time = 1)
public class Membership {
    @Param({"16", "4096"})
    public int size;
    private int[] values, keys;
    private int cursor;

    @Setup(Level.Trial)
    public void prepare() {
        values = new int[size];
        keys = new int[1024];
        SplittableRandom random = new SplittableRandom(42);
        for (int i = 0; i < size; ++i) values[i] = i << 1;
        for (int i = 0; i < keys.length; ++i) keys[i] = (random.nextInt(size) << 1) + (i & 1);
        cursor = 0;
    }

    private int nextKey() {
        cursor = (cursor + 1) & (keys.length - 1);
        return keys[cursor];
    }

    @Benchmark
    public boolean scan() {
        int key = nextKey();
        for (int num : values) if (num == key) return true;
        return false;
    }

    @Benchmark
    public boolean search() {
        return Arrays.binarySearch(values, nextKey()) >= 0;
    }
}
```

Each benchmark includes the same cursor and key load. The mask requires a power-of-two key count. A scan examines at most `n` values. Binary search halves the remaining interval and examines `O(log(n + 1))` values. Both need constant scratch. The fixture holds `4(n + 1024)` payload bytes per thread. It deliberately excludes sorting. For unsorted input, benchmark sorting and the actual number of queries together.

## Test what the result can support

First compare both methods for the same complete key sequence outside the timed region. Run independent JVM forks to limit profile interference. Inspect the warmup trend and between-fork variability. Adjust the example iteration counts to the observed variability. Change the input size, hit rate, locality and order to reflect the caller. A deterministic alternating pattern can be unusually predictable. If key generation dominates, benchmark the real batch size.

Use a separate allocation profile where available, for example JMH's `-prof gc`. Check the reported units and normalization. Compare [collection counts and pauses](measure-java-gc.md) in the real workload as well. Warm steady-state measurements cannot determine startup cost or the effect of queueing.

The OpenJDK examples cover [dead code](https://github.com/openjdk/jmh/blob/master/jmh-samples/src/main/java/org/openjdk/jmh/samples/JMHSample_08_DeadCode.java), [constant folding](https://github.com/openjdk/jmh/blob/master/jmh-samples/src/main/java/org/openjdk/jmh/samples/JMHSample_10_ConstantFold.java), [artificial loops](https://github.com/openjdk/jmh/blob/master/jmh-samples/src/main/java/org/openjdk/jmh/samples/JMHSample_11_Loops.java) and [independent forks](https://github.com/openjdk/jmh/blob/master/jmh-samples/src/main/java/org/openjdk/jmh/samples/JMHSample_12_Forking.java).
