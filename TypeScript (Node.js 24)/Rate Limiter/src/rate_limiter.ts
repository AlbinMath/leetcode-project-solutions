import type { Decision, Stats } from "./types.js";

interface TokenBucket {
    tokens: number;
    lastRefillNs: bigint;
}

const NANOS_PER_MS = 1_000_000n;
const NANOS_PER_SEC = 1_000_000_000;

export class RateLimiter {
    private readonly strategy: string;
    private readonly windowState?: Map<string, bigint[]>;
    private readonly bucketState?: Map<string, TokenBucket>;
    private totalAllowed = 0;
    private totalRejected = 0;

    constructor(strategy = "policy_a") {
        if (strategy !== "policy_a" && strategy !== "policy_b") {
            throw new RangeError(`Unknown strategy: ${strategy}`);
        }
        this.strategy = strategy;
        if (strategy === "policy_a") {
            this.windowState = new Map<string, bigint[]>();
        } else {
            this.bucketState = new Map<string, TokenBucket>();
        }
    }

    check(
        clientId: string,
        endpoint: string,
        limit: number,
        windowMs: number,
        capacity: number,
        refillRate: number,
    ): Decision {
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

    private static makeKey(clientId: string, endpoint: string): string {
        return JSON.stringify([clientId, endpoint]);
    }

    private static computeWindowResetMs(
        oldestNs: bigint,
        nowNs: bigint,
        windowNs: bigint,
    ): number {
        const remainingNs = windowNs - (nowNs - oldestNs);
        if (remainingNs <= 0n) {
            return 0;
        }
        return Number(remainingNs / NANOS_PER_MS);
    }

    private policyA(
        clientId: string,
        endpoint: string,
        limit: number,
        windowMs: number,
        nowNs: bigint,
    ): Decision {
        const windowNs = BigInt(Math.trunc(windowMs)) * NANOS_PER_MS;
        const key = RateLimiter.makeKey(clientId, endpoint);
        const state = this.windowState!;

        let timestamps = state.get(key);
        if (!timestamps) {
            timestamps = [];
            state.set(key, timestamps);
        }

        let expired = 0;
        while (
            expired < timestamps.length &&
            nowNs - timestamps[expired] >= windowNs
        ) {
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

    private policyB(
        clientId: string,
        endpoint: string,
        capacity: number,
        refillRate: number,
        nowNs: bigint,
    ): Decision {
        const key = RateLimiter.makeKey(clientId, endpoint);
        const state = this.bucketState!;

        let bucket = state.get(key);
        if (!bucket) {
            bucket = { tokens: capacity, lastRefillNs: nowNs };
            state.set(key, bucket);
        }

        const elapsedNs = nowNs - bucket.lastRefillNs;
        const elapsedSec = elapsedNs > 0n ? Number(elapsedNs) / NANOS_PER_SEC : 0;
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

    stats(): Stats {
        const activeKeys =
            this.windowState?.size ?? this.bucketState?.size ?? 0;
        return {
            strategy: this.strategy,
            totalAllowed: this.totalAllowed,
            totalRejected: this.totalRejected,
            activeKeys,
        };
    }
}
