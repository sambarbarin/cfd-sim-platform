# Instructions Copilot — cfd-sim-platform

Mini plateforme de trading CFD **simulée** (projet d'entraînement, données fictives uniquement).

## Architecture
- `services/pricing-feed` : Go, flux de prix simulé (marche aléatoire).
- `services/order-api` : Python 3.12 + FastAPI, ordres, positions, P&L, marge.
- Postgres, Docker Compose, puis Kubernetes (kind), Prometheus/Grafana.

## Conventions
- Commits Conventional Commits ; branches `feat/*`, `fix/*`, `chore/*`, `docs/*`.
- Une issue = une petite PR ; ne jamais pousser sur `main`.
- Toujours ajouter ou mettre à jour les tests.
- Montants financiers : jamais de `float` (Python `Decimal`, Go entiers ou décimal).
- Aucun secret en dur ; configuration par variables d'environnement (`.env.example`).
- Logs structurés (JSON) ; pas de données personnelles ni professionnelles.

## Commandes
Voir le `Makefile` quand il existe (`make test`, `make lint`, `make up`).
