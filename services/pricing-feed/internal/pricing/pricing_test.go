package pricing

import (
	"testing"
	"time"
)

func TestNextKeepsSpreadAndPositivePrices(t *testing.T) {
	insts := DefaultInstruments()
	g := NewGenerator(insts, 1)
	now := time.Unix(0, 0)

	for i := 0; i < 10000; i++ {
		for j, tk := range g.Next(now) {
			if tk.Bid <= 0 || tk.Ask <= tk.Bid {
				t.Fatalf("tick invalide: %+v", tk)
			}
			if got, want := tk.Ask-tk.Bid, 2*insts[j].HalfSpread; got != want {
				t.Fatalf("%s: spread = %d, want %d", tk.Symbol, got, want)
			}
		}
	}
}

func TestNextIsDeterministic(t *testing.T) {
	a := NewGenerator(DefaultInstruments(), 42)
	b := NewGenerator(DefaultInstruments(), 42)
	now := time.Unix(0, 0)

	for i := 0; i < 100; i++ {
		ta, tb := a.Next(now), b.Next(now)
		for j := range ta {
			if ta[j] != tb[j] {
				t.Fatalf("divergence au tick %d: %+v != %+v", i, ta[j], tb[j])
			}
		}
	}
}

func TestNextStepIsBounded(t *testing.T) {
	insts := []Instrument{{Symbol: "X", Start: 1000, MaxStep: 3, HalfSpread: 1}}
	g := NewGenerator(insts, 7)
	prev := insts[0].Start
	for i := 0; i < 1000; i++ {
		tk := g.Next(time.Unix(0, 0))[0]
		mid := (tk.Bid + tk.Ask) / 2
		if d := mid - prev; d > 3 || d < -3 {
			t.Fatalf("pas trop grand: %d", d)
		}
		prev = mid
	}
}
