package server

import (
	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/promauto"
)

var (
	ticksPublished = promauto.NewCounterVec(prometheus.CounterOpts{
		Name: "pricing_feed_ticks_published_total",
		Help: "Ticks publiés sur le flux SSE.",
	}, []string{"symbol"})

	streamClients = promauto.NewGauge(prometheus.GaugeOpts{
		Name: "pricing_feed_stream_clients",
		Help: "Clients actuellement connectés au flux de prix.",
	})
)
