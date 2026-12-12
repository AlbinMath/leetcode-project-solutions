package ratelimiter

type Decision struct {
	Allowed      bool
	Remaining    int
	ResetAfterMs int64
}

type Stats struct {
	Strategy      string `json:"strategy"`
	TotalAllowed  int64  `json:"total_allowed"`
	TotalRejected int64  `json:"total_rejected"`
	ActiveKeys    int    `json:"active_keys"`
}
