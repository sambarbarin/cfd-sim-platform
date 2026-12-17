# cfd-sim-platform

Mini plateforme de trading CFD **simulée** (projet d'entraînement, données 100 % fictives).

## Objectifs
- Bonnes pratiques GitHub : issues, PR, Actions, sécurité, protections de branche
- Workflow avec GitHub Copilot
- DevOps : Docker, Kubernetes, observabilité

## Architecture prévue
- `pricing-feed` (Go) : flux de prix simulé
- `order-api` (Python/FastAPI) : ordres et positions
- Postgres, Docker Compose, puis kind + Prometheus/Grafana

## Démarrage rapide
```bash
cp .env.example .env     # puis changer POSTGRES_PASSWORD
make up                  # pricing-feed :8081, order-api :8000, postgres
curl -XPOST localhost:8000/orders -H 'content-type: application/json' \
  -d '{"symbol":"EURUSD","side":"BUY","quantity":"100"}'
curl localhost:8000/positions
```
Documentation interactive de l'API : http://localhost:8000/docs

Développement : `make test`, `make lint`, `make fmt` (Go 1.23 et un venv dans `services/order-api/.venv`).

## Statut
MVP : flux de prix simulé, ordres au marché, positions, P&L et marge. CI, K8s et observabilité à venir.
