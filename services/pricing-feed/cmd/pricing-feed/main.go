package main

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"strconv"
	"syscall"
	"time"

	"github.com/sambarbarin/cfd-sim-platform/services/pricing-feed/internal/pricing"
	"github.com/sambarbarin/cfd-sim-platform/services/pricing-feed/internal/server"
)

func envOr(key, def string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return def
}

func main() {
	logger := slog.New(slog.NewJSONHandler(os.Stdout, nil))

	addr := envOr("PRICING_ADDR", ":8081")
	intervalMs, err := strconv.Atoi(envOr("PRICING_INTERVAL_MS", "500"))
	if err != nil || intervalMs <= 0 {
		logger.Error("PRICING_INTERVAL_MS invalide")
		os.Exit(1)
	}
	seed, err := strconv.ParseInt(envOr("PRICING_SEED", strconv.FormatInt(time.Now().UnixNano(), 10)), 10, 64)
	if err != nil {
		logger.Error("PRICING_SEED invalide")
		os.Exit(1)
	}

	gen := pricing.NewGenerator(pricing.DefaultInstruments(), seed)
	srv := &http.Server{
		Addr:              addr,
		Handler:           server.New(gen, time.Duration(intervalMs)*time.Millisecond),
		ReadHeaderTimeout: 5 * time.Second,
	}

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	go func() {
		logger.Info("démarrage", "addr", addr)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			logger.Error("serveur arrêté", "err", err)
			os.Exit(1)
		}
	}()

	<-ctx.Done()
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		logger.Error("arrêt forcé", "err", err)
	}
}
