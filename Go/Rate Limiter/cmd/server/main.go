package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"strconv"
	"time"

	ratelimiter "example.com/rate-limiter"
)

func main() {
	strategy := os.Getenv("STRATEGY")
	if strategy == "" {
		strategy = "policy_a"
	}
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}
	limiter := ratelimiter.NewRateLimiter(strategy)
	router := http.NewServeMux()
	router.HandleFunc("GET /stats", func(response http.ResponseWriter, request *http.Request) {
		response.Header().Set("Content-Type", "application/json")
		json.NewEncoder(response).Encode(limiter.Stats())
	})
	completion := func(response http.ResponseWriter, request *http.Request) {
		clientID := request.Header.Get("X-Client-ID")
		if clientID == "" {
			clientID = "anonymous"
		}
		decision := limiter.Check(clientID, request.URL.Path, 5, 10_000, 5, 0.5)
		response.Header().Set("X-RateLimit-Remaining", strconv.Itoa(decision.Remaining))
		response.Header().Set("X-RateLimit-Reset-Ms", strconv.FormatInt(decision.ResetAfterMs, 10))
		response.Header().Set("X-RateLimit-Policy", strategy)
		if !decision.Allowed {
			http.Error(response, "Rate limit exceeded", http.StatusTooManyRequests)
			return
		}
		response.Header().Set("Content-Type", "application/json")
		json.NewEncoder(response).Encode(map[string]string{"reply": "Hello from " + request.URL.Path, "client": clientID, "policy": strategy})
	}
	router.HandleFunc("POST /v1/chat", completion)
	router.HandleFunc("POST /v1/complete", completion)
	server := &http.Server{Addr: "0.0.0.0:" + port, Handler: router, ReadHeaderTimeout: 5 * time.Second}
	fmt.Printf("Rate limiter listening on http://localhost:%s (policy=%s)\n", port, strategy)
	log.Fatal(server.ListenAndServe())
}
