.PHONY: help up down logs test test-go test-py lint fmt

PY := services/order-api/.venv/bin
GO ?= go

help:
	@grep -E '^[a-z-]+:' Makefile | cut -d: -f1

up: ## Lance la stack (copier .env.example vers .env avant)
	docker compose up --build -d

down:
	docker compose down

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
