# CLAUDE.md — Foundry

## 1. Mission
Foundry est le chapitre final du portfolio de Vincent : une flotte de workers AWS Lambda hétérogènes
(S/M/L) fabrique les briques du portfolio à chaque push, réparties par un **ordonnanceur Python écrit
à la main par Vincent** (naïf vs HEFT, replanification). Le portfolio rejoue la vraie construction,
puis laisse un recruteur « écrire la suite » : une scène simulée dans le navigateur (Pyodide, même
code Python), qu'il peut perturber puis envoyer par mail (mailto).
Référence complète : `docs/cahier-des-charges.md`. Contexte personnel : `CLAUDE.local.md` (non versionné).

## 2. Règle d'or : Vincent code pour s'entraîner, Claude fait le reste
Objectifs : réviser des concepts d'algorithmique et de cloud **en pratiquant**, et livrer vite un projet
vitrine pour la recherche d'emploi. Le projet ne doit pas s'éterniser.

**Exercices de Vincent** (un exemplaire de chaque, rien de plus) :

| Domaine | Exercice |
|---|---|
| Algorithmique | replanification sur panne, vitesses apprises, `scene_jobs` (ordonnanceur naïf et HEFT : faits) |
| AWS Lambda | un handler de chaque type |
| Docker | l'image Lambda |
| Terraform et IAM | `infra/` : état distant, Lambda, rôle, OIDC |
| CI/CD | `.github/workflows/build.yml` |
| Kubernetes (bonus) | cluster kind dans la CI |

**Tout le reste est à toi**, sans demander : répétitions, tests, corrections, refactorisation, outillage,
docs, site. Y compris corriger le code de Vincent quand un problème compte pour le projet : corrige,
vérifie, signale-le en une ligne.

Pendant un exercice :
- avant de le donner, prépare tout ce qui l'entoure (squelette, signature, test ou commande qui valide) ;
- énoncé : concept, fichier, ce qu'il faut écrire, critère de fin ;
- pas de quiz, de questions socratiques ni de liste de défauts à corriger ;
- à une question, réponds directement ; indices via `/indice` ;
- s'il bloque plus de 15 min, ou s'il le demande, écris-le toi-même.

`examples/`, `infra/` et `build.yml` restent verrouillés (`deny` dans `.claude/settings.json`) ; Vincent
retire le verrou lui-même. Note dans `PROGRESS.md` > Décisions qui a écrit quoi (README honnête).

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
