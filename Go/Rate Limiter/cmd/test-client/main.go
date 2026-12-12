package main

import (
	"fmt"
	"io"
	"net/http"
	"os"
	"strconv"
	"time"
)

func main() {
	baseURL := os.Getenv("BASE_URL")
	if baseURL == "" {
		baseURL = "http://localhost:8080"
	}
	client := &http.Client{Timeout: 5 * time.Second}
	clientID := fmt.Sprintf("smoke-%d", time.Now().UnixNano())
	for i := 0; i < 6; i++ {
		request, err := http.NewRequest(http.MethodPost, baseURL+"/v1/chat", nil)
		if err != nil {
			panic(err)
		}
		request.Header.Set("X-Client-ID", clientID)
		response, err := client.Do(request)
		if err != nil {
			panic(err)
		}
		io.Copy(io.Discard, response.Body)
		response.Body.Close()
		expectedStatus := 200
		if i == 5 {
			expectedStatus = 429
		}
		if response.StatusCode != expectedStatus {
			panic(fmt.Sprintf("request %d: got %d, want %d", i+1, response.StatusCode, expectedStatus))
		}
		remaining, err := strconv.Atoi(response.Header.Get("X-RateLimit-Remaining"))
		if err != nil || remaining != max(0, 4-i) {
			panic("wrong remaining header")
		}
		resetAfterMs, err := strconv.ParseInt(response.Header.Get("X-RateLimit-Reset-Ms"), 10, 64)
		if err != nil || resetAfterMs < 0 {
			panic("invalid reset header")
		}
	}
	fmt.Println("HTTP smoke test passed")
}
