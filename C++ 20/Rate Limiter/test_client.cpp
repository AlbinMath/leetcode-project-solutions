#include <chrono>
#include <cstdlib>
#include <iostream>

#include "http.hpp"

int main() {
  const int port = std::getenv("PORT") ? std::stoi(std::getenv("PORT")) : 8080;
  const auto client_id =
      "smoke-" +
      std::to_string(
          std::chrono::steady_clock::now().time_since_epoch().count());
  for (int i = 0; i < 6; ++i) {
    http::Socket client(::socket(AF_INET, SOCK_STREAM, 0));
    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_port = htons(port);
    inet_pton(AF_INET, "127.0.0.1", &address.sin_addr);
    if (::connect(client.socket_fd, reinterpret_cast<sockaddr*>(&address),
                  sizeof(address)) < 0) {
      throw std::runtime_error(
          "Start the server before running the smoke test");
    }
    http::send_all(
        client.socket_fd,
        "POST /v1/chat HTTP/1.1\r\nHost: localhost\r\nX-Client-ID: " +
            client_id + "\r\nContent-Length: 0\r\nConnection: close\r\n\r\n");
    const auto response = http::read_headers(client.socket_fd);
    std::istringstream status_line(response);
    std::string http_version;
    int status_code;
    status_line >> http_version >> status_code;
    const auto headers = http::headers(response);
    if (status_code != (i == 5 ? 429 : 200) ||
        std::stoi(headers.at("x-ratelimit-remaining")) != std::max(0, 4 - i) ||
        std::stoll(headers.at("x-ratelimit-reset-ms")) < 0) {
      throw std::runtime_error("HTTP smoke test failed at request " +
                               std::to_string(i + 1));
    }
  }
  std::cout << "HTTP smoke test passed\n";
}
