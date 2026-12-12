package ratelimiter

import (
	"math"
	"sync"
	"time"
)

type limiterKey struct {
	clientID string
	endpoint string
}

type tokenBucket struct {
	tokens     float64
	lastRefill time.Time
}

const maxWindowMs = math.MaxInt64 / int64(time.Millisecond)

type RateLimiter struct {
	strategy      string
	mutex         sync.Mutex
	windowState   map[limiterKey][]time.Time
	bucketState   map[limiterKey]*tokenBucket
	totalAllowed  int64
	totalRejected int64
}

func NewRateLimiter(strategy string) *RateLimiter {
	if strategy != "policy_a" && strategy != "policy_b" {
		panic("unknown strategy: " + strategy)
	}
	return &RateLimiter{
		strategy:    strategy,
		windowState: make(map[limiterKey][]time.Time),
		bucketState: make(map[limiterKey]*tokenBucket),
	}
}

func (limiter *RateLimiter) Check(
	clientID, endpoint string,
	limit int,
	windowMs int64,
	capacity int,
	refillRate float64,
) Decision {
	limiter.mutex.Lock()
	defer limiter.mutex.Unlock()

	now := time.Now()
	var result Decision
	if limiter.strategy == "policy_a" {
		result = limiter.policyA(clientID, endpoint, limit, windowMs, now)
	} else {
		result = limiter.policyB(clientID, endpoint, capacity, refillRate, now)
	}

	if result.Allowed {
		limiter.totalAllowed++
	} else {
		limiter.totalRejected++
	}
	return result
}

func computeWindowResetMs(oldest, now time.Time, window time.Duration) int64 {
	remaining := window - now.Sub(oldest)
	if remaining <= 0 {
		return 0
	}
	return remaining.Nanoseconds() / int64(time.Millisecond)
}

func (limiter *RateLimiter) policyA(
	clientID, endpoint string,
	limit int,
	windowMs int64,
	now time.Time,
) Decision {
	var window time.Duration
	if windowMs <= maxWindowMs {
		window = time.Duration(windowMs) * time.Millisecond
	} else {
		window = time.Duration(math.MaxInt64)
	}

	key := limiterKey{clientID: clientID, endpoint: endpoint}
	timestamps := limiter.windowState[key]

	expired := 0
	for expired < len(timestamps) && now.Sub(timestamps[expired]) >= window {
		expired++
	}
	if expired > 0 {
		remainingCount := copy(timestamps, timestamps[expired:])
		timestamps = timestamps[:remainingCount]
	}

	if limit > 0 && len(timestamps) < limit {
		timestamps = append(timestamps, now)
		limiter.windowState[key] = timestamps
		remaining := limit - len(timestamps)
		resetAfterMs := computeWindowResetMs(timestamps[0], now, window)
		return Decision{Allowed: true, Remaining: remaining, ResetAfterMs: resetAfterMs}
	}

	limiter.windowState[key] = timestamps
	var resetAfterMs int64
	if len(timestamps) > 0 {
		resetAfterMs = computeWindowResetMs(timestamps[0], now, window)
	}
	return Decision{Allowed: false, Remaining: 0, ResetAfterMs: resetAfterMs}
}

func (limiter *RateLimiter) policyB(
	clientID, endpoint string,
	capacity int,
	refillRate float64,
	now time.Time,
) Decision {
	key := limiterKey{clientID: clientID, endpoint: endpoint}
	bucket, exists := limiter.bucketState[key]
	if !exists {
		bucket = &tokenBucket{
			tokens:     float64(capacity),
			lastRefill: now,
		}
		limiter.bucketState[key] = bucket
	}

	elapsedSec := now.Sub(bucket.lastRefill).Seconds()
	if elapsedSec < 0 {
		elapsedSec = 0
	}
	tokens := math.Min(float64(capacity), math.Max(0, bucket.tokens+elapsedSec*refillRate))
	bucket.lastRefill = now

	if tokens >= 1.0 {
		tokens -= 1.0
		bucket.tokens = tokens
		return Decision{Allowed: true, Remaining: int(tokens), ResetAfterMs: 0}
	}

	bucket.tokens = tokens
	var resetAfterMs int64
	if refillRate > 0 {
		needed := 1.0 - tokens
		waitMs := int64((needed / refillRate) * 1000.0)
		if waitMs > 0 {
			resetAfterMs = waitMs
		}
	}
	return Decision{Allowed: false, Remaining: 0, ResetAfterMs: resetAfterMs}
}

func (limiter *RateLimiter) Stats() Stats {
	limiter.mutex.Lock()
	defer limiter.mutex.Unlock()

	activeKeys := len(limiter.bucketState)
	if limiter.strategy == "policy_a" {
		activeKeys = len(limiter.windowState)
	}
	return Stats{
		Strategy:      limiter.strategy,
		TotalAllowed:  limiter.totalAllowed,
		TotalRejected: limiter.totalRejected,
		ActiveKeys:    activeKeys,
	}
}
