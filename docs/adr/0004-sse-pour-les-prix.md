# ADR 0004 — SSE plutôt que WebSocket/gRPC

Statut : accepté

## Décision
Le flux de prix est unidirectionnel : Server-Sent Events sur HTTP.

## Conséquences
Simple, testable avec curl, reconnexion facile. Pas de multiplexage ni de typage fort comme gRPC.
