// Package pricing génère des prix simulés par marche aléatoire.
package pricing

import (
	"math/rand"
	"sync"
	"time"
)

// Scale est le facteur d'échelle des prix : 100000 = 1.00000.
// Les prix sont des entiers pour éviter tout flottant sur des montants.
const Scale int64 = 100000

// Tick est une cotation bid/ask à un instant donné.
type Tick struct {
	Symbol string    `json:"symbol"`
	Bid    int64     `json:"bid"`
	Ask    int64     `json:"ask"`
	Time   time.Time `json:"time"`
}

// Instrument décrit un instrument simulé.
type Instrument struct {
	Symbol     string
	Start      int64 // prix initial (mid), en unités de Scale
	MaxStep    int64 // variation maximale par tick, en unités de Scale
	HalfSpread int64 // demi-spread, en unités de Scale
}

// DefaultInstruments retourne les instruments par défaut.
func DefaultInstruments() []Instrument {
	return []Instrument{
		{Symbol: "EURUSD", Start: 108000, MaxStep: 20, HalfSpread: 5},
		{Symbol: "US500", Start: 500000000, MaxStep: 50000, HalfSpread: 25000},
		{Symbol: "XAUUSD", Start: 260000000, MaxStep: 30000, HalfSpread: 15000},
	}
}

// Generator produit des ticks successifs pour chaque instrument.
type Generator struct {
	mu    sync.Mutex
	rng   *rand.Rand
	insts []Instrument
	mid   map[string]int64
}

// NewGenerator crée un générateur déterministe pour un seed donné.
func NewGenerator(insts []Instrument, seed int64) *Generator {
	g := &Generator{
		rng:   rand.New(rand.NewSource(seed)),
		insts: insts,
		mid:   make(map[string]int64, len(insts)),
	}
	for _, in := range insts {
		g.mid[in.Symbol] = in.Start
	}
	return g
}

// Next avance tous les instruments d'un pas et retourne les nouveaux ticks.
func (g *Generator) Next(now time.Time) []Tick {
	g.mu.Lock()
	defer g.mu.Unlock()

	ticks := make([]Tick, 0, len(g.insts))
	for _, in := range g.insts {
		step := g.rng.Int63n(2*in.MaxStep+1) - in.MaxStep
		m := g.mid[in.Symbol] + step
		if m < in.HalfSpread+1 {
			m = in.HalfSpread + 1
		}
		g.mid[in.Symbol] = m
		ticks = append(ticks, Tick{
			Symbol: in.Symbol,
			Bid:    m - in.HalfSpread,
			Ask:    m + in.HalfSpread,
			Time:   now.UTC(),
		})
	}
	return ticks
}
