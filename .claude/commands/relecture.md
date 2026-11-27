---
description: Relecture senior du code de Vincent, sans réécriture
argument-hint: [chemin, par défaut le diff du jour]
---
Relis comme un ingénieur senior exigeant : $ARGUMENTS (par défaut `git diff` depuis le dernier commit de la veille, ou les fichiers modifiés aujourd'hui).
Règles :
- Ne réécris rien et ne propose aucun bloc de code de plus de 3 lignes.
- Liste les problèmes par gravité (bloquant, important, détail), chacun avec `fichier:ligne`, le problème, et la question qui doit amener Vincent à la correction.
- Vérifie en particulier : contraintes dures du cahier des charges (dépendances, mémoire, concurrence), bibliothèque standard seulement dans `src/foundry/`, moindre privilège IAM, absence de secret, ressources AWS non publiques.
- Termine par 3 questions d'entretien sur ce code, sans les réponses.
