
# Q1: In-memory rate limiter for an LLM API gateway

## What you should know

You will need a working knowledge of:

- Rate limiting concepts
- Sliding window
- Token bucket
- Shared state under concurrency
- Basic locking

---

## Scenario

You are adding rate limiting to an LLM API gateway. Several clients share endpoints such as `/v1/chat` and `/v1/complete`, so the gateway needs to stop one client from taking all of the available capacity.

The project includes the HTTP server. Implement the `RateLimiter` type in `rate_limiter.go`. The server calls it before accepting a request. Calls may arrive from several server goroutines at the same time, so access to shared limiter state must be safe. You do not need to create goroutines or implement the server.

---

## Goal

Build an in-memory limiter with two policies. Configuration decides which policy is active at runtime.

Each check receives three pieces of information:

- `clientID`
- `endpoint`
- policy parameters

It returns the decision and two pieces of client-facing metadata:

- `Allowed bool`
- `Remaining int`
- `ResetAfterMs int64`

---

## Return contract

`RateLimiter.Check(...)` returns a `Decision` value:

```go
Decision{Allowed: allowed, Remaining: remaining, ResetAfterMs: delayMs}
```

The return types are supplied in `types.go`. Keep their fields unchanged.

### Allowed

Set `Allowed` to `true` when the request can proceed. A rejected request must not consume capacity or appear in the history of accepted requests.

### Remaining

Calculate `Remaining` after making the current decision.

- If the request is accepted, `Remaining` is the number of additional requests that can be accepted immediately for the same `(clientID, endpoint)` before the limiter would reject another request.
- If the request is rejected, `Remaining` must be `0`.

Only capacity available right now counts. Do not include capacity that will appear later at `ResetAfterMs`.

### ResetAfterMs

`ResetAfterMs` is a non-negative integer measured in milliseconds. If a calculation produces a fractional millisecond, truncate it toward `0`.

Its meaning changes slightly between the two policies:

- For Policy A, it is the time until the oldest currently counted accepted request is no longer counted.
- For Policy B, it is `0` when the current request is accepted, and otherwise the time until one full token becomes available.

---

## Policies

### General

- State must be isolated per `(clientID, endpoint)`.
- `Remaining` is measured after the current decision.
- Rejected requests must return `Remaining = 0`.
- All timer values must be non-negative integers.
- `Check(...)` takes no time argument. The time of a request is the moment `Check(...)` is called, so read the clock inside the limiter. In the examples below, values such as `0 ms` and `3000 ms` are the time elapsed since the first request for that `(clientID, endpoint)`. They are not arguments.
- When Policy A is active, `Check(...)` receives `limit >= 1` and `windowMs >= 1`; when Policy B is active, it receives `capacity >= 1` and `refillRate >= 0`. The parameters the active policy does not use may hold any value.

The examples write each decision as `(Allowed, Remaining, ResetAfterMs)`.

### Policy A

For each `(clientID, endpoint)`, it allows at most `limit` requests in the latest `windowMs` milliseconds.

- Only accepted requests inside the most recent `windowMs` should count.
- Expired requests must be removed before evaluating the current request.
- If the current request is accepted, it becomes part of the counted window.
- `Remaining` is `limit - number_of_counted_requests` after the current decision.
- `ResetAfterMs` is the time until the oldest currently counted accepted request is no longer counted.

An accepted request can therefore have a positive `ResetAfterMs`.

#### Examples: exact limit and rejection

Parameters:

```text
limit = 2
windowMs = 10000
```

For the same `(clientID, endpoint)`:

```text
0 ms     -> accepted
3000 ms  -> accepted
3500 ms  -> rejected
```

Expected decisions:

```text
0 ms     -> (true,  1, ~10000)
3000 ms  -> (true,  0, ~7000)
3500 ms  -> (false, 0, ~6500)
```

Why:

- At `0 ms`, the first accepted request is now the oldest counted request. It expires at `10000 ms`, so `ResetAfterMs` is ~`10000`.
- At `3000 ms`, the second request is accepted. There are no remaining slots, and the oldest counted request still expires at `10000 ms`, so `ResetAfterMs` is ~`7000`.
- At `3500 ms`, the window is full, so the request is rejected. `Remaining` is `0`, and the oldest counted request expires in ~`6500 ms`.

#### Examples: recovery after expiry

Parameters:

```text
limit = 2
windowMs = 120
```

For the same `(clientID, endpoint)`:

```text
0 ms    -> accepted
0 ms    -> accepted
140 ms  -> accepted
```

At `140 ms`, neither earlier request is still in the window. The new request is accepted and is now the only timestamp being counted.

Expected decision at `140 ms`:

```text
(true, 1, ~120)
```


### Policy B

Each `(clientID, endpoint)` gets its own bucket, which starts with `capacity` tokens. Every accepted request spends one token. Tokens are added back continuously at `refillRate` tokens per second, but the bucket can never hold more than `capacity`.

- The budget must refill continuously over elapsed time.
- The internal budget may be fractional. Do not round it before deciding whether to accept or reject a request.
- The budget must never exceed `capacity`.
- Each accepted request consumes exactly 1 unit.
- If the request is accepted, `Remaining` is the number of whole tokens left after consuming 1 token.
- If the request is accepted, `ResetAfterMs` must be `0`.
- If the request is rejected and `refillRate > 0`, `ResetAfterMs` is the truncated integer time until 1 full token becomes available.
- If the request is rejected and `refillRate == 0`, return any non-negative integer for `ResetAfterMs`, since capacity will not recover.

> Configuration chooses the active policy at runtime.

#### Examples: initial burst

Parameters:

```text
capacity   = 3
refillRate = 0.5
```

A new bucket starts full, so for the same `(clientID, endpoint)`:

```text
request 1 -> (true,  2, 0)
request 2 -> (true,  1, 0)
request 3 -> (true,  0, 0)
request 4 -> (false, 0, ~2000)
```

The first three requests empty the bucket. At `0.5` tokens per second, the fourth request has to wait about `2` seconds for a complete token.


#### Examples: partial refill

Parameters:

```text
capacity   = 3
refillRate = 0.5
```

Suppose the bucket is empty. After `1200 ms`:

```text
0.5 × 1.2 = 0.6  =>  budget = 0.6
```

Since the budget is below 1 unit, the request is rejected. To reach 1 full token:

```text
1 - 0.6 = 0.4 units
0.4 ÷ 0.5 = 0.8 s = 800 ms
```

Expected decision:

```text
(false, 0, ~800)
```

---

## Implementation checklist

The implementation must:

- implement Policy A
- implement Policy B
- track state independently for each `(clientID, endpoint)` pair
- return `Decision{Allowed: allowed, Remaining: remaining, ResetAfterMs: delayMs}` correctly
- preserve compatibility with the existing `cmd/server/main.go`
- keep shared state correct under concurrent requests from the provided server
- maintain correct stats in `Stats()`


---

## Files

- `rate_limiter.go`: your limiter implementation
- `cmd/server/main.go`: the completed HTTP server
- `rate_limiter_test.go`: public unit tests
- `cmd/test-client/main.go`: smoke test against a running server
- `go.mod`: build configuration
- `REFLECTION.essay`: your explanation of concurrency and multi-instance deployment
- `types.go`: the fixed return types

Implement the limiter in `rate_limiter.go` and complete `REFLECTION.essay`. Keep the supplied API and server contract intact. Use the Go standard library for your implementation.

Construct a limiter with `NewRateLimiter("policy_a")` or `NewRateLimiter("policy_b")`. `Stats()` returns `Strategy`, `TotalAllowed`, `TotalRejected` and `ActiveKeys`. The counters start at zero; `ActiveKeys` counts tracked `(clientID, endpoint)` pairs.

---

## Estimated completion time

45 minutes

---

## Running locally

Click **Run** in the IDE to run the public unit tests. They call `RateLimiter` directly, so **you do not need to start a server.** The starter compiles, but its unfinished policies fail the tests.

### Optional: HTTP smoke test

`cmd/test-client` sends requests to a running server to check the HTTP integration. **Run** does not run it, and you do not have to. To try it after implementing the policies, start the server with one policy.

```bash
STRATEGY=policy_a go run -buildvcs=false ./cmd/server
# Or select Policy B:
STRATEGY=policy_b go run -buildvcs=false ./cmd/server
```

In a second terminal:

```bash
go run -buildvcs=false ./cmd/test-client
```

The server listens on port 8080 by default.
