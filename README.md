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

Développement : `make test`, `make lint`, `make fmt` (Go 1.26 et un venv dans `services/order-api/.venv`).

## Kubernetes (kind)
Prérequis : `docker`, `kind`, `kubectl`.
```bash
make k8s-up         # cluster kind, build + chargement des images, déploiement Kustomize
curl localhost:8080/readyz
make k8s-rollback   # annule le dernier déploiement d'order-api
make k8s-down       # supprime le cluster
```
Manifests dans `k8s/` (base + overlay `local`) : pods non-root et en lecture seule, probes, PDB, NetworkPolicies
(deny par défaut), migrations Alembic en initContainer. Le mot de passe Postgres est généré à la volée dans un Secret, jamais commité.

## Statut
MVP : flux de prix simulé, ordres au marché, positions, P&L et marge. CI, K8s et observabilité à venir.
