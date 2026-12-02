# ADR 0003 — La CI ne lance pas `terraform apply`

- Date : 2026-12-02
- Statut : acceptée

## Contexte
Le cahier des charges (§6) prévoyait `terraform apply` à chaque push. Il faudrait donner au rôle CI
des droits de création IAM, dans un dépôt public.

## Options envisagées
1. `apply` en CI avec un rôle large.
2. Infrastructure appliquée en local ; la CI pousse l'image et met à jour le code des fonctions.

## Décision
Option 2 : le rôle CI reste limité à invoquer, mettre à jour le code, pousser l'image et lire les briques.

## Conséquences
Un changement dans `infra/` n'est pris en compte qu'après un `apply` manuel.
