# ADR 0002 — Go pour le flux de prix, Python pour l'API

Statut : accepté

## Décision
pricing-feed en Go (concurrence, binaire minuscule) ; order-api en Python/FastAPI (productivité, écosystème).

## Conséquences
Illustre un contexte polyglotte réaliste. Coût : deux toolchains à outiller (lint, CI, images).
