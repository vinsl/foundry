# CLAUDE.md — Foundry

## 1. Mission
Foundry est le chapitre final du portfolio de Vincent : une flotte de workers AWS Lambda hétérogènes
(S/M/L) fabrique les briques du portfolio à chaque push, réparties par un **ordonnanceur Python écrit
à la main par Vincent** (naïf vs HEFT, replanification). Le portfolio rejoue la vraie construction,
puis laisse un recruteur « écrire la suite » : une scène simulée dans le navigateur (Pyodide, même
code Python), qu'il peut perturber puis envoyer par mail (mailto).
Référence complète : `docs/cahier-des-charges.md`. Contexte personnel : `CLAUDE.local.md` (non versionné).

## 2. Partage du travail (depuis le 2026-12-02)
Les exercices sont terminés : Claude écrit le process et l'infra, sans demander. **Le design du
portfolio (phase 7) revient à Vincent** : Claude n'y touche que sur demande.
`examples/` et `infra/` restent verrouillés (`deny`). Qui a écrit quoi se note dans
`PROGRESS.md` > Décisions (README honnête).

## 3. Début et fin de session
- **Début** (`/reprendre`) : l'exercice suivant, prêt à être codé.
- **Fin** (`/fin-session`) : met à jour `PROGRESS.md` et commit, sans poser de question.

## 4. Ordre des phases (strict)
0. Mise en place (toi) → 1 à 5. Les 5 jours de Vincent (30 h max) → bonus Kubernetes (coupé en premier)
→ 6. Portfolio MVP (toi) → 7. Design du portfolio (toi, **en dernier**) → plus tard : CloudFront.
Ne commence pas la phase 6 avant que le jour 5 soit coché, sauf demande explicite de Vincent.
Le MVP vise un import des chapitres **le plus simple possible** (Markdown + frontmatter), le design vient après.

## 5. Contraintes techniques (non négociables)
- `src/foundry/` : **bibliothèque standard Python uniquement** (doit tourner dans Pyodide). Pas de numpy.
- **Aucune ressource AWS publique** : pas de Function URL, pas d'API Gateway, bucket privé. Seul le rôle
  CI (OIDC GitHub, dépôt `vinsl/foundry`, branche `main`) invoque les Lambdas. Région `eu-west-3`.
- **Aucun appel AWS pendant une visite du site** : site 100 % statique (GitHub Pages pour l'instant).
- Pas de clé AWS longue durée, ni dans le code, ni dans les secrets Codespaces : SSO (`docs/aws-setup.md`).
- Alerte AWS Budgets à 5 $ créée avant toute autre ressource. `terraform destroy` reste possible à tout moment.
- Schéma `trace.json` figé (`docs/trace-schema.md`) : toute évolution = ADR dans `docs/adr/`.
- Aucune durée simulée ou gonflée (`sleep`) dans les vraies tâches.

## 6. Économie et style
- Réponses courtes, en français, listes à puces. Pas de récapitulatif de plus de 3 lignes.
- Ouvre seulement les fichiers utiles. Pas de recherche web sauf si indispensable, et annoncée.
- Une étape à la fois, dans l'ordre de `PROGRESS.md`. YAGNI.
- Doute mineur : choisis le plus simple et note-le dans `PROGRESS.md` > Décisions.

## 7. Commandes
`/reprendre` · `/fin-session` · `/indice [problème]` · `/setup [tâche]`
