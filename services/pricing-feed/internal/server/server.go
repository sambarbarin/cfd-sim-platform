// Package server expose le flux de prix en HTTP (SSE) et un endpoint de santé.
package server

import (
	"encoding/json"
	"fmt"
	"net/http"
	"time"

	"github.com/prometheus/client_golang/prometheus/promhttp"

	"github.com/sambarbarin/cfd-sim-platform/services/pricing-feed/internal/pricing"
)

// New retourne le handler HTTP du service.
func New(gen *pricing.Generator, interval time.Duration) http.Handler {
	mux := http.NewServeMux()

	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		w.WriteHeader(http.StatusOK)
		_, _ = w.Write([]byte("ok"))
	})

	mux.Handle("GET /metrics", promhttp.Handler())

	mux.HandleFunc("GET /prices/stream", func(w http.ResponseWriter, r *http.Request) {
		flusher, ok := w.(http.Flusher)
		if !ok {
			http.Error(w, "streaming non supporté", http.StatusInternalServerError)
			return
		}
		streamClients.Inc()
		defer streamClients.Dec()

		w.Header().Set("Content-Type", "text/event-stream")
		w.Header().Set("Cache-Control", "no-cache")
		w.Header().Set("Connection", "keep-alive")

		ticker := time.NewTicker(interval)
		defer ticker.Stop()

		for {
			select {
			case <-r.Context().Done():
				return
			case now := <-ticker.C:
				for _, tk := range gen.Next(now) {
					b, err := json.Marshal(tk)
					if err != nil {
						continue
					}
					fmt.Fprintf(w, "event: tick\ndata: %s\n\n", b)
					ticksPublished.WithLabelValues(tk.Symbol).Inc()
				}
				flusher.Flush()
			}
		}
	})

	return mux
}
