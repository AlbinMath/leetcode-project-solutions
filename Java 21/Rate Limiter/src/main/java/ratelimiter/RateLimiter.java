package ratelimiter;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;

public class RateLimiter {
    private record Key(String clientId, String endpoint) {
    }

    private static final class TokenBucket {
        double tokens;
        long lastRefillNs;

        TokenBucket(double tokens, long lastRefillNs) {
            this.tokens = tokens;
            this.lastRefillNs = lastRefillNs;
        }
    }

    private static final long NANOS_PER_MS = 1_000_000L;
    private static final double NANOS_PER_SEC = 1_000_000_000.0;

    private final String strategy;
    private final Object lock = new Object();

    private final Map<Key, Deque<Long>> windowState = new HashMap<>();
    private final Map<Key, TokenBucket> bucketState = new HashMap<>();

    private long totalAllowed;
    private long totalRejected;

    public RateLimiter(String strategy) {
        if (strategy == null || (!strategy.equals("policy_a") && !strategy.equals("policy_b"))) {
            throw new IllegalArgumentException("Unknown strategy: " + strategy);
        }
        this.strategy = strategy;
    }

    public Decision check(
            String clientId,
            String endpoint,
            int limit,
            long windowMs,
            int capacity,
            double refillRate) {
        synchronized (lock) {
            Decision result = strategy.equals("policy_a")
                    ? policyALimit(clientId, endpoint, limit, windowMs)
                    : policyBLimit(clientId, endpoint, capacity, refillRate);

            if (result.allowed()) {
                totalAllowed++;
            } else {
                totalRejected++;
            }
            return result;
        }
    }

    private Decision policyALimit(String clientId, String endpoint, int limit, long windowMs) {
        long nowNs = System.nanoTime();
        long windowNs = windowMs <= Long.MAX_VALUE / NANOS_PER_MS
                ? windowMs * NANOS_PER_MS
                : Long.MAX_VALUE;

        Key key = new Key(clientId, endpoint);
        Deque<Long> timestamps = windowState.computeIfAbsent(key, ignored -> new ArrayDeque<>());

        while (!timestamps.isEmpty() && nowNs - timestamps.peekFirst() >= windowNs) {
            timestamps.pollFirst();
        }

        if (timestamps.size() < limit) {
            timestamps.addLast(nowNs);
            int remaining = limit - timestamps.size();
            long resetAfterMs = computeWindowResetMs(timestamps.peekFirst(), nowNs, windowNs);
            return new Decision(true, remaining, resetAfterMs);
        }

        long resetAfterMs = timestamps.isEmpty()
                ? 0L
                : computeWindowResetMs(timestamps.peekFirst(), nowNs, windowNs);
        return new Decision(false, 0, resetAfterMs);
    }

    private static long computeWindowResetMs(long oldestNs, long nowNs, long windowNs) {
        long elapsedNs = nowNs - oldestNs;
        long remainingNs = windowNs - elapsedNs;
        return remainingNs <= 0L ? 0L : remainingNs / NANOS_PER_MS;
    }

    private Decision policyBLimit(
            String clientId, String endpoint, int capacity, double refillRate) {
        long nowNs = System.nanoTime();
        Key key = new Key(clientId, endpoint);
        TokenBucket bucket = bucketState.computeIfAbsent(
                key, ignored -> new TokenBucket(capacity, nowNs));

        double elapsedSec = Math.max(0.0, (nowNs - bucket.lastRefillNs) / NANOS_PER_SEC);
        double tokens = Math.min(capacity, Math.max(0.0, bucket.tokens + elapsedSec * refillRate));
        bucket.lastRefillNs = nowNs;

        if (tokens >= 1.0) {
            tokens -= 1.0;
            bucket.tokens = tokens;
            int remaining = (int) tokens;
            return new Decision(true, remaining, 0L);
        }

        bucket.tokens = tokens;
        long resetAfterMs = 0L;
        if (refillRate > 0.0) {
            double needed = 1.0 - tokens;
            resetAfterMs = Math.max(0L, (long) ((needed / refillRate) * 1000.0));
        }
        return new Decision(false, 0, resetAfterMs);
    }

    public Stats stats() {
        synchronized (lock) {
            int activeKeys = strategy.equals("policy_a") ? windowState.size() : bucketState.size();
            return new Stats(strategy, totalAllowed, totalRejected, activeKeys);
        }
    }
}