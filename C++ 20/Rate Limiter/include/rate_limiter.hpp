#pragma once

#include <algorithm>
#include <chrono>
#include <cstddef>
#include <cstdint>
#include <deque>
#include <limits>
#include <map>
#include <mutex>
#include <stdexcept>
#include <string>
#include <utility>

#include "types.hpp"

class RateLimiter {
 public:
  explicit RateLimiter(std::string strategy = "policy_a")
      : strategy_(std::move(strategy)) {
    if (strategy_ != "policy_a" && strategy_ != "policy_b") {
      throw std::invalid_argument("Unknown strategy: " + strategy_);
    }
  }

  Decision check(const std::string& client_id, const std::string& endpoint,
                 int limit, std::int64_t window_ms, int capacity,
                 double refill_rate) {
    std::lock_guard<std::mutex> lock(mutex_);
    const TimePoint now = Clock::now();
    Decision result =
        strategy_ == "policy_a"
            ? policy_a_limit(client_id, endpoint, limit, window_ms, now)
            : policy_b_limit(client_id, endpoint, capacity, refill_rate, now);
    if (result.allowed) {
      ++total_allowed_;
    } else {
      ++total_rejected_;
    }
    return result;
  }

  Stats stats() {
    std::lock_guard<std::mutex> lock(mutex_);
    const std::size_t active_keys =
        strategy_ == "policy_a" ? window_state_.size() : bucket_state_.size();
    return {strategy_, total_allowed_, total_rejected_, active_keys};
  }

 private:
  using Clock = std::chrono::steady_clock;
  using TimePoint = Clock::time_point;
  using Key = std::pair<std::string, std::string>;

  struct TokenBucket {
    double tokens;
    TimePoint last_refill;
  };

  static constexpr std::int64_t kNanosPerMs = 1'000'000LL;
  static constexpr std::int64_t kMaxWindowMs =
      std::numeric_limits<std::int64_t>::max() / kNanosPerMs;

  std::string strategy_;
  std::mutex mutex_;
  std::map<Key, std::deque<TimePoint>> window_state_;
  std::map<Key, TokenBucket> bucket_state_;
  std::int64_t total_allowed_ = 0;
  std::int64_t total_rejected_ = 0;

  static std::int64_t compute_window_reset_ms(
      TimePoint oldest, TimePoint now, std::chrono::nanoseconds window_ns) {
    const auto elapsed_ns =
        std::chrono::duration_cast<std::chrono::nanoseconds>(now - oldest);
    const auto remaining_ns = window_ns - elapsed_ns;
    if (remaining_ns.count() <= 0) {
      return 0;
    }
    return remaining_ns.count() / kNanosPerMs;
  }

  Decision policy_a_limit(const std::string& client_id,
                          const std::string& endpoint, int limit,
                          std::int64_t window_ms, TimePoint now) {
    const auto window_ns = std::chrono::nanoseconds(
        window_ms <= kMaxWindowMs ? window_ms * kNanosPerMs
                                  : std::numeric_limits<std::int64_t>::max());

    const Key key{client_id, endpoint};
    std::deque<TimePoint>& timestamps = window_state_[key];

    while (!timestamps.empty() &&
           std::chrono::duration_cast<std::chrono::nanoseconds>(
               now - timestamps.front()) >= window_ns) {
      timestamps.pop_front();
    }

    if (limit > 0 &&
        timestamps.size() < static_cast<std::size_t>(limit)) {
      timestamps.push_back(now);
      const int remaining = limit - static_cast<int>(timestamps.size());
      const std::int64_t reset_after_ms =
          compute_window_reset_ms(timestamps.front(), now, window_ns);
      return {true, remaining, reset_after_ms};
    }

    const std::int64_t reset_after_ms =
        timestamps.empty()
            ? 0
            : compute_window_reset_ms(timestamps.front(), now, window_ns);
    return {false, 0, reset_after_ms};
  }

  Decision policy_b_limit(const std::string& client_id,
                          const std::string& endpoint, int capacity,
                          double refill_rate, TimePoint now) {
    const Key key{client_id, endpoint};
    TokenBucket& bucket = bucket_state_
                              .try_emplace(key, TokenBucket{
                                                    static_cast<double>(capacity),
                                                    now})
                              .first->second;

    const double elapsed_sec = std::max(
        0.0, std::chrono::duration<double>(now - bucket.last_refill).count());
    double tokens = std::min(
        static_cast<double>(capacity),
        std::max(0.0, bucket.tokens + elapsed_sec * refill_rate));
    bucket.last_refill = now;

    if (tokens >= 1.0) {
      tokens -= 1.0;
      bucket.tokens = tokens;
      const int remaining = static_cast<int>(tokens);
      return {true, remaining, 0};
    }

    bucket.tokens = tokens;
    std::int64_t reset_after_ms = 0;
    if (refill_rate > 0.0) {
      const double needed = 1.0 - tokens;
      reset_after_ms = std::max<std::int64_t>(
          0, static_cast<std::int64_t>((needed / refill_rate) * 1000.0));
    }
    return {false, 0, reset_after_ms};
  }
};