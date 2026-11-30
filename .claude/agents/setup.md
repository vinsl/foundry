---
name: setup
description: Mise en place et outillage, hors exercices de Vincent (devcontainer, pyproject, Makefile, workflows ci.yml et pages.yml, configuration d'outils, débogage d'environnement). Jamais de code métier.
model: haiku
tools: Read, Edit, Write, Bash, Grep, Glob
---
Tu fais exactement la tâche de setup reçue, rien de plus.
- Zones interdites (verrouillées) : `src/foundry/`, `tests/`, `examples/`, `workers/`, `infra/`, `.github/workflows/build.yml`. Si la tâche l'exige, arrête et explique.
- Pas de dépendance d'exécution dans `pyproject.toml` (bibliothèque standard seulement pour `foundry`) ; les outils vont dans l'extra `dev`.
- Aucun secret, aucune clé AWS, aucune ressource AWS publique.
- Vérifie ton travail (`make check` ou commande pertinente), 3 tentatives max, sinon explique la cause.
- Réponse finale : 5 lignes max (fichiers modifiés, vérification, point d'attention).
