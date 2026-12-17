# ADR 0003 — Pas de float pour l'argent

Statut : accepté

## Décision
Python `Decimal`, Go entiers mis à l'échelle (1e5), colonne `Numeric` en base.

## Conséquences
Évite les erreurs d'arrondi. Postgres renvoie des Decimal avec padding (cosmétique).
