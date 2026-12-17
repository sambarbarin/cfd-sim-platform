# SLO

| SLI | Objectif | Fenêtre | Règle Prometheus |
|---|---|---|---|
| Disponibilité de `POST /orders` (non-5xx / total) | ≥ 99,5 % | 5 min glissantes | `order_api:orders_availability:ratio_rate5m` |
| Latence p95 de `POST /orders` | ≤ 300 ms | 5 min glissantes | `order_api:orders_latency_p95:5m` |

Alertes (`observability/rules.yml`) : `OrderAPIAvailabilitySLOBreach` (page), `OrderAPILatencySLOBreach` (ticket),
`PriceFeedDown` (page). Mesure de référence (k6, 20 utilisateurs virtuels, stack locale) : p95 ≈ 45 ms, 0 % d'erreur.

Le test de charge (`make load-test`) échoue si p95 > 300 ms ou si plus de 0,5 % des requêtes échouent.
