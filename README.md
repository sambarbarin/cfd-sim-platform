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

## Statut
Initialisation.
