---
applyTo: "services/order-api/**/*.py"
---
- Python 3.12, FastAPI, typage strict (mypy), formatage et lint avec ruff.
- Modèles Pydantic pour les entrées/sorties ; `Decimal` pour tous les montants.
- Tests avec pytest dans `services/order-api/tests`.
- Migrations avec Alembic ; jamais de SQL brut non paramétré.
