---
applyTo: "services/pricing-feed/**/*.go"
---
- Go idiomatique : `gofmt`, `go vet`, erreurs retournées et enrobées (`%w`), `context.Context` en premier paramètre.
- Tests table-driven avec `go test -race ./...`.
- Pas de variable globale mutable ; gérer l'arrêt propre (signaux) et la concurrence explicitement.
