#pragma once

#include <cstdint>
#include <string>

struct Decision {
  bool allowed;
  int remaining;
  std::int64_t reset_after_ms;
};

struct Stats {
  std::string strategy;
  std::int64_t total_allowed;
  std::int64_t total_rejected;
  std::size_t active_keys;
};
