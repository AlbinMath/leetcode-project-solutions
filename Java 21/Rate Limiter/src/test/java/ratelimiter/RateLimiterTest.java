package ratelimiter;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.Test;

/** Starter and regression unit tests. Run them with {@code mvn test}. */
class RateLimiterTest {
    @Test
    void rejectsAnUnknownOrNullStrategy() {
        assertThrows(IllegalArgumentException.class, () -> new RateLimiter("policy_c"));
        assertThrows(IllegalArgumentException.class, () -> new RateLimiter(null));
    }

    @Test
    void aNewLimiterHasEmptyStats() {
        assertEquals(new Stats("policy_a", 0, 0, 0), new RateLimiter("policy_a").stats());
        assertEquals(new Stats("policy_b", 0, 0, 0), new RateLimiter("policy_b").stats());
    }

    @Test
    void policyARecoversAfterWindowExpiresAndIgnoresRejections() throws InterruptedException {
        RateLimiter limiter = new RateLimiter("policy_a");

        Decision first = limiter.check("alice", "/v1/chat", 2, 120, -1, -5.0);
        Decision second = limiter.check("alice", "/v1/chat", 2, 120, -1, -5.0);
        Decision rejected = limiter.check("alice", "/v1/chat", 2, 120, -1, -5.0);

        assertTrue(first.allowed());
        assertEquals(1, first.remaining());
        assertTrue(second.allowed());
        assertEquals(0, second.remaining());
        assertFalse(rejected.allowed());
        assertEquals(0, rejected.remaining());
        assertTrue(rejected.resetAfterMs() >= 0 && rejected.resetAfterMs() <= 120);

        Thread.sleep(150);

        Decision recovered = limiter.check("alice", "/v1/chat", 2, 120, -1, -5.0);
        assertTrue(recovered.allowed());
        assertEquals(1, recovered.remaining());
        assertTrue(recovered.resetAfterMs() >= 1 && recovered.resetAfterMs() <= 120);
        assertEquals(new Stats("policy_a", 3, 1, 1), limiter.stats());
    }

    @Test
    void policyBPartialRefillRemainsRejectedUntilOneFullToken() throws InterruptedException {
        RateLimiter limiter = new RateLimiter("policy_b");

        assertTrue(limiter.check("alice", "/v1/chat", 0, 0, 2, 0.5).allowed());
        assertTrue(limiter.check("alice", "/v1/chat", 0, 0, 2, 0.5).allowed());

        Thread.sleep(250);

        Decision stillEmpty = limiter.check("alice", "/v1/chat", 0, 0, 2, 0.5);
        assertFalse(stillEmpty.allowed());
        assertEquals(0, stillEmpty.remaining());
        assertTrue(stillEmpty.resetAfterMs() > 0 && stillEmpty.resetAfterMs() <= 2000);
    }

    @Test
    void policyBCapsRefillAtCapacityAndAllowsBurstAgain() throws InterruptedException {
        RateLimiter limiter = new RateLimiter("policy_b");

        assertTrue(limiter.check("alice", "/v1/chat", 0, 0, 2, 20.0).allowed());
        assertTrue(limiter.check("alice", "/v1/chat", 0, 0, 2, 20.0).allowed());
        assertFalse(limiter.check("alice", "/v1/chat", 0, 0, 2, 20.0).allowed());

        // 200 ms at 20 tokens/sec produces 4 tokens, which must cap at capacity=2.
        Thread.sleep(200);

        Decision firstAfterCap = limiter.check("alice", "/v1/chat", 0, 0, 2, 20.0);
        Decision secondAfterCap = limiter.check("alice", "/v1/chat", 0, 0, 2, 20.0);
        Decision thirdAfterCap = limiter.check("alice", "/v1/chat", 0, 0, 2, 20.0);

        assertTrue(firstAfterCap.allowed());
        assertEquals(1, firstAfterCap.remaining());
        assertEquals(0, firstAfterCap.resetAfterMs());

        assertTrue(secondAfterCap.allowed());
        assertEquals(0, secondAfterCap.remaining());
        assertEquals(0, secondAfterCap.resetAfterMs());

        assertFalse(thirdAfterCap.allowed());
        assertEquals(0, thirdAfterCap.remaining());
        assertTrue(thirdAfterCap.resetAfterMs() > 0 && thirdAfterCap.resetAfterMs() <= 50);
    }

    @Test
    void policyBZeroRefillDoesNotRecover() throws InterruptedException {
        RateLimiter limiter = new RateLimiter("policy_b");

        assertTrue(limiter.check("alice", "/v1/complete", 0, 0, 1, 0.0).allowed());
        Thread.sleep(60);

        Decision rejected = limiter.check("alice", "/v1/complete", 0, 0, 1, 0.0);
        assertFalse(rejected.allowed());
        assertEquals(0, rejected.remaining());
        assertTrue(rejected.resetAfterMs() >= 0);
    }

    @Test
    void concurrentPolicyACallsPreserveLimitAndStatsAtomically() throws Exception {
        runConcurrentBurst("policy_a", 20, 5_000, 0, 0.0, 32);
    }

    @Test
    void concurrentPolicyBCallsPreserveCapacityAndStatsAtomically() throws Exception {
        runConcurrentBurst("policy_b", 0, 0, 20, 0.0, 32);
    }

    private static void runConcurrentBurst(
            String strategy,
            int limit,
            long windowMs,
            int capacity,
            double refillRate,
            int threads)
            throws Exception {
        RateLimiter limiter = new RateLimiter(strategy);
        ExecutorService pool = Executors.newFixedThreadPool(threads);
        CountDownLatch ready = new CountDownLatch(threads);
        CountDownLatch start = new CountDownLatch(1);
        List<Future<Decision>> futures = new ArrayList<>(threads);

        try {
            for (int i = 0; i < threads; i++) {
                futures.add(pool.submit(() -> {
                    ready.countDown();
                    start.await();
                    return limiter.check("concurrent-client", "/v1/chat", limit, windowMs, capacity, refillRate);
                }));
            }
            ready.await();
            start.countDown();

            int allowed = 0;
            int rejected = 0;
            for (Future<Decision> future : futures) {
                if (future.get().allowed()) {
                    allowed++;
                } else {
                    rejected++;
                }
            }

            int expectedAllowed = strategy.equals("policy_a") ? limit : capacity;
            assertEquals(expectedAllowed, allowed);
            assertEquals(threads - expectedAllowed, rejected);
            assertEquals(new Stats(strategy, expectedAllowed, threads - expectedAllowed, 1), limiter.stats());
        } finally {
            pool.shutdownNow();
        }
    }
}