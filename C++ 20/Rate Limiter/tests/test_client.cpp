#include <barrier>
#include <chrono>
#include <exception>
#include <iostream>
#include <stdexcept>
#include <thread>
#include <vector>

#include "rate_limiter.hpp"

void require(bool condition, const std::string& message) {
  if (!condition) {
    throw std::runtime_error(message);
  }
}
void assert_decision(const Decision& actual_decision, bool allowed,
                     int remaining, std::int64_t minimum_reset_ms,
                     std::int64_t maximum_reset_ms) {
  require(actual_decision.allowed == allowed, "wrong admission decision");
  require(actual_decision.remaining == remaining, "wrong remaining capacity");
  require(actual_decision.reset_after_ms >= minimum_reset_ms &&
              actual_decision.reset_after_ms <= maximum_reset_ms,
          "reset delay outside expected range");
}
void assert_statistics(RateLimiter& limiter, const std::string& strategy,
                       std::int64_t allowed, std::int64_t rejected,
                       std::size_t keys) {
  const auto snapshot = limiter.stats();
  require(snapshot.strategy == strategy && snapshot.total_allowed == allowed &&
              snapshot.total_rejected == rejected &&
              snapshot.active_keys == keys,
          "incorrect statistics snapshot");
}
// Allows requests up to the sliding-window limit, then rejects the next one.
void exact_limit_then_reject() {
  RateLimiter limiter("policy_a");
  const auto first_decision = limiter.check("alice", "/v1/chat", 2, 500, 0, 0);
  const auto second_decision = limiter.check("alice", "/v1/chat", 2, 500, 0, 0);
  const auto third_decision = limiter.check("alice", "/v1/chat", 2, 500, 0, 0);
  assert_decision(first_decision, true, 1, 1, 500);
  assert_decision(second_decision, true, 0, 1, 500);
  assert_decision(third_decision, false, 0, 1, 500);
}

// Allows an initial token-bucket burst up to capacity, then rejects.
void initial_burst_then_reject() {
  RateLimiter limiter("policy_b");
  const auto first_decision = limiter.check("alice", "/v1/chat", 0, 0, 3, 0.5);
  const auto second_decision = limiter.check("alice", "/v1/chat", 0, 0, 3, 0.5);
  const auto third_decision = limiter.check("alice", "/v1/chat", 0, 0, 3, 0.5);
  const auto fourth_decision = limiter.check("alice", "/v1/chat", 0, 0, 3, 0.5);
  assert_decision(first_decision, true, 2, 0, 0);
  assert_decision(second_decision, true, 1, 0, 0);
  assert_decision(third_decision, true, 0, 0, 0);
  assert_decision(fourth_decision, false, 0, 1700, 2000);
}

// Keeps state separate for different clients.
void client_isolation() {
  RateLimiter limiter("policy_a");
  limiter.check("alice", "/v1/chat", 1, 500, 0, 0);
  const auto second_decision = limiter.check("alice", "/v1/chat", 1, 500, 0, 0);
  const auto third_decision = limiter.check("bob", "/v1/chat", 1, 500, 0, 0);
  assert_decision(second_decision, false, 0, 1, 500);
  assert_decision(third_decision, true, 0, 1, 500);
}

// Keeps state separate for different endpoints.
void endpoint_isolation() {
  RateLimiter limiter("policy_b");
  limiter.check("alice", "/v1/chat", 2, 500, 1, 0);
  const auto second_decision = limiter.check("alice", "/v1/chat", 2, 500, 1, 0);
  const auto third_decision =
      limiter.check("alice", "/v1/complete", 2, 500, 1, 0);
  assert_decision(second_decision, false, 0, 0, 9223372036854775807LL);
  assert_decision(third_decision, true, 0, 0, 0);
}

// Reports accurate acceptance, rejection and active-key totals for policy_a.
void stats_policy_a() {
  RateLimiter limiter("policy_a");
  assert_statistics(limiter, "policy_a", 0, 0, 0);
  limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
  limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
  limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
  limiter.check("bob", "/v1/chat", 2, 500, 2, 0);
  assert_statistics(limiter, "policy_a", 3, 1, 2);
}

// Reports accurate acceptance, rejection and active-key totals for policy_b.
void stats_policy_b() {
  RateLimiter limiter("policy_b");
  assert_statistics(limiter, "policy_b", 0, 0, 0);
  limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
  limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
  limiter.check("alice", "/v1/chat", 2, 500, 2, 0);
  limiter.check("bob", "/v1/chat", 2, 500, 2, 0);
  assert_statistics(limiter, "policy_b", 3, 1, 2);
}
int main() {
  int failures = 0;
  try {
    exact_limit_then_reject();
    std::cout << "PASS: Allows requests up to the sliding-window limit, then "
                 "rejects the next one.\n";
  } catch (const std::exception& error) {
    ++failures;
    std::cerr << "FAIL: Allows requests up to the sliding-window limit, then "
                 "rejects the next one. "
              << error.what() << "\n";
  }
  try {
    initial_burst_then_reject();
    std::cout << "PASS: Allows an initial token-bucket burst up to capacity, "
                 "then rejects.\n";
  } catch (const std::exception& error) {
    ++failures;
    std::cerr << "FAIL: Allows an initial token-bucket burst up to capacity, "
                 "then rejects. "
              << error.what() << "\n";
  }
  try {
    client_isolation();
    std::cout << "PASS: Keeps state separate for different clients.\n";
  } catch (const std::exception& error) {
    ++failures;
    std::cerr << "FAIL: Keeps state separate for different clients. "
              << error.what() << "\n";
  }
  try {
    endpoint_isolation();
    std::cout << "PASS: Keeps state separate for different endpoints.\n";
  } catch (const std::exception& error) {
    ++failures;
    std::cerr << "FAIL: Keeps state separate for different endpoints. "
              << error.what() << "\n";
  }
  try {
    stats_policy_a();
    std::cout << "PASS: Reports accurate acceptance, rejection and active-key "
                 "totals for policy_a.\n";
  } catch (const std::exception& error) {
    ++failures;
    std::cerr << "FAIL: Reports accurate acceptance, rejection and active-key "
                 "totals for policy_a. "
              << error.what() << "\n";
  }
  try {
    stats_policy_b();
    std::cout << "PASS: Reports accurate acceptance, rejection and active-key "
                 "totals for policy_b.\n";
  } catch (const std::exception& error) {
    ++failures;
    std::cerr << "FAIL: Reports accurate acceptance, rejection and active-key "
                 "totals for policy_b. "
              << error.what() << "\n";
  }
  return failures ? 1 : 0;
}
