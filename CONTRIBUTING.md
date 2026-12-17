# Contribuer

## Workflow
1. Une issue décrit chaque changement.
2. Branche depuis `main` : `feat/<sujet>`, `fix/<sujet>`, `chore/<sujet>`, `docs/<sujet>`.
3. Commits en [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `chore:`, `docs:`, `test:`, `ci:`).
4. Petite PR liée à l'issue (`Closes #N`), CI verte, puis squash merge.

## Règles
- `main` est protégée : pas de push direct.
- Aucune donnée ni code professionnel : tout est fictif.
- Aucun secret dans le dépôt (utiliser `.env`, ignoré par git).
- Ajouter ou mettre à jour les tests avec chaque changement.
