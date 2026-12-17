# ADR 0001 — Monorepo

Statut : accepté

## Décision
Les deux services et l'infra vivent dans un seul dépôt.

## Conséquences
Une issue = une PR, CI avec path filters, versions et releases coordonnées (release-please). Inconvénient : CI plus complexe, couplage des releases.
