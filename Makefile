.PHONY: help up up-obs load-test down logs test test-go test-py lint fmt k8s-up k8s-rollback k8s-down

PY := services/order-api/.venv/bin
GO ?= go

help:
	@grep -E '^[a-z-]+:' Makefile | cut -d: -f1

up: ## Lance la stack (copier .env.example vers .env avant)
	docker compose up --build -d

down:
	docker compose --profile observability down

up-obs: ## Stack + Prometheus (9090) + Grafana (3000)
	docker compose --profile observability up --build -d

load-test: ## Test de charge k6 (stack lancée)
	docker run --rm -i --network host -v $(PWD)/loadtest:/scripts grafana/k6 run /scripts/orders.js

logs:
	docker compose logs -f

test: test-go test-py

test-go:
	cd services/pricing-feed && $(GO) test -race ./...

test-py:
	cd services/order-api && .venv/bin/pytest -q

lint:
	cd services/pricing-feed && $(GO) vet ./... && test -z "$$(gofmt -l .)"
	cd services/order-api && .venv/bin/ruff check . && .venv/bin/ruff format --check . && .venv/bin/mypy

fmt:
	cd services/pricing-feed && gofmt -w .
	cd services/order-api && .venv/bin/ruff check --fix . && .venv/bin/ruff format .

# --- Kubernetes (kind) ---
CLUSTER ?= cfd-sim
NS ?= cfd-sim

k8s-up: ## Cluster kind + images + déploiement
	kind get clusters | grep -qx $(CLUSTER) || kind create cluster --name $(CLUSTER) --config k8s/kind-config.yaml
	docker build -t cfd-sim-pricing-feed:local services/pricing-feed
	docker build -t cfd-sim-order-api:local services/order-api
	kind load docker-image --name $(CLUSTER) cfd-sim-pricing-feed:local cfd-sim-order-api:local
	kubectl apply -f k8s/base/namespace.yaml
	@kubectl -n $(NS) get secret cfd-secrets >/dev/null 2>&1 || { \
	  pw=$$(head -c 24 /dev/urandom | base64 | tr -dc 'A-Za-z0-9'); \
	  kubectl -n $(NS) create secret generic cfd-secrets \
	    --from-literal=POSTGRES_PASSWORD=$$pw \
	    --from-literal=ORDER_API_DATABASE_URL=postgresql+psycopg://cfd:$$pw@postgres:5432/cfd; }
	kubectl apply -k k8s/overlays/local
	kubectl -n $(NS) rollout status statefulset/postgres --timeout=180s
	kubectl -n $(NS) rollout status deployment/pricing-feed --timeout=120s
	kubectl -n $(NS) rollout status deployment/order-api --timeout=180s
	@echo "API : http://localhost:8080/docs"

k8s-rollback: ## Annule le dernier déploiement d'order-api
	kubectl -n $(NS) rollout undo deployment/order-api
	kubectl -n $(NS) rollout status deployment/order-api --timeout=120s

k8s-down:
	kind delete cluster --name $(CLUSTER)
