# cfd-sim-platform

Mini plateforme de trading CFD **simulée** (projet d'entraînement, données 100 % fictives).

## Objectifs
- Bonnes pratiques GitHub : issues, PR, Actions, sécurité, protections de branche
- Workflow avec GitHub Copilot
- DevOps : Docker, Kubernetes, observabilité

## Architecture
- `pricing-feed` (Go) : flux de prix simulé
- `order-api` (Python/FastAPI) : ordres et positions
- Postgres, Docker Compose, kind, Prometheus/Grafana

Diagrammes : [docs/architecture.md](docs/architecture.md). Décisions : [docs/adr](docs/adr/README.md).

## Lancer en local

### Option A — Docker Compose (recommandé)
Prérequis : Docker + Compose.
```bash
cp .env.example .env     # puis changer POSTGRES_PASSWORD
make up                  # postgres + pricing-feed :8081 + order-api :8000
curl -XPOST localhost:8000/orders -H 'content-type: application/json' \
  -d '{"symbol":"EURUSD","side":"BUY","quantity":"100"}'
curl localhost:8000/positions
make down
```
API interactive : http://localhost:8000/docs

Avec observabilité (Prometheus :9090, Grafana :3000, login `admin` / `GRAFANA_PASSWORD` ou `admin`) :
```bash
make up-obs
make load-test           # k6 : génère du trafic, le dashboard « CFD Sim » se remplit
```

### Option B — Sans Docker
Prérequis : Go 1.26, Python 3.12.
```bash
# terminal 1 : flux de prix
cd services/pricing-feed && PRICING_ADDR=:8081 go run ./cmd/pricing-feed

# terminal 2 : API (SQLite, aucune base à installer)
cd services/order-api
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
export ORDER_API_DATABASE_URL=sqlite:///./dev.db
export ORDER_API_PRICING_FEED_URL=http://localhost:8081/prices/stream
.venv/bin/alembic upgrade head
.venv/bin/uvicorn app.main:app --port 8000
```

### Option C — Kubernetes (kind)
Voir la section ci-dessous (`make k8s-up`).

### Développement
`make test`, `make lint`, `make fmt`.

## Observabilité
Métriques Prometheus sur `/metrics` (order-api et pricing-feed), logs JSON, dashboard Grafana provisionné,
règles d'alerte SLO. Détails : [docs/slo.md](docs/slo.md) et [docs/runbook.md](docs/runbook.md).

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
MVP : flux de prix simulé, ordres au marché, positions, P&L et marge. CI/CD, Kubernetes et observabilité en place ; documentation (ADR, diagrammes) en place.
