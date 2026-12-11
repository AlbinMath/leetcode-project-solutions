package ratelimiter;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * Public unit tests. They call {@link RateLimiter} directly, so no server is
 * needed.
 */
class PublicContractTest {
    private static void assertDecision(
            Decision decision,
            boolean allowed,
            int remaining,
            long minimumResetMs,
            long maximumResetMs) {
        assertEquals(allowed, decision.allowed(), "allowed");
        assertEquals(remaining, decision.remaining(), "remaining");
        assertTrue(
                decision.resetAfterMs() >= minimumResetMs
                        && decision.resetAfterMs() <= maximumResetMs,
                "reset "
                        + decision.resetAfterMs()
                        + " outside ["
                        + minimumResetMs
                        + ","
                        + maximumResetMs
                        + "]");
    }

    private static void assertStats(
            RateLimiter limiter,
            String strategy,
            long totalAllowed,
            long totalRejected,
            int activeKeys) {
        assertEquals(new Stats(strategy, totalAllowed, totalRejected, activeKeys), limiter.stats());
    }

    @Test
    @DisplayName("Allows requests up to the sliding-window limit, then rejects the next one.")
    void exactLimitThenReject() {
        RateLimiter limiter = new RateLimiter("policy_a");
        Decision first = limiter.check("alice", "/v1/chat", 2, 500, 0, 0);
        Decision second = limiter.check("alice", "/v1/chat", 2, 500, 0, 0);
        Decision third = limiter.check("alice", "/v1/chat", 2, 500, 0, 0);
        assertDecision(first, true, 1, 1, 500);
        assertDecision(second, true, 0, 1, 500);
        assertDecision(third, false, 0, 1, 500);
    }

    @Test
    @DisplayName("Allows an initial token-bucket burst up to capacity, then rejects.")
    void initialBurstThenReject() {
        RateLimiter limiter = new RateLimiter("policy_b");
        Decision first = limiter.check("alice", "/v1/chat", 0, 0, 3, 0.5);
        Decision second = limiter.check("alice", "/v1/chat", 0, 0, 3, 0.5);
        Decision third = limiter.check("alice", "/v1/chat", 0, 0, 3, 0.5);
        Decision fourth = limiter.check("alice", "/v1/chat", 0, 0, 3, 0.5);
        assertDecision(first, true, 2, 0, 0);
        assertDecision(second, true, 1, 0, 0);
        assertDecision(third, true, 0, 0, 0);
        assertDecision(fourth, false, 0, 1700, 2000);
    }

    @Test
    @DisplayName("Keeps state separate for different clients.")
    void clientIsolation() {
        RateLimiter limiter = new RateLimiter("policy_a");
        limiter.check("alice", "/v1/chat", 1, 500, 0, 0);
        Decision second = limiter.check("alice", "/v1/chat", 1, 500, 0, 0);
        Decision third = limiter.check("bob", "/v1/chat", 1, 500, 0, 0);
        assertDecision(second, false, 0, 1, 500);
        assertDecision(third, true, 0, 1, 500);
    }

    @Test
    @DisplayName("Keeps state separate for different endpoints.")
    void endpointIsolation() {
        RateLimiter limiter = new RateLimiter("policy_b");
        limiter.check("alice", "/v1/chat", 2, 500, 1, 0);
        Decision second = limiter.check("alice", "/v1/chat", 2, 500, 1, 0);
        Decision third = limiter.check("alice", "/v1/complete", 2, 500, 1, 0);
        assertDecision(second, false, 0, 0, Long.MAX_VALUE);
        assertDecision(third, true, 0, 0, 0);
    }

    @Test
    @DisplayName("Reports accurate acceptance, rejection and active-key totals for policy_a.")
    void statsPolicyA() {
        RateLimiter limiter = new RateLimiter("policy_a");
        assertStats(limiter, "policy_a", 0, 0, 0);
        limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
        limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
        limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
        limiter.check("bob", "/v1/chat", 2, 500, 2, 0);
        assertStats(limiter, "policy_a", 3, 1, 2);
    }

    @Test
    @DisplayName("Reports accurate acceptance, rejection and active-key totals for policy_b.")
    void statsPolicyB() {
        RateLimiter limiter = new RateLimiter("policy_b");
        assertStats(limiter, "policy_b", 0, 0, 0);
        limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
        limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
        limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
        limiter.check("bob", "/v1/chat", 2, 500, 2, 0);
        assertStats(limiter, "policy_b", 3, 1, 2);
    }
}
