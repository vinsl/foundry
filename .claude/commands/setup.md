---
description: Déléguer une tâche de mise en place au sous-agent setup
argument-hint: [tâche de setup]
---
Délègue au sous-agent `setup` la tâche suivante, avec une consigne précise (fichiers à toucher, critère de réussite) : $ARGUMENTS
Si la tâche touche la zone Vincent (voir CLAUDE.md §2), refuse et explique pourquoi en une ligne.
Après son retour, vérifie le résultat (`make check` ou la commande pertinente) et résume en 3 lignes.
