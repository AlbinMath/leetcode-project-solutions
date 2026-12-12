#pragma once

#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>

#include <algorithm>
#include <cctype>
#include <cerrno>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>

namespace http {
struct Socket {
  int socket_fd;
  explicit Socket(int value) : socket_fd(value) {
    if (socket_fd < 0) {
      throw std::runtime_error("socket failed");
    }
  }
  ~Socket() { ::close(socket_fd); }
  Socket(const Socket&) = delete;
  Socket& operator=(const Socket&) = delete;
};

inline void send_all(int socket_fd, const std::string& data) {
  std::size_t sent = 0;
  while (sent < data.size()) {
    const auto bytes_transferred =
        ::send(socket_fd, data.data() + sent, data.size() - sent, MSG_NOSIGNAL);
    if (bytes_transferred < 0 && errno == EINTR) {
      continue;
    }
    if (bytes_transferred <= 0) {
      throw std::runtime_error("send failed");
    }
    sent += static_cast<std::size_t>(bytes_transferred);
  }
}

inline std::string read_headers(int socket_fd) {
  timeval timeout{5, 0};
  setsockopt(socket_fd, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout));
  setsockopt(socket_fd, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof(timeout));
  std::string data;
  char buffer[4096];
  while (data.find("\r\n\r\n") == std::string::npos) {
    const auto bytes_transferred = ::recv(socket_fd, buffer, sizeof(buffer), 0);
    if (bytes_transferred < 0 && errno == EINTR) {
      continue;
    }
    if (bytes_transferred <= 0 || data.size() + bytes_transferred > 16384) {
      throw std::runtime_error("invalid HTTP headers");
    }
    data.append(buffer, static_cast<std::size_t>(bytes_transferred));
  }
  return data;
}

inline std::map<std::string, std::string> headers(const std::string& data) {
  std::map<std::string, std::string> result;
  std::istringstream input(data);
  std::string line;
  std::getline(input, line);
  while (std::getline(input, line) && line != "\r") {
    const auto colon = line.find(':');
    if (colon == std::string::npos) {
      continue;
    }
    auto key = line.substr(0, colon);
    std::transform(
        key.begin(), key.end(), key.begin(),
        [](unsigned char character) { return std::tolower(character); });
    auto value = line.substr(colon + 1);
    const auto begin = value.find_first_not_of(" \t");
    const auto end = value.find_last_not_of(" \t\r");
    result[key] =
        begin == std::string::npos ? "" : value.substr(begin, end - begin + 1);
  }
  return result;
}

inline std::string quote(const std::string& value) {
  const char* hex = "0123456789abcdef";
  std::string result = "\"";
  for (unsigned char character : value) {
    if (character == '"' || character == '\\') {
      result += '\\';
      result += character;
    } else if (character < 32) {
      result += "\\u00";
      result += hex[character >> 4];
      result += hex[character & 15];
    } else {
      result += character;
    }
  }
  return result + '"';
}

inline void reply(int socket_fd, int status, const std::string& body,
                  const std::string& extra = "") {
  const std::string reason = status == 200   ? "OK"
                             : status == 429 ? "Too Many Requests"
                             : status == 404 ? "Not Found"
                                             : "Internal Server Error";
  send_all(socket_fd, "HTTP/1.1 " + std::to_string(status) + " " + reason +
                          "\r\nConnection: close\r\nContent-Type: "
                          "application/json\r\nContent-Length: " +
                          std::to_string(body.size()) + "\r\n" + extra +
                          "\r\n" + body);
}
}  // namespace http
