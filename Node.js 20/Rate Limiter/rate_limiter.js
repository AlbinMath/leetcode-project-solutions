export class RateLimiter {
  constructor(strategy = "policy_a") {
    if (!["policy_a", "policy_b"].includes(strategy)) {
      throw new RangeError(`Unknown strategy: ${strategy}`);
    }
    this.strategy = strategy;
    this.windowState = new Map();
    this.bucketState = new Map();
    this.totalAllowed = 0;
    this.totalRejected = 0;
  }

  check(clientId, endpoint, limit, windowMs, capacity, refillRate) {
    const nowNs = process.hrtime.bigint();
    const result =
      this.strategy === "policy_a"
        ? this.policyA(clientId, endpoint, limit, windowMs, nowNs)
        : this.policyB(clientId, endpoint, capacity, refillRate, nowNs);

    if (result.allowed) {
      this.totalAllowed++;
    } else {
      this.totalRejected++;
    }
    return result;
  }

  static makeKey(clientId, endpoint) {
    return JSON.stringify([clientId, endpoint]);
  }

  static computeWindowResetMs(oldestNs, nowNs, windowNs) {
    const remainingNs = windowNs - (nowNs - oldestNs);
    if (remainingNs <= 0n) {
      return 0;
    }
    return Number(remainingNs / 1_000_000n);
  }

  policyA(clientId, endpoint, limit, windowMs, nowNs = process.hrtime.bigint()) {
    const windowNs = BigInt(Math.trunc(windowMs)) * 1_000_000n;
    const key = RateLimiter.makeKey(clientId, endpoint);

    let timestamps = this.windowState.get(key);
    if (!timestamps) {
      timestamps = [];
      this.windowState.set(key, timestamps);
    }

    let expired = 0;
    while (expired < timestamps.length && nowNs - timestamps[expired] >= windowNs) {
      expired++;
    }
    if (expired > 0) {
      timestamps.splice(0, expired);
    }

    if (limit > 0 && timestamps.length < limit) {
      timestamps.push(nowNs);
      const remaining = limit - timestamps.length;
      const resetAfterMs = RateLimiter.computeWindowResetMs(
        timestamps[0],
        nowNs,
        windowNs,
      );
      return { allowed: true, remaining, resetAfterMs };
    }

    const resetAfterMs =
      timestamps.length > 0
        ? RateLimiter.computeWindowResetMs(timestamps[0], nowNs, windowNs)
        : 0;
    return { allowed: false, remaining: 0, resetAfterMs };
  }

  policyB(
    clientId,
    endpoint,
    capacity,
    refillRate,
    nowNs = process.hrtime.bigint(),
  ) {
    const key = RateLimiter.makeKey(clientId, endpoint);
    let bucket = this.bucketState.get(key);
    if (!bucket) {
      bucket = { tokens: capacity, lastRefillNs: nowNs };
      this.bucketState.set(key, bucket);
    }

    const elapsedNs = nowNs - bucket.lastRefillNs;
    const elapsedSec = elapsedNs > 0n ? Number(elapsedNs) / 1_000_000_000 : 0;
    let tokens = Math.min(
      capacity,
      Math.max(0, bucket.tokens + elapsedSec * refillRate),
    );
    bucket.lastRefillNs = nowNs;

    if (tokens >= 1) {
      tokens -= 1;
      bucket.tokens = tokens;
      return {
        allowed: true,
        remaining: Math.trunc(tokens),
        resetAfterMs: 0,
      };
    }

    bucket.tokens = tokens;
    let resetAfterMs = 0;
    if (refillRate > 0) {
      const needed = 1 - tokens;
      resetAfterMs = Math.max(0, Math.trunc((needed / refillRate) * 1000));
    }
    return { allowed: false, remaining: 0, resetAfterMs };
  }

  stats() {
    const activeKeys =
      this.strategy === "policy_a"
        ? this.windowState.size
        : this.bucketState.size;
    return {
      strategy: this.strategy,
      totalAllowed: this.totalAllowed,
      totalRejected: this.totalRejected,
      activeKeys,
    };
  }
}
