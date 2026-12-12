#include <cstdlib>
#include <iostream>
#include <thread>

#include "http.hpp"
#include "rate_limiter.hpp"

int main() {
  const std::string strategy =
      std::getenv("STRATEGY") ? std::getenv("STRATEGY") : "policy_a";
  const int port = std::getenv("PORT") ? std::stoi(std::getenv("PORT")) : 8080;
  RateLimiter limiter(strategy);
  http::Socket listener(::socket(AF_INET, SOCK_STREAM, 0));
  int reuse = 1;
  setsockopt(listener.socket_fd, SOL_SOCKET, SO_REUSEADDR, &reuse,
             sizeof(reuse));
  sockaddr_in address{};
  address.sin_family = AF_INET;
  address.sin_addr.s_addr = htonl(INADDR_ANY);
  address.sin_port = htons(port);
  if (::bind(listener.socket_fd, reinterpret_cast<sockaddr*>(&address),
             sizeof(address)) < 0 ||
      ::listen(listener.socket_fd, 128) < 0) {
    throw std::runtime_error("Cannot listen on requested port");
  }
  std::cout << "Rate limiter listening on http://localhost:" << port
            << " (policy=" << strategy << ")" << std::endl;
  for (;;) {
    const int socket_fd = ::accept(listener.socket_fd, nullptr, nullptr);
    if (socket_fd < 0) {
      if (errno == EINTR) {
        continue;
      }
      throw std::runtime_error("accept failed");
    }
    std::thread([socket_fd, &limiter, strategy] {
      http::Socket client(socket_fd);
      try {
        const auto request = http::read_headers(socket_fd);
        std::istringstream first_line(request);
        std::string method;
        std::string path;
        first_line >> method >> path;
        if (method == "GET" && path == "/stats") {
          const auto snapshot = limiter.stats();
          http::reply(socket_fd, 200,
                      "{\"strategy\":" + http::quote(snapshot.strategy) +
                          ",\"total_allowed\":" +
                          std::to_string(snapshot.total_allowed) +
                          ",\"total_rejected\":" +
                          std::to_string(snapshot.total_rejected) +
                          ",\"active_keys\":" +
                          std::to_string(snapshot.active_keys) + "}");
        } else if (method == "POST" &&
                   (path == "/v1/chat" || path == "/v1/complete")) {
          const auto headers = http::headers(request);
          const auto client_id = headers.contains("x-client-id")
                                     ? headers.at("x-client-id")
                                     : "anonymous";
          const auto decision =
              limiter.check(client_id, path, 5, 10'000, 5, 0.5);
          const auto extra =
              "X-RateLimit-Remaining: " + std::to_string(decision.remaining) +
              "\r\nX-RateLimit-Reset-Ms: " +
              std::to_string(decision.reset_after_ms) +
              "\r\nX-RateLimit-Policy: " + strategy + "\r\n";
          const auto body =
              decision.allowed
                  ? "{\"reply\":" + http::quote("Hello from " + path) +
                        ",\"client\":" + http::quote(client_id) +
                        ",\"policy\":" + http::quote(strategy) + "}"
                  : "{\"error\":\"Rate limit exceeded\"}";
          http::reply(socket_fd, decision.allowed ? 200 : 429, body, extra);
        } else {
          http::reply(socket_fd, 404, "{\"error\":\"Not found\"}");
        }
      } catch (const std::exception&) {
        try {
          http::reply(socket_fd, 500, "{\"error\":\"Request failed\"}");
        } catch (...) {
        }
      }
    }).detach();
  }
}
