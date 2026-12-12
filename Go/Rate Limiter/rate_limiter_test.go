package ratelimiter_test

import (
	ratelimiter "example.com/rate-limiter"
	"testing"
)

func assertDecision(test *testing.T, actualDecision ratelimiter.Decision, allowed bool, remaining int, minimumResetMs, maximumResetMs int64) {
	test.Helper()
	if actualDecision.Allowed != allowed || actualDecision.Remaining != remaining || actualDecision.ResetAfterMs < minimumResetMs || actualDecision.ResetAfterMs > maximumResetMs {
		test.Fatalf("decision %+v; want allowed=%v remaining=%d reset in [%d,%d]", actualDecision, allowed, remaining, minimumResetMs, maximumResetMs)
	}
}
func assertStatistics(test *testing.T, limiter *ratelimiter.RateLimiter, strategy string, allowed, rejected int64, keys int) {
	test.Helper()
	expectedStats := ratelimiter.Stats{Strategy: strategy, TotalAllowed: allowed, TotalRejected: rejected, ActiveKeys: keys}
	if actualStats := limiter.Stats(); actualStats != expectedStats {
		test.Fatalf("stats %+v; want %+v", actualStats, expectedStats)
	}
}

// Allows requests up to the sliding-window limit, then rejects the next one.
func TestExactLimitThenReject(test *testing.T) {
	limiter := ratelimiter.NewRateLimiter("policy_a")
	firstDecision := limiter.Check("alice", "/v1/chat", 2, 500, 0, 0)
	secondDecision := limiter.Check("alice", "/v1/chat", 2, 500, 0, 0)
	thirdDecision := limiter.Check("alice", "/v1/chat", 2, 500, 0, 0)
	assertDecision(test, firstDecision, true, 1, 1, 500)
	assertDecision(test, secondDecision, true, 0, 1, 500)
	assertDecision(test, thirdDecision, false, 0, 1, 500)
}

// Allows an initial token-bucket burst up to capacity, then rejects.
func TestInitialBurstThenReject(test *testing.T) {
	limiter := ratelimiter.NewRateLimiter("policy_b")
	firstDecision := limiter.Check("alice", "/v1/chat", 0, 0, 3, 0.5)
	secondDecision := limiter.Check("alice", "/v1/chat", 0, 0, 3, 0.5)
	thirdDecision := limiter.Check("alice", "/v1/chat", 0, 0, 3, 0.5)
	fourthDecision := limiter.Check("alice", "/v1/chat", 0, 0, 3, 0.5)
	assertDecision(test, firstDecision, true, 2, 0, 0)
	assertDecision(test, secondDecision, true, 1, 0, 0)
	assertDecision(test, thirdDecision, true, 0, 0, 0)
	assertDecision(test, fourthDecision, false, 0, 1700, 2000)
}

// Keeps state separate for different clients.
func TestClientIsolation(test *testing.T) {
	limiter := ratelimiter.NewRateLimiter("policy_a")
	limiter.Check("alice", "/v1/chat", 1, 500, 0, 0)
	secondDecision := limiter.Check("alice", "/v1/chat", 1, 500, 0, 0)
	thirdDecision := limiter.Check("bob", "/v1/chat", 1, 500, 0, 0)
	assertDecision(test, secondDecision, false, 0, 1, 500)
	assertDecision(test, thirdDecision, true, 0, 1, 500)
}

// Keeps state separate for different endpoints.
func TestEndpointIsolation(test *testing.T) {
	limiter := ratelimiter.NewRateLimiter("policy_b")
	limiter.Check("alice", "/v1/chat", 2, 500, 1, 0)
	secondDecision := limiter.Check("alice", "/v1/chat", 2, 500, 1, 0)
	thirdDecision := limiter.Check("alice", "/v1/complete", 2, 500, 1, 0)
	assertDecision(test, secondDecision, false, 0, 0, 9223372036854775807)
	assertDecision(test, thirdDecision, true, 0, 0, 0)
}

// Reports accurate acceptance, rejection and active-key totals for policy_a.
func TestStatsPolicyA(test *testing.T) {
	limiter := ratelimiter.NewRateLimiter("policy_a")
	assertStatistics(test, limiter, "policy_a", 0, 0, 0)
	limiter.Check("alice", "/v1/chat", 2, 500, 2, 0)
	limiter.Check("alice", "/v1/chat", 2, 500, 2, 0)
	limiter.Check("alice", "/v1/chat", 2, 500, 2, 0)
	limiter.Check("bob", "/v1/chat", 2, 500, 2, 0)
	assertStatistics(test, limiter, "policy_a", 3, 1, 2)
}

// Reports accurate acceptance, rejection and active-key totals for policy_b.
func TestStatsPolicyB(test *testing.T) {
	limiter := ratelimiter.NewRateLimiter("policy_b")
	assertStatistics(test, limiter, "policy_b", 0, 0, 0)
	limiter.Check("alice", "/v1/chat", 2, 500, 2, 0)
	limiter.Check("alice", "/v1/chat", 2, 500, 2, 0)
	limiter.Check("alice", "/v1/chat", 2, 500, 2, 0)
	limiter.Check("bob", "/v1/chat", 2, 500, 2, 0)
	assertStatistics(test, limiter, "policy_b", 3, 1, 2)
}
