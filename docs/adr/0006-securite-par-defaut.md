# ADR 0006 — Sécurité par défaut

Statut : accepté

## Décision
Branch protection, secret scanning, CodeQL, Trivy, pods non-root et NetworkPolicies deny-all.

## Conséquences
Les checks obligatoires bloquent les régressions ; le secret Postgres est généré au déploiement, jamais commité.
