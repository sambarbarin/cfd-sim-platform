# Architecture

## Vue d'ensemble
```mermaid
flowchart LR
  C[Client / k6] -->|POST /orders| API[order-api<br/>FastAPI]
  API -->|SQL| DB[(Postgres)]
  PF[pricing-feed<br/>Go] -->|SSE /prices/stream| API
  P[Prometheus] -.scrape /metrics.-> API
  P -.scrape /metrics.-> PF
  G[Grafana] --> P
```

## Vie d'un ordre
```mermaid
sequenceDiagram
  participant C as Client
  participant A as order-api
  participant F as pricing-feed
  participant D as Postgres
  F-->>A: tick (bid/ask)
  C->>A: POST /orders
  A->>A: prix = ask (BUY) ou bid (SELL)
  A->>D: INSERT ordre
  A-->>C: 201 + prix d'exécution
  C->>A: GET /positions
  A->>D: SELECT ordres
  A-->>C: net, P&L, marge
```

## Chaîne CI/CD
```mermaid
flowchart LR
  PR[Pull request] --> CI[lint + tests + Trivy + CodeQL]
  CI --> M[merge squash sur main]
  M --> RP[release-please]
  RP --> R[Release + tag]
  R --> IMG[Images GHCR + SBOM + provenance]
```
