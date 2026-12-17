# ADR 0007 — Prometheus + Grafana, SLO sur POST /orders

Statut : accepté

## Décision
Métriques /metrics, logs JSON, dashboard provisionné, SLO 99,5 % et p95 300 ms.

## Conséquences
Reproductible via un profil compose. OpenTelemetry (traces) reporté.
