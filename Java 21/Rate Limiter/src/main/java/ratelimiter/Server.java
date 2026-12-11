package ratelimiter;

import com.sun.net.httpserver.Headers;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;

import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.Set;
import java.util.concurrent.Executors;

/**
 * In-Memory Rate Limiter for an LLM API Gateway.
 *
 * <p>
 * The HTTP server is already implemented. Do not modify this file. Implement
 * the RateLimiter
 * class in RateLimiter.java.
 *
 * <p>
 * The active policy is selected with the STRATEGY environment variable:
 * policy_a or policy_b.
 */
public final class Server {
    static final int LIMIT = 5;
    static final long WINDOW_MS = 10_000;
    static final int CAPACITY = 5;
    static final double REFILL_RATE = 0.5;

    private static final int PORT = 8080;
    private static final Set<String> COMPLETION_ENDPOINTS = Set.of("/v1/chat", "/v1/complete");

    private final String strategy;
    private final RateLimiter limiter;

    private Server(String strategy) {
        this.strategy = strategy;
        this.limiter = new RateLimiter(strategy);
    }

    public static void main(String[] args) throws IOException {
        String strategy = System.getenv().getOrDefault("STRATEGY", "policy_a");
        if (!strategy.equals("policy_a") && !strategy.equals("policy_b")) {
            throw new IllegalArgumentException("Unsupported STRATEGY: " + strategy);
        }

        Server app = new Server(strategy);
        HttpServer http = HttpServer.create(new InetSocketAddress(PORT), 0);
        http.createContext("/", app::route);
        // Requests are handled on several threads at the same time.
        http.setExecutor(Executors.newFixedThreadPool(16));
        http.start();
        System.out.printf(
                "Rate limiter server listening on http://localhost:%d (policy=%s)%n",
                PORT, strategy);
    }

    private void route(HttpExchange exchange) throws IOException {
        try (exchange) {
            String path = exchange.getRequestURI().getPath();
            String method = exchange.getRequestMethod();
            try {
                if (COMPLETION_ENDPOINTS.contains(path) && method.equals("POST")) {
                    handleCompletion(exchange, path);
                } else if (path.equals("/stats") && method.equals("GET")) {
                    handleStats(exchange);
                } else {
                    send(exchange, 404, "text/plain; charset=utf-8", "Not found");
                }
            } catch (RuntimeException caughtError) {
                caughtError.printStackTrace();
                send(exchange, 500, "text/plain; charset=utf-8", "Internal server error");
            }
        }
    }

    private void handleCompletion(HttpExchange exchange, String endpoint) throws IOException {
        String clientId = exchange.getRequestHeaders().getFirst("X-Client-ID");
        if (clientId == null) {
            clientId = "anonymous";
        }

        Decision decision = limiter.check(clientId, endpoint, LIMIT, WINDOW_MS, CAPACITY, REFILL_RATE);

        Headers headers = exchange.getResponseHeaders();
        headers.set("X-RateLimit-Remaining", Integer.toString(decision.remaining()));
        headers.set("X-RateLimit-Reset-Ms", Long.toString(decision.resetAfterMs()));
        headers.set("X-RateLimit-Policy", strategy);

        if (!decision.allowed()) {
            send(exchange, 429, "text/plain; charset=utf-8", "Rate limit exceeded");
            return;
        }
        String body = "{\"reply\": "
                + json("Hello from " + endpoint)
                + ", \"client\": "
                + json(clientId)
                + ", \"policy\": "
                + json(strategy)
                + "}";
        send(exchange, 200, "application/json", body);
    }

    private void handleStats(HttpExchange exchange) throws IOException {
        Stats stats = limiter.stats();
        String body = "{\"strategy\": "
                + json(stats.strategy())
                + ", \"total_allowed\": "
                + stats.totalAllowed()
                + ", \"total_rejected\": "
                + stats.totalRejected()
                + ", \"active_keys\": "
                + stats.activeKeys()
                + "}";
        send(exchange, 200, "application/json", body);
    }

    private static void send(HttpExchange exchange, int status, String contentType, String body)
            throws IOException {
        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", contentType);
        exchange.sendResponseHeaders(status, bytes.length);
        try (OutputStream out = exchange.getResponseBody()) {
            out.write(bytes);
        }
    }

    private static String json(String value) {
        StringBuilder out = new StringBuilder("\"");
        for (char character : value.toCharArray()) {
            switch (character) {
                case '"' -> out.append("\\\"");
                case '\\' -> out.append("\\\\");
                default -> {
                    if (character < 0x20) {
                        out.append(String.format("\\u%04x", (int) character));
                    } else {
                        out.append(character);
                    }
                }
            }
        }
        return out.append('"').toString();
    }
}
