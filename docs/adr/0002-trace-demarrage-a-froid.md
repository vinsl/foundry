# ADR 0002 — Démarrage à froid et identifiants de workers dans `trace.json`

- Date : 2026-11-30
- Statut : acceptée

## Contexte
Les vitesses apprises (jour 5) se calculent sur les durées de la trace, qui ne distinguaient pas
l'initialisation de l'exécution. L'exemple écrivait `M-2`, l'ordonnanceur produit `M_2`.
Aucune trace n'a encore été produite.

## Options envisagées
1. Inclure l'initialisation dans `start_s`..`end_s`, sans la signaler.
2. Ajouter `cold_start_s` à chaque tâche et reprendre les identifiants de l'ordonnanceur.

## Décision
Option 2 : l'apprentissage peut séparer vitesse et démarrage à froid, sans conversion d'identifiants.
`schema_version` reste à 1, faute de trace existante.

## Conséquences
L'orchestrateur doit mesurer l'initialisation de chaque instance (jour 4).
