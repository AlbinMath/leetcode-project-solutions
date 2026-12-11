import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Candidate-visible smoke test.
 *
 * <p>
 * A quick behavioral check for burst limits, isolation, and recovery after
 * waiting. It is not
 * the primary concurrency grader.
 *
 * <p>
 * Start the server first, then run this file in another terminal:
 * {@code java TestClient.java}
 */
public class TestClient {
    static final String BASE_URL = "http://localhost:8080";
    static final int LIMIT = 5;
    static final long WINDOW_MS = 10_000;
    static final double REFILL_RATE = 0.5;

    static final HttpClient CLIENT = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .connectTimeout(Duration.ofSeconds(15))
            .build();

    record ServerStats(String strategy, long totalAllowed, long totalRejected, long activeKeys) {
    }

    public static void main(String[] args) {
        try {
            ServerStats stats = getStats();
            check(
                    stats.totalAllowed() == 0 && stats.totalRejected() == 0,
                    "Server stats are not fresh. Restart the server before running"
                            + " TestClient.java");

            String strategy = stats.strategy();
            check(
                    strategy.equals("policy_a") || strategy.equals("policy_b"),
                    "Unknown strategy: " + strategy);

            expectCounts("/v1/chat", "alice", LIMIT + 1, LIMIT, 1, "same-key burst");
            expectCounts("/v1/chat", "bob", 1, 1, 0, "client isolation");
            expectCounts("/v1/complete", "alice", 1, 1, 0, "endpoint isolation");

            if (strategy.equals("policy_a")) {
                Thread.sleep(WINDOW_MS + 100);
                HttpResponse<String> response = burst("/v1/chat", "alice", 1).get(0);
                check(response.statusCode() == 200, "policy_a recovery failed");
                String remaining = response.headers().firstValue("X-RateLimit-Remaining").orElse("");
                check(remaining.equals(Integer.toString(LIMIT - 1)), "policy_a remaining mismatch");
                ServerStats finalStats = getStats();
                check(
                        finalStats.equals(new ServerStats("policy_a", LIMIT + 3, 1, 3)),
                        "unexpected final stats: " + finalStats);
            } else {
                Thread.sleep((long) (2 / REFILL_RATE * 1000) + 100);
                expectCounts("/v1/chat", "alice", 3, 2, 1, "policy_b refill");
                ServerStats finalStats = getStats();
                check(
                        finalStats.equals(new ServerStats("policy_b", LIMIT + 4, 2, 3)),
                        "unexpected final stats: " + finalStats);
            }

            System.out.println("ALL TESTS PASSED");
        } catch (AssertionError caughtError) {
            System.out.println("TEST FAILED: " + caughtError.getMessage());
            System.exit(1);
        } catch (IOException | CompletionException caughtError) {
            System.out.println("HTTP ERROR: " + caughtError);
            System.out.println("Make sure the server is running first.");
            System.exit(1);
        } catch (Exception caughtError) {
            System.out.println("FATAL ERROR: " + caughtError);
            System.exit(1);
        }
    }

    static List<HttpResponse<String>> burst(String endpoint, String clientId, int count) {
        List<CompletableFuture<HttpResponse<String>>> pending = new ArrayList<>();
        for (int i = 0; i < count; i++) {
            HttpRequest request = HttpRequest.newBuilder(URI.create(BASE_URL + endpoint))
                    .header("X-Client-ID", clientId)
                    .timeout(Duration.ofSeconds(15))
                    .POST(HttpRequest.BodyPublishers.noBody())
                    .build();
            pending.add(CLIENT.sendAsync(request, HttpResponse.BodyHandlers.ofString()));
        }
        return pending.stream().map(CompletableFuture::join).toList();
    }

    static void expectCounts(
            String endpoint,
            String clientId,
            int count,
            int expectedOk,
            int expectedBlocked,
            String label) {
        List<HttpResponse<String>> responses = burst(endpoint, clientId, count);
        long ok = responses.stream()
                .filter(localResponse -> localResponse.statusCode() == 200)
                .count();
        long blocked = responses.stream()
                .filter(localResponse -> localResponse.statusCode() == 429)
                .count();

        check(ok == expectedOk, label + ": expected " + expectedOk + " allowed, got " + ok);
        check(
                blocked == expectedBlocked,
                label + ": expected " + expectedBlocked + " rejected, got " + blocked);
    }

    static ServerStats getStats() throws IOException, InterruptedException {
        HttpRequest request = HttpRequest.newBuilder(URI.create(BASE_URL + "/stats"))
                .timeout(Duration.ofSeconds(15))
                .GET()
                .build();
        HttpResponse<String> response = CLIENT.send(request, HttpResponse.BodyHandlers.ofString());
        if (response.statusCode() != 200) {
            throw new IOException("GET /stats returned " + response.statusCode());
        }
        String body = response.body();
        return new ServerStats(
                field(body, "strategy", "\"([^\"]*)\""),
                Long.parseLong(field(body, "total_allowed", "(\\d+)")),
                Long.parseLong(field(body, "total_rejected", "(\\d+)")),
                Long.parseLong(field(body, "active_keys", "(\\d+)")));
    }

    static String field(String json, String name, String valuePattern) throws IOException {
        Matcher localMatcher = Pattern.compile("\"" + name + "\"\\s*:\\s*" + valuePattern).matcher(json);
        if (!localMatcher.find()) {
            throw new IOException("/stats response has no " + name + ": " + json);
        }
        return localMatcher.group(1);
    }

    static void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
