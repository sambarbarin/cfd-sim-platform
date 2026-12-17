package server

import (
	"bufio"
	"context"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/sambarbarin/cfd-sim-platform/services/pricing-feed/internal/pricing"
)

func TestHealthz(t *testing.T) {
	srv := httptest.NewServer(New(pricing.NewGenerator(pricing.DefaultInstruments(), 1), time.Millisecond))
	defer srv.Close()

	resp, err := http.Get(srv.URL + "/healthz")
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		t.Fatalf("status = %d", resp.StatusCode)
	}
}

func TestStreamEmitsTicks(t *testing.T) {
	srv := httptest.NewServer(New(pricing.NewGenerator(pricing.DefaultInstruments(), 1), time.Millisecond))
	defer srv.Close()

	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	req, _ := http.NewRequestWithContext(ctx, http.MethodGet, srv.URL+"/prices/stream", nil)
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()

	if ct := resp.Header.Get("Content-Type"); ct != "text/event-stream" {
		t.Fatalf("content-type = %q", ct)
	}
	sc := bufio.NewScanner(resp.Body)
	for sc.Scan() {
		if strings.HasPrefix(sc.Text(), "data: ") && strings.Contains(sc.Text(), `"symbol":"EURUSD"`) {
			return
		}
	}
	t.Fatal("aucun tick EURUSD reçu")
}
